#!/usr/bin/env python3
"""Mechanical form checks for a Diffract review.

Takes a review and the artifact(s) it reviewed, and reports form violations:
missing or misordered lens sections, nothing-found lenses without cognitive
anchoring, a missing CHECK table or competing-hypotheses block, missing
mandated sections, illegal verdict or severity values, Scorecard rows that
are absent, repeated, not in the template or in disagreement with the
Findings Index, index rows with an empty `Line(s)` cell or, from 0.6.0, a line
outside the artifact,
an index block that is missing or says something else than the table,
and Evidence quotes that do not appear verbatim at the place they cite.

This checks form, never judgment. It cannot tell you whether a finding is
real, whether its severity is right, or whether a lens was applied well.
What it does check, it names in its output: a pass states each check by
name, so a pass on a conforming review is distinguishable from a pass that
never looked (issue: cycle-6 OBS-1).

The normative lens list, the Scorecard row set, the mandated traces, and
every closed vocabulary are read at runtime from the machine-readable
specification block fenced in PROMPT.md, not hard-coded and not scraped from
its prose, so the enforced form follows the instrument (issue #51). `--prompt` overrides which
PROMPT.md that is; the default is the one shipped beside this script, and
the run reports which file it used. Point it at a PROMPT.md belonging to the
artifact under review and the artifact defines the norm it is judged by —
the hazard PROMPT.md states for `render_scorecard.py`, one step removed.

  python3 scripts/check_review.py REVIEW.md --artifact PATH [--artifact PATH]
  python3 scripts/check_review.py REVIEW.md --no-artifact

`--no-artifact` is for a review whose artifact is not available, such as an
anonymized example. It skips the checks that need the artifact — artifact
hashes, the existence of a cited place, and Evidence quote verification — and says so
in its output. It refuses any review that carries an Evidence quote, or
whose Integrity governor requires one per finding: a quote that is present
is verified or the review fails, and without the artifact it cannot be
verified (#54).

Exit code 0 = all checks pass; 1 = at least one failure (each is printed).
"""

import argparse
import collections
import hashlib
import html
import json
import os
import re
import sys

# How a finding ID is recognised in a table or a citation: wider than the
# grammar, on purpose. A row whose ID breaks PROMPT.md's grammar is found here
# and then failed by index_rows against the grammar PROMPT.md defines, rather
# than passed over as if it were not a finding at all.
ID_SHAPE = r'[A-Z0-9]{2,4}-\d+'
CYCLE_SHAPE = r'0*[1-9][0-9]{0,8}'
# What PROMPT.md says of a finding that seems to have no place.
MISSING = 'a finding about something missing cites where it belongs, or line 1'

# The traces a review must carry, and the vocabulary every check below
# applies, are read from PROMPT.md's machine-readable specification block
# (issue #51). They were constants here until then, held to PROMPT.md by a
# release gate that searched its prose for each phrase.
SPEC_BLOCK = re.compile(r'^```json diffract-spec\n(.*?)^```[ \t]*$', re.S | re.M)



def plain(text):
    """Strip markdown emphasis so cell values compare as literal strings."""
    return re.sub(r'[*`]', '', text).strip()


def split_row(line):
    """The raw cells of a table row written `| a | b |`, or None.

    A row in any other form is one only by its place in a table, which one
    line cannot show: row_cells() reads those.

    Escape-aware: `\\|` is a literal pipe inside a cell, as in GitHub's
    table syntax, and does not end the cell. Splitting on every `|` shifted
    every column after a cell that contained one, and failed a correct review
    with "illegal verdict" or a missing Scorecard row — PROMPT.md writes the
    Cobra levels pipe-separated, so restating them in a Governors row was
    enough (cycle-6 VAR-3, issue #43). Cells come back stripped but still
    escaped, so a caller that rewrites a row can write it back unchanged;
    `unescape()` gives the value.
    """
    line = line.rstrip()
    if not re.match(r'\|(?:.*(?<!\\))?\|$', line):
        return None
    cells = re.split(r'(?<!\\)\|', line[1:-1])
    return [c.strip() for c in cells]


# A line that opens another block, and so ends a table with no blank line
# between: a heading, a quote, a list item, a fence, a thematic break, a
# footnote, or HTML. Each part follows what GitHub's renderer does: one of its
# block-level tags opens a block with text after it, any other tag only when it
# stands alone on the line.
BLOCK_START = re.compile(
    r'#{1,6}(?:[ \t]|$)|>|[-+*](?:[ \t]|$)|\d{1,9}[.)](?:[ \t]|$)|`{3,}[^`]*$|~~~'
    r'|([-_*])[ \t]*(?:\1[ \t]*){2,}$|\[\^[^\]\s]+\]:'
    r'|<!--|<\?|<![A-Z]|<!\[CDATA\[|<(?i:script|pre|style|textarea)(?:[ \t]|>|$)'
    r'|</?(?i:address|article|aside|base|basefont|blockquote|body|caption'
    r'|center|col|colgroup|dd|details|dialog|dir|div|dl|dt|fieldset|figcaption'
    r'|figure|footer|form|frame|frameset|h[1-6]|head|header|hr|html|iframe'
    r'|legend|li|link|main|menu|menuitem|nav|noframes|ol|optgroup|option|p'
    r'|param|section|source|summary|table|tbody|td|tfoot|th|thead|title|tr'
    r'|track|ul)(?:[ \t]|/?>|$)'
    r'|</[A-Za-z][A-Za-z0-9-]*\s*>$'
    r'|<[A-Za-z][A-Za-z0-9-]*(?:\s+[A-Za-z_:][\w.:-]*'
    r"""(?:\s*=\s*(?:[^\s"'=<>`]+|'[^']*'|"[^"]*"))?)*\s*/?>$""")


def split_loose(text):
    """The raw cells of a row's text, with either outer pipe or without it."""
    text = re.sub(r'(?<!\\)\|$', '', re.sub(r'^\|', '', text))
    return [c.strip() for c in re.split(r'(?<!\\)\|', text)]


def loose_row(line):
    """The raw cells GitHub reads in a line that stands in a table, or None.

    None for a line that ends the table instead: a blank one, a `|` alone, one
    indented by four columns or more, or one that opens another block.
    """
    text = line.strip(' \t\r')
    wide = line.expandtabs(4)
    if (text in ('', '|') or len(wide) - len(wide.lstrip(' ')) > 3
            or BLOCK_START.match(text)):
        return None
    return split_loose(text)


def row_cells(lines):
    """Per line, the raw cells of the table row it is, or None.

    GitHub needs neither outer pipe on a row and allows an indent of up to
    three spaces, and under a table's header it takes every line for a row
    until the table ends, one with no pipe at all included. Read by
    split_row() alone, such a row was on the page and in no count (issue #64).
    A header in that form is known by the rule row below it, which GitHub
    requires to be of the same width.
    """
    out, inside = [], False
    for line, below in zip(lines, [*lines[1:], '']):
        cells = split_row(line)
        if cells is None:
            cells = loose_row(line)
            if cells and not inside:
                rule = loose_row(below) if '|' in below else None
                if not (rule and is_rule(rule) and len(rule) == len(cells)):
                    cells = None
        inside = cells is not None
        out.append(cells)
    return out


def unescape(cell):
    """A cell's value: escaped pipes restored and emphasis stripped."""
    return plain(cell.replace('\\|', '|'))


def wrong_width(where, cells, want):
    """The failure for a table row that is not `want` cells wide.

    Every reader of a mandated table names a row of the wrong width rather
    than dropping it: an unescaped `|` inside a cell ends it (PROMPT.md, the
    literal-pipe rule), and a dropped row surfaced later as "Scorecard has no
    'Governors' row", or as nothing at all (issue #43, D1).
    """
    first = unescape(cells[0]) if cells else ''
    # The hint only where it is the likely cause: a row too narrow has lost a
    # cell, and no pipe escape restores one.
    hint = ': a literal | inside a cell is written \\|' if len(cells) > want else ''
    columns = 'column' if len(cells) == 1 else 'columns'
    return (f'{where} row {first[:40]!r} is {len(cells)} {columns}, expected '
            f'{want}{hint}')


# A rule row (`|---|:--:|`) is one whose every cell is dashes with optional
# colons. At least one dash: `^:?-*:?$` also matched an empty cell, so a row
# of empty cells was dropped as a rule row and never read (issue #43, D1).
RULE_CELL = re.compile(r'^:?-+:?$')


def is_rule(cells):
    return all(RULE_CELL.match(c) for c in cells)


def table_parts(body):
    """(rows, rules, strays, heads, openers) of the tables in a body.

    The rule row is the line straight after a table's header: GFM reads only
    that one as the rule. `rules` holds those, `strays` every other row whose
    cells are all dashes, and `rows` everything else, header included. A stray
    used to be dropped as a rule row wherever it sat; GFM renders it as a data
    row, so a reader that dropped it read a table GitHub does not show (issue
    #43, D1). `heads` holds each table's header, the row above its rule row,
    by position: a reader that skips its header by content skipped a data row
    that merely repeated it. `openers` holds the first row of each run of rows
    with no rule row under it, and a rule row with nothing above it is in no
    list: GitHub shows no table there, and table_faults() says so (issue #65).
    """
    rows, rules, strays, heads, openers = [], [], [], [], []
    at, first = 0, None
    for cells in row_cells(body.split('\n')):
        if cells is None:
            at = 0
            continue
        if at == 0:
            first = cells
            if not is_rule(cells):
                rows.append(cells)
                openers.append(cells)
        elif not is_rule(cells):
            rows.append(cells)
        elif at == 1:
            rules.append(cells)
            heads.append(first)
            if is_rule(first):
                rows.append(first)
            else:
                openers.pop()
        else:
            strays.append(cells)
        at += 1
    return rows, rules, strays, heads, openers


# What may stand before the `|` of a row that GitHub shows in a quote or a list.
ROW_MARK = re.compile(r'(?:>|[-+*]|\d{1,9}[.)])\s*(?=\|)')


