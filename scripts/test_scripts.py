#!/usr/bin/env python3
"""Regression fixtures for the scripts in this directory.

Each fixture is a mutation of a review this repository publishes, written to a
temporary file and run through the real scripts by their command lines: the
published reviews are the positive fixtures, and each mutation reproduces one
defect a blind cycle or an issue found, so the script that let it through
fails here if it ever lets it through again. Mutations rather than stored
copies, because a stored copy of a review is one more file that drifts from
the review it was copied from.

Run from anywhere:  python3 scripts/test_scripts.py
Exit code 0 = every fixture behaves as expected. Standard library only.
"""

import itertools
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, 'scripts')

EXAMPLE = os.path.join(ROOT, 'examples', 'semver-2.0.0-review.md')
EXAMPLE_ARTIFACT = os.path.join(ROOT, 'examples', 'artifacts', 'semver-2.0.0.md')
SEEDED = os.path.join(ROOT, 'calibration', 'semver-2.0.0-seeded-review.md')
SEEDED_ARTIFACT = os.path.join(ROOT, 'calibration', 'artifacts', 'semver-2.0.0-seeded.md')
WEB = os.path.join(ROOT, 'examples', 'web-service.md')


def run(script, *args, cwd=ROOT):
    """(exit code, stdout + stderr) of one script run."""
    done = subprocess.run([sys.executable, os.path.join(SCRIPTS, script), *args],
                          cwd=cwd, capture_output=True, text=True)
    return done.returncode, done.stdout + done.stderr


def read(path):
    with open(path) as handle:
        return handle.read()


