#!/usr/bin/env python3
"""Check that SKILL.md has the form of an Agent Skill and still points at PROMPT.md.

Repository tooling, not instrument: this file is outside `scripts/` and
`scripts/MANIFEST`, and asks nothing of a review.

It holds what breaks without a word. Clients differ in the frontmatter they
accept: Claude Code 2.1.354 lists a skill whose frontmatter the format's
reference validator refuses, so loading in one client shows little. And a
skill whose pointer is dead loads as if nothing were wrong; that validator
passes it, and the agent is left to review from memory. So each of these fails
here:

- frontmatter that is missing, a line of it that is not one `key: value` in
  plain text, a value YAML reads as something other than text, or a field
  given twice;
- a field outside the five in FIELDS. The format defines one more, `metadata`,
  which takes more than a line; its validator refuses the rest
  (https://agentskills.io/specification);
- a `name` other than `diffract`: the format wants the folder's name, and that
  is the folder a clone makes;
- a `description` that is missing or over 1024 characters;
- no link to PROMPT.md, or none to its last section, because SKILL.md tells
  the agent to read that far. A link in a comment, a code fence or a code span
  is none;
- a script for the finished review that it does not name, or one it names that
  does not exist;
- Diffract's own version: AGENTS.md, house rule 4, names the files that carry
  it, and SKILL.md is not one of them.

It reads form. Whether a sentence in SKILL.md is right, or restates a rule of
the protocol, CONTRIBUTING.md's Release Gates leave to a reader.

Run from anywhere:  python3 tools/check_skill.py
Exit code 0 = every check passes; 1 = at least one failure (each is printed).
Standard library only.
"""

import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
from check_review import outside_fences  # noqa: E402

NAME = 'diffract'
FIELDS = ('name', 'description', 'license', 'compatibility', 'allowed-tools')
MAX_DESCRIPTION = 1024
# One word that YAML reads as nothing, as true or false, or as a number or date.
NOT_TEXT = r'(?i)null|true|false|yes|no|on|off|y|n|\d\S*'
FOR_THE_FINISHED_REVIEW = {'scripts/render_scorecard.py', 'scripts/check_review.py'}


def read(name, failures):
    """A repository file's contents, or None with a recorded failure."""
    try:
        with open(os.path.join(ROOT, name), encoding='utf-8') as handle:
            return handle.read()
    except OSError as e:
        failures.append(f'cannot read {name}: {e.strerror}')
        return None


def frontmatter(text, failures):
    """{field: value}; a line that is not plain `key: value` is a failure."""
    block = re.match(r'---\n(.*?)\n---\n', text, re.S)
    if not block:
        failures.append('SKILL.md does not open with frontmatter between two --- lines')
        return None
    fields = {}
    for line in block.group(1).split('\n'):
        key = line.split(':')[0]
        if key in fields:
            failures.append(f'SKILL.md frontmatter gives {key!r} twice')
        field = re.match(r'[a-z-]+: ([A-Za-z0-9].*)$', line)
        # `: ` and ` #` end a plain value, or break it, depending on the reader.
        if not field or re.search(r': |:$| #|\s$', field.group(1)):
            failures.append(f'SKILL.md frontmatter: {line[:50]!r} is not one '
                            '"key: value" line of plain text')
            fields[key] = None
        elif key not in FIELDS:
            failures.append(f'SKILL.md frontmatter: {key!r} is not one of '
                            f'{", ".join(FIELDS)}')
        elif re.fullmatch(NOT_TEXT, field.group(1)):
            failures.append(f'SKILL.md frontmatter: {line[:50]!r} has a value that YAML '
                            'does not read as text')
            fields[key] = None
        else:
            fields[key] = field.group(1)
    return fields


def check_fields(fields, failures):
    for key in ('name', 'description'):
        if key not in fields:
            failures.append(f'SKILL.md frontmatter has no {key!r}')
    name, description = fields.get('name'), fields.get('description')
    if name and name != NAME:
        failures.append(f'SKILL.md is named {name!r}, not {NAME!r}, the folder a clone makes')
    if description and len(description) > MAX_DESCRIPTION:
        failures.append(f'SKILL.md description is {len(description)} characters, '
                        f'over {MAX_DESCRIPTION}')


def visible(text):
    """The lines a reader sees as prose: no comment, no fence, no link in a code span."""
    lines = re.sub(r'<!--.*?-->', '', text, flags=re.S).split('\n')
    return [re.sub(r'(`+)(.+?)\1', lambda code: '' if '](' in code[2] else code[0], line)
            for line, live in zip(lines, outside_fences(lines)) if live]


def check_pointer(text, prompt, failures):
    """The links to PROMPT.md: one at least, and one to its last section."""
    links = re.findall(r'\[([^\]]+)\]\(PROMPT\.md(?:#([\w-]+))?\)', '\n'.join(visible(text)))
    if not links:
        failures.append('SKILL.md does not link to PROMPT.md')
        return
    last = [line[3:].strip() for line in visible(prompt) if line.startswith('## ')][-1]
    anchor = re.sub(r'\s', '-', re.sub(r'[^\w\s-]', '', last.lower()))
    if (last, anchor) not in links:
        failures.append(f'SKILL.md does not link to the last section of PROMPT.md, '
                        f'[{last}](PROMPT.md#{anchor}), so the agent is not told to read that far')


def check_scripts(text, failures):
    named = set(re.findall(r'scripts/[\w-]+\.py', text))
    for script in sorted(FOR_THE_FINISHED_REVIEW - named):
        failures.append(f'SKILL.md does not name {script}')
    for script in sorted(named):
        if not os.path.isfile(os.path.join(ROOT, script)):
            failures.append(f'SKILL.md names {script}, which does not exist')


def main():
    failures = []
    text, prompt = read('SKILL.md', failures), read('PROMPT.md', failures)
    if text is not None:
        fields = frontmatter(text, failures)
        if fields is not None:
            check_fields(fields, failures)
        check_scripts(text, failures)
        if prompt is not None:
            check_pointer(text, prompt, failures)
            version = re.search(r'\*\*Version: ([\d.]+)\*\*', prompt)
            if version and re.search(rf'(?<![\d.]){re.escape(version.group(1))}(?!\.?\d)', text):
                failures.append(f'SKILL.md states the version, {version.group(1)}; AGENTS.md, '
                                'house rule 4, names the files that carry it')
    if failures:
        for failure in failures:
            print(f'FAIL: {failure}')
        return 1
    print('SKILL.md has the form of a skill and points at PROMPT.md')
    return 0


if __name__ == '__main__':
    sys.exit(main())