def table_faults(where, heading, body, is_row):
    """The failure for each part of a mandated table GitHub does not show as one.

    Every reader checked the rows and none checked the table, so an index with
    no rule row, which GitHub shows as a paragraph of pipes, and one cut in two
    by a blank line both passed (issue #65). `body` has its fenced lines
    emptied. `is_row(opens, cells)` says whether a line that stands in no table
    is one of this table's rows all the same, given whether it opens with `|`:
    without both outer pipes no reader reads it, and none said so. Two whole
    tables pass, since GitHub shows every row of both.
    """
    lines = body.split('\n')
    runs, cut, inside, above = [], [], False, 0
    for i, (line, cells) in enumerate(zip(lines, row_cells(lines))):
        if cells is None:
            text = ROW_MARK.sub('', line.strip(), count=1)
            loose = [unescape(c) for c in split_loose(text)]
            if is_row(text.startswith('|'), loose):
                cut.append((loose[0], 1, i))
        elif inside:
            runs[-1].append(cells)
        else:
            runs.append([cells])
            if len(runs) == 1 and i and is_rule(cells):
                # The line above is no header to GitHub, or it would be in this
                # run. If it could be a row, its width is what differs. It is
                # not named as cut off as well.
                head = loose_row(lines[i - 1]) or []
                above = len(head) if len(head) > 1 else 0
                cut = [found for found in cut if found[2] != i - 1]
        inside = cells is not None
    ruled = [len(run) > 1 and is_rule(run[1]) for run in runs]
    if not runs:
        return [f'no table in "{heading}" that GitHub shows outside a fence, '
                f'a quote and a list']
    faults = []
    if any(ruled):
        cut += [(unescape(run[0][0]), len(run), None)
                for run, has_rule in zip(runs, ruled) if not has_rule]
    elif not is_rule(runs[0][0]):
        faults.append(f'{where} table has no rule row (|---|) below its first '
                      f'row: GitHub shows no table')
    elif above:
        faults.append(f'{where} table has a header row of {above} '
                      f'columns above a rule row of {len(runs[0][0])}: GitHub '
                      f'shows no table')
    else:
        faults.append(f'{where} table has no header row above its rule row: '
                      f'GitHub shows no table')
    for first, count, _ in cut:
        more = f', with the {count - 1} below it,' if count > 1 else ''
        faults.append(f'{where} row {first[:40]!r}{more} is outside the table: '
                      f'GitHub shows it as text, not as a row')
    return faults


def is_header(cells, heads):
    """Whether these cells are, by identity, one of table_parts()'s heads."""
    return any(cells is head for head in heads)


def repeated_header(where, cells):
    """The failure for a data row that repeats the header's first cell."""
    return (f'{where} row {unescape(cells[0])[:40]!r} repeats the header but is '
            f'not the table\'s header: GitHub shows it as a data row')


def misplaced_header(where, cells):
    """The failure for a header-position row that is not the header.

    The row above a rule row is what GitHub shows as the header, so a finding
    there is a finding no reader may skip: skipped by position, it was dropped
    and the seed score undercounted without a word (issue #43, D1).
    """
    return (f'{where} row {unescape(cells[0])[:40]!r} is above the rule row: '
            f'GitHub shows it as the header, not as a row')


def rule_rows(body):
    """Cells of each table's rule row: the rows table_rows drops.

    GFM does not render a table whose rule row is not the header's width, so
    a reader that drops rule rows must still name one of the wrong width.
    """
    return table_parts(body)[1]


def stray_rules(where, body):
    """The failure for each all-dash row that is not a table's rule row."""
    return [f'{where} row {unescape(cells[0])[:40]!r} is all dashes below the '
            f'rule row: GitHub shows it as a data row'
            for cells in table_parts(body)[2]]


def table_rows(body):
    """Raw cells of every table row in a body; rule rows and strays dropped.

    A caller that reads a mandated table names the strays with stray_rules().
    """
    return table_parts(body)[0]


# `* * *` opens like a list item and is a line across the page.
THEMATIC_BREAK = re.compile(r'([-_*])[ \t]*(?:\1[ \t]*){2,}$')
FENCE = re.compile(r' {0,3}(`{3,}(?=[^`]*$)|~{3,})')
LIST_MARK = re.compile(r'(?:[-+*]|\d{1,9}[.)])(?: +|$)')


def item_starts(text, indent, base):
    """Columns where the text of each list item opened by a line begins.

    `text` stands at column `indent`, in a block whose own text begins at
    `base`. One line may open several items: `- 1. text`.
    """
    starts = []
    while indent - base < 4 and not THEMATIC_BREAK.match(text):
        mark = LIST_MARK.match(text)
        if not mark:
            break
        marker, rest = mark.group().rstrip(' '), text[mark.end():]
        gap = mark.end() - len(marker)
        # Five spaces or more: the item opens with code, one space in.
        base = indent + len(marker) + (gap if rest and gap < 5 else 1)
        starts.append(base)
        text, indent = rest, indent + mark.end()
    return starts


def outside_fences(lines):
    """Per line, whether it sits outside a fenced block."""
    return read_fences(lines)[0]


def read_fences(lines):
    """(live, fences, texts): per line whether it sits outside a fenced block,
    the [first line, closing line or None] of every such block, and per line
    whether it is paragraph text that stands in no list and no quote.

    A fence is three or more backticks or tildes, and only a line of at least
    as many of the same, and nothing else, closes it. Any line with three
    backticks used to open or close one: a table inside a ~~~ block was read as
    a table, and a fence quoted in a longer one ended it (issue #65).

    Four columns or more to the right of the text it belongs to, a marker is
    code and no fence. That text begins at column 0, or where the innermost
    open list item's does: any indent under a list used to count as the item's
    own, so a `~~~` in code there hid the rest of the review (issue #82). A
    fence may open on the item's own line, and it ends where the item does.
    """
    fence, base, items, live, fences, texts = None, 0, [], [], [], []
    # Whether the line above is in a paragraph, in a quote, an item with no text.
    prose = quoted = empty = False
    # Whether the line above is more of a quote's paragraph, without the `>`.
    lazy = False
    for at, line in enumerate(lines):
        texts.append(False)
        wide = line.expandtabs(4).rstrip()
        text = wide.lstrip(' ')
        indent = len(wide) - len(text)
        if fence and text and indent < base:
            fence = None
        if fence:
            live.append(False)
            if (indent - base < 4 and text.startswith(fence)
                    and not text.strip(fence[0])):
                fence = None
                fences[-1][1] = at
            continue
        if not text:
            # A blank line ends an item that has no text yet.
            items = items[:-1] if empty else items
            prose = empty = False
            live.append(True)
            continue
        empty = False
        around = [start for start in items if start <= indent]
        base = around[-1] if around else 0
        opens = indent - base < 4 and BLOCK_START.match(text)
        lazy = (quoted or lazy) and prose and not opens
        if prose and not opens and around != items:
            # More of an item's paragraph, however far to the left it stands.
            live.append(True)
            continue
        if around != items or quoted:
            prose = False
        items = around
        if indent - base > 3:
            # Code, or more of the paragraph above it: neither opens a block.
            live.append(True)
            texts[-1] = prose and not items and not lazy
            continue
        # Inside a paragraph only a bullet or a 1 opens an item, and no empty one.
        if not (prose and LIST_MARK.match(text)
                and not re.match(r'(?:[-+*]|0*1[.)]) +\S', text)):
            starts = item_starts(text, indent, base)
            items = items + starts
            rest = wide[starts[-1]:] if starts else text
            empty = not rest
            inner = re.sub(r'^(?: {0,3}> ?)+', '', rest)
            quoted = inner != rest
            prose = bool(re.match(r' {0,3}\S', inner)) and not BLOCK_START.match(inner.strip())
            mark = FENCE.match(rest)
            if mark:
                fence, base = mark.group(1), items[-1] if items else 0
                fences.append([at, None])
        live.append(not fence)
        texts[-1] = prose and not items and not quoted and not lazy
    return live, fences, texts


UNDERLINE = re.compile(r' {0,3}(=+|-+)[ \t\r]*$')
# A line that only defines a link: `[name]: address`. It is not on the page.
LINK_DEFINITION = re.compile(r' {0,3}\[[^\]]+\]:')
# How a block of HTML ends, by how it opens. Any other ends at a blank line.
HTML_ENDS = (
    (re.compile(r'<!--'), re.compile(r'-->')),
    (re.compile(r'<\?'), re.compile(r'\?>')),
    (re.compile(r'<!\[CDATA\['), re.compile(r'\]\]>')),
    (re.compile(r'<![A-Z]'), re.compile(r'>')),
    (re.compile(r'<(?:script|pre|style|textarea)(?:[ \t]|>|$)', re.I),
     re.compile(r'</(?:script|pre|style|textarea)>', re.I)),
)
BLANK = re.compile(r'^\s*$')


def underlined_headings(lines):
    """(line, depth, text) of every heading that is underlined, not marked `#`.

    `===` under a paragraph makes it a heading of level 1, `---` one of level
    2, and the whole paragraph is the heading's text. The same dashes are a
    line across the page under a table, a list, a quote or a blank line, and
    nothing at all in a fence or in HTML (issue #93).
    """
    live, _, texts = read_fences(lines)
    rows = row_cells(lines)
    found, start, html = [], None, None
    for at, line in enumerate(lines):
        if html:
            html = None if html.search(line) else html
            continue
        mark = UNDERLINE.match(line)
        if start is not None and live[at] and mark:
            text = ' '.join(part.strip() for part in lines[start:at])
            found.append((start, 1 if mark.group(1)[0] == '=' else 2, text))
            start = None
            continue
        tag = re.match(r' {0,3}(<.*)', line)
        if live[at] and tag and BLOCK_START.match(tag.group(1)):
            start = None
            html = next((end for opens, end in HTML_ENDS if opens.match(tag.group(1))), BLANK)
            html = None if html.search(tag.group(1)) else html
            continue
        if not texts[at] or rows[at] is not None:
            start = None
        elif start is None and not LINK_DEFINITION.match(line):
            start = at
    return found