class Fixtures(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def write(self, name, text):
        path = os.path.join(self.tmp.name, name)
        with open(path, 'w') as handle:
            handle.write(text)
        return path

    def check(self, review, artifact):
        return run('check_review.py', review, '--artifact', artifact)

    # -- positive fixtures: everything this repository publishes passes ----

    def test_repository_checks_pass(self):
        code, out = run('check.py')
        self.assertEqual(code, 0, out)

    def test_published_reviews_pass(self):
        for review, artifact in ((EXAMPLE, EXAMPLE_ARTIFACT), (SEEDED, SEEDED_ARTIFACT)):
            code, out = self.check(review, artifact)
            self.assertEqual(code, 0, f'{review}\n{out}')
            self.assertIn('all checks pass', out)

    def test_published_scorecards_agree(self):
        for review in (WEB, EXAMPLE, SEEDED):
            code, out = run('render_scorecard.py', review)
            self.assertEqual(code, 0, f'{review}\n{out}')

    # -- issue #50: a skipped lens is never corrected away -----------------

    def without_efficiency(self):
        text = read(SEEDED)
        cut = re.sub(r'^### ⚡ Efficiency.*?(?=^### )', '', text, count=1, flags=re.M | re.S)
        self.assertNotEqual(cut, text)
        return cut

    def test_50_render_refuses_a_high_lenses_run(self):
        review = self.write('no-efficiency.md', self.without_efficiency())
        code, out = run('render_scorecard.py', review, '--write')
        self.assertEqual(code, 2, out)
        self.assertIn('REFUSED: Lenses run states 10', out)
        self.assertNotIn('CORRECTED: Lenses run', out)
        self.assertIn('| Lenses run | 10 of 10', read(review))
        code, out = self.check(review, SEEDED_ARTIFACT)
        self.assertEqual(code, 1, out)
        self.assertIn('no section for: Efficiency', out)

    def test_50_check_rejects_a_hand_laundered_lenses_run(self):
        text = self.without_efficiency().replace(
            '| Lenses run | 10 of 10', '| Lenses run | 9 of 10', 1)
        review = self.write('laundered.md', text)
        code, out = self.check(review, SEEDED_ARTIFACT)
        self.assertEqual(code, 1, out)
        self.assertIn('does not name the omitted: Efficiency', out)

    def test_50_a_declared_narrowing_still_passes(self):
        text = self.without_efficiency().replace(
            '| Lenses run | 10 of 10 — none omitted',
            '| Lenses run | 9 of 10 — Efficiency omitted by the requester', 1)
        review = self.write('narrowed.md', text)
        code, out = self.check(review, SEEDED_ARTIFACT)
        self.assertEqual(code, 0, out)

    def test_50_a_low_lenses_run_is_still_corrected(self):
        text = read(SEEDED).replace('| Lenses run | 10 of 10', '| Lenses run | 8 of 10', 1)
        review = self.write('low.md', text)
        code, out = run('render_scorecard.py', review)
        self.assertEqual(code, 1, out)
        self.assertIn('CORRECTED: Lenses run: 8 -> 10', out)

    # -- issue #49: a cited path must be a suffix of the supplied path -----

    def test_49_a_citation_to_another_directory_fails(self):
        text = read(EXAMPLE).replace(
            'examples/artifacts/semver-2.0.0.md:', 'totally/other/dir/semver-2.0.0.md:')
        self.assertIn('totally/other/dir/semver-2.0.0.md:', text)
        review = self.write('elsewhere.md', text)
        code, out = self.check(review, EXAMPLE_ARTIFACT)
        self.assertEqual(code, 1, out)
        self.assertIn('cites totally/other/dir/semver-2.0.0.md', out)
        self.assertNotIn('all checks pass', out)

    def test_49_shorter_and_absolute_suffixes_pass(self):
        for cited in ('semver-2.0.0.md', 'artifacts/semver-2.0.0.md', EXAMPLE_ARTIFACT):
            text = read(EXAMPLE).replace('examples/artifacts/semver-2.0.0.md:', cited + ':')
            review = self.write('suffix.md', text)
            code, out = self.check(review, EXAMPLE_ARTIFACT)
            self.assertEqual(code, 0, f'{cited}\n{out}')

    def test_49_a_shared_basename_is_told_apart_by_its_path(self):
        twin = os.path.join(self.tmp.name, 'twin', 'semver-2.0.0.md')
        os.makedirs(os.path.dirname(twin))
        with open(twin, 'w') as handle:
            handle.write('not the artifact\n')
        code, out = run('check_review.py', EXAMPLE, '--artifact', EXAMPLE_ARTIFACT,
                        '--artifact', twin)
        self.assertEqual(code, 0, out)
        text = read(EXAMPLE).replace('examples/artifacts/semver-2.0.0.md:', 'semver-2.0.0.md:')
        review = self.write('ambiguous.md', text)
        code, out = run('check_review.py', review, '--artifact', EXAMPLE_ARTIFACT,
                        '--artifact', twin)
        self.assertEqual(code, 1, out)
        self.assertIn('names more than one supplied artifact', out)

    # -- issue #46: the scripts are held to scripts/MANIFEST ---------------

    def copy_of_repo(self):
        """A copy of the files check.py reads, scripts/ and its manifest included."""
        root = os.path.join(self.tmp.name, 'repo')
        shutil.copytree(ROOT, root, ignore=shutil.ignore_patterns('.git', '__pycache__'))
        return root

    def manifest_failures(self, root):
        done = subprocess.run([sys.executable, os.path.join(root, 'scripts', 'check.py')],
                              cwd=root, capture_output=True, text=True)
        return done.returncode, [l for l in done.stdout.splitlines() if 'MANIFEST' in l]

    def test_79_a_quote_from_a_path_with_a_space_is_read(self):
        folder = os.path.join(self.tmp.name, 'my docs')
        os.makedirs(folder)
        artifact = os.path.join(folder, 'the spec.md')
        with open(artifact, 'w') as handle:
            handle.write(read(SEEDED_ARTIFACT))
        old = 'calibration/artifacts/semver-2.0.0-seeded.md:'
        source, line = read(SEEDED), f'- SUB-3 — {old}325\n'
        quote = source.split(line)[1].split('\n')[0]
        self.assertIn(quote.strip(' >'), read(artifact))
        cited = source.replace(old, 'my docs/the spec.md:')
        first = cited.replace('my docs/the spec.md:', 'the spec.md:', 1)
        heading = 'Does SemVer have a size limit on the version string?'
        by_heading = cited.replace('- SUB-3 — my docs/the spec.md:325\n',
                                   f'- SUB-3 — my docs/the spec.md § {heading}\n')
        self.assertNotIn(by_heading, (cited, source))
        for text in (cited, first, by_heading):
            code, out = self.check(self.write('spaced.md', text), artifact)
            self.assertEqual(code, 0, out)
            self.assertIn('| verified verbatim 24', out)
        for text, message in (
                (cited.replace(quote, quote + ' indeed', 1), 'SUB-3: quote does not appear at '),
                (by_heading.replace(quote, quote + ' indeed', 1), 'SUB-3: quote does not appear under '),
                (cited.replace('SUB-3 — my docs/', 'SUB-3 — our docs/'),
                 'SUB-3: cites our docs/the spec.md, not among the supplied artifacts')):
            code, out = self.check(self.write('spaced.md', text), artifact)
            self.assertEqual(code, 1, out)
            self.assertEqual(out.count('FAIL: '), 1, out)
            self.assertIn('FAIL: ' + message, out)

    def test_79_a_sentence_with_a_quote_under_it_is_no_citation(self):
        text = read(SEEDED)
        line = '- SUB-3 — it contradicts semver-2.0.0-seeded.md § Summary\n  > as the reviewer sees it\n\n'
        at = text.index('\n## FINDINGS INDEX') + 1
        code, out = self.check(self.write('sentence.md', text[:at] + line + text[at:]), SEEDED_ARTIFACT)
        self.assertEqual(code, 0, out)
        self.assertIn('| quote blocks 24 ', out)
        self.assertIn('NOTE: not read as an Evidence quote: SUB-3 cites it contradicts ', out)

    def test_79_only_a_path_with_a_space_is_passed_over(self):
        text = read(SEEDED)
        at = text.index('\n## FINDINGS INDEX') + 1
        for cited, code in (('elsewhere/semver-2.0.0-seeded.md:7', 1),
                            ('see\u00a0semver-2.0.0-seeded.md § Summary', 0)):
            line = f'- SUB-1 — {cited}\n  > not in the artifact\n\n'
            got, out = self.check(self.write('extra.md', text[:at] + line + text[at:]), SEEDED_ARTIFACT)
            self.assertEqual(got, code, out)
            self.assertEqual('NOTE: not read as an Evidence quote: SUB-1 cites ' in out, code == 0, out)

    def test_79_a_path_with_a_space_that_names_two_artifacts_fails(self):
        given = []
        for cycle in ('cycle-1', 'cycle-2'):
            os.makedirs(os.path.join(self.tmp.name, cycle, 'my docs'))
            given += ['--artifact', os.path.join(self.tmp.name, cycle, 'my docs', 'spec.md')]
            with open(given[-1], 'w') as handle:
                handle.write(read(SEEDED_ARTIFACT))
        text = read(SEEDED).replace('calibration/artifacts/semver-2.0.0-seeded.md:', 'cycle-1/my docs/spec.md:')
        extra = '- SUB-1 — my docs/spec.md:7\n  > not in the artifact\n\n'
        at = text.index('\n## FINDINGS INDEX') + 1
        self.assertEqual(run('check_review.py', self.write('two.md', text), *given)[0], 0)
        code, out = run('check_review.py', self.write('two.md', text[:at] + extra + text[at:]), *given)
        self.assertEqual(code, 1, out)
        self.assertIn('FAIL: SUB-1: cites my docs/spec.md, which names more than one supplied artifact', out)

    def test_79_a_quote_from_a_path_with_a_space_needs_its_artifact(self):
        text = read(WEB) + '\n- SUB-1 — my docs/spec.md:3\n  > quoted\n'
        code, out = run('check_review.py', self.write('quoted.md', text), '--no-artifact')
        self.assertEqual(code, 1, out)
        self.assertIn('1 Evidence quote block(s) present', out)

    def test_79_a_heading_that_ends_like_a_line_is_a_heading(self):
        sys.path.insert(0, SCRIPTS)
        try:
            import check_review
        finally:
            sys.path.pop(0)
        for text, place in (
                ('spec.md § Step 3:12', ('spec.md', 'Step 3:12')),
                ('my docs/spec.md § Step 3:12', ('my docs/spec.md', 'Step 3:12')),
                ('spec.md § A § B', ('spec.md', 'A § B')),
                ('my docs/spec.md:12', ('my docs/spec.md', 12, 12)),
                ('my docs/spec.md:12-14', ('my docs/spec.md', 12, 14)),
                ('C:\\a b\\c.py:7–9', ('C:\\a b\\c.py', 7, 9)),
                ('spec.md', None), ('spec.md:', None), (':12', None), ('§ Goals', None)):
            with self.subTest(text):
                self.assertEqual(check_review.read_place(text), place)

    def test_46_an_edited_script_fails_the_manifest(self):
        root = self.copy_of_repo()
        self.assertEqual(self.manifest_failures(root), (0, []))
        with open(os.path.join(root, 'scripts', 'score_seeds.py'), 'a') as handle:
            handle.write('# edited\n')
        code, lines = self.manifest_failures(root)
        self.assertEqual(code, 1)
        self.assertIn('score_seeds.py does not match its scripts/MANIFEST hash', ' '.join(lines))

    def test_46_a_missing_or_unlisted_script_fails_the_manifest(self):
        root = self.copy_of_repo()
        os.remove(os.path.join(root, 'scripts', 'score_seeds.py'))
        with open(os.path.join(root, 'scripts', 'extra.py'), 'w') as handle:
            handle.write('')
        code, lines = self.manifest_failures(root)
        self.assertEqual(code, 1)
        joined = ' '.join(lines)
        self.assertIn('lists score_seeds.py, which is not in scripts/', joined)
        self.assertIn('scripts/extra.py is not in scripts/MANIFEST', joined)

    # -- issue #43 VAR-3: an escaped pipe is part of its cell ---------------

    def with_escaped_pipes(self):
        text = read(EXAMPLE)
        governors = '· 🐍 Library/Framework ·'
        claim = 'what its parser does on receiving it.'
        self.assertIn(governors, text)
        self.assertIn(claim, text)
        text = text.replace(
            governors, '· 🐍 Library/Framework (of prototype \\| production \\| library/framework) ·', 1)
        return text.replace(claim, 'what its parser does on receiving it: accept \\| strip \\| reject.')

    def test_43_escaped_pipes_do_not_shift_columns(self):
        review = self.write('pipes.md', self.with_escaped_pipes())
        code, out = self.check(review, EXAMPLE_ARTIFACT)
        self.assertEqual(code, 0, out)
        code, out = run('render_scorecard.py', review)
        self.assertEqual(code, 0, out)
        code, out = run('score_seeds.py', review, '--seeds',
                        os.path.join(ROOT, 'calibration', 'seeds.md'))
        self.assertEqual(code, 0, out)

    def test_43_an_unescaped_pipe_still_fails(self):
        text = read(EXAMPLE).replace(
            'what its parser does on receiving it.', 'accept | strip | reject.', 1)
        review = self.write('bare-pipes.md', text)
        code, out = self.check(review, EXAMPLE_ARTIFACT)
        self.assertEqual(code, 1, out)
        self.assertIn("index row 'SUB-1' is 10 columns, expected 8: "
                      "a literal | inside a cell is written \\|", out)

    # -- issue #43 D1: every reader names a row of the wrong width ---------

    def with_bare_scorecard_pipe(self):
        text = read(EXAMPLE)
        governors = '· 🐍 Library/Framework ·'
        self.assertIn(governors, text)
        return text.replace(governors, '· 🐍 Library | Framework ·', 1)

    def test_43_a_bare_pipe_in_the_scorecard_is_named_once(self):
        review = self.write('scorecard-pipe.md', self.with_bare_scorecard_pipe())
        code, out = self.check(review, EXAMPLE_ARTIFACT)
        self.assertEqual(code, 1, out)
        named = "Scorecard row 'Governors' is 3 columns, expected 2"
        self.assertEqual(out.count(named), 1, out)

    def test_43_render_scorecard_refuses_a_wrong_width_row(self):
        review = self.write('scorecard-pipe.md', self.with_bare_scorecard_pipe())
        code, out = run('render_scorecard.py', review)
        self.assertEqual(code, 2, out)
        self.assertIn("REFUSED: Scorecard row 'Governors' is 3 columns, expected 2", out)

    def scorecard_mutant(self, old, new):
        text = read(EXAMPLE)
        self.assertIn(old, text)
        return self.write('scorecard-mutant.md', text.replace(old, new, 1))

    def test_43_a_rule_row_of_the_wrong_width_is_named(self):
        review = self.scorecard_mutant('| Metric | Value |\n|--------|-------|',
                                       '| Metric | Value |\n|--------|-------|-------|')
        named = "Scorecard row '--------' is 3 columns, expected 2"
        code, out = self.check(review, EXAMPLE_ARTIFACT)
        self.assertEqual(code, 1, out)
        self.assertEqual(out.count(named), 1, out)
        code, out = run('render_scorecard.py', review)
        self.assertEqual(code, 2, out)
        self.assertIn(f'REFUSED: {named}', out)

    def test_43_a_row_of_empty_cells_is_not_a_rule_row(self):
        # Eight empty cells is the index's width, so only the rule-row
        # pattern decides whether it is read: `^:?-*:?$` dropped it unread.
        rule = '|----|------|-------|---------|----------|---------|----------------------|------------|\n'
        text = read(EXAMPLE)
        self.assertIn(rule, text)
        review = self.write('empty-row.md', text.replace(rule, rule + '|' + '  |' * 8 + '\n', 1))
        code, out = self.check(review, EXAMPLE_ARTIFACT)
        self.assertEqual(code, 1, out)
        self.assertIn('index rows 18 |', out)
        self.assertIn("FAIL: : Lens '' is not a lens or W5H1", out)

    def test_43_an_index_rule_row_of_the_wrong_width_is_named(self):
        rule = '|----|------|-------|---------|----------|---------|----------------------|------------|'
        named = "index row '----' is 9 columns, expected 8"
        text = read(SEEDED)
        self.assertIn(rule, text)
        review = self.write('index-rule.md', text.replace(rule, rule + '---|', 1))
        code, out = self.check(review, SEEDED_ARTIFACT)
        self.assertEqual(code, 1, out)
        self.assertEqual(out.count(named), 1, out)
        code, out = run('score_seeds.py', review, '--seeds',
                        os.path.join(ROOT, 'calibration', 'seeds.md'))
        self.assertNotEqual(code, 0, out)
        self.assertIn(named, out)

    def test_43_a_dash_row_below_the_index_rule_is_named(self):
        # Only the line after the header is a rule row; GitHub shows a later
        # all-dash row as data, so dropping it read a table it does not show.
        rule = '|----|------|-------|---------|----------|---------|----------------------|------------|'
        text = read(SEEDED)
        self.assertIn(rule, text)
        for extra, first in (('|' + ' - |' * 8, '-'), (rule, '----')):
            named = (f"index row {first!r} is all dashes below the rule row: "
                     f"GitHub shows it as a data row")
            review = self.write('index-dashes.md', text.replace(rule, rule + '\n' + extra, 1))
            code, out = self.check(review, SEEDED_ARTIFACT)
            self.assertEqual(code, 1, out)
            self.assertEqual(out.count(named), 1, out)
            code, out = run('score_seeds.py', review, '--seeds',
                            os.path.join(ROOT, 'calibration', 'seeds.md'))
            self.assertNotEqual(code, 0, out)
            self.assertIn(named, out)

    def test_43_each_table_has_its_own_rule_row(self):
        # The rule row is counted from each table's header, not the body's
        # first line: a second table's rule is not a stray.
        sys.path.insert(0, SCRIPTS)
        try:
            import check_review
        finally:
            sys.path.pop(0)
        body = '| A | B |\n|---|---|\n| 1 | 2 |\n\ntext\n\n| C | D |\n|---|---|\n| 3 | 4 |\n'
        rows, rules, strays, heads, _ = check_review.table_parts(body)
        self.assertEqual([h[0] for h in heads], ['A', 'C'])
        self.assertEqual(len(rules), 2, (rules, strays))
        self.assertEqual(strays, [])
        self.assertEqual(len(rows), 4, rows)

    def test_43_a_row_repeating_the_index_header_is_named(self):
        # The header is the row above the rule row, by position. Skipped by
        # content, a data row whose ID cell read 'ID' was never checked.
        rule = '|----|------|-------|---------|----------|---------|----------------------|------------|'
        extra = '| ID | Subtract | 1 | x | Major | Fix | hidden finding | High |'
        named = ("index row 'ID' repeats the header but is not the table's "
                 "header: GitHub shows it as a data row")
        text = read(SEEDED)
        self.assertIn(rule, text)
        review = self.write('index-id.md', text.replace(rule, rule + '\n' + extra, 1))
        code, out = self.check(review, SEEDED_ARTIFACT)
        self.assertEqual(code, 1, out)
        self.assertEqual(out.count(named), 1, out)
        code, out = run('score_seeds.py', review, '--seeds',
                        os.path.join(ROOT, 'calibration', 'seeds.md'))
        self.assertNotEqual(code, 0, out)
        self.assertIn(named, out)

    def test_43_a_finding_in_the_header_place_is_named(self):
        # Skipped by position, a finding above a rule row was dropped: a
        # second table opened by one, or an index whose ID line was lost.
        rule = '|----|------|-------|---------|----------|---------|----------------------|------------|'
        header = '| ID | Lens | Cycle | Line(s) | Severity | Verdict | Claim (one sentence) | Confidence |'
        sub9 = '| SUB-9 | Subtract | 1 | semver-2.0.0-seeded.md:10-11 | Major | Fix | hidden finding | High |'
        text = read(SEEDED)
        self.assertIn(header + '\n' + rule, text)
        index = text.split('\n## FINDINGS INDEX\n', 1)[1]
        rows = [l for l in index.split('\n') if l.startswith('| SUB-')]
        first, last = rows[0], rows[-1]
        # B: a second table under the index, opened by a finding.
        second = text.replace(last, last + '\n\n' + sub9 + '\n' + rule, 1)
        self.assertNotEqual(second, text)
        # D: the ID line lost, so the first finding sits in the header's place.
        lost = text.replace(header + '\n' + rule + '\n' + first,
                            first + '\n' + rule, 1)
        self.assertNotEqual(lost, text)
        for review_text, fid in ((second, 'SUB-9'), (lost, 'SUB-1')):
            named = (f"index row {fid!r} is above the rule row: GitHub shows it "
                     f"as the header, not as a row")
            review = self.write('header-place.md', review_text)
            code, out = self.check(review, SEEDED_ARTIFACT)
            self.assertEqual(code, 1, out)
            self.assertEqual(out.count(named), 1, out)
            code, out = run('score_seeds.py', review, '--seeds',
                            os.path.join(ROOT, 'calibration', 'seeds.md'))
            self.assertNotEqual(code, 0, out)
            self.assertIn(named, out)

    def test_43_a_dash_row_in_the_scorecard_body_is_named(self):
        review = self.scorecard_mutant('|--------|-------|\n',
                                       '|--------|-------|\n| Spare | x |\n|---|---|\n')
        named = ("Scorecard row '---' is all dashes below the rule row: "
                 "GitHub shows it as a data row")
        code, out = self.check(review, EXAMPLE_ARTIFACT)
        self.assertEqual(code, 1, out)
        self.assertEqual(out.count(named), 1, out)
        code, out = run('render_scorecard.py', review)
        self.assertEqual(code, 2, out)
        self.assertIn(f'REFUSED: {named}', out)

    def test_43_a_narrow_row_gets_no_pipe_hint(self):
        review = self.scorecard_mutant('|--------|-------|\n',
                                       '|--------|-------|\n| Spare |\n')
        code, out = self.check(review, EXAMPLE_ARTIFACT)
        self.assertEqual(code, 1, out)
        line = [l for l in out.splitlines() if "Scorecard row 'Spare'" in l]
        self.assertEqual(len(line), 1, out)
        self.assertTrue(line[0].rstrip().endswith('is 1 column, expected 2'), out)

    def test_43_an_index_header_of_the_wrong_width_is_named(self):
        header = '| ID | Lens | Cycle | Line(s) | Severity | Verdict | Claim (one sentence) | Confidence |'
        for review_path, artifact in ((EXAMPLE, EXAMPLE_ARTIFACT), (SEEDED, SEEDED_ARTIFACT)):
            text = read(review_path)
            self.assertIn(header, text)
            review = self.write('header.md', text.replace(header, header + ' Extra |', 1))
            code, out = self.check(review, artifact)
            self.assertEqual(code, 1, out)
            self.assertIn("index row 'ID' is 9 columns, expected 8", out)
        code, out = run('score_seeds.py', review, '--seeds',
                        os.path.join(ROOT, 'calibration', 'seeds.md'))
        self.assertNotEqual(code, 0, out)
        self.assertIn("index row 'ID' is 9 columns, expected 8", out)

    def test_43_score_seeds_names_a_wrong_width_row(self):
        claim = '| SUB-2 | Subtract | 1 | semver-2.0.0-seeded.md:84-85 | Minor | Skip:Cobra | Clause 7'
        text = read(SEEDED)
        self.assertIn(claim, text)
        review = self.write('seeded-pipe.md', text.replace(
            claim, claim.replace('Clause 7', 'Clause | 7'), 1))
        code, out = run('score_seeds.py', review, '--seeds',
                        os.path.join(ROOT, 'calibration', 'seeds.md'))
        self.assertNotEqual(code, 0, out)
        self.assertIn("index row 'SUB-2' is 9 columns, expected 8", out)

    # -- issue #66: a Scorecard metric is written once, from the template ----

    def assert_scorecard_named(self, text, named, line=None):
        """Both Scorecard readers name `named` once; `line` stays as written."""
        review = self.write('metrics.md', text)
        code, out = self.check(review, SEEDED_ARTIFACT)
        self.assertEqual(code, 1, out)
        self.assertEqual(out.count(f'FAIL: {named}\n'), 1, out)
        code, out = run('render_scorecard.py', review)
        self.assertEqual(code, 2, out)
        self.assertEqual(out.count(f'REFUSED: {named}\n'), 1, out)
        self.assertNotIn('CORRECTED', out)
        if line:
            self.assertIn(f'\n{line}\n', out)

    def test_66_a_metric_written_twice_is_named(self):
        text, row = read(SEEDED), '| Findings raised | 24 |'
        self.assertIn(row, text)
        extra = '| Findings raised | 99 |'
        named = "Scorecard metric 'Findings raised' is written 2 times, expected once"
        self.assert_scorecard_named(text.replace(row, f'{extra}\n{row}', 1), named, extra)
        self.assert_scorecard_named(text.replace(row, f'{row}\n{extra}', 1), named, extra)
        # Not only the derived counts, and not only an exact copy of the cell.
        tags = '| Tags | '
        self.assertIn(tags, text)
        self.assert_scorecard_named(text.replace(tags, f'| **Tags** | none |\n{tags}', 1),
                                    "Scorecard metric 'Tags' is written 2 times, expected once")

    def test_66_a_metric_not_in_the_template_is_named(self):
        text, row = read(SEEDED), '| Findings raised | 24 |'
        self.assertIn(row, text)
        # The published review is pre-0.4.0, so a 0.4.0 metric is not in its set.
        for metric in ('Findings raised (corrected)', 'Fix verdicts', '', ':'):
            self.assert_scorecard_named(
                text.replace(row, f'{row}\n| {metric} | 99 |', 1),
                f"Scorecard row {metric!r} is not a metric in the template's Scorecard")

    def both(self, text):
        """(check exit, output, render exit, output) of a web-service mutant."""
        review = self.write('web.md', text)
        return (*run('check_review.py', review, '--no-artifact'),
                *run('render_scorecard.py', review))

    def test_66_a_fenced_row_is_a_quotation(self):
        # Read as a row, a fenced count after the table replaced the live one:
        # a wrong count passed on it, and a right one failed on it.
        text = read(WEB)
        row, last = '| Findings raised | 15 |\n', '| Tags | none |\n'
        self.assertIn(row, text)
        self.assertIn(last, text)
        def quoting(live, fenced):
            return text.replace(row, live).replace(last, f'{last}\n```\n{fenced}```\n', 1)
        wrong = row.replace('15', '99')
        checked, out, rendered, shown = self.both(quoting(row, wrong + '| Spare | x |\n'))
        self.assertEqual((checked, rendered), (0, 0), out + shown)
        self.assertIn(wrong, shown)
        checked, out, rendered, shown = self.both(quoting(wrong, row))
        self.assertEqual((checked, rendered), (1, 1), out + shown)
        self.assertIn('FAIL: Scorecard Findings raised = 99, index says 15\n', out)
        checked, out, _, _ = self.both(quoting('', row))
        self.assertEqual(checked, 1, out)
        self.assertIn("FAIL: Scorecard has no 'Findings raised' row\n", out)
        # The version the rows are held to is the live one, wherever it is quoted.
        old, head = '| Instrument | Diffract 0.3.0 |\n', '| Metric | Value |\n'
        for mutant in (quoting(row, old),
                       text.replace(head, f'```\n{old}```\n\n{head}', 1)):
            checked, out, rendered, shown = self.both(mutant)
            self.assertEqual((checked, rendered), (0, 0), out + shown)
        # So is the scope: nine lenses declared, ten in the quotation.
        ran = '| Lenses run | 10 of 10 — none omitted |\n'
        self.assertIn(ran, text)
        nine = quoting(row, ran).replace(ran, ran.replace('10 of', '9 of'), 1)
        checked, out, _, _ = self.both(nine)
        self.assertEqual(checked, 1, out)
        self.assertIn('FAIL: Scorecard declares 9 of 10 lenses run', out)

    def test_66_a_scorecard_in_a_fence_is_not_a_table(self):
        text = read(WEB)
        head, last = '| Metric | Value |\n', '| Tags | none |\n'
        checked, out, rendered, shown = self.both(
            text.replace(head, '```\n' + head, 1).replace(last, last + '```\n', 1))
        self.assertEqual((checked, rendered), (1, 2), out + shown)
        self.assertIn("FAIL: Scorecard has no 'Findings raised' row\n", out)
        self.assertIn('REFUSED: no table in "### Scorecard" that GitHub shows outside a fence, a quote and a list\n', shown)

    def test_66_no_metric_is_unknown_when_the_template_is_unread(self):
        prompt = self.write('none.md', read(os.path.join(ROOT, 'PROMPT.md')).replace(
            '```json diffract-spec', '```json', 1))
        code, out = run('check_review.py', WEB, '--no-artifact', '--prompt', prompt)
        self.assertEqual(code, 1, out)
        self.assertNotIn('is not a metric', out)

    def test_66_the_template_is_the_declared_instruments(self):
        # `Fixed` left the template in 0.4.0: named in a review that declares a
        # later version, and required in the older published ones.
        text, row = read(WEB), '| Fix verdicts | 13 |'
        self.assertIn(row, text)
        review = self.write('fixed.md', text.replace(row, f'{row}\n| Fixed | 13 |', 1))
        named = "Scorecard row 'Fixed' is not a metric in the template's Scorecard"
        code, out = run('check_review.py', review, '--no-artifact')
        self.assertEqual(code, 1, out)
        self.assertIn(f'FAIL: {named}\n', out)
        code, out = run('render_scorecard.py', review)
        self.assertEqual(code, 2, out)
        self.assertIn(f'REFUSED: {named}\n', out)

    def test_66_a_metric_in_the_header_place_is_named(self):
        text, head = read(SEEDED), '| Metric | Value |\n'
        self.assertEqual(text.count(head), 1)
        row = '| Findings raised | 24 |\n'
        named = ("Scorecard row 'Findings raised' is above the rule row: GitHub "
                 "shows it as the header, not as a row")
        self.assert_scorecard_named(text.replace(row, '').replace(head, row), named)

    def test_66_a_row_repeating_the_scorecard_header_is_named(self):
        text, rule = read(SEEDED), '| Metric | Value |\n|--------|-------|\n'
        self.assertIn(rule, text)
        named = ("Scorecard row 'Metric' repeats the header but is not the "
                 "table's header: GitHub shows it as a data row")
        self.assert_scorecard_named(text.replace(rule, rule + '| Metric | Value |\n', 1), named)

    # -- issue #64: a row GitHub shows is read, whatever its outer pipes ----

    LOOSE = (('no closing pipe', lambda row: row[:-2]),
             ('no leading pipe', lambda row: row[2:]),
             ('neither', lambda row: row[2:-2]),
             ('indented', lambda row: '   ' + row))

    def seeds(self, review):
        return run('score_seeds.py', review, '--seeds',
                   os.path.join(ROOT, 'calibration', 'seeds.md'))

    def seeded_row(self, start):
        index = read(SEEDED).split('\n## FINDINGS INDEX\n', 1)[1]
        return next(l for l in index.split('\n') if l.startswith(start))

    def test_64_a_loose_index_row_is_read_by_every_reader(self):
        text, row = read(SEEDED), self.seeded_row('| SUB-2 |')
        for shape, loosen in self.LOOSE:
            with self.subTest(shape):
                review = self.write('loose.md', text.replace(row, loosen(row), 1))
                code, out = self.check(review, SEEDED_ARTIFACT)
                self.assertEqual(code, 0, out)
                self.assertIn('index rows 24 |', out)
                code, out = run('render_scorecard.py', review)
                self.assertEqual(code, 0, out)
                code, out = self.seeds(review)
                self.assertEqual(code, 0, out)
                self.assertIn('| 24 findings in the review', out)

    def test_64_a_loose_scorecard_row_is_read_by_both_readers(self):
        text, row = read(SEEDED), '| Findings raised | 24 |'
        self.assertIn(row, text)
        for shape, loosen in self.LOOSE:
            with self.subTest(shape):
                review = self.write('loose.md', text.replace(row, loosen(row), 1))
                code, out = self.check(review, SEEDED_ARTIFACT)
                self.assertEqual(code, 0, out)
                code, out = run('render_scorecard.py', review)
                self.assertEqual(code, 0, out)
                self.assertTrue(out.startswith(read(review)), out)
                # A wrong count is named by one and corrected by the other.
                wrong = self.write('loose.md', text.replace(
                    row, loosen(row.replace('24', '99')), 1))
                code, out = self.check(wrong, SEEDED_ARTIFACT)
                self.assertEqual(code, 1, out)
                self.assertIn('FAIL: Scorecard Findings raised = 99, index says 24\n', out)
                code, out = run('render_scorecard.py', wrong)
                self.assertEqual(code, 1, out)
                self.assertIn(f'\n{row}\n', out)
                # And a second row for the metric is one, however it is written.
                twice = text.replace(row, f'{row}\n{loosen(row)}', 1)
                self.assert_scorecard_named(
                    twice, "Scorecard metric 'Findings raised' is written 2 times, expected once")

    def test_64_a_loose_header_and_rule_row_are_read(self):
        text = read(SEEDED)
        index = ('| ID | Lens | Cycle | Line(s) | Severity | Verdict | Claim (one sentence) | Confidence |',
                 '|----|------|-------|---------|----------|---------|----------------------|------------|')
        card = ('| Metric | Value |', '|--------|-------|')
        for head, rule in (index, card):
            self.assertIn(f'{head}\n{rule}\n', text)
            for new in ((head[2:-2], rule), (head, rule[1:-1]), (head[2:-2], rule[1:-1]),
                        ('  ' + head, '  ' + rule)):
                with self.subTest(new[0][:20] + ' / ' + new[1][:12]):
                    review = self.write('loose.md', text.replace(
                        f'{head}\n{rule}\n', '\n'.join(new) + '\n', 1))
                    for code, out in (self.check(review, SEEDED_ARTIFACT),
                                      run('render_scorecard.py', review), self.seeds(review)):
                        self.assertEqual(code, 0, out)

    def test_64_a_line_with_no_pipe_under_a_table_is_named(self):
        text, row = read(SEEDED), self.seeded_row('| W5H-4 |')
        named = "index row 'A closing remark.' is 1 column, expected 8"
        review = self.write('remark.md', text.replace(row, row + '\nA closing remark.', 1))
        for code, out in (self.check(review, SEEDED_ARTIFACT), self.seeds(review)):
            self.assertEqual(code, 1, out)
            self.assertIn(named, out)

    def test_64_a_loose_lens_row_needs_its_index_row(self):
        text, row = read(SEEDED), self.seeded_row('| SUB-2 |')
        lens = next(l for l in text.split('\n') if l.startswith('| SUB-2 |'))
        self.assertNotEqual(lens, row)
        for shape, loosen in self.LOOSE:
            with self.subTest(shape):
                loose = text.replace(lens, loosen(lens), 1)
                review = self.write('lens.md', loose)
                code, out = self.check(review, SEEDED_ARTIFACT)
                self.assertEqual(code, 0, out)
                code, out = self.check(self.write('lens.md', loose.replace(row + '\n', '', 1)),
                                       SEEDED_ARTIFACT)
                self.assertEqual(code, 1, out)
                self.assertIn('SUB-2: raised in the Subtract lens table, no index row', out)

    def test_64_a_lens_row_split_off_its_table_still_raises_its_finding(self):
        text = read(WEB)
        last = [l for l in text.split('\n## FINDINGS INDEX\n')[0].split('\n')
                if re.match(r'\| W5H-\d+ \| [^|]*\.go', l)][-1]
        self.assertEqual(self.both(text)[0], 0)
        extra = re.sub(r'W5H-\d+', 'W5H-9', last, count=1)
        for row in (extra, extra[:-2]):
            code, out, _, _ = self.both(text.replace(last, f'{last}\n\n{row}', 1))
            self.assertEqual(code, 1, out)
            self.assertIn('W5H-9: raised in the W5H1 lens table, no index row', out)
        # A cell that only opens like an ID raises none.
        note = extra.replace('W5H-9', 'W5H-9 withdrawn')
        code, out, _, _ = self.both(text.replace(last, f'{last}\n{note}', 1))
        self.assertEqual(code, 0, out)

    def test_64_a_loose_check_table_is_a_table(self):
        text = read(SEEDED)
        head, check = text.split('\n## CHECK', 1)
        check, tail = check.split('\n## ', 1)
        rows = [l for l in check.split('\n') if l.startswith('|')]
        self.assertTrue(rows)
        none = {'gone': lambda row: '', 'one column': lambda row: '| - |'}
        for shape, loosen in (*self.LOOSE, *none.items()):
            with self.subTest(shape):
                loose = '\n'.join(loosen(l) if l in rows else l for l in check.split('\n'))
                review = self.write('check.md', f'{head}\n## CHECK{loose}\n## {tail}')
                code, out = self.check(review, SEEDED_ARTIFACT)
                self.assertEqual(code, 1 if shape in none else 0, out)
                self.assertEqual('CHECK section contains no table' in out, shape in none, out)

    def test_64_a_loose_artifact_row_names_the_artifact(self):
        text = read(SEEDED)
        row = next(l for l in text.split('\n') if l.startswith('| Artifact |'))
        root = self.copy_of_repo()
        for shape, loosen in self.LOOSE:
            with self.subTest(shape):
                self.put(root, 'calibration/semver-2.0.0-seeded-review.md',
                         text.replace(row, loosen(row), 1))
                code, out = self.examples(root)
                self.assertEqual(code, 0, out)

    def test_64_rows_are_the_ones_github_shows(self):
        # Each expectation is what GitHub's own renderer made of the line.
        sys.path.insert(0, SCRIPTS)
        try:
            import check_review
        finally:
            sys.path.pop(0)
        table = ['| A | B |', '|---|---|']
        for line, want in (
                ('| x | y', ['x', 'y']), ('x | y |', ['x', 'y']), ('x | y', ['x', 'y']),
                ('   | x | y |', ['x', 'y']), ('| x | y \\|', ['x', 'y \\|']), ('x', ['x']),
                ('#x | y', ['#x', 'y']), ('**x** | y', ['**x**', 'y']),
                ('<span>x</span> | y', ['<span>x</span>', 'y']), ('--- | ---', ['---', '---']),
                ('    | x | y |', None), ('\t| x | y |', None), ('', None), ('# x | y', None),
                ('> x | y', None), ('- x | y', None), ('* x | y', None), ('+ x | y', None),
                ('-', None), ('7. x | y', None), ('---', None), ('```', None), ('~~~', None),
                ('````', None), ('````md', None), ('#\u00a0x | y', ['#\u00a0x', 'y']),
                ('<div>x | y</div>', None), ('<!-- x -->', None), ('|', None),
                ('[^1]: x', None), ('<br>', None), ('</span>', None),
                ('<a href="q">', None), ('<source> | y', None), ('<br> x | y', ['<br> x', 'y']),
                ('</pre> | y', ['</pre>', 'y']), ('<search> | y', ['<search>', 'y']),
                ('```a``` | y', ['```a```', 'y']), ('[1]: x | y', ['[1]: x', 'y'])):
            with self.subTest(line):
                self.assertEqual(check_review.row_cells(table + [line])[2], want)
        # A header is one only above a rule row of its width; prose is not.
        for lines in (['x | y'], ['x | y', 'z'], ['x', '--'], ['x | y', '---'],
                      ['x | y', '---|---|---'], ['- x | y', '---|---'],
                      ['    x | y', '---|---']):
            with self.subTest(lines):
                self.assertIsNone(check_review.row_cells(lines)[0])
        self.assertEqual(check_review.row_cells(['x | y', '---|:-:'])[0], ['x', 'y'])

    # -- issue #65: a mandated table is one table on GitHub -----------------

    CUT = 'is outside the table: GitHub shows it as text, not as a row'

    def seeded_table(self, heading):
        """(text above, the table's lines, text below) of the seeded review."""
        text = read(SEEDED)
        start = text.index('\n|', text.index(f'\n{heading}\n')) + 1
        table = re.match(r'(?:\|.*\n)+', text[start:]).group(0)
        return text[:start], table.splitlines(), text[start + len(table):]

    def assert_table_named(self, heading, change, named):
        """Every reader of the table gives `named`, once and as its only reason."""
        above, table, below = self.seeded_table(heading)
        review = self.write('table.md', above + '\n'.join(change(table)) + '\n' + below)
        index = heading == '## FINDINGS INDEX'
        code, out = self.check(review, SEEDED_ARTIFACT)
        self.assertEqual(code, 1, out)
        self.assertEqual(out.count(f'FAIL: {named}\n'), 1, out)
        for wrong in ('repeats the header', 'all dashes', 'above the rule row'):
            self.assertNotIn(wrong, out)
        code, out = run('render_scorecard.py', review)
        self.assertEqual(code, 2, out)
        self.assertEqual(re.findall('REFUSED: (.*)', out),
                         [f'index rejected: {named}' if index else named])
        if index:
            self.assertEqual(self.seeds(review), (1, f'{named}\n'))

    TABLES = (('## FINDINGS INDEX', 'index', 'SUB-2'), ('### Scorecard', 'Scorecard', 'Artifact'))

    def test_65_a_table_with_no_rule_row_is_named(self):
        for heading, where, _ in self.TABLES:
            for shape, change in (('no rule', lambda t: t[:1] + t[2:]),
                                  ('no header, no rule', lambda t: t[2:]),
                                  ('blank above the rule', lambda t: t[:1] + [''] + t[1:])):
                with self.subTest(f'{where}: {shape}'):
                    self.assert_table_named(
                        heading, change, f'{where} table has no rule row (|---|) below its '
                                         'first row: GitHub shows no table')

    def test_65_a_table_with_no_header_row_is_named(self):
        for heading, where, _ in self.TABLES:
            with self.subTest(where):
                self.assert_table_named(
                    heading, lambda t: t[1:], f'{where} table has no header row above its '
                                              'rule row: GitHub shows no table')

    def test_65_a_table_cut_in_two_is_named(self):
        for heading, where, first in self.TABLES:
            for cut in ([''], ['', 'Continued.', ''], ['<!-- more -->']):
                with self.subTest(f'{where}: {cut}'):
                    left = len(self.seeded_table(heading)[1]) - 4
                    self.assert_table_named(
                        heading, lambda t: t[:3] + cut + t[3:],
                        f'{where} row {first!r}, with the {left} below it, {self.CUT}')

    def test_65_a_cut_off_row_with_no_outer_pipe_is_named(self):
        # No reader reads such a line, so the seed score dropped its finding.
        above, table, below = self.seeded_table('## FINDINGS INDEX')
        self.assertTrue(table[-1].startswith('| W5H-4 |'))
        for shape, loosen in (*self.LOOSE, ('indented by four', lambda row: '    ' + row),
                              ('a cell short', lambda row: row.rsplit(' |', 2)[0])):
            with self.subTest(shape):
                review = self.write('cut.md', above + '\n'.join(
                    table[:-1] + ['', loosen(table[-1])]) + '\n' + below)
                named = f"index row 'W5H-4' {self.CUT}"
                self.assertIn(f'FAIL: {named}\n', self.check(review, SEEDED_ARTIFACT)[1])
                self.assertEqual(self.seeds(review), (1, f'{named}\n'))
        above, table, below = self.seeded_table('### Scorecard')
        for shape, loosen in self.LOOSE:
            with self.subTest(f'Scorecard: {shape}'):
                review = self.write('cut.md', above + '\n'.join(
                    table[:-1] + ['', loosen(table[-1])]) + '\n' + below)
                named = f"Scorecard row 'Tags' {self.CUT}"
                self.assertIn(f'FAIL: {named}\n', self.check(review, SEEDED_ARTIFACT)[1])
                self.assertIn(f'REFUSED: {named}\n', run('render_scorecard.py', review)[1])

    def test_65_prose_beside_a_table_is_not_a_cut_off_row(self):
        text = read(SEEDED)
        for heading, _, _ in self.TABLES:
            above, table, below = self.seeded_table(heading)
            prose = ('Severity is Major | Minor, and `a | b` is a pipe.\n'
                     'SUB-1 | SUB-2 share a cause.\n|x| is a size.\n')
            review = self.write('prose.md', f'{above}{prose}\n' + '\n'.join(table)
                                + f'\n\n{prose}|\n\n{below}')
            self.assertEqual(self.check(review, SEEDED_ARTIFACT)[0], 0)
            self.assertEqual(run('render_scorecard.py', review)[0], 0)
            self.assertEqual(self.seeds(review)[0], 0)
        self.assertEqual(read(SEEDED), text)

    def test_65_a_fenced_index_is_no_table(self):
        named = ('no table in "## FINDINGS INDEX" that GitHub shows outside a '
                 'fence, a quote and a list')
        above, table, below = self.seeded_table('## FINDINGS INDEX')
        for fence in ('```', '~~~', '````'):
            with self.subTest(fence):
                whole = self.write('fenced.md', above + '\n'.join([fence, *table, fence]) + '\n' + below)
                self.assertIn(f'FAIL: {named}\n', self.check(whole, SEEDED_ARTIFACT)[1])
                code, out = run('render_scorecard.py', whole)
                self.assertEqual(code, 2, out)
                self.assertTrue(out.startswith(read(whole)), out)
                self.assertEqual(self.seeds(whole), (1, f'{named}\n'))
                # A row quoted below the index is not a second finding.
                quoted = self.write('quoted.md', above + '\n'.join(
                    [*table, '', fence, table[-1], fence]) + '\n' + below)
                self.assertEqual(self.check(quoted, SEEDED_ARTIFACT)[0], 0)
                self.assertEqual(run('render_scorecard.py', quoted)[0], 0)
                self.assertIn('| 24 findings in the review', self.seeds(quoted)[1])

    def test_65_a_row_in_a_quote_or_a_list_is_named(self):
        for heading, where, _ in self.TABLES:
            above, table, below = self.seeded_table(heading)
            last = table[-1].split('|')[1].strip()
            for mark in ('> ', '- ', '1. '):
                with self.subTest(f'{where}: {mark}'):
                    self.assert_cut(above, [*table[:-1], mark + table[-1]], below,
                                    where, f'{where} row {last!r} {self.CUT}')
                    self.assert_cut(above, [mark + row for row in table], below, where,
                                    f'no table in "{heading}" that GitHub shows '
                                    'outside a fence, a quote and a list')

    def assert_cut(self, above, table, below, where, named):
        review = self.write('cut.md', above + '\n'.join(table) + '\n' + below)
        self.assertIn(f'FAIL: {named}\n', self.check(review, SEEDED_ARTIFACT)[1])
        code, out = run('render_scorecard.py', review)
        self.assertEqual(code, 2, out)
        self.assertIn(f'{named}\n', out)
        if where == 'index':
            self.assertEqual(self.seeds(review), (1, f'{named}\n'))

    def test_65_a_header_of_another_width_is_named_as_that(self):
        for heading, where, _ in self.TABLES:
            above, table, below = self.seeded_table(heading)
            for head, rule in ((table[0][2:-2], table[1] + '---|'),
                               (table[0][2:-2] + ' | x', table[1])):
                with self.subTest(f'{where}: {head}'):
                    self.assert_cut(above, [head, rule, *table[2:]], below, where,
                                    f'{where} table has a header row of {head.count("|") + 1} columns '
                                    f'above a rule row of {rule.count("|") - 1}: GitHub shows no table')

    def test_65_a_header_github_does_not_read_is_no_header(self):
        for heading, where, _ in self.TABLES:
            for mark in ('    ', '> '):
                with self.subTest(f'{where}: {mark!r}'):
                    self.assert_table_named(
                        heading, lambda t: [mark + t[0], *t[1:]],
                        f'{where} table has no header row above its rule row: '
                        'GitHub shows no table')

    def test_65_two_whole_tables_pass(self):
        for heading, _, _ in self.TABLES:
            above, table, below = self.seeded_table(heading)
            review = self.write('two.md', above + '\n'.join(
                [*table[:4], '', *table[:2], *table[4:]]) + '\n' + below)
            self.assertEqual(self.check(review, SEEDED_ARTIFACT)[0], 0)
            self.assertEqual(run('render_scorecard.py', review)[0], 0)
            self.assertIn('| 24 findings in the review', self.seeds(review)[1])

    def fences(self, *cases):
        """Each case: lines, and per line 1 if it stands outside a fence, else 0."""
        sys.path.insert(0, SCRIPTS)
        try:
            import check_review
        finally:
            sys.path.pop(0)
        for lines, live in cases:
            with self.subTest(lines):
                self.assertEqual(''.join(str(int(n)) for n in check_review.outside_fences(lines)), live)

    def test_65_a_fence_ends_at_its_own_kind(self):
        self.fences(
            (['```', 'x', '```', 'y'], '0001'), (['~~~', 'x', '~~~', 'y'], '0001'),
            (['````md', '```', 'x', '```', '````', 'y'], '000001'),
            (['~~~', '```', '~~~', 'y'], '0001'), (['```', '~~~', '```', 'y'], '0001'),
            (['```', '```js', 'x', '`````', 'y'], '00001'), (['```a``` b', 'y'], '11'),
            (['  ```', 'x', '  ```', 'y'], '0001'), (['~~~ a`b', 'x', '~~~~', 'y'], '0001'),
            # Four columns in is code, unless a list item is open above it.
            (['p', '', '    ~~~', '', 'y'], '11111'), (['```', '    ```', 'x', '```', 'y'], '00001'),
            (['- p', '', '    ```', '    x', '    ```', 'y'], '110001'),
            (['1. p', '   - q', '     ~~~', '     x', '     ~~~', 'y'], '110001'),
            (['- p', '', 'q', '', '\t```', 'y'], '111111'),
            (['* * *', '', '    ~~~', '', 'y'], '11111'))

    def test_82_code_under_a_list_item_is_no_fence(self):
        # Each marker stands where GitHub shows it as code or as text: four
        # columns past its item's own text, or inside a paragraph.
        self.fences(
            (['- p', '', '      ~~~', '      x', '', 'y'], '111111'),
            (['1. p', '', '       ```', '', 'y'], '11111'),
            (['- p', '  - q', '', '        ~~~', '', 'y'], '111111'),
            (['- p', '      ~~~', 'y'], '111'),
            # The deeper item has ended, so its text no longer sets the column.
            (['- p', '  - q', '', '  r', '', '      ~~~', 'y'], '1111111'),
            # Five spaces after a mark: the item's text begins one space in.
            (['-      p', '', '       ~~~', 'y'], '1111'),
            # In a paragraph a 2 opens no item, so the marker belongs to none.
            (['p', '2. q', '', '    ~~~', 'y'], '11111'))

    def test_82_a_fence_of_a_list_item_is_one(self):
        self.fences(
            (['- p', '', '  ~~~', '  x', '  ~~~', 'y'], '110001'),
            (['- p', '', '     ~~~', '  x', '     ~~~', 'y'], '110001'),
            (['10. p', '    ```', '    x', '    ```', '    y'], '10001'),
            (['- 1. p', '', '      ~~~', '     x', '      ~~~', 'y'], '110001'),
            (['- p', '  - q', '', '    ~~~', '    x', '    ~~~', 'y'], '1110001'),
            # A line further left goes on with the item's paragraph, quoted or not.
            (['1. p', 'q', '    ~~~', '   x', '    ~~~', 'y'], '110001'),
            (['- p', '  > q', 'r', '', '    ~~~', '  x', '    ~~~', 'y'], '11110001'),
            # It may open on the item's own line, and it ends with the item.
            (['1. ```sh', '   x', '   ```', 'y'], '0001'), (['- - ~~~', '    ~~~', 'y'], '001'),
            (['-     ~~~', 'y'], '11'), (['- p', '', '  ~~~', '', '  x', 'y'], '110001'),
            (['- p', '  - ~~~', '    x', '  q', 'y'], '10011'),
            # An item with no text yet ends at a blank line.
            (['-', '', '  ~~~', '# x', '  ~~~', 'y'], '110001'), (['-', '     ~~~', '     x', 'y'], '1001'),
            (['-', '  ~~~', '', '  x', 'y'], '10001'),
            # Back in the outer item once the inner one has ended.
            (['10. p', '    - q', '', '    r', '', '       ~~~', '       x', '    s', '       ~~~', 'y'], '1111100001'),
            # So does a marker four columns in, though it looks like a new item.
            (['  1. p', '    - q', '      ~~~', '     x', '      ~~~', 'y'], '110001'),
            (['> p', '2. q', '', '    ~~~', '   x', '    ~~~', 'y'], '1110001'))

    def test_82_a_sound_review_with_a_list_passes(self):
        text = read(SEEDED)
        first = text.index('\n## ') + 1
        for lines in ('- An item:\n\n      ~~~\n      code\n', '- An item:\n\n  ~~~\n  code\n  ~~~\n',
                      '- An item:\n\n  ~~~\n  code\n', '1. ```sh\n   code\n   ```\n'):
            with self.subTest(lines):
                review = self.write('listed.md', f'{text[:first]}{lines}\n{text[first:]}')
                self.assertEqual(self.check(review, SEEDED_ARTIFACT)[0], 0)

    def test_65_a_row_of_dashes_in_the_header_place_is_named(self):
        for heading, where, _ in self.TABLES:
            above, table, below = self.seeded_table(heading)
            review = self.write('dashes.md', above + '\n'.join(table[1:2] + table[1:]) + '\n' + below)
            code, out = self.check(review, SEEDED_ARTIFACT)
            self.assertEqual(code, 1, out)
            self.assertRegex(out, rf"FAIL: {where} row '-+' is above the rule row")

    # -- issue #67: a row the seed score cannot place is named --------------

    def test_67_score_seeds_names_a_row_with_no_line_number(self):
        cite = '| SUB-2 | Subtract | 1 | semver-2.0.0-seeded.md:84-85 |'
        text = read(SEEDED)
        self.assertIn(cite, text)
        for cell in ('none', '', 'semver-2.0.0-seeded.md § Summary'):
            review = self.write('no-line.md', text.replace(
                cite, f'| SUB-2 | Subtract | 1 | {cell} |', 1))
            code, out = run('score_seeds.py', review, '--seeds',
                            os.path.join(ROOT, 'calibration', 'seeds.md'))
            self.assertNotEqual(code, 0, out)
            self.assertIn(f"index row 'SUB-2' has no :<line> in its Line(s) cell, "
                          f"so no seed can be matched to it: {cell!r}", out)

    def test_67_score_seeds_names_a_row_of_empty_cells(self):
        rule = '|----|------|-------|---------|----------|---------|----------------------|------------|\n'
        text = read(SEEDED)
        self.assertIn(rule, text)
        review = self.write('empty-row.md', text.replace(rule, rule + '|' + '  |' * 8 + '\n', 1))
        code, out = run('score_seeds.py', review, '--seeds',
                        os.path.join(ROOT, 'calibration', 'seeds.md'))
        self.assertNotEqual(code, 0, out)
        self.assertIn("index row '' has no :<line>", out)

    # -- issue #78: every place in a Line(s) cell is read --------------------

    def test_78_every_place_in_a_cell_is_matched_to_the_seeds(self):
        text = read(SEEDED)
        want = self.seeds(SEEDED)
        self.assertIn('seeds with at least one finding on the line: 4/4', want[1])
        spec = r'(\| 1 \| )(semver-2\.0\.0-seeded\.md):([\d-]+) \|'
        for shape in (r'\1\2:1, :\3 |', r'\1\2:1, \3 |', r'\1\2:1; \2:\3 |', r'\1\2:1-2,\3, 3 |',
                      r'\1`\2:1`, `\2:\3` |', r'\1\2:1,\3,b.md:3 |', r'\1\2:1;\3;b.md:3 |',
                      r'\1\2:1, \3,b.md:3 |', r'\1\2:\3, 1 |', r'\1my docs/\2:1, \3 |'):
            with self.subTest(shape):
                changed, count = re.subn(spec, shape, text)
                self.assertEqual(count, 24)
                code, out = self.seeds(self.write('two-places.md', changed))
                self.assertEqual(code, 0, out)
                self.assertEqual(re.sub(r' cites .*', '', out), re.sub(r' cites .*', '', want[1]))

    def test_78_a_candidate_lists_every_place(self):
        cite = '| SUB-2 | Subtract | 1 | semver-2.0.0-seeded.md:84-85 |'
        text = read(SEEDED)
        self.assertIn(cite, text)
        review = self.write('listed.md', text.replace(cite, cite[:-2] + ', 9 |', 1))
        self.assertIn('CANDIDATE SUB-2 (Subtract, Minor, Skip:Cobra) cites 84-85, 9-9', self.seeds(review)[1])

    def test_78_a_cell_read_only_in_part_is_named(self):
        cite = '| SUB-2 | Subtract | 1 | semver-2.0.0-seeded.md:84-85 |'
        text = read(SEEDED)
        self.assertIn(cite, text)
        for cell in ('a.md:84 and 90', 'a.md:84 and a.md:90', 'a.md:12, 84 and b.md:3',
                     'a.md:84; a.md § Goals', 'a.md:90-84'):
            with self.subTest(cell):
                review = self.write('part.md', text.replace(cite, f'| SUB-2 | Subtract | 1 | {cell} |', 1))
                code, out = self.seeds(review)
                self.assertEqual(code, 1, out)
                self.assertIn("index row 'SUB-2' has a Line(s) cell that is not only lines and ranges, "
                              f'so a seed could be missed: {cell!r}', out)

    def test_78_what_a_cell_may_hold(self):
        sys.path.insert(0, SCRIPTS)
        try:
            import check_review
        finally:
            sys.path.pop(0)
        for cell, places in (
                ('a.md:12-14, 40; b.md:4', [('a.md', 12, 14), ('a.md', 40, 40), ('b.md', 4, 4)]),
                ('a.md:12–14, :40', [('a.md', 12, 14), ('a.md', 40, 40)]),
                ('a.md:12, b.md:4', [('a.md', 12, 12), ('b.md', 4, 4)]),
                ('my docs/a.md:12,13', [('my docs/a.md', 12, 12), ('my docs/a.md', 13, 13)]),
                ('C:\\a b\\c.py:7', [('C:\\a b\\c.py', 7, 7)]),
                (' :12 ', [(None, 12, 12)]), ('12', [(None, 12, 12)]),
                ('a.md § Goals; § Scope', [('a.md', 'Goals'), ('a.md', 'Scope')]),
                ('§ Goals', [(None, 'Goals')]),
                ('a.md § Step 3:12', [('a.md', 'Step 3:12')]),
                ('a.md § Step 3, 40', [('a.md', 'Step 3, 40')]),
                ('a.md:12, my b.md § A § B; 7', [('a.md', 12, 12), ('my b.md', 'A § B'), ('my b.md', 7, 7)]),
                ('', None), ('banana', None), ('a.md', None), ('a.md:', None), ('a.md:9-3', None),
                ('a.md:0', None), ('a.md:84 and 90', None), ('a.md:84 and b.md:90', None),
                ('a.md:84 § Goals', None), ('L84, a.md:90', None), ('a.md:12,L84,b.md:3', None), ('a.md:12, 84: b.md:3', None),
                ('84/:90', None), ('84\\:90', None), ('a, b.md:3', None), ('a,b.md:3', None),
                ('a.md:12,84,b.md:3', [('a.md', 12, 12), ('a.md', 84, 84), ('b.md', 3, 3)]),
                ('a.md:12-14,40;b.md:4', [('a.md', 12, 14), ('a.md', 40, 40), ('b.md', 4, 4)]),
                ('12,b.md:3', [(None, 12, 12), ('b.md', 3, 3)]), ('a.md:1-' + '1' * 5000, None),
                ('a.md §   Goals', [('a.md', 'Goals')]), ('a.md:12, banana', None),
                ('84 and a.md:90', None), ('84-90 to a.md:3', None), ('1 intro.md:12', None),
                ('./1 intro.md:12', [('./1 intro.md', 12, 12)]), ('2024-01 notes.md:12', None),
                ('2024-01-02 notes.md:12', [('2024-01-02 notes.md', 12, 12)]),
                ('a.md § A;B', [('a.md', 'A;B')]), ('a.md :12', None), ('a.md::12', None),
                (', a.md:12', None), ('a.md:' + '1' * 5000, None), ('a.md:12:5', None)):
            with self.subTest(cell):
                self.assertEqual(check_review.read_places(cell), places)
        for one in ('a.md:12', 'my docs/a.md:12-14', 'a.md § Step 3:12', 'C:\\a b\\c.py:7–9'):
            self.assertEqual(check_review.read_places(one), [check_review.read_place(one)])

    # -- issue #77: the Line(s) column is checked ----------------------------

    CITE_77 = '| SUB-2 | Subtract | 1 | semver-2.0.0-seeded.md:84-85 |'

    def cell_77(self, cell, *artifacts):
        """check_review.py on the published review with one Line(s) cell changed."""
        text = read(SEEDED)
        self.assertIn(self.CITE_77, text)
        review = self.write('cell.md', text.replace(self.CITE_77, f'| SUB-2 | Subtract | 1 | {cell} |', 1))
        return run('check_review.py', review, *[x for a in artifacts or (SEEDED_ARTIFACT,)
                                                for x in ('--artifact', a)])

    def test_77_an_empty_cell_is_named(self):
        for cell in ('', '  '):
            with self.subTest(cell):
                code, out = self.cell_77(cell)
                self.assertEqual(code, 1, out)
                self.assertEqual(re.findall('FAIL: .*', out), [
                    'FAIL: SUB-2: Line(s) is empty, expected file:line or file § heading'])

    def test_77_the_output_says_what_was_read(self):
        code, out = run('check_review.py', SEEDED, '--artifact', SEEDED_ARTIFACT)
        self.assertEqual(code, 0, out)
        self.assertIn('no Line(s) cell empty, and no line read from one outside its artifact, '
                      'except what a NOTE names as not checked; every mandated', out)
        self.assertIn('whether a heading cited in Line(s) exists', out.split('not checked: ')[1])

    def test_77_without_the_artifact(self):
        text, cite = read(WEB), 'Subtract | 1 | accesslog.go:17 |'
        self.assertIn(cite, text)
        for cell, code, note in (('', 1, 0), ('banana', 0, 1), ('accesslog.go:9000', 0, 0)):
            with self.subTest(cell):
                review = self.write('web.md', text.replace(cite, f'Subtract | 1 | {cell} |'))
                got, out = run('check_review.py', review, '--no-artifact')
                self.assertEqual(got, code, out)
                self.assertEqual('SUB-1: Line(s) is empty' in out, code == 1, out)
                self.assertEqual(out.count('NOTE: '), note, out)
                if not code:
                    self.assertIn('no Line(s) cell empty; every mandated', out)
                    self.assertIn('any Evidence citation or Line(s) cell resolves', out)

    def test_77_a_line_outside_the_artifact_is_named(self):
        lines = len(read(SEEDED_ARTIFACT).split('\n'))
        spec = 'semver-2.0.0-seeded.md'
        for cell, cited in ((f'{spec}:8400-8500', '8400-8500'), (f'{spec}:84, :{lines + 1}', f'{lines + 1}'),
                            (f'{spec}:84-{lines + 1}', f'84-{lines + 1}'), (':9000', '9000')):
            with self.subTest(cell):
                code, out = self.cell_77(cell)
                self.assertEqual(code, 1, out)
                self.assertEqual(out.count('FAIL: '), 1, out)
                self.assertIn(f'FAIL: SUB-2: Line(s) cites {cited}, outside ', out)
                self.assertIn(f'{spec} (1-{lines})', out)
        for cell in (f'{spec}:1-{lines}', f'{spec}:84, 90; {spec}:7', '84', f'`{spec}:84`',
                     f'{spec} § Summary', f'{spec} § Summary, line 9000'):
            with self.subTest(cell):
                code, out = self.cell_77(cell)
                self.assertEqual(code, 0, out)
                self.assertNotIn('NOTE: ', out)

    def test_77_another_form_passes_with_a_note(self):
        spec = 'semver-2.0.0-seeded.md'
        for cell in (f'{spec}:84 and 90', f'{spec}:84 & {spec}:90', f'{spec}:84 / 90', '84 and 90',
                     f'{spec}: 84', f'{spec}:L84-L85', f'{spec}#L84', f'{spec}:~84', f'{spec}, line 84',
                     f'{spec}:120-30', f'{spec}:0', f'{spec}:84:0', f'{spec} §Summary',
                     f'{spec} ¶ 3', f'{spec}, 3rd paragraph', f'{spec} third paragraph', f'{spec} para. 3',
                     f'{spec} sec. 2', f'{spec} (Summary section)', 'Section 2',
                     f'{spec} ¶ Summary', f'{spec}, para on size', f'{spec}, Sec. Summary',
                     '2026-10-05-plan.md:84 and 85', '2026-10-05-plan.md ¶ 7', '0000-template.md:3 and 5',
                     # Forms no pattern foresaw, and cells that say nothing:
                     # an older PROMPT.md gives no way to tell them apart.
                     f'{spec} §"Summary"', f'{spec} §4.b', f'{spec} ¶ 4.b', f'{spec} §🛡️ Shield',
                     f'{spec}, item 3.b', f'{spec}-84', f'{spec}, last line', f'{spec}:Foo()',
                     f'{spec}, Summary', f'{spec}:', spec, 'see above', 'banana', '-', '*', '``',
                     f'{spec} § Roadmap; 2026', f'{spec} § 1201; 1202', '§ Summary',
                     f'{spec}:84; {spec} § Summary'):
            with self.subTest(cell):
                code, out = self.cell_77(cell)
                self.assertEqual(code, 0, out)
                self.assertIn('NOTE: SUB-2: Line(s) could not be read as places, so it was '
                              f'not checked: {cell[:40]!r}', out)

    def test_77_a_number_with_no_colon_passes_with_a_note(self):
        lines, spec = len(read(SEEDED_ARTIFACT).split('\n')), 'semver-2.0.0-seeded.md'
        for cell, cited in (('1201', '1201'), ('1201-1210', '1201-1210'), (f'{spec}:84, 1201', '1201')):
            with self.subTest(cell):
                code, out = self.cell_77(cell)
                self.assertEqual(code, 0, out)
                self.assertEqual(out.count('NOTE: '), 1, out)
                self.assertRegex(out, rf'NOTE: SUB-2: Line\(s\) has {cited} with no colon, which is no line of '
                                      rf'.*{spec} \(1-{lines}\), so it was not checked')

    def test_77_a_short_path_names_the_file_it_was_checked_against(self):
        docs = os.path.join(self.tmp.name, 'docs', 'README.md')
        os.makedirs(os.path.dirname(docs))
        with open(docs, 'w') as handle:
            handle.write('one\ntwo')
        text = read(SEEDED).replace(self.CITE_77, '| SUB-2 | Subtract | 1 | README.md:500 |', 1)
        code, out = run('check_review.py', self.write('readme.md', text), '--artifact', SEEDED_ARTIFACT,
                        '--artifact', docs)
        self.assertEqual(code, 1, out)
        self.assertIn(f'FAIL: SUB-2: Line(s) cites 500, outside {docs} (1-2)', out)

    def test_77_a_lone_carriage_return_ends_a_line(self):
        sys.path.insert(0, SCRIPTS)
        try:
            import check_review
        finally:
            sys.path.pop(0)
        for text, last in (('a\rb\rc', 3), ('a\r\nb\r\nc', 3), ('a\nb\n', 3)):
            artifacts = {'a.md': (['a.md'], text.split('\n'))}
            for line, count in ((last, 0), (last + 1, 1)):
                failures = []
                check_review.check_places([['SUB-1', '', '1', f'a.md:{line}']], artifacts, failures)
                self.assertEqual(len(failures), count, (text, line, failures))

    def test_77_a_cell_with_a_heading_never_fails(self):
        # Every row of up to four parts with a `§` in it, whatever it says.
        sys.path.insert(0, SCRIPTS)
        try:
            import check_review
        finally:
            sys.path.pop(0)
        parts = ('§', ' § ', 'a.md', 'b.md', 'docs/a.md', 'c.md', 'Goals', '9000', ':9000', ' 7-3', '; ', ', ',
                 ' (', ')', ' ')
        cells = {''.join(p) for n in range(1, 5) for p in itertools.product(parts, repeat=n)}
        cells = sorted(cell.strip() for cell in cells if '§' in cell)
        self.assertGreater(len(cells), 20000)
        one = {'a.md': (['docs', 'a.md'], ['x'] * 5), 'cycle-2/a.md': (['Goals§a.md'], ['x'] * 5)}
        for artifacts in (one, {**one, 'b.md': (['b.md'], ['x'] * 5)}):
            rows, failures = [[str(n), 'Subtract', '1', cell] for n, cell in enumerate(cells)], []
            notes = check_review.check_places(rows, artifacts, failures)
            self.assertEqual(failures, [])
            # A cell that no note names is one ` § ` heading of a supplied file.
            noted = set()
            for note in notes:
                noted.update([note.split(':')[0]] if ': Line(s) could' in note
                             else note.rsplit(': ', 1)[1].split(', '))
            passed = [cell for n, cell in enumerate(cells) if str(n) not in noted]
            self.assertGreater(len(passed), 100)
            for cell in passed:
                self.assertRegex(cell, r'^(docs/)?[ab]\.md § *[^ ]')

    def test_77_headings_through_the_whole_script(self):
        spec, other = 'semver-2.0.0-seeded.md', self.write('other.md', 'one line')
        text = read(SEEDED).replace('| semver-2.0.0-seeded.md:', '| artifacts/semver-2.0.0-seeded.md:')
        cite = self.CITE_77.replace('semver', 'artifacts/semver')
        self.assertIn(cite, text)
        for cell, note in ((f'§ Summary ({spec})', 1), (f'§ Summary of {spec}', 1), (f'§ Summary, {spec}', 1),
                           ('§ Summary', 1), ('docs/§1.md:9000', 1), (f'{spec} § Roadmap; 2026', 1), (f'{spec} § Goals; {spec}:9000', 1),
                           (f'{spec} § Summary', 0), ('other.md § Summary', 0)):
            with self.subTest(cell):
                review = self.write('heading.md', text.replace(cite, f'| SUB-2 | Subtract | 1 | {cell} |'))
                code, out = run('check_review.py', review, '--artifact', SEEDED_ARTIFACT, '--artifact', other)
                self.assertEqual(code, 0, out)
                self.assertEqual(out.count('NOTE: '), note, out)

    def test_77_a_dated_artifact_is_read(self):
        dated = os.path.join(self.tmp.name, '2026-10-05-plan.md')
        shutil.copy(SEEDED_ARTIFACT, dated)
        text = read(SEEDED).replace('calibration/artifacts/semver-2.0.0-seeded.md:', '2026-10-05-plan.md:')
        text = text.replace('| semver-2.0.0-seeded.md:', '| 2026-10-05-plan.md:')
        code, out = self.check(self.write('dated.md', text), dated)
        self.assertEqual(code, 0, out)
        self.assertNotIn('NOTE: ', out)

    def test_77_a_file_that_is_no_artifact_is_named_once(self):
        text = read(SEEDED)
        for row in ('SUB-2 | Subtract | 1 | ', 'NAM-1 | Name | 1 | '):
            self.assertIn(row, text)
            text = text.replace(row, row + 'elsewhere.md:9000, 9001; ')
        code, out = self.check(self.write('absent.md', text), SEEDED_ARTIFACT)
        self.assertEqual(code, 0, out)
        self.assertEqual(out.count('NOTE: '), 1, out)
        self.assertIn('NOTE: Line(s) cites elsewhere.md, not among the supplied artifacts, '
                      'so it was not checked: SUB-2, NAM-1', out)

    def test_77_a_line_after_an_absent_file_is_still_read(self):
        code, out = self.cell_77('elsewhere.md:1; semver-2.0.0-seeded.md:9000')
        self.assertEqual(code, 1, out)
        self.assertIn('FAIL: SUB-2: Line(s) cites 9000, outside ', out)
        # A run that fails still shows its notes.
        self.assertIn('NOTE: Line(s) cites elsewhere.md, not among the supplied artifacts', out)

    def test_77_with_more_than_one_artifact(self):
        short = os.path.join(self.tmp.name, 'cycle-2', 'semver-2.0.0-seeded.md')
        other = os.path.join(self.tmp.name, 'other.md')
        os.makedirs(os.path.dirname(short))
        for path in (short, other):
            with open(path, 'w') as handle:
                handle.write('one line')
        # The other rows and quotes name the published copy's folder, so that
        # only the changed cell can be read two ways.
        text = read(SEEDED).replace('| semver-2.0.0-seeded.md:', '| artifacts/semver-2.0.0-seeded.md:')
        cite = self.CITE_77.replace('semver', 'artifacts/semver')
        self.assertIn(cite, text)
        nameless = 'names no file, and more than one was supplied, so it was not checked: '
        for second, cell, want in (
                (short, 'semver-2.0.0-seeded.md:84', None), (short, ':84', None),
                (short, 'cycle-2/semver-2.0.0-seeded.md:84', 'cites 84, outside '),
                (short, 'semver-2.0.0-seeded.md:9000', 'cites 9000, outside '),
                (other, 'semver-2.0.0-seeded.md:84', None),
                (other, ':84', nameless + "':84'"), (other, '84-85', nameless + "'84-85'"),
                (other, ':84, 85; :90', nameless + "':84, 85; :90'"),
                (other, ':9000', 'cites 9000, outside ')):
            with self.subTest(cell, second=second):
                review = self.write('several.md', text.replace(cite, f'| SUB-2 | Subtract | 1 | {cell} |'))
                # The longer copy may stand first or last.
                for first, last in ((SEEDED_ARTIFACT, second), (second, SEEDED_ARTIFACT)):
                    code, out = run('check_review.py', review, '--artifact', first, '--artifact', last)
                    fails = bool(want) and want.startswith('cites')
                    self.assertEqual(code, int(fails), out)
                    self.assertEqual(out.count('FAIL: '), int(fails), out)
                    self.assertEqual(out.count('NOTE: '), int(bool(want) and not fails), out)
                    if want:
                        self.assertIn(f'{"FAIL" if fails else "NOTE"}: SUB-2: Line(s) {want}', out)
                    if cell in ('semver-2.0.0-seeded.md:9000', ':9000'):
                        self.assertRegex(out, r'outside .*\.md \(1-\d+\) and .*\.md \(1-\d+\)')

    # -- issue #47: no failure state survives between calls ----------------

    def test_47_no_module_level_failure_list(self):
        sys.path.insert(0, SCRIPTS)
        try:
            import check
            import check_review
            import render_scorecard
        finally:
            sys.path.remove(SCRIPTS)
        self.assertFalse(hasattr(check_review, 'failures'))
        self.assertFalse(hasattr(check, 'failures'))
        broken = read(SEEDED).replace('| Major | Fix |', '| Major | Fixx |', 1)
        self.assertNotEqual(broken, read(SEEDED))
        _, _, _, refused = render_scorecard.render(broken)
        self.assertTrue(refused)
        rendered, changes, _, refused = render_scorecard.render(read(SEEDED))
        self.assertEqual((changes, refused), ([], []))
        self.assertEqual(rendered, read(SEEDED))

    # -- issue #39: restated vocabulary is held to PROMPT.md ---------------

    def drift_failures(self, root):
        done = subprocess.run([sys.executable, os.path.join(root, 'scripts', 'check.py')],
                              cwd=root, capture_output=True, text=True)
        return done.returncode, [l for l in done.stdout.splitlines()
                                 if 'MANIFEST' not in l and l.startswith('FAIL')]

    def edit(self, root, name, old, new):
        path = os.path.join(root, name)
        text = read(path)
        self.assertIn(old, text, name)
        with open(path, 'w') as handle:
            handle.write(text.replace(old, new, 1))

    def test_39_the_old_integrity_options_fail(self):
        root = self.copy_of_repo()
        self.edit(root, 'examples/diffract.yaml',
                  '# Options: file-line | file-line-with-anchoring |\n'
                  '#          file-line-with-anchoring-and-quotes (the PLAN default)',
                  '# Options: file-line, file-line-with-anchoring (default)')
        code, lines = self.drift_failures(root)
        self.assertEqual(code, 1)
        joined = ' '.join(lines)
        self.assertIn('Options for integrity list file-line | file-line-with-anchoring;', joined)
        self.assertIn("marks 'file-line-with-anchoring' as the integrity default", joined)

    def test_39_illegal_config_keys_and_values_fail(self):
        root = self.copy_of_repo()
        self.edit(root, 'examples/diffract.yaml', 'cobra: production', 'cobra: strict')
        self.edit(root, 'examples/diffract.yaml', 'max_cycles: 3', 'max_cycles: 5\nlenses: 3')
        self.edit(root, 'CONTRIBUTING.md', '`scope: full`', '`scope: repo`')
        code, lines = self.drift_failures(root)
        self.assertEqual(code, 1)
        joined = ' '.join(lines)
        self.assertIn("cobra: 'strict' is not a permitted value", joined)
        self.assertIn("max_cycles: '5' is outside 1–3", joined)
        self.assertIn("'lenses' is not a PROMPT.md config key", joined)
        self.assertRegex(joined, r"CONTRIBUTING.md:\d+: scope: 'repo' is not a permitted value")

    def test_39_verdicts_tags_and_bins_restated_wrongly_fail(self):
        root = self.copy_of_repo()
        self.edit(root, 'README.md', '`[entry waived: cannot run checks]`',
                  '`[entry skipped: cannot run checks]`')
        self.edit(root, 'CONTRIBUTING.md', '`[async — no PLAN confirmation]`',
                  '`[async: no PLAN confirmation]` or Skip:Scope')
        self.edit(root, 'PROMPT.md', '| Major/Minor | High/Medium/Low |',
                  '| Major/Minor | High/Low |')
        code, lines = self.drift_failures(root)
        self.assertEqual(code, 1)
        joined = ' '.join(lines)
        self.assertIn("tag '[entry skipped: cannot run checks]' matches no PROMPT.md tag", joined)
        self.assertIn("tag '[async: no PLAN confirmation]' matches no PROMPT.md tag", joined)
        self.assertIn("'Skip:Scope' is not a PROMPT.md verdict", joined)
        self.assertIn("'High/Low' is not PROMPT.md's High/Medium/Low", joined)

    def test_60_the_vocabulary_check_reads_github(self):
        root = self.copy_of_repo()
        self.assertEqual(self.drift_failures(root), (0, []))
        for name in ('.github/ISSUE_TEMPLATE/zz.yml', '.github/ISSUE_TEMPLATE/zz.yaml',
                     '.github/workflows/zz.yml', '.github/zz.yml', '.github/zz.md'):
            with self.subTest(name):
                self.put(root, name, 'about: x\nverdict: Skip:Banana\n')
                self.assertEqual(self.drift_failures(root), (1, [
                    f"FAIL: {name}:2: 'Skip:Banana' is not a PROMPT.md verdict"]))
                os.remove(os.path.join(root, name))
        # The forms themselves are read, not only a file beside them.
        form = '.github/ISSUE_TEMPLATE/bug.yml'
        self.put(root, form, read(os.path.join(root, form)) + '# Severity is Minor/Major\n')
        code, failures = self.drift_failures(root)
        self.assertEqual((code, len(failures)), (1, 1), failures)
        self.assertIn(form, failures[0])

    def test_60_another_hidden_directory_is_not_read(self):
        root = self.copy_of_repo()
        os.mkdir(os.path.join(root, '.zz-tool'))
        for name in ('.zz-tool/zz.yml', '.zz-tool/zz.md'):
            self.put(root, name, 'Skip:Banana\n')
        self.assertEqual(self.drift_failures(root), (0, []))

    def test_39_a_verdict_added_to_prompt_is_accepted_from_it(self):
        prompt = read(os.path.join(ROOT, 'PROMPT.md'))
        row = '| `Discard:Integrity` | Fails the evidence bar — not established as real |\n'
        self.assertIn(row, prompt)
        block = '"verdicts": ["Fix", "Skip:Compass", "Skip:Cobra", "Discard:Integrity"]'
        self.assertIn(block, prompt)
        # Added at both ends: the prose table and the spec block (issue #51).
        widened = self.write('PROMPT.md', prompt.replace(
            row, row + '| `Skip:Budget` | Real, but over the review budget |\n', 1).replace(
            block, block[:-1] + ', "Skip:Budget"]', 1))
        review = self.write('budget.md', read(SEEDED).replace('| Minor | Fix |', '| Minor | Skip:Budget |', 1))
        code, out = self.check(review, SEEDED_ARTIFACT)
        self.assertEqual(code, 1, out)
        self.assertIn("illegal verdict 'Skip:Budget'", out)
        code, out = run('check_review.py', review, '--artifact', SEEDED_ARTIFACT,
                        '--prompt', widened)
        self.assertNotIn('illegal verdict', out)

    # -- issue #41: every rule check_review applies is read from PROMPT.md --

    def test_41_an_id_whose_prefix_is_not_its_lens_fails(self):
        row = '| SUB-1 | Subtract | 1 |'
        text = read(SEEDED)
        self.assertIn(row, text)
        review = self.write('prefix.md', text.replace(row, '| SIM-1 | Subtract | 1 |', 1))
        code, out = self.check(review, SEEDED_ARTIFACT)
        self.assertEqual(code, 1, out)
        self.assertIn("SIM-1: ID is not SUB-<n> for lens 'Subtract'", out)

    def test_41_an_illegal_confidence_fails(self):
        text = read(SEEDED)
        start = text.index('| SUB-1 | Subtract | 1 |')
        end = text.index('\n', start)
        row = text[start:end]
        self.assertTrue(row.endswith('| High |'), row)
        review = self.write('confidence.md',
                            text[:start] + row[:-len('High |')] + 'Certain |' + text[end:])
        code, out = self.check(review, SEEDED_ARTIFACT)
        self.assertEqual(code, 1, out)
        self.assertIn("illegal Confidence 'Certain'", out)

    def test_41_a_template_literal_is_read_from_prompt(self):
        prompt = read(os.path.join(ROOT, 'PROMPT.md'))
        literal = 'No findings matching this pattern.'
        self.assertIn(literal, prompt)
        changed = self.write('PROMPT.md', prompt.replace(literal, 'Nothing matched this pattern.'))
        code, out = run('check_review.py', SEEDED, '--artifact', SEEDED_ARTIFACT,
                        '--prompt', changed)
        self.assertEqual(code, 1, out)
        self.assertIn('Nothing matched this pattern.', out)

    def test_41_a_slash_lenses_run_is_not_read_as_a_narrowing(self):
        # PROMPT.md's row is `X of 10`; the `X/10` form the checker also
        # accepted was a script-only rule, so it no longer declares a scope.
        text = self.without_efficiency().replace(
            '| Lenses run | 10 of 10 — none omitted',
            '| Lenses run | 9/10 — Efficiency omitted by the requester', 1)
        review = self.write('slash.md', text)
        code, out = self.check(review, SEEDED_ARTIFACT)
        self.assertEqual(code, 1, out)
        self.assertIn('no section for: Efficiency', out)
        # And the value itself fails, rather than being skipped (call 6 of
        # the #41 judgment calls, settled with #51's spec block).
        self.assertIn("'Lenses run' value '9/10", out)
        self.assertIn("does not open in PROMPT.md's form 'X of 10'", out)

    # -- issue #42: `scope: path` can name its path --------------------------

    def vocabulary(self, prompt=os.path.join(ROOT, 'PROMPT.md')):
        sys.path.insert(0, SCRIPTS)
        try:
            import check_review
        finally:
            sys.path.remove(SCRIPTS)
        failures = []
        vocab = check_review.normative_vocabulary(prompt, failures)
        self.assertEqual(failures, [])
        return vocab

    def test_42_path_is_a_config_key_with_no_value_list(self):
        vocab = self.vocabulary()
        self.assertEqual(vocab['config_keys'], ['version', 'compass', 'cobra', 'integrity',
                                                'scope', 'path', 'max_cycles'])
        self.assertNotIn('path', vocab['config_values'])
        self.assertEqual(vocab['config_values']['scope'], ['pr', 'full', 'path'])

    def test_42_a_config_that_sets_path_passes(self):
        root = self.copy_of_repo()
        self.edit(root, 'examples/diffract.yaml', 'scope: pr\n', 'scope: path\n')
        self.edit(root, 'examples/diffract.yaml', '# path: src/payments', 'path: src/payments')
        self.assertEqual(self.drift_failures(root), (0, []))

    def test_42_the_key_is_read_from_prompt_not_assumed(self):
        root = self.copy_of_repo()
        self.edit(root, 'examples/diffract.yaml', '# path: src/payments', 'path: src/payments')
        self.edit(root, 'PROMPT.md', '`scope`, `path` (the subtree a\n  `scope: path` run reviews), ',
                  '`scope`, ')
        # Removed from the prose alone, the block and the prose disagree.
        code, lines = self.drift_failures(root)
        self.assertEqual(code, 1)
        self.assertIn('the spec block disagrees with the diffract.yaml key list', ' '.join(lines))
        # Removed from both, the example config's key is no longer permitted.
        self.edit(root, 'PROMPT.md', '"scope", "path", "max_cycles"', '"scope", "max_cycles"')
        code, lines = self.drift_failures(root)
        self.assertEqual(code, 1)
        joined = ' '.join(lines)
        self.assertIn("'path' is not a PROMPT.md config key", joined)
        self.assertNotIn('the spec block disagrees', joined)


    # -- issue #40: the entry gate is keyed on what is missing ---------------

    def entry_tables(self):
        """PROMPT.md's two entry-gate tables, as lists of unescaped rows."""
        sys.path.insert(0, SCRIPTS)
        try:
            import check_review
        finally:
            sys.path.remove(SCRIPTS)
        text = read(os.path.join(ROOT, 'PROMPT.md'))
        start = text.index('**First, classify each check by what is missing for it**')
        end = text.index('Then propose governors')
        tables, current = [], None
        for line in text[start:end].split('\n'):
            cells = check_review.split_row(line)
            if cells is None:
                current = None
                continue
            if current is None:
                current = []
                tables.append(current)
            if not check_review.is_rule(cells):
                current.append([check_review.unescape(c) for c in cells])
        self.assertEqual(len(tables), 2, tables)
        return [rows[1:] for rows in tables]

    def test_40_what_is_missing_decides_one_result_each(self):
        classify, _ = self.entry_tables()
        results = [row[2] for row in classify]
        self.assertEqual(len(results), 4, classify)
        self.assertEqual(len(set(results)), 4, results)
        tool, subset, none = (next(r for r in results if key in r) for key in
                              ('no tool', 'target not supplied', 'inapplicable'))
        self.assertEqual(len({tool, subset, none}), 3)
        # Rows are ordered and the first yes decides; the target rows come
        # first, so a check missing both is settled by its target.
        order = [r for r in results if r in (tool, subset, none)]
        self.assertEqual(order, [none, subset, tool])

    def test_40_the_three_cases_carry_three_different_tags(self):
        _, outcomes = self.entry_tables()
        self.assertEqual(len(outcomes), 6, outcomes)
        tag = {}
        for condition, _, row_tag in outcomes:
            if condition.startswith('Nothing failed'):
                tag[condition] = row_tag
        self.assertEqual(len(tag), 3, tag)
        # No check ran / some ran, some not run / some ran, rest inapplicable.
        self.assertEqual(sorted(tag.values()),
                         sorted(['[entry waived: cannot run checks]',
                                 '[entry partial: <checks not run>]', 'none']))
        # The partial tag says which of the two was missing, so a run that
        # lacked a tool and one that lacked a file stay apart in the record.
        prose = ' '.join(read(os.path.join(ROOT, 'PROMPT.md')).split())
        self.assertIn('names each check not run and what was missing for it — '
                      '`no tool` or `target not supplied`', prose)

    # -- issue #51: one machine-readable spec, held to the prose ------------

    SPEC_TAGS_LINE = '    "[exit unestimated]",\n'

    def test_51_the_spec_block_is_the_one_the_scripts_read(self):
        sys.path.insert(0, SCRIPTS)
        try:
            import check_review
        finally:
            sys.path.remove(SCRIPTS)
        failures = []
        data = check_review.spec(os.path.join(ROOT, 'PROMPT.md'), failures)
        self.assertEqual(failures, [])
        self.assertEqual(sorted(data), sorted(check_review.SPEC_SHAPE))
        vocab = self.vocabulary()
        self.assertEqual(vocab['traces_mandated'][0][0], 'Cold-Start Calibration')
        self.assertEqual(vocab['traces_conditional'],
                         [('Competing Hypotheses',
                           'the rival explanations weighed for a Low finding', 'Low')])
        self.assertEqual(vocab['lenses_run_form'], '{run} of 10')
        # The trace table and the phrase-search gate it needed are gone.
        source = read(os.path.join(SCRIPTS, 'check_review.py'))
        self.assertNotIn('MANDATED_TRACES', source)
        self.assertNotIn('CONDITIONAL_TRACES', source)

    def test_51_a_trace_added_to_the_block_is_required_of_a_review(self):
        prompt = read(os.path.join(ROOT, 'PROMPT.md'))
        last = '{"name": "Defect Prevention", "purpose": "the upstream cause of each Major"}'
        self.assertIn(last, prompt)
        added = self.write('PROMPT.md', prompt.replace(
            last, last + ',\n      {"name": "Root Cause Ledger", "purpose": "a test trace"}', 1))
        code, out = run('check_review.py', SEEDED, '--artifact', SEEDED_ARTIFACT,
                        '--prompt', added)
        self.assertEqual(code, 1, out)
        self.assertIn("no 'Root Cause Ledger' section — a test trace", out)

    def test_51_a_conditional_trace_follows_its_confidence(self):
        # Moving the conditional trace to Medium makes it due on reviews with
        # Medium findings; the seeded review has some and no block for them.
        prompt = read(os.path.join(ROOT, 'PROMPT.md'))
        moved = self.write('PROMPT.md', prompt.replace(
            '"when_confidence": "Low"', '"when_confidence": "Medium"', 1))
        text = read(SEEDED)
        self.assertRegex(text, r'\| Medium \|\n')
        code, out = run('check_review.py', SEEDED, '--artifact', SEEDED_ARTIFACT,
                        '--prompt', moved)
        self.assertEqual(code, 1, out)
        self.assertRegex(out, r'Medium Confidence, named in no competing hypotheses block'
                              r'|Medium-Confidence finding\(s\) but no "Competing Hypotheses"')

    def test_51_a_missing_or_broken_block_fails_cleanly(self):
        prompt = read(os.path.join(ROOT, 'PROMPT.md'))
        for name, text, want in (
                ('none.md', prompt.replace('```json diffract-spec', '```json', 1),
                 'expected one ```json diffract-spec block, found 0'),
                ('broken.md', prompt.replace(self.SPEC_TAGS_LINE, '    "[exit unestimated]"\n', 1),
                 'the diffract-spec block is not valid JSON'),
                ('shape.md', prompt.replace('"lenses_run_form"', '"lenses_run_shape"', 1),
                 "'lenses_run_form' is missing or not a str")):
            changed = self.write(name, text)
            code, out = run('check_review.py', SEEDED, '--artifact', SEEDED_ARTIFACT,
                            '--prompt', changed)
            self.assertEqual(code, 1, out)
            self.assertIn(want, out)
            self.assertNotIn('Traceback', out)
            code, out = run('render_scorecard.py', SEEDED, '--prompt', changed)
            self.assertEqual(code, 2, out)
            self.assertNotIn('Traceback', out)

    def test_51_prose_and_block_that_disagree_fail_the_release(self):
        # One edit at one end for each list the block carries; each must fail
        # check.py by name. Every edit is made in a fresh copy.
        cases = (
            ('"Skip:Cobra", "Discard:Integrity"]', '"Skip:Cobra", "Discard:Integrity", "Skip:Budget"]',
             'the Verdict table'),
            ('"severities": ["Major", "Minor"]', '"severities": ["Major", "Minor", "Nit"]',
             'the Severity paragraph'),
            ('"confidences": ["High", "Medium", "Low"]', '"confidences": ["High", "Low"]',
             'the Confidence paragraph'),
            (self.SPEC_TAGS_LINE, self.SPEC_TAGS_LINE + '    "[exit guessed]",\n',
             'the inline tag strings'),
            ('"question": "Can I remove this entirely?"', '"question": "Can I delete it?"',
             'the 10 Lenses list'),
            ('"prefix": "SUB"', '"prefix": "SUBT"', 'the finding ID abbreviations'),
            ('"prefix": "W5H"', '"prefix": "WH"', 'the finding ID abbreviations'),
            ('"cobra": ["prototype", "production", "library-framework"]',
             '"cobra": ["prototype", "production"]', 'the diffract.yaml permitted values'),
            ('"ranges": {"max_cycles": [1, 3]}', '"ranges": {"max_cycles": [1, 5]}',
             'the diffract.yaml ranges'),
            ('"always": ["Checked:"]', '"always": ["Checked:", "Read:"]',
             'the Output A and B templates'),
            ('    "W5H1 run",\n', '', 'the Scorecard template'),
            ('"lenses_run_form": "{run} of {total}"', '"lenses_run_form": "{run}/{total}"',
             "the Scorecard template's Lenses run value"),
            ('{"name": "Gap Analysis", "purpose": "what the review could not reach"},\n', '',
             'the CHECK trace list'),
            ('step\'s name: Cold-Start Calibration, ', 'step\'s name: ',
             'the CHECK trace list'),
            ('| Lenses run | X of 10 —', '| Lenses run | X/10 —',
             "the Scorecard template's Lenses run value"),
        )
        for old, new, site in cases:
            with self.subTest(site=site, old=old[:40]):
                shutil.rmtree(os.path.join(self.tmp.name, 'repo'), ignore_errors=True)
                root = self.copy_of_repo()
                self.edit(root, 'PROMPT.md', old, new)
                code, lines = self.drift_failures(root)
                self.assertEqual(code, 1, lines)
                self.assertIn(f'the spec block disagrees with {site}', ' '.join(lines))

    def test_51_a_prose_only_template_change_fails_the_release(self):
        # test_41's literal change edits both ends; one end alone is caught.
        root = self.copy_of_repo()
        self.edit(root, 'PROMPT.md', 'No findings matching this pattern.\n```',
                  'Nothing matched this pattern.\n```')
        code, lines = self.drift_failures(root)
        self.assertEqual(code, 1)
        self.assertIn('the spec block disagrees with the Output B template', ' '.join(lines))

    def test_51_the_block_lists_every_row_the_scripts_derive(self):
        root = self.copy_of_repo()
        self.edit(root, 'PROMPT.md', '    "Cobra-skipped",\n', '')
        self.edit(root, 'PROMPT.md', '| Cobra-skipped |', '| Cobra-skips |')
        code, lines = self.drift_failures(root)
        self.assertEqual(code, 1)
        self.assertIn("check_review.py derives a 'Cobra-skipped' Scorecard row", ' '.join(lines))

    def test_51_render_refuses_an_unreadable_lenses_run(self):
        text = read(SEEDED).replace('| Lenses run | 10 of 10', '| Lenses run | 10/10', 1)
        review = self.write('slash-full.md', text)
        code, out = run('render_scorecard.py', review)
        self.assertEqual(code, 2, out)
        self.assertIn("REFUSED: Lenses run value '10/10", out)
        code, out = self.check(review, SEEDED_ARTIFACT)
        self.assertEqual(code, 1, out)
        self.assertIn("'Lenses run' value '10/10", out)


    # -- issue #54: a review without its artifact, checked honestly -------

    def test_54_no_artifact_names_what_it_skipped(self):
        code, out = run('check_review.py', WEB, '--no-artifact')
        self.assertEqual(code, 0, out)
        self.assertIn('skipped (--no-artifact): the artifact hash', out)
        self.assertIn('NOT verified: no artifact', out)
        self.assertNotIn('verbatim at its citation', out)
        self.assertNotIn('verified verbatim', out)

    def test_54_no_artifact_refuses_a_review_that_requires_quotes(self):
        for review in (EXAMPLE, SEEDED):
            code, out = run('check_review.py', review, '--no-artifact')
            self.assertEqual(code, 1, f'{review}\n{out}')
            self.assertIn('Integrity governor requires a verbatim quote', out)
            self.assertNotIn('all checks pass', out)

    def test_54_no_artifact_refuses_an_unrequested_quote(self):
        # A quote present is verified or the review fails; without the
        # artifact it cannot be verified, required or not.
        text = read(WEB)
        self.assertNotIn('\n  > ', text)
        heading = '\n## FINDINGS INDEX'
        self.assertIn(heading, text)
        block = ('\n## Evidence\n\n- W5H-1 — cmd/api/main.go:42\n'
                 '  > a quote no one can check\n')
        review = self.write('quoted.md', text.replace(heading, block + heading, 1))
        code, out = run('check_review.py', review, '--no-artifact')
        self.assertEqual(code, 1, out)
        self.assertIn('Evidence quote block(s) present', out)
        self.assertNotIn('all checks pass', out)

    def test_54_artifact_or_no_artifact_is_required_and_exclusive(self):
        code, out = run('check_review.py', WEB)
        self.assertEqual(code, 2, out)
        code, out = run('check_review.py', WEB, '--no-artifact', '--artifact', EXAMPLE_ARTIFACT)
        self.assertEqual(code, 2, out)

    def test_54_no_artifact_still_runs_the_form_checks(self):
        text = read(WEB)
        checked = 'Checked: Why — rationale'
        self.assertIn(checked, text)
        review = self.write('no-checked.md', text.replace(checked, 'Why — rationale', 1))
        code, out = run('check_review.py', review, '--no-artifact')
        self.assertEqual(code, 1, out)
        self.assertIn("W5H1: no 'Checked:' line", out)
        row = '| W5H-2 | internal/upstream/decode.go |'
        self.assertIn(row, text)
        review = self.write('no-row.md', text.replace(row, '| Why | W5H-2 | internal/upstream/decode.go |', 1))
        code, out = run('check_review.py', review, '--no-artifact')
        self.assertEqual(code, 1, out)
        self.assertIn('W5H-2: in the Findings Index, raised in no lens table', out)


    # -- releases: a version tag publishes its CHANGELOG entry ------------
    #
    # The refusals run against a small synthetic repository, so no release
    # cut can invalidate them; the next cut runs against the real CHANGELOG,
    # in a copy, so the fixtures say whether the repository can be released.

    SYNTHETIC = (
        '# Changelog\n\n## [Unreleased]\n\nNext.\n\n'
        '## [1.1.0] — 2026-02-01\n\nThe newest release.\n\n'
        '## [1.0.1] — 2026-01-15\n\nA patch.\n\n'
        '## [1.0.0] — 2026-01-01\n\nThe first release.\n')

    def synthetic(self, changelog=SYNTHETIC, badge='1.1.0', header='1.1.0'):
        root = os.path.join(self.tmp.name, 'synthetic')
        shutil.rmtree(root, ignore_errors=True)
        os.makedirs(os.path.join(root, 'scripts'))
        shutil.copy(os.path.join(SCRIPTS, 'release_notes.py'), os.path.join(root, 'scripts'))
        for name, text in (('CHANGELOG.md', changelog),
                           ('README.md', f'![v](https://img.shields.io/badge/version-{badge}-green)\n'),
                           ('PROMPT.md', f'**Version: {header}**\n')):
            with open(os.path.join(root, name), 'w') as handle:
                handle.write(text)
        return root

    def notes(self, root, tag):
        done = subprocess.run([sys.executable, os.path.join(root, 'scripts', 'release_notes.py'), tag],
                              cwd=root, capture_output=True, text=True)
        return done.returncode, done.stdout, done.stderr

    def check_in(self, root):
        done = subprocess.run([sys.executable, os.path.join(root, 'scripts', 'check.py')],
                              cwd=root, capture_output=True, text=True)
        return done.returncode, done.stdout

    def test_release_notes_are_the_entry_alone(self):
        code, out, err = self.notes(self.synthetic(), 'v1.1.0')
        self.assertEqual(code, 0, err)
        self.assertEqual(out, 'The newest release.\n')

    def test_release_a_tag_that_cannot_publish_is_refused(self):
        root = self.synthetic()
        for tag, failure in (('1.1.0', 'is not vX.Y.Z'),
                             ('v9.9.9', 'no "## [9.9.9] — <date>" entry'),
                             ('v1.0.1', 'v1.0.1 is not the newest CHANGELOG entry'),
                             ('v1.0.0', 'v1.0.0 is not the newest CHANGELOG entry')):
            code, out, err = self.notes(root, tag)
            self.assertEqual((code, out), (1, ''), f'{tag}\n{err}')
            self.assertIn(failure, err, tag)
        empty = self.SYNTHETIC.replace('The newest release.\n', '')
        code, _, err = self.notes(self.synthetic(empty), 'v1.1.0')
        self.assertEqual(code, 1, err)
        self.assertIn('entry 1.1.0 is empty', err)

    def test_release_a_version_string_that_disagrees_with_the_tag_is_refused(self):
        for badge, header, failure in (('1.0.0', '1.1.0', 'README badge reads 1.0.0, tag is v1.1.0'),
                                       ('1.1.0', '1.0.0', 'PROMPT.md header reads 1.0.0, tag is v1.1.0')):
            code, _, err = self.notes(self.synthetic(badge=badge, header=header), 'v1.1.0')
            self.assertEqual(code, 1, err)
            self.assertIn(failure, err)

    def test_release_the_newest_entry_prints_and_the_next_is_refused(self):
        # Against the repository as it stands: the newest entry's tag prints
        # that section alone; a version not yet cut is refused.
        changelog = read(os.path.join(ROOT, 'CHANGELOG.md'))
        newest = re.search(r'^## \[(\d+\.\d+\.\d+)\]', changelog, re.M).group(1)
        major, minor, _ = newest.split('.')
        code, out, err = self.notes(ROOT, f'v{newest}')
        self.assertEqual(code, 0, err)
        self.assertFalse(out.startswith('## ['), out[:80])
        self.assertTrue(out.strip(), out)
        self.assertNotIn('## [', out)
        nxt = f'{major}.{int(minor) + 1}.0'
        code, out, err = self.notes(ROOT, f'v{nxt}')
        self.assertEqual((code, out), (1, ''), err)
        self.assertIn(f'no "## [{nxt}] — <date>" entry', err)

    def test_release_the_next_cut_publishes(self):
        root = self.copy_of_repo()
        changelog = read(os.path.join(root, 'CHANGELOG.md'))
        newest = re.search(r'^## \[(\d+\.\d+\.\d+)\]', changelog, re.M).group(1)
        major, minor, _ = newest.split('.')
        nxt = f'{major}.{int(minor) + 1}.0'
        # Cut [Unreleased] as the next minor in a copy, the way a release will.
        # Right after a release there is none, so one line stands in for it.
        def edit(name, old, new):
            path = os.path.join(root, name)
            text = read(path)
            self.assertIn(old, text)
            with open(path, 'w') as handle:
                handle.write(text.replace(old, new, 1))
        edit('PROMPT.md', f'**Version: {newest}**', f'**Version: {nxt}**')
        edit('README.md', f'version-{newest}-green', f'version-{nxt}-green')
        unreleased = re.search(r'^## \[Unreleased\]\n(.*?)(?=^## \[)', changelog, re.M | re.S)
        body = unreleased.group(1).strip() if unreleased else ''
        cut = f'## [{nxt}] — 2026-11-09\n\n{body or "Next."}\n\n'
        if unreleased:
            edit('CHANGELOG.md', unreleased.group(0), cut)
        else:
            edit('CHANGELOG.md', f'## [{newest}]', f'{cut}## [{newest}]')
        code, out = self.check_in(root)
        self.assertEqual(code, 0, out)
        code, out, err = self.notes(root, f'v{nxt}')
        self.assertEqual(code, 0, err)
        self.assertTrue(out.strip(), out)
        self.assertNotIn(f'## [{newest}]', out)

    def test_release_check_fails_entries_out_of_order_or_misheaded(self):
        root = self.copy_of_repo()
        path = os.path.join(root, 'CHANGELOG.md')
        text = read(path)
        for old, new, failure in (
                ('## [0.2.3] — 2026-08-29', '## [0.2.5] — 2026-08-29',
                 '0.2.4 is listed above 0.2.5, not newest first'),
                ('## [0.2.3] — 2026-08-29', '## [0.2.3] 2026-08-29',
                 'an entry heading is not'),
                ('## [0.2.3] — 2026-08-29', '## [0.2.3] — 2026-08-29\n\n## Notes',
                 '"## Notes" below the first entry')):
            self.assertIn(old, text)
            with open(path, 'w') as handle:
                handle.write(text.replace(old, new, 1))
            code, out = self.check_in(root)
            self.assertEqual(code, 1, out)
            self.assertIn(failure, out)

    # -- issue #58: every published review is checked, none by name -------

    def examples(self, root=ROOT):
        done = subprocess.run([sys.executable, os.path.join(root, 'tools', 'check_examples.py')],
                              cwd=root, capture_output=True, text=True)
        return done.returncode, done.stdout + done.stderr

    def put(self, root, name, text):
        with open(os.path.join(root, name), 'w') as handle:
            handle.write(text)

    def test_58_every_published_review_passes_both_scripts(self):
        code, out = self.examples()
        self.assertEqual(code, 0, out)
        for review, given in (('examples/semver-2.0.0-review.md',
                               '--artifact examples/artifacts/semver-2.0.0.md'),
                              ('examples/web-service.md', '--no-artifact'),
                              ('calibration/semver-2.0.0-seeded-review.md',
                               '--artifact calibration/artifacts/semver-2.0.0-seeded.md')):
            self.assertIn(f'{review}: {given}\n  check_review.py exit 0\n'
                          '  render_scorecard.py exit 0\n', out)
        self.assertIn('3 reviews pass', out)

    def test_58_a_new_review_is_checked_without_naming_it(self):
        root = self.copy_of_repo()
        text = read(EXAMPLE)
        self.assertIn('| SUB-1 |', text)
        self.put(root, 'examples/new-review.md', text.replace('| SUB-1 |', '| SUB-99 |', 1))
        code, out = self.examples(root)
        self.assertEqual(code, 1, out)
        self.assertIn('examples/new-review.md: --artifact examples/artifacts/semver-2.0.0.md', out)
        self.assertIn('examples/new-review.md: check_review.py exited 1', out)

    def test_58_each_script_failing_fails_the_run(self):
        # Stub each script in a copy: dropping either run must fail a fixture.
        for script in ('check_review.py', 'render_scorecard.py'):
            shutil.rmtree(os.path.join(self.tmp.name, 'repo'), ignore_errors=True)
            root = self.copy_of_repo()
            # Importable, so the runner can still use its locators; exits 1 as a script.
            stub = 'import sys\nif __name__ == "__main__":\n    sys.exit(1)\n'
            self.put(root, os.path.join('scripts', script), stub + read(os.path.join(SCRIPTS, script)))
            code, out = self.examples(root)
            self.assertEqual(code, 1, f'{script}\n{out}')
            self.assertIn(f'examples/web-service.md: {script} exited 1', out)

    def test_58_the_artifacts_come_from_the_scorecard_row(self):
        root = self.copy_of_repo()
        path = 'examples/semver-2.0.0-review.md'
        text = read(EXAMPLE)
        named = '`examples/artifacts/semver-2.0.0.md`'
        self.assertIn(named, text)
        for new, failure in (
                ('`examples/artifacts/moved.md`', 'names examples/artifacts/moved.md, which is not a file'),
                ('`/etc/hosts`', 'names /etc/hosts, which is outside the repository'),
                ('`../diffract/README.md`', 'which is outside the repository')):
            self.put(root, path, text.replace(named, new, 1))
            code, out = self.examples(root)
            self.assertEqual(code, 1, out)
            self.assertIn(failure, out)
        # No file span: run without the artifact, which this review's
        # Integrity governor refuses.
        self.put(root, path, text.replace(named, 'Semantic Versioning', 1))
        code, out = self.examples(root)
        self.assertEqual(code, 1, out)
        self.assertIn(f'{path}: --no-artifact', out)
        self.assertIn('Integrity governor requires a verbatim quote', out)
        # No Artifact row in the Scorecard.
        self.put(root, path, text.replace('| Artifact |', '| Subject |', 1))
        code, out = self.examples(root)
        self.assertEqual(code, 1, out)
        self.assertIn('no "| Artifact |" row in its ### Scorecard', out)

    def test_58_every_file_on_the_row_is_an_artifact(self):
        root = self.copy_of_repo()
        named = '`examples/artifacts/semver-2.0.0.md`'
        both = named + ' and `calibration/artifacts/semver-2.0.0-seeded.md`'
        self.put(root, 'examples/semver-2.0.0-review.md', read(EXAMPLE).replace(named, both, 1))
        code, out = self.examples(root)
        self.assertEqual(code, 0, out)
        self.assertIn('examples/semver-2.0.0-review.md: --artifact examples/artifacts/semver-2.0.0.md '
                      '--artifact calibration/artifacts/semver-2.0.0-seeded.md', out)

    def test_58_a_fenced_row_or_heading_is_not_read(self):
        root = self.copy_of_repo()
        text = read(EXAMPLE)
        self.assertIn('\n## PLAN', text)
        quoted = ('\n```markdown\n| Artifact | `calibration/artifacts/semver-2.0.0-seeded.md` |\n'
                  '```\n\n```markdown\n### Scorecard\n\n| Artifact | `examples/artifacts/moved.md` |\n```\n')
        self.put(root, 'examples/semver-2.0.0-review.md', text.replace('\n## PLAN', quoted + '\n## PLAN', 1))
        self.put(root, 'examples/notes.md', '# Notes\n\n```markdown\n## FINDINGS INDEX\n```\n')
        code, out = self.examples(root)
        self.assertEqual(code, 0, out)
        self.assertIn('examples/semver-2.0.0-review.md: --artifact examples/artifacts/semver-2.0.0.md\n', out)
        self.assertNotIn('examples/notes.md', out)

    def test_58_a_fenced_row_inside_the_scorecard_is_not_read(self):
        # The row's own fence filter, apart from section scope.
        root = self.copy_of_repo()
        text = read(EXAMPLE)
        heading = re.search(r'^### Scorecard[^\n]*\n', text, re.M)
        self.assertIsNotNone(heading)
        quoted = '\n```markdown\n| Artifact | `examples/artifacts/moved.md` |\n```\n\n'
        self.put(root, 'examples/semver-2.0.0-review.md',
                 text[:heading.end()] + quoted + text[heading.end():])
        code, out = self.examples(root)
        self.assertEqual(code, 0, out)
        self.assertIn('examples/semver-2.0.0-review.md: --artifact examples/artifacts/semver-2.0.0.md\n', out)

    def test_58_a_live_row_outside_the_scorecard_is_not_read(self):
        # Section scope, apart from the fence filter.
        root = self.copy_of_repo()
        text = read(EXAMPLE)
        self.assertIn('\n## PLAN', text)
        table = '\n| Field | Value |\n|---|---|\n| Artifact | `examples/artifacts/moved.md` |\n'
        self.put(root, 'examples/semver-2.0.0-review.md', text.replace('\n## PLAN', table + '\n## PLAN', 1))
        code, out = self.examples(root)
        self.assertEqual(code, 0, out)
        self.assertIn('examples/semver-2.0.0-review.md: --artifact examples/artifacts/semver-2.0.0.md\n', out)

    # -- SKILL.md has the form of a skill and points at PROMPT.md -----------

    def skill(self, root=ROOT):
        done = subprocess.run([sys.executable, os.path.join(root, 'tools', 'check_skill.py')],
                              cwd=self.tmp.name, capture_output=True, text=True)
        return done.returncode, [l for l in (done.stdout + done.stderr).splitlines() if l]

    def test_skill_file_passes(self):
        self.assertEqual(self.skill(), (0, ['SKILL.md has the form of a skill and points at PROMPT.md']))

    def test_skill_each_defect_is_the_one_failure(self):
        root = self.copy_of_repo()
        skill, prompt = (read(os.path.join(root, name)) for name in ('SKILL.md', 'PROMPT.md'))
        description = re.search(r'^description: .*\n', skill, re.M).group(0)
        version = re.search(r'\*\*Version: ([\d.]+)\*\*', prompt).group(1)
        link = '(PROMPT.md#machine-readable-specification)'
        not_plain, not_text = 'is not one "key: value" line', 'does not read as text'
        no_end = 'does not link to the last section of PROMPT.md, [Machine-Readable Specification]'
        for old, new, failure in (
                ('---\n', '', 'does not open with frontmatter'),
                ('description: Run', 'description: Run: ', not_plain),
                ('license: MIT\n', 'license: MIT #1\n', not_plain),
                ('license: MIT\n', 'license: MIT:\n', not_plain),
                ('license: MIT\n', 'license: MIT \n', not_plain),
                ('license: MIT\n', 'license: "MIT"\n', not_plain),
                ('license: MIT\n', 'license: MIT\n\n', not_plain),
                (description, 'description: null\n', not_text),
                (description, 'description: No\n', not_text),
                (description, 'description: 2026-12-27\n', not_text),
                ('license: MIT\n', 'license: MIT\nlicense: MIT\n', "gives 'license' twice"),
                ('license: MIT\n', 'license: MIT\ndisable-model-invocation: true\n',
                 "'disable-model-invocation' is not one of"),
                ('name: diffract\n', 'name: diffract-review\n', "is named 'diffract-review'"),
                ('name: diffract\n', '', "has no 'name'"),
                (description, '', "has no 'description'"),
                (description, f'description: {"long " * 205}end\n', 'over 1024'),
                (link, '(PROMPT.md)', no_end),
                (link, '(PROMPT.md#rules)', no_end),
                ('[Machine-Readable Specification]', '[Rules]', no_end),
                ('scripts/check_review.py', 'scripts/check.py',
                 'does not name scripts/check_review.py'),
                ('# Diffract\n', '# Diffract\n\nscripts/check_reviews.py\n',
                 'names scripts/check_reviews.py, which does not exist'),
                ('# Diffract\n', f'# Diffract {version}\n', f'states the version, {version}')):
            self.assertIn(old, skill)
            self.put(root, 'SKILL.md', skill.replace(old, new))
            code, lines = self.skill(root)
            self.assertEqual((code, len(lines)), (1, 1), f'{new!r}\n{lines}')
            self.assertIn(failure, lines[0])
        # A link nobody can follow points nowhere: it goes to another file, or
        # stands in a comment, a code fence or a code span.
        dead = (1, ['FAIL: SKILL.md does not link to PROMPT.md'])
        unlinked = skill.replace('(PROMPT.md', '(README.md')
        for hidden in ('', f'<!--\n[x]{link}\n-->\n', f'```\n[x]{link}\n```\n',
                       f'`[x]{link}`\n', f'``[x]{link}``\n'):
            self.put(root, 'SKILL.md', unlinked + hidden)
            self.assertEqual(self.skill(root), dead, hidden)
        # The drift that would go unseen: PROMPT.md gains a section, and the
        # agent is still told to stop at the one before it.
        self.put(root, 'SKILL.md', skill)
        self.put(root, 'PROMPT.md', prompt + '\n## One More Section\n')
        code, lines = self.skill(root)
        self.assertEqual((code, len(lines)), (1, 1), lines)
        self.assertIn('[One More Section](PROMPT.md#one-more-section)', lines[0])

    def test_skill_what_it_must_not_refuse(self):
        root = self.copy_of_repo()
        skill, prompt = (read(os.path.join(root, name)) for name in ('SKILL.md', 'PROMPT.md'))
        for more in ('compatibility: Python 3 for the scripts\n', 'allowed-tools: Read Write\n'):
            self.put(root, 'SKILL.md', skill.replace('license: MIT\n', 'license: MIT\n' + more))
            self.assertEqual(self.skill(root)[0], 0, more)
        version = re.search(r'\*\*Version: ([\d.]+)\*\*', prompt).group(1)
        self.put(root, 'SKILL.md', skill.replace('[PROMPT.md](', '[`PROMPT.md`](')
                 + f'\n[`a`](PROMPT.md#rules), [`b`](PROMPT.md), `examples/`, 1{version}, {version}.1\n')
        self.assertEqual(self.skill(root), (0, ['SKILL.md has the form of a skill and points at PROMPT.md']))
        self.put(root, 'SKILL.md', skill)
        self.put(root, 'PROMPT.md', prompt + '\n```\n## Not A Section\n```\n')
        self.assertEqual(self.skill(root)[0], 0)
        # A title with code in it keeps its label and its anchor.
        self.put(root, 'SKILL.md', skill + '\n[The `spec` Block](PROMPT.md#the-spec-block)\n')
        self.put(root, 'PROMPT.md', prompt + '\n## The `spec` Block\n')
        self.assertEqual(self.skill(root)[0], 0)

    def test_skill_a_missing_file_fails_by_name(self):
        root = self.copy_of_repo()
        for name in ('PROMPT.md', 'SKILL.md'):
            os.remove(os.path.join(root, name))
            code, lines = self.skill(root)
            self.assertEqual(code, 1, lines)
            self.assertIn(f'FAIL: cannot read {name}: No such file or directory', lines)


if __name__ == '__main__':
    unittest.main(verbosity=2)