def heading_span(lines, name, level=None, prefix=False, underlined=False):
    """(start, end) line indices of the named heading's section, or None.

    The one section locator in this file. A heading matches only at the start
    of a line, only outside a fenced block, and — where a level is given —
    only at that level; the section runs to the next heading of the same or
    higher level.

    Every section lookup here used to be `str.split()` on the literal heading
    text. That reads a heading quoted inside an Evidence block as the section
    itself, and the Integrity rule requires a review of Diffract to quote
    Diffract's own headings verbatim, so a conforming self-review could not
    pass this checker (cycle-7 SHI-1). The same substring matching made a
    `§ Heading` citation resolve to a template copy inside a fence (VAR-6).

    With `underlined`, a heading underlined with `===` or `---` counts too, as
    a cited artifact may be written that way (issue #93). A review's own
    headings are the ones PROMPT.md gives it, and those are marked `#`.
    """
    want = re.sub(r'\s+', ' ', plain(name)).strip().lower()
    live = outside_fences(lines)
    heads = []
    for i, line in enumerate(lines):
        m = re.match(r'^(#+)\s+(.*)$', line)
        if live[i] and m:
            heads.append((i, len(m.group(1)), m.group(2)))
    if underlined:
        heads = sorted(heads + underlined_headings(lines))
    for at, (i, depth, text) in enumerate(heads):
        if level is not None and depth != level:
            continue
        head = re.sub(r'\s+', ' ', plain(text)).strip().lower()
        if head != want and not (prefix and head.startswith(want)):
            continue
        return i, next((j for j, other, _ in heads[at + 1:] if other <= depth), len(lines))
    return None


def section(review, name, level=None):
    """The named section's body text, or None. Heading line excluded."""
    lines = review.split('\n')
    span = heading_span(lines, name, level=level, prefix=True)
    return None if span is None else '\n'.join(lines[span[0] + 1:span[1]])


def stated_at_line_start(lines, phrase):
    """Whether a heading or bold label outside a fence carries this phrase.

    Presence, not parsing: a step's trace may be a heading at any level or a
    bold label, and reviews use both. Requiring line start and excluding
    fences keeps a review that merely *quotes* the phrase from satisfying it.
    """
    live = outside_fences(lines)
    pattern = re.compile(r'^(?:#+\s+|\*\*)[^\n]*' + re.escape(phrase), re.I)
    return any(live[i] and pattern.match(line) for i, line in enumerate(lines))



def read_text(path):
    with open(path) as handle:
        return handle.read()


def default_prompt():
    """PROMPT.md next to this script's repository root."""
    return os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'PROMPT.md')


# What the specification block must hold, and the type of each entry. A
# block that breaks this shape is one failure and an empty vocabulary, never
# an exception in whichever check first touched the missing part.
SPEC_SHAPE = {
    'lenses': list, 'question_set': dict, 'verdicts': list, 'severities': list,
    'confidences': list, 'tags': list, 'config': dict, 'lens_output': dict,
    'scorecard_rows': list, 'lenses_run_form': str, 'index': dict, 'traces': dict,
}
SPEC_ITEMS = {
    'lenses': ('name', 'icon', 'prefix', 'question'),
    'question_set': ('name', 'prefix'),
    'config': ('keys', 'values', 'defaults', 'ranges'),
    'lens_output': ('always', 'nothing_found'),
    'index': ('format', 'fields', 'place_fields'),
    'traces': ('mandated', 'conditional'),
}


def spec_shape_failures(data):
    """Every way the parsed block departs from SPEC_SHAPE, as messages."""
    if not isinstance(data, dict):
        return ['is not a JSON object']
    wrong = []
    for key, kind in SPEC_SHAPE.items():
        if not isinstance(data.get(key), kind):
            wrong.append(f'{key!r} is missing or not a {kind.__name__}')
    if wrong:
        return wrong
    for lens in data['lenses']:
        if not (isinstance(lens, dict) and all(
                isinstance(lens.get(k), str) for k in SPEC_ITEMS['lenses'])):
            wrong.append(f'lens entry {lens!r} lacks one of {SPEC_ITEMS["lenses"]}')
    for key in ('question_set', 'config', 'lens_output', 'index', 'traces'):
        for item in SPEC_ITEMS[key]:
            if item not in data[key]:
                wrong.append(f'{key!r} has no {item!r}')
    if not (type(data['index'].get('format')) is int
            and isinstance(data['index'].get('fields'), dict)
            and isinstance(data['index'].get('place_fields'), list)):
        wrong.append("'index' needs a number, an object and a list")
    if '{run}' not in data['lenses_run_form'] or '{total}' not in data['lenses_run_form']:
        wrong.append("'lenses_run_form' names neither {run} nor {total}")
    for kind in ('mandated', 'conditional'):
        for trace in data['traces'].get(kind) or []:
            if not (isinstance(trace, dict) and isinstance(trace.get('name'), str)
                    and isinstance(trace.get('purpose'), str)):
                wrong.append(f'{kind} trace {trace!r} lacks a name or purpose')
            elif kind == 'conditional' and not isinstance(trace.get('when_confidence'), str):
                wrong.append(f'conditional trace {trace["name"]!r} has no when_confidence')
    ranges = data['config'].get('ranges')
    for key, span in (ranges.items() if isinstance(ranges, dict) else []):
        if not (isinstance(span, list) and len(span) == 2
                and all(isinstance(n, int) for n in span)):
            wrong.append(f'range for {key!r} is not [low, high]')
    return wrong


def spec(prompt_path, failures):
    """PROMPT.md's machine-readable specification block, parsed, or {}.

    The one place the scripts read PROMPT.md's closed lists from. Before
    issue #51 each list was scraped out of the prose at its own site by its
    own regex, and a rule that lived in no list (the mandated traces) was a
    constant here, held to PROMPT.md by a phrase search. The block is fenced
    in PROMPT.md itself, so a reviewer reads the same lists the scripts do,
    and `scripts/check.py` fails the release when it and the prose disagree.
    """
    try:
        text = read_text(prompt_path)
    except OSError as e:
        failures.append(f'{prompt_path}: cannot read: {e}')
        return {}
    blocks = SPEC_BLOCK.findall(text)
    if len(blocks) != 1:
        failures.append(f'{prompt_path}: expected one ```json diffract-spec block, '
                        f'found {len(blocks)}')
        return {}
    try:
        data = json.loads(blocks[0])
    except ValueError as e:
        failures.append(f'{prompt_path}: the diffract-spec block is not valid JSON: {e}')
        return {}
    wrong = spec_shape_failures(data)
    if wrong:
        failures.extend(f'{prompt_path}: diffract-spec block: {w}' for w in wrong)
        return {}
    return data


def normative_lens_rows(prompt_path, failures):
    """(icon and name, question) per lens, in order, from the spec block.

    `scripts/check.py` diffs README's lens table against this rather than
    reading PROMPT.md a second time: two copies of an anti-drift parser are
    themselves something to drift.
    """
    lenses = spec(prompt_path, failures).get('lenses', [])
    if lenses and len(lenses) != 10:
        failures.append(f'{prompt_path}: expected 10 lenses, the spec block has {len(lenses)}')
    return [(f"{lens['icon']} {lens['name']}", lens['question']) for lens in lenses]


def normative_lenses(prompt_path, failures):
    """The ten lens names, in order, without their icons."""
    return [lens['name'] for lens in spec(prompt_path, failures).get('lenses', [])]


# The Scorecard row set of the instrument that produced a review. 0.4.0 and
# later are read from PROMPT.md; earlier reviews are frozen evidence (see
# CONTRIBUTING.md, Release Gates) and are checked against the set that was
# normative when they were written. This stays here, not in the spec block:
# PROMPT.md specifies the current instrument, and a superseded row list in it
# would be a second specification of the past (issue #41, call 1).
PRE_040_ROWS = [
    'Reviewer', 'Artifact', 'Instrument', 'Governors', 'Entry checks',
    'Findings raised', 'Major findings raised', 'Fixed', 'Cobra-skipped',
    'Compass-skipped', 'Integrity-discarded', 'PDCA cycles run', 'Lenses run',
    'Most productive lens', 'Estimated remaining Majors', 'Calibration', 'Tags',
]


def normative_scorecard_rows(prompt_path, failures):
    """The Scorecard rows, in order, from the spec block.

    Read rather than hard-coded for the same reason the lens list is: a row
    added to the template is a row the checker must require, and a checker
    that has to be edited in step with the document it enforces will
    eventually not be (issue #39).
    """
    data = spec(prompt_path, failures)
    rows = data.get('scorecard_rows', [])
    if data and not rows:
        failures.append(f'{prompt_path}: the spec block lists no Scorecard rows')
    return rows


def normative_vocabulary(prompt_path, failures):
    """Every closed vocabulary PROMPT.md enumerates, from its spec block.

    Hard-coded once, so a value added to PROMPT.md failed every review that
    used it, against the wrong instrument and without saying so (cycle-6
    W5H-3); then scraped from the prose, one regex per site (#39, #41); now
    read from the block (#51), which `scripts/check.py` holds to the prose.
    The keys are the ones the callers have always used.
    """
    data = spec(prompt_path, failures)
    vocab = {key: [] for key in (
        'verdicts', 'severities', 'confidences', 'tags', 'config_keys',
        'literals_always', 'literals_nothing_found', 'traces_mandated',
        'traces_conditional')}
    vocab.update(config_values={}, config_defaults={}, config_ranges={},
                 id_prefixes={}, lenses_run_form='', index_format=0,
                 index_fields={}, place_fields=[])
    if not data:
        return vocab
    for key in ('verdicts', 'severities', 'confidences'):
        vocab[key] = list(data[key])
    vocab['tags'] = sorted(data['tags'])
    config = data['config']
    vocab['config_keys'] = list(config['keys'])
    vocab['config_values'] = {k: list(v) for k, v in config['values'].items()}
    vocab['config_defaults'] = dict(config['defaults'])
    vocab['config_ranges'] = {k: tuple(v) for k, v in config['ranges'].items()}
    # Finding IDs are `<lens abbreviation>-<n>`. The checker accepted any two
    # to four capitals before, a grammar PROMPT.md never stated (issue #41).
    vocab['id_prefixes'] = {lens['name']: lens['prefix'] for lens in data['lenses']}
    vocab['id_prefixes'][data['question_set']['name']] = data['question_set']['prefix']
    # Text both lens-output templates carry is required of every lens
    # section; text only Output B carries, of a lens that found nothing.
    vocab['literals_always'] = list(data['lens_output']['always'])
    vocab['literals_nothing_found'] = list(data['lens_output']['nothing_found'])
    vocab['lenses_run_form'] = data['lenses_run_form'].replace(
        '{total}', str(len(data['lenses'])))
    vocab['index_format'] = data['index']['format']
    vocab['index_fields'] = dict(data['index']['fields'])
    vocab['place_fields'] = list(data['index']['place_fields'])
    vocab['traces_mandated'] = [(t['name'], t['purpose'])
                                for t in data['traces']['mandated']]
    vocab['traces_conditional'] = [(t['name'], t['purpose'], t['when_confidence'])
                                   for t in data['traces']['conditional']]

    for key in ('verdicts', 'severities', 'confidences', 'tags', 'config_keys',
                'config_values', 'id_prefixes', 'index_fields', 'place_fields', 'literals_always',
                'literals_nothing_found', 'traces_mandated'):
        if not vocab[key]:
            failures.append(f'{prompt_path}: the spec block lists no {key}')
    return vocab


def lenses_run_pattern(vocab):
    """A regex for the opening of a `Lenses run` value, its count captured."""
    form = vocab.get('lenses_run_form') or ''
    if '{run}' not in form:
        return None
    head, tail = form.split('{run}', 1)
    return re.compile(r'\s*' + re.escape(head) + r'(\d+)' + re.escape(tail) + r'(?!\d)')


def trace_heading(name):
    """A regex for a heading or a bold label opening a line that names a trace."""
    return re.compile(r'^(?:#+\s+|\*\*)[^\n]*' + re.escape(name), re.I)


def blank_fences(body):
    """The body with every line of a fenced block emptied, line count kept."""
    lines = body.split('\n')
    return '\n'.join(line if live else ''
                     for line, live in zip(lines, outside_fences(lines)))


def scorecard_table(review):
    """The Scorecard section with its fenced lines emptied, or None.

    A fenced row is a quotation and GitHub shows it as text, so no reader may
    take it for a row: read as one, it replaced the live row for its metric,
    and a wrong count on the page passed on the number in the quotation
    (issue #66).
    """
    body = section(review, 'Scorecard', level=3)
    return None if body is None else blank_fences(body)


def index_table(review):
    """The FINDINGS INDEX section with its fenced lines emptied, or None."""
    body = section(review, 'FINDINGS INDEX', level=2)
    return None if body is None else blank_fences(body)


def index_faults(body):
    """table_faults() of the Findings Index: a row has eight cells, or its ID."""
    return table_faults(
        'index', '## FINDINGS INDEX', body, lambda opens, cells:
        len(cells) == 8 or opens and re.fullmatch(ID_SHAPE, cells[0]))


def scorecard_faults(table, metrics):
    """table_faults() of the Scorecard, whose rows open with one of `metrics`."""
    return table_faults(
        'Scorecard', '### Scorecard', table, lambda opens, cells:
        cells[0] in metrics and (opens or len(cells) == 2))


def instrument_version(review):
    """(major, minor) of the instrument the Scorecard declares, or None."""
    value = scorecard_cells(scorecard_table(review) or '').get('Instrument', '')
    m = re.match(r'Diffract v?(\d+)\.(\d+)', value)
    return (int(m.group(1)), int(m.group(2))) if m else None


def derived_counts(rows):
    """The Scorecard rows that are a count of index rows and nothing else.

    Defined once and used by both this checker and render_scorecard.py: two
    copies of this arithmetic had already drifted apart before cycle 6 found
    them.  'Fixes applied' and 'PDCA cycles run' are absent deliberately —
    neither is derivable from the index (see the counting policy in
    PROMPT.md).
    """
    return {
        'Findings raised': len(rows),
        'Major findings raised': sum(1 for r in rows if r[4] == 'Major'),
        'Fix verdicts': sum(1 for r in rows if r[5] == 'Fix'),
        'Cobra-skipped': sum(1 for r in rows if r[5] == 'Skip:Cobra'),
        'Compass-skipped': sum(1 for r in rows if r[5] == 'Skip:Compass'),
        'Integrity-discarded': sum(1 for r in rows if r[5] == 'Discard:Integrity'),
    }


def lens_name(cell):
    """A Lens cell's name without its icon: '🗑️ Subtract' -> 'Subtract'."""
    return re.sub(r'^[\W_]+', '', plain(cell))


def lens_sections(review, lenses):
    """Map lens name -> section body, for headings that name a lens."""
    found, order = {}, []
    live = outside_fences(review.split('\n'))
    for m in re.finditer(r'^### (.+?)$\n(.*?)(?=^### |^## |\Z)', review, re.M | re.S):
        # A quoted template inside a fence is not a lens section (cycle-8 VAR-2).
        if not live[review.count('\n', 0, m.start())]:
            continue
        head = plain(m.group(1))
        for name in lenses + ['W5H1']:
            if re.match(r'^[\W\d_]*' + re.escape(name) + r'(?!\w)', head):
                # The done-rule mandates up to 3 PDCA cycles, so a conforming
                # review repeats every lens once per cycle. Bodies accumulate
                # and the order records first appearance; keeping only the last
                # body and appending a duplicate rejected multi-cycle reviews
                # twice over (cycle-8b VAR-1).
                found[name] = found.get(name, '') + '\n' + m.group(2)
                if name not in order:
                    order.append(name)
                break
    return found, order


def declared_scope(review, vocab):
    """How many lenses the Scorecard says were run, or None if it does not say.

    Rule 6 lets a review narrow its scope, and PROMPT.md's Scope verification
    says so in as many words: a section is required for every lens "in the
    run's declared scope (all ten, unless narrowed under Rule 6)". This
    checker required all ten unconditionally until cycle 7, which made the one
    documented way to narrow a review the one way to fail this check.
    """
    stated = lenses_run_row(review, vocab)
    return None if stated is None else stated[0]


def lenses_run_row(review, vocab):
    """(number, full value) of the Scorecard's `Lenses run` row, or None.

    Read only in the form the spec block gives, `X of 10`. A value in any
    other form is None here, and check_scorecard fails it (issue #41, call 6).
    """
    body = scorecard_table(review)
    pattern = lenses_run_pattern(vocab)
    if body is None or pattern is None:
        return None
    value = scorecard_cells(body).get('Lenses run')
    m = value and pattern.match(value)
    return (int(m.group(1)), value) if m else None


def scorecard_cells(table, failures=None):
    """{metric: value} for every two-cell row of a Scorecard table body.

    A row of any other width is named in `failures`, when given. Only
    check_scorecard passes it; lenses_run_row reads the same table and does
    not, so each such row is reported once per review.
    """
    card = {}
    for cells in table_rows(table):
        if len(cells) == 2:
            card[unescape(cells[0])] = unescape(cells[1])
        elif failures is not None:
            failures.append(wrong_width('Scorecard', cells, 2))
    if failures is not None:
        failures.extend(wrong_width('Scorecard', cells, 2)
                        for cells in rule_rows(table) if len(cells) != 2)
        failures.extend(stray_rules('Scorecard', table))
    return card


def misnamed_metrics(table, allowed):
    """(metric, failure) for each Scorecard row whose metric is not to be read.

    scorecard_cells() keys rows by metric, so a metric written twice kept its
    last value and nothing named the other, and a metric outside the template
    was never looked at, though GitHub shows both (issue #66). A row in the
    header's place, or one that repeats the header, is named as the index
    names it. `allowed` is empty only when PROMPT.md could not be read, which
    is its own failure, so nothing is called unknown then. Rows of the wrong
    width are scorecard_cells()'s to name.
    """
    wrong, seen = [], {}
    rows, _, _, heads, openers = table_parts(table)
    for cells in rows:
        if len(cells) != 2:
            continue
        metric = unescape(cells[0])
        if is_header(cells, heads):
            if metric != 'Metric':
                wrong.append((metric, misplaced_header('Scorecard', cells)))
        elif metric == 'Metric' and is_header(cells, openers):
            continue
        elif metric == 'Metric':
            wrong.append((metric, repeated_header('Scorecard', cells)))
        else:
            seen[metric] = seen.get(metric, 0) + 1
    for metric, times in seen.items():
        if allowed and metric not in allowed:
            wrong.append((metric, f'Scorecard row {metric[:40]!r} is not a metric '
                                  f"in the template's Scorecard"))
        if times > 1:
            wrong.append((metric, f'Scorecard metric {metric[:40]!r} is written '
                                  f'{times} times, expected once'))
    return wrong


def finding_cells(body):
    """The first cell of every row in a lens section that opens with an ID.

    A line that opens with `|` counts wherever it stands: a row split off its
    table raises its finding all the same, and one left out is a finding whose
    missing index row nobody is told of.
    """
    lines, firsts = body.split('\n'), []
    for line, cells in zip(lines, row_cells(lines)):
        if cells is None and line.startswith('|'):
            cells = re.split(r'(?<!\\)\|', line[1:])
        if cells and re.match(ID_SHAPE, unescape(cells[0])):
            firsts.append(unescape(cells[0]))
    return firsts


def check_lenses(review, lenses, scope, vocab, failures):
    found, order = lens_sections(review, lenses)
    present = [n for n in lenses if n in found]

    if 'W5H1' not in found:
        # W5H1 is mandatory at every scope: PROMPT.md makes it not a lens but
        # not exempt either, and Rule 6 narrows lenses, not W5H1.
        failures.append('no section for: W5H1')
    if scope is None or scope >= len(lenses):
        missing = [n for n in lenses if n not in found]
        if missing:
            failures.append(f"no section for: {', '.join(missing)}")
    elif len(present) != scope:
        failures.append(
            f'Scorecard declares {scope} of {len(lenses)} lenses run, but '
            f'{len(present)} lens sections are present: {", ".join(present)}')
    else:
        # A narrowed scope is declared, not inferred: PROMPT.md's template
        # makes the row "name any omitted". A row reading "9 of 10 — none
        # omitted" over nine sections is a skipped lens with its count edited
        # to match, which is how render_scorecard.py used to launder one
        # (issue #50).
        stated = (lenses_run_row(review, vocab) or (None, ''))[1].lower()
        unnamed = [n for n in lenses if n not in found and n.lower() not in stated]
        if unnamed:
            failures.append(
                f'Scorecard declares {scope} of {len(lenses)} lenses run but its '
                f'Lenses run row does not name the omitted: {", ".join(unnamed)}')

    expected = present + (['W5H1'] if 'W5H1' in found else [])
    if order != expected:
        failures.append(f'lens sections out of normative order: {order}')

    for name, body in found.items():
        for literal in vocab['literals_always']:
            if literal not in body:
                failures.append(f"{name}: no {literal!r} line")
        if finding_cells(body):
            continue
        for literal in vocab['literals_nothing_found']:
            if literal not in body:
                failures.append(f'{name}: nothing-found lens without "{literal}"')


def check_index_completeness(review, rows, lenses, failures):
    """Every finding raised in a lens table is in the index, and vice versa.

    PROMPT.md makes the index authoritative for every count in the review, so
    a finding that exists in its lens table and nowhere else is absent from
    the Scorecard, the Exit Estimate and the done-rule at once — and until
    cycle 7 nothing here noticed. A Major could be dropped between DO and the
    index and the checker would still print `all checks pass` (cycle-7 OBS-3).
    """
    found, _ = lens_sections(review, lenses)
    order = [n for n in lenses if n in found] + (['W5H1'] if 'W5H1' in found else [])
    raised = {}
    for name in order:
        for fid in finding_cells(found[name]):
            if re.fullmatch(ID_SHAPE, fid):
                raised.setdefault(fid, name)
    indexed = {r[0] for r in rows}
    for fid, name in sorted(raised.items()):
        if fid not in indexed:
            failures.append(f'{fid}: raised in the {name} lens table, no index row')
    for fid in sorted(indexed - set(raised)):
        failures.append(f'{fid}: in the Findings Index, raised in no lens table')


def index_rows(review, vocab, failures):
    """The Findings Index rows, each checked against PROMPT.md's vocabularies:
    the ID grammar and its lens, the verdict, the severity, the Confidence."""
    body = index_table(review)
    if body is None:
        failures.append('no "## FINDINGS INDEX" section')
        return []
    failures.extend(index_faults(body))
    # The header and rule rows are dropped, but only once they are the right
    # width: either one of the wrong width was dropped unnamed (issue #43, D1).
    failures.extend(wrong_width('index', cells, 8)
                    for cells in rule_rows(body) if len(cells) != 8)
    failures.extend(stray_rules('index', body))
    rows = []
    parts, _, _, heads, openers = table_parts(body)
    for cells in parts:
        if is_header(cells, heads):
            if unescape(cells[0]) != 'ID':
                failures.append(misplaced_header('index', cells))
            elif len(cells) != 8:
                failures.append(wrong_width('index', cells, 8))
            continue
        if unescape(cells[0]) == 'ID':
            if is_header(cells, openers):
                continue
            # Skipped by content, this row was a finding no check read.
            failures.append(repeated_header('index', cells))
            continue
        rows.append([unescape(c) for c in cells])
        # `*` alone is a mark that is shown, not an empty cell.
        if len(cells) == 8 and not rows[-1][3]:
            rows[-1][3] = cells[3]
    for row in rows:
        if len(row) != 8:
            failures.append(wrong_width('index', row, 8))
            continue
        prefix = vocab['id_prefixes'].get(lens_name(row[1]))
        if not re.fullmatch(r'[A-Z0-9]+-\d+', row[0]) or (
                prefix and row[0].split('-')[0] != prefix):
            want = f'{prefix}-<n>' if prefix else '<lens abbreviation>-<n>'
            failures.append(f'{row[0]}: ID is not {want} for lens {row[1]!r}')
        if lens_name(row[1]) not in vocab['id_prefixes']:
            failures.append(f'{row[0]}: Lens {row[1]!r} is not a lens or W5H1')
        if row[7] not in vocab['confidences']:
            failures.append(f'{row[0]}: illegal Confidence {row[7]!r}')
        if row[5] not in vocab['verdicts']:
            failures.append(f'{row[0]}: illegal verdict {row[5]!r}')
        if not re.fullmatch(CYCLE_SHAPE, row[2]):
            failures.append(f'{row[0]}: Cycle is {row[2][:40]!r}, expected a whole number from 1')
        if row[4] not in vocab['severities']:
            failures.append(f'{row[0]}: illegal severity {row[4]!r}')
    return [r for r in rows if len(r) == 8]


def scorecard_row_set(review, prompt_path, failures):
    """The Scorecard metrics of the instrument the review declares."""
    version = instrument_version(review)
    if version is not None and version < (0, 4):
        return PRE_040_ROWS
    return normative_scorecard_rows(prompt_path, failures)


def check_scorecard(review, rows, prompt_path, vocab, failures):
    """Every mandated Scorecard row is present once, no other row is, and every
    derived count is right.

    Presence and arithmetic are separate failures. Before cycle 6 only the
    arithmetic was checked, so a review that simply omitted eleven of the
    sixteen rows — 'Fix verdicts' among them — passed: the rows that were
    missing were the rows that went unreconciled.

    Three rows are deliberately not reconciled. 'Fixes applied' and 'PDCA
    cycles run' are not derivable from the index at all — see the counting
    policy in PROMPT.md. Pre-0.4.0 'Fixed' conflated verdict Fix with fixes
    applied (issue #33), so it is accepted unchecked; a review that states the
    0.4.0 'Fix verdicts' row instead has it reconciled.
    """
    table = scorecard_table(review)
    if table is None:
        failures.append('no "### Scorecard" section')
        return
    card = scorecard_cells(table, failures)

    if instrument_version(review) is None:
        failures.append('Scorecard states no "Instrument | Diffract X.Y" row')
    required = scorecard_row_set(review, prompt_path, failures)
    failures.extend(scorecard_faults(table, required))
    failures.extend(f for _, f in misnamed_metrics(table, required))
    for key in required:
        if key not in card:
            failures.append(f'Scorecard has no {key!r} row')

    # An unreadable `Lenses run` value used to be skipped: the scope it
    # declares could not be read, so all ten lenses were required and nothing
    # said why. PROMPT.md now states the form, and a value outside it fails
    # as itself (issue #41, call 6).
    form = vocab.get('lenses_run_form')
    if 'Lenses run' in card and form and lenses_run_row(review, vocab) is None:
        failures.append(
            f"Scorecard 'Lenses run' value {card['Lenses run'][:40]!r} does not "
            f"open in PROMPT.md's form {form.replace('{run}', 'X')!r}")

    expected = {k: v for k, v in derived_counts(rows).items() if k in card}
    for key, want in expected.items():
        m = re.match(r'\s*(\d+)', card[key])
        if not m:
            failures.append(f'Scorecard {key!r} states no number: {card[key][:40]!r}')
        elif int(m.group(1)) != want:
            failures.append(f'Scorecard {key} = {m.group(1)}, index says {want}')


def hypotheses_region(check_body, heading):
    """The competing-hypotheses blocks of a CHECK section, joined, or None.

    Bounded deliberately. The per-finding check used to search the whole CHECK
    section — which contains the CHECK table, which lists every finding ID — so
    it passed on any ID whatever was written beneath the table, while the pass
    message reported competing-hypotheses blocks as checked (cycle-7 OBS-1).
    """
    lines = check_body.split('\n')
    live = outside_fences(lines)
    starts = [i for i, line in enumerate(lines) if live[i] and heading.match(line)]
    if not starts:
        return None
    region = []
    for i in starts:
        head = re.match(r'^(#+)\s', lines[i])
        depth = len(head.group(1)) if head else 6
        j = i + 1
        while j < len(lines):
            nxt = re.match(r'^(#+)\s', lines[j])
            if (nxt and live[j] and len(nxt.group(1)) <= depth
                    and not heading.match(lines[j])):
                break
            j += 1
        region.extend(lines[i:j])
    return '\n'.join(region)


def check_structure(review, rows, vocab, failures):
    """The mandated output elements that prove a mandated step ran.

    A step whose only evidence is the reviewer's word is not checkable, so
    PROMPT.md mandates that each leaves a trace in the output. This looks for
    every mandated trace the spec block lists, and — for each conditional
    trace, where a finding has the Confidence it names — for a block under
    that name that actually names the finding.

    Both halves failed before cycle 7: three mandated traces were unlisted
    (OBS-2), and the per-finding hypotheses check searched a region that always
    contained the finding ID and so could never fail (OBS-1).
    """
    lines = review.split('\n')
    # PROMPT.md heads this phase '### CHECK' and never said what level a
    # REVIEW must use, while this demanded level 2 — so a review that copied
    # the instrument's own level could not pass (cycle-8 TRU-2, cycle-8b
    # BOU-1). Both are accepted here and PROMPT.md now states the rule.
    # `or` is wrong for the fallback: a section present but empty is falsy.
    check_body = section(review, 'CHECK', level=2)
    if check_body is None:
        check_body = section(review, 'CHECK', level=3)
    if check_body is None:
        failures.append('no "## CHECK" or "### CHECK" section')
        return []
    if not any(cells and len(cells) > 1 for cells in row_cells(check_body.split('\n'))):
        failures.append('CHECK section contains no table')

    checked = []
    for phrase, purpose in vocab['traces_mandated']:
        checked.append(phrase)
        if not stated_at_line_start(lines, phrase):
            failures.append(f'no {phrase!r} section — {purpose}')

    for name, purpose, when in vocab['traces_conditional']:
        due = [r[0] for r in rows if r[7] == when]
        if not due:
            continue
        checked.append(name)
        region = hypotheses_region(check_body, trace_heading(name))
        if region is None:
            failures.append(
                f'{len(due)} {when}-Confidence finding(s) but no "{name}" '
                f'block below the CHECK table: {", ".join(due)}')
            continue
        for fid in due:
            if fid not in region:
                failures.append(
                    f'{fid}: {when} Confidence, named in no {name.lower()} block')
    return checked


def requires_quotes(review, failures):
    """Whether this run's Integrity governor demands a quote block per finding.

    The Integrity governor (PROMPT.md, PLAN) makes evidence rules a per-run
    parameter the requester sets,
    not a fixed rule of the instrument, so the requirement is read from the
    review's own declared governors rather than assumed. Quotes that are
    present are verified either way: an unrequested quote that misquotes the
    artifact is still a fabrication.
    """
    # Anchored at column 0, with no blockquote marker: an unanchored search
    # took the first 'Integrity:' anywhere in the review, so a line quoted from
    # the artifact could turn the evidence requirement off for the whole run
    # (cycle-8 SHI-3). Fences are deliberately NOT skipped — the governors are
    # declared inside one. The residual limit: a review that reproduces a
    # governor block at column 0 inside a fence before declaring its own is
    # still read from the quote.
    lines = review.split('\n')
    for i, line in enumerate(lines):
        m = re.match(r'^(?![ \t>])[^\w>]*\*{0,2}Integrity:\*{0,2}(.*)', line)
        if not m:
            continue
        tail = [m.group(1)]
        for nxt in lines[i + 1:]:
            if not re.match(r'^[ \t]{2,}\S', nxt):
                break
            tail.append(nxt)
        return bool(re.search(r'verbatim|quote', '\n'.join(tail), re.I))
    failures.append('no Integrity governor line found')
    return False


QUOTE_BLOCK = r'((?:^\s+> ?.*$\n?)+)'
CITE = re.compile(r'^- (' + ID_SHAPE + r') — (\S.*?)\s*$\n' + QUOTE_BLOCK, re.M)


def read_place(text):
    """(path, start, end) or (path, heading) of one cited place, or None.

    The two forms are `path:line`, or `path:line-line`, and `path § Heading`.
    The path may hold spaces (issue #79). The heading form is tried first:
    `spec.md § Step 3:12` is a heading, not line 12 of `spec.md § Step 3`.
    """
    m = re.fullmatch(r'(\S.*?) § (.+)', text)
    if m:
        return m.groups()
    m = re.fullmatch(r'(\S.*?):(\d+)(?:[-–](\d+))?', text)
    return m and (m[1], int(m[2]), int(m[3] or m[2]))


# A file in a `Line(s)` cell holds no comma, no semicolon, no ` § ` and no
# `:<digit>`. It does not begin with a number and a space or colon, and does not
# end in a slash. Without that, `a.md:12,84,b.md:3`, `a.md:84 and a.md:90` and
# `84 and a.md:90` each give the last line of a file with an odd name, and line
# 84 is lost without a word. A file that is really called `1 intro.md` can be
# cited as `./1 intro.md`.
CELL_FILE = r'(?P<file>(?!\d+(?:[-–]\d+)?[\s:])[^\s§:,;](?:(?! § |:\d)[^,;])*?(?<![\s:/\\]))'
CELL_LINES = re.compile(r'(?:' + CELL_FILE + r'?:)?(?P<a>\d{1,9})(?:[-–](?P<b>\d{1,9}))?\s*(?:[,;]\s*|$)')
CELL_HEADING = re.compile(r'(?:' + CELL_FILE + r' )?§ \s*(?P<heading>\S(?:.*?\S)??)\s*(?:;\s+|$)')


def read_places(cell):
    """Every place in a `Line(s)` cell, as read_place() gives them, or None.

    `a.md:12-14, 40; b.md:4` is three places and `a.md § Goals; § Scope` two. A
    place with no file has the file before it, and None if there is none. A
    comma does not end a heading. None means that some part of the cell is not
    a place: a caller names such a cell, because reading the rest of it would
    drop that part silently (issue #78).
    """
    out, at, file, cell = [], 0, None, cell.strip()
    while at < len(cell):
        m = CELL_LINES.match(cell, at)
        if m:
            where = int(m['a']), int(m['b'] or m['a'])
            if not 1 <= where[0] <= where[1]:
                return None
        else:
            m = CELL_HEADING.match(cell, at)
            if not m:
                return None
            where = (m['heading'],)
        file = m['file'] or file
        out.append((file, *where))
        at = m.end()
    return out or None


def citations(review):
    """(finding ID, place, quote lines) of every quote block, in order."""
    return [(fid, place, dedent_quote(block))
            for fid, text, block in CITE.findall(review)
            for place in [read_place(text)] if place]


def dedent_quote(block):
    return [re.sub(r'^\s+> ?', '', l) for l in block.rstrip('\n').split('\n')]


def squash(lines):
    return [re.sub(r'\s+', ' ', x).strip() for x in lines]


def quoted_in_place(quote, lines):
    """Whether `quote` appears in `lines` with the artifact's own line breaks.

    A quote under a heading may begin and end mid-line, so its first line is
    matched as the end of an artifact line and its last as the start of one;
    every line between must be whole. Matching the joined text instead
    accepted a reflowed quote, which PROMPT.md forbids (issue #41).
    """
    n = len(quote)
    if n == 1:
        return any(quote[0] in line for line in lines)
    for i in range(len(lines) - n + 1):
        if (lines[i].endswith(quote[0]) and lines[i + n - 1].startswith(quote[-1])
                and lines[i + 1:i + n - 1] == quote[1:-1]):
            return True
    return False


def heading_body(lines, heading):
    """Lines of the named heading's section, heading line included, or None."""
    span = heading_span(lines, heading, underlined=True)
    return None if span is None else lines[span[0]:span[1]]


def path_parts(path):
    """A path's components after normalisation, absolute paths keeping '/'."""
    norm = os.path.normpath(path)
    parts = [p for p in norm.split(os.sep) if p not in ('', '.')]
    return (['/'] if os.path.isabs(norm) else []) + parts


def named_artifacts(path, artifacts):
    """(display name, lines) of every supplied artifact a cited path names."""
    want = path_parts(path)
    return [(name, lines) for name, (parts, lines) in artifacts.items()
            if want and parts[len(parts) - len(want):] == want]


def resolve_citation(path, artifacts):
    """(display name, lines) of the one supplied artifact a citation names.

    A cited path names a supplied artifact when its components are a suffix of
    that artifact's absolute path: `semver.md`, `artifacts/semver.md` and the
    full path all name `examples/artifacts/semver.md`; `vendor/semver.md` does
    not. Citations used to resolve by basename alone, so a quote verified
    against a file the review never cited and the checker reported it
    "verbatim at its citation" (issue #49). Suffix rather than equality,
    because a blind reviewer is handed files in a layout it cannot see and
    cites them relative to whatever it was shown.

    Returns (None, reason) when no artifact, or more than one, matches.
    """
    hits = named_artifacts(path, artifacts)
    if len(hits) == 1:
        return hits[0]
    if not hits:
        return None, f'cites {path}, not among the supplied artifacts'
    return None, (f'cites {path}, which names more than one supplied artifact: '
                  f'{", ".join(n for n, _ in hits)}')


def check_evidence(review, rows, artifacts, require, failures):
    """Every Evidence quote must appear verbatim where it says it does.

    Two citation forms, both specified in PROMPT.md: `path:line` for code and
    anything else with stable line numbers, and `path § Heading` for the
    non-code artifacts PROMPT.md tells reviewers to cite by section instead.
    Before cycle 6 only the first was accepted, so a reviewer following the
    non-code citation rule could not pass this checker at all.
    """
    ids = {r[0] for r in rows}
    seen, unread = set(), []
    verified = 0
    blocks = 0

    for fid, (path, *where), quote in citations(review):
        name, lines = resolve_citation(path, artifacts)
        if re.search(r'\s', path) and not named_artifacts(path, artifacts):
            # As likely a sentence that ends like a citation, `see § Goals`.
            # It counts as one only if the finding turns out to have no quote.
            unread.append((fid, lines))
            continue
        blocks += 1
        seen.add(fid)
        if fid not in ids:
            failures.append(f'{fid}: Evidence for a finding with no index row')
        if name is None:
            failures.append(f'{fid}: {lines}')
            continue
        if len(where) == 2:
            a, b = where
            if not 1 <= a <= b <= len(lines):
                failures.append(f'{fid}: line range {a}-{b} outside {name} (1-{len(lines)})')
                continue
            window = lines[a - 1:b]
            if quote != window and squash(quote) != squash(window):
                failures.append(
                    f'{fid}: quote does not appear at {name}:{a}-{b}\n'
                    f'       quoted: {quote[0][:64]!r}\n'
                    f'       actual: {(window[0][:64] if window else "")!r}')
                continue
        else:
            heading = where[0]
            section = heading_body(lines, heading)
            if section is None:
                failures.append(f'{fid}: {name} has no heading {heading!r}')
                continue
            if not quoted_in_place(squash(quote), squash(section)):
                failures.append(
                    f'{fid}: quote does not appear under {name} § {heading}\n'
                    f'       quoted: {quote[0][:64]!r}')
                continue
        verified += 1

    if require:
        for fid in sorted(ids - seen):
            failures.append(f'{fid}: ' + dict(reversed(unread)).get(
                fid, 'Integrity requires a quote block, none found'))
    return verified, blocks, [f'{fid} {why}' for fid, why in unread]


def check_places(rows, artifacts, cited, failures):
    """The notes on `Line(s)` cells (issue #77).

    PROMPT.md gives two forms, `file:line` and `file § heading`. Up to 0.5.2 it
    did not say how to list several places, write a range or end a heading, and
    PLAN allowed a section or paragraph reference in no set form. So whatever a
    cell seems to say, a sound one may mean something else: only an empty cell
    fails, and what looks wrong is named in a note, for a reader to judge.

    `cited` holds the places of the index block by finding ID, for a review made
    under 0.6.0 or later: check_index_block() has compared them with the cell.
    They need no guess, so there a line past the end of its file fails. A place
    with no file beside a second supplied file is a note in both: a review of
    one file may write it, and cite the other as a source.
    """
    notes, absent = [], {}
    several = len({os.path.basename(name) for name in artifacts}) > 1
    # The newline that ends a file starts no line of its own. An empty file has one.
    ends_at = {name: len(lines) - (len(lines) > 1 and lines[-1] == '') for name, (_, lines) in artifacts.items()}
    for row in rows:
        fid, cell = row[0], row[3]
        known = cited.get(fid)
        places = known or read_places(cell)
        said = f'the index block cites {show_places(known)}'[:80] if known else repr(cell[:40])
        if not cell.strip():
            failures.append(f'{fid}: Line(s) is empty, expected file:line or file § heading')
        elif places is None:
            notes.append(f'{fid}: Line(s) is not read as file:line or file § heading, '
                         f'so it was not checked: {said}')
        if not places or not artifacts:
            continue
        if several and any(file is None for file, *_ in places):
            notes.append(f'{fid}: Line(s) is read with no file, and more than one was '
                         f'supplied: {said}')
        for file, *where in dict.fromkeys(places):
            # A short path can name the copy of each cycle, and a line with no
            # file can be in any artifact.
            named = ([name for name, _ in named_artifacts(file, artifacts)] if file else
                     list(artifacts))
            if not named:
                absent.setdefault(file, {})[fid] = None
            elif len(where) == 2 and all(where[1] > ends_at[name] for name in named):
                line = '-'.join(map(str, dict.fromkeys(where)))
                ends = ' and '.join(f'{name} (1-{ends_at[name]})' for name in named)
                (failures if known else notes).append(
                    f'{fid}: Line(s) is read as line {line}, past the end of {ends}: {said}')
    return notes + [f'Line(s) cites {file[:80]!r}, not among the supplied artifacts, '
                    f'so it was not checked: {", ".join(fids)}' for file, fids in absent.items()]


INDEX_BLOCK = '```json diffract-index'


def asks_for_block(review):
    """Whether the instrument the review declares asks for the index block."""
    version = instrument_version(review)
    return version is not None and version >= (0, 6)


def find_index_block(review):
    """(blocks, fault) for the index block, wherever it stands in the review.

    `blocks` holds the (first, closing) line of each block below the Findings
    Index heading; closing is None for one never closed. `fault` says what
    stands there instead, or None.
    """
    lines = review.split('\n')
    span = heading_span(lines, 'FINDINGS INDEX', level=2, prefix=True)
    if span is None:
        return [], None
    fences = read_fences(lines)[1]
    exact = [f for f in fences if lines[f[0]].rstrip() == INDEX_BLOCK]
    here = [f for f in fences if span[0] < f[0] < span[1]]
    found = [f for f in exact if f in here]
    if found:
        return (found if len(exact) == 1 else exact), None
    for first, last in here:
        if any(line.strip() == INDEX_BLOCK for line in lines[first + 1:last]):
            return [], 'there is one inside another fence, which GitHub shows as text'
    for first, last in here:
        opener, inner = lines[first].rstrip(), '\n'.join(lines[first + 1:last])
        if re.search('json|diffract', opener, re.I) or inner.lstrip().startswith('{'):
            return [], (f'a fence opens with {opener[:40]!r}, and its first line '
                        f'must be {INDEX_BLOCK}, with nothing before it')
    return [], 'there is one under another heading' if exact else None


def same_text(text):
    """A claim or heading without what the table and the block may differ in.

    PROMPT.md names those marks. Both sides get the same steps in the same
    order, the table's after its `\\|` is read as `|`.
    """
    text = html.unescape(text)
    text = re.sub(r'\\([!-/:-@\[-`{-~])', r'\1', text)
    return re.sub(r'\s+', ' ', re.sub(r'[*`]', '', text)).strip()


def holds_a_place(place):
    """Whether a heading could itself be read as a place, or as two."""
    return len(place) == 2 and re.search(r'[;§]|:\d|,\s*\d', place[1]) is not None


def same_places(cell, places):
    """Whether a raw `Line(s)` cell surely says the places of the block.

    A file name or heading can hold what separates two places, so a cell may
    mean something else than it reads as. File names are compared as written,
    headings as text. A heading that could itself hold a place is never sure:
    `a § b.md:3` can be line 3 of a file called `a § b.md`.
    """
    def key(places):
        return sorted(((file, *([same_text(where[0])] if len(where) == 1 else where))
                       for file, *where in places), key=str)
    read = read_places(cell.replace('`', ''))
    return (read is not None and key(read) == key(places)
            and not any(map(holds_a_place, places)))


def block_place(place, fields):
    """The (file, from, to) or (file, heading) of a place in the block, or None."""
    def line(key):
        return type(place[key]) is int and place[key] > 0
    if not isinstance(place, dict) or set(place) - set(fields):
        return None
    if not all(isinstance(place[k], str) and place[k].strip()
               for k in ('file', 'heading') if k in place):
        return None
    file = place['file'].replace('`', '') if 'file' in place else None
    where = set(place) - {'file'}
    if where == {'heading'}:
        return file, place['heading']
    if where == {'from', 'to'} and line('from') and line('to') and place['from'] <= place['to']:
        return file, place['from'], place['to']
    return None


def places_apart(cell, places):
    """(only in the cell, only in the block): the places that one side lacks, or
    None for a cell that is not read as places."""
    def key(place):
        return (place[0], same_text(place[1])) if len(place) == 2 else place
    def only(ours, theirs):
        left, out = collections.Counter(map(key, theirs)), []
        for place in ours:
            if left[key(place)]:
                left[key(place)] -= 1
            else:
                out.append(place)
        return out
    read = read_places(cell.replace('`', ''))
    return read and (only(read, places), only(places, read))


def show_places(places):
    """Each place in quotes of its own, so that `'a.md § A; b.md:4'` is one."""
    return ', '.join(repr(
        f'{file or ""} § {where[0]}'.strip() if len(where) == 1 else
        f'{file or ""}:' + '-'.join(map(str, dict.fromkeys(where)))) for file, *where in places)


def near(one, other):
    """Two texts cut to a window around their first difference."""
    at = next((i for i, (a, b) in enumerate(zip(one, other)) if a != b),
              min(len(one), len(other)))
    start = max(0, at - 15)
    return ['…' * (start > 0) + text[start:at + 25] + '…' * (len(text) > at + 25)
            for text in (one, other)]


class RepeatedKey(Exception):
    pass


def once(pairs):
    """json.loads keeps the last of two equal keys without a word; this names it."""
    out = {}
    for key, value in pairs:
        if key in out:
            raise RepeatedKey(key)
        out[key] = value
    return out


def block_entries(review, block, vocab, failures):
    """The block's entries by ID, each with its values ready to compare; None
    for an entry that is itself at fault. Or None if the block cannot be read."""
    lines, (first, last) = review.split('\n'), block
    if last is None:
        failures.append('the index block is never closed')
        return None
    span = heading_span(lines, 'FINDINGS INDEX', level=2, prefix=True)
    table = row_cells(index_table(review).split('\n'))
    if not any(cells for at, cells in enumerate(table, span[0] + 1) if at < first):
        failures.append('the index block is above the table, expected below it')
        return None
    try:
        data = json.loads('\n'.join(lines[first + 1:last]), object_pairs_hook=once)
    except RepeatedKey as e:
        failures.append(f'index block: the key {str(e)!r} is written twice in one entry')
        return None
    except json.JSONDecodeError as e:
        failures.append(f'index block is not valid JSON: {e.msg}, at line '
                        f'{first + 1 + e.lineno} of the review')
        return None
    except (ValueError, RecursionError) as e:
        failures.append(f'index block is not valid JSON: {str(e)[:80]}')
        return None
    if not (isinstance(data, dict) and set(data) == {'format', 'findings'}
            and isinstance(data['findings'], list)):
        failures.append("index block: expected an object with 'format' and 'findings' "
                        'and nothing else')
        return None
    if type(data['format']) is not int or data['format'] != vocab['index_format']:
        failures.append(f'index block: format {json.dumps(data["format"])[:20]} is not one this '
                        f'script knows ({vocab["index_format"]})')
        return None

    fields, entries = list(vocab['index_fields']), {}
    for n, entry in enumerate(data['findings'], 1):
        if not isinstance(entry, dict):
            failures.append(f'index block: entry {n} is not an object')
            continue
        fid = entry.get('id')
        name = fid if isinstance(fid, str) and re.fullmatch(ID_SHAPE, fid) else f'entry {n}'
        wrong = [f'the index block has an unknown field {k[:40]!r}' for k in entry if k not in fields]
        wrong += [f'the index block has no {k!r}' for k in fields if k not in entry]
        read = {}
        for key in fields:
            if key not in entry:
                continue
            value = entry[key]
            if key == 'cycle':
                if type(value) is not int or value < 1:
                    wrong.append(f'cycle in the index block is {repr(value)[:40]}, '
                                 'expected a whole number from 1')
            elif key == 'lines':
                places = [block_place(p, vocab['place_fields']) for p in value] \
                    if isinstance(value, list) else []
                if not places or None in places:
                    shown = json.dumps(value)[:60]
                    wrong.append(f'lines in the index block is {shown}, expected a list of '
                                 "places, each with 'from' and 'to', or 'heading'; " + MISSING)
                    continue
                value = places
            elif not isinstance(value, str):
                wrong.append(f'{key} in the index block is not text')
                continue
            read[key] = (lens_name(value) if key == 'lens' else
                         same_text(value) if key == 'claim' else value)
        failures.extend(f'{name}: {w}' for w in wrong)
        if name in entries:
            failures.append(f'{name}: in the index block twice')
        entries.setdefault(name, None if wrong else read)
    return entries


def table_entries(review, vocab):
    """The index rows by ID, as block_entries() gives the block's."""
    rows, _, _, heads, _ = table_parts(index_table(review))
    entries = {}
    for cells in rows:
        if is_header(cells, heads) or unescape(cells[0]) == 'ID':
            continue
        if len(cells) != 8:
            # index_rows() names it. Its values are in the wrong columns.
            entries.setdefault(plain(cells[0]), None)
            continue
        # Read from the raw cell: unescape() would leave the backslash of `\*`.
        raw = [cell.replace('\\|', '|') for cell in cells]
        read = dict(zip(vocab['index_fields'], map(plain, raw)))
        read['lens'] = lens_name(raw[1])
        read['cycle'] = int(read['cycle']) if re.fullmatch(CYCLE_SHAPE, read['cycle']) else None
        read['lines'] = raw[3]
        read['claim'] = raw[6].strip()
        entries.setdefault(read['id'], read)
    return entries


def check_index_block(review, vocab, failures, notes):
    """The block below the Findings Index says what the table says (issue #43).

    Returns the places of each entry by ID, or None for a review with no block.
    One made under a version before 0.6.0 needs none, but a block it has is held
    to the same rules.
    """
    blocks, fault = find_index_block(review)
    if not blocks:
        if asks_for_block(review):
            failures.append(f'the Findings Index has no {INDEX_BLOCK} block: '
                            + (fault or 'write one below the table, '
                                        'or run render_scorecard.py --index-block'))
        return None
    if len(blocks) > 1:
        failures.append(f'the review has {len(blocks)} {INDEX_BLOCK} blocks, expected one')
        return {}
    entries = block_entries(review, blocks[0], vocab, failures)
    if entries is None:
        return {}
    table = table_entries(review, vocab)
    failures.extend(f'{fid}: in the index table, not in the index block'
                    for fid, row in table.items() if row and fid not in entries)
    for fid, entry in entries.items():
        if fid not in table:
            failures.append(f'{fid}: in the index block, not in the index table')
            continue
        for key, said in (entry or {}).items() if table[fid] else ():
            told = same_text(table[fid][key]) if key == 'claim' else table[fid][key]
            # None is a cell that already failed for what it holds.
            if told is None or told == said:
                continue
            if key == 'lines':
                # An empty cell fails in check_places().
                if told.strip() and not same_places(told, said):
                    sides = f'table {told!r}, block {show_places(said)}'
                    apart = places_apart(told, said) if len(sides) > 400 else None
                    if apart and any(apart):
                        # In a long cell nobody finds the one place that differs.
                        sides = '; '.join(f'only in the {side}, {show_places(places)}' for side, places
                                          in zip(('table', 'block'), apart) if places)
                    notes.append(f'{fid}: compare Line(s) with the index block, a script cannot '
                                 f'tell that they name the same places: {sides}')
                continue
            if key == 'claim':
                told, said = near(told, said)
            failures.append(f'{fid}: the index table and the index block disagree on '
                            f'{key}: table {told!r}, block {said!r}')
    return {fid: entry['lines'] for fid, entry in entries.items() if entry}


def implementation():
    """One line naming the checker that ran: its hash, and the manifest's.

    A pass names the instrument it enforced; it must name the implementation
    too, or a run against one revision of this file is indistinguishable from
    a run against the next (issue #46). scripts/check.py holds the scripts to
    scripts/MANIFEST; this only reports whether this file agrees with it.
    """
    here = os.path.abspath(__file__)
    with open(here, 'rb') as handle:
        mine = hashlib.sha256(handle.read()).hexdigest()
    manifest = os.path.join(os.path.dirname(here), 'MANIFEST')
    try:
        with open(manifest, 'rb') as handle:
            data = handle.read()
    except OSError:
        return f'checker sha256 {mine} (no scripts/MANIFEST beside it)'
    listed = re.search(r'^([0-9a-f]{64})  check_review\.py$', data.decode(), re.M)
    agrees = 'matches' if listed and listed.group(1) == mine else 'does NOT match'
    return (f'checker sha256 {mine}, {agrees} scripts/MANIFEST '
            f'(sha256 {hashlib.sha256(data).hexdigest()})')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('review')
    given = ap.add_mutually_exclusive_group(required=True)
    given.add_argument('--artifact', action='append', default=[])
    given.add_argument('--no-artifact', action='store_true',
                       help='the artifact is not available: skip the checks '
                            'that need it; refused if Integrity requires quotes')
    ap.add_argument('--prompt', default=default_prompt())
    args = ap.parse_args()

    try:
        review = open(args.review).read()
    except OSError as e:
        print(f'FAIL: cannot read review: {e}')
        return 1

    artifacts = {}
    for path in args.artifact:
        try:
            data = open(path, 'rb').read()
        except OSError as e:
            print(f'FAIL: cannot read artifact: {e}')
            return 1
        # Keyed by the path as supplied, matched by path suffix: two artifacts
        # that share a basename are told apart by a citation that names
        # enough of the path, and a citation too short to is a failure of
        # that citation rather than of the run (issue #49).
        name = os.path.normpath(path)
        text = data.decode()
        if '\n' not in text:
            # Old Mac files end a line with a bare carriage return.
            text = text.replace('\r', '\n')
        artifacts[name] = (path_parts(os.path.abspath(path)), text.split('\n'))
        print(f'artifact {name} sha256 {hashlib.sha256(data).hexdigest()}')

    # What this run enforced, and where it got it: a pass is only meaningful
    # against a named instrument (cycle-6 PRO-2).
    prompt_version = re.search(r'\*\*Version: ([\d.]+)\*\*', open(args.prompt).read())
    print(f'instrument {args.prompt} '
          f'version {prompt_version.group(1) if prompt_version else "unknown"}')
    print(implementation())
    if args.no_artifact:
        print('artifact: none supplied (--no-artifact)')

    # Collected here and passed to every check, never held at module level:
    # a module-global list leaked one call's failures into the next, and each
    # caller had to remember to clear it by hand (cycle-7 BOU-1, issue #47).
    failures = []
    lenses = normative_lenses(args.prompt, failures)
    vocab = normative_vocabulary(args.prompt, failures)
    check_lenses(review, lenses, declared_scope(review, vocab), vocab, failures)
    rows = index_rows(review, vocab, failures)
    notes = []
    cited = check_index_block(review, vocab, failures, notes)
    has_block, exact = cited is not None, asks_for_block(review)
    if has_block or exact:
        # Older versions of PROMPT.md did not say that an ID is used once (#84).
        ids = [row[0] for row in rows]
        failures.extend(f'{fid}: in the index table twice'
                        for fid in dict.fromkeys(ids) if ids.count(fid) > 1)
    # An older review keeps the older rule: its cells are read, not its block.
    notes += check_places(rows, artifacts, cited if exact and cited else {}, failures)
    check_index_completeness(review, rows, lenses, failures)
    check_scorecard(review, rows, args.prompt, vocab, failures)
    ran = check_structure(review, rows, vocab, failures) or []
    require = requires_quotes(review, failures)
    if args.no_artifact:
        # Without the artifact, a quote is the reviewer's word. A run whose
        # Integrity governor makes the quotes its evidence cannot pass on the
        # reviewer's word, so it is refused rather than passed unverified.
        # Neither can an unrequested quote: one that misquotes the artifact is
        # still a fabrication, and every quote present is verified or fails.
        blocks = len(citations(review))
        if require:
            failures.append('--no-artifact: the Integrity governor requires a '
                            'verbatim quote per finding, and quotes cannot be '
                            'verified without the artifact; supply --artifact')
        elif blocks:
            failures.append(f'--no-artifact: {blocks} Evidence quote block(s) '
                            'present, and none can be verified without the '
                            'artifact; supply --artifact')
        print(f'index rows {len(rows)} | quote blocks {blocks} '
              f'(required: {"yes" if require else "no"}) | NOT verified: no artifact')
    else:
        verified, blocks, unread = check_evidence(review, rows, artifacts, require, failures)
        print(f'index rows {len(rows)} | quote blocks {blocks} '
              f'(required: {"yes" if require else "no"}) | verified verbatim {verified}')
        for line in unread:
            print(f'NOTE: not read as an Evidence quote: {line}')
    for note in notes:
        print(f'NOTE: {note}')
    print()
    if failures:
        for failure in failures:
            print(f'FAIL: {failure}')
        return 1
    # Built from the phrases check_structure actually looked for on THIS run,
    # not from the tables it could have looked for. Joining both tables
    # reported the conditional Competing Hypotheses check as run on reviews
    # that have no Low-Confidence finding, where it returns before looking —
    # reintroducing, inside the fix for it, the defect it was named for
    # (cycle-7 OBS-1, found again as cycle-8 OBS-1 and cycle-8b OBS-1).
    traces = '; '.join(ran)
    evidence = ('' if args.no_artifact else
                'every Evidence quote verbatim at its citation; ')
    block = ('no ID used twice; the index block below the table saying the same '
             'as the table'
             ', except a Line(s) cell that a NOTE asks to compare; '
             if has_block else '')
    lines = ('no Line(s) cell empty; ' if args.no_artifact else
             'no Line(s) cell empty, and each line read from '
             + ('the index block' if exact and has_block else 'one')
             + ' inside an artifact it can mean, except where a NOTE names the row; ')
    print('checked: the Scorecard and the Findings Index each a table with '
          'its header and rule rows, and no row found outside it; '
          'lens sections present, in normative order, and agreeing '
          'with the declared scope; cognitive anchoring on nothing-found '
          'lenses; every finding in a lens table carried into the Findings '
          'Index and every index row raised by a lens; the CHECK table; index '
          'IDs, lenses, cycles, verdicts, severities and Confidence legal; '
          f'{lines}{block}every '
          'mandated Scorecard row present once and no other; '
          'every derived count equal to the index; '
          f'{evidence}and these mandated sections: {traces}.')
    if args.no_artifact:
        print('skipped (--no-artifact): the artifact hash, and whether any '
              'Evidence citation or Line(s) cell resolves — the review carries no Evidence '
              'quotes, and no artifact was supplied, so nothing in this '
              'review was checked against what it reviewed.')
    if not has_block:
        print('skipped: the index block and whether an ID is used twice — the '
              'review has no block, and its version of Diffract asked for none.')
    print('not checked: whether any finding is real, whether a severity is '
          'right, whether a lens was applied well, whether a heading cited in '
          'Line(s) exists, whether the cycle bound or '
          'the done-rule was respected, or whether the Exit Estimate has a '
          'basis.')
    print('all checks pass')
    return 0


if __name__ == '__main__':
    sys.exit(main())
