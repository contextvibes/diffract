#!/usr/bin/env python3
"""Match a review's findings against a calibration fixture's seeds.

Reports, for each seed, every finding that cites a line or range covering the
seeded line. That is the whole of what can be decided mechanically.

Whether a candidate is a HIT is a judgment call and is left to a person: a
finding that lands on a seeded line for an unrelated reason is not a hit, and
a finding that names the seeded defect while citing a neighbouring line is.
This script narrows the reading; it does not do it.

  python3 scripts/score_seeds.py REVIEW.md --seeds calibration/seeds.md
"""

import argparse
import re
import sys

import check_review


def seeds(path):
    out = []
    for sid, line, lens in re.findall(r'^## (S\d+) — line (\d+) · predicted lens (.+)$',
                                      open(path).read(), re.M):
        out.append((sid, int(line), lens.strip()))
    return out


def findings(path):
    # The index is located and split the way check_review.py does it: at its
    # heading, outside fences, and escape-aware. A literal split on the heading
    # text and on every `|` were each a defect already fixed there (cycle-7
    # SHI-1, cycle-6 VAR-3).
    body = check_review.index_table(open(path).read())
    if body is None:
        sys.exit('no FINDINGS INDEX in review')
    out = []
    wrong = [check_review.wrong_width('index', cells, 8)
             for cells in check_review.rule_rows(body) if len(cells) != 8]
    wrong += check_review.stray_rules('index', body)
    # A row cut off from the table is one the score would not see (issue #65).
    wrong += check_review.index_faults(body)
    parts, _, _, heads, openers = check_review.table_parts(body)
    for cells in parts:
        c = [check_review.unescape(x) for x in cells]
        if check_review.is_header(cells, heads):
            if c[0] != 'ID':
                wrong.append(check_review.misplaced_header('index', cells))
            elif len(c) != 8:
                wrong.append(check_review.wrong_width('index', cells, 8))
            continue
        if c and c[0] == 'ID':
            if not check_review.is_header(cells, openers):
                wrong.append(check_review.repeated_header('index', cells))
            continue
        if len(c) != 8:
            # Named, not skipped: a skipped row is a finding the score never
            # saw, so the seed count could undercount silently (issue #43, D1).
            wrong.append(check_review.wrong_width('index', cells, 8))
            continue
        places = check_review.read_places(c[3])
        if not places or any(len(place) == 2 for place in places):
            # Named for the same reason. PROMPT.md lets a finding cite
            # `file § heading`, but a seed is a line, so such a place cannot be
            # matched to one and the score would not be the review's (#67). Nor
            # would it be if part of the cell could not be read (#78).
            why = ('has no :<line> in its Line(s) cell, so no seed can be matched to it'
                   if not re.search(r':\d', c[3]) else
                   'has a Line(s) cell that is not only lines and ranges, so a seed could be missed')
            wrong.append(f'index row {c[0][:40]!r} {why}: {c[3][:40]!r}')
            continue
        out.append((c[0], c[1], [place[1:] for place in places], c[4], c[5], c[6]))
    if wrong:
        sys.exit('\n'.join(wrong))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('review')
    ap.add_argument('--seeds', required=True)
    a = ap.parse_args()

    ss, ff = seeds(a.seeds), findings(a.review)
    print(f'{len(ss)} seeds | {len(ff)} findings in the review\n')
    covered = 0
    for sid, line, lens in ss:
        hits = [f for f in ff if any(s <= line <= e for s, e in f[2])]
        covered += bool(hits)
        print(f'{sid}  line {line}  predicted {lens}')
        if not hits:
            print('    no finding cites this line')
        for fid, flens, ranges, sev, verdict, claim in hits:
            cited = ', '.join(f'{s}-{e}' for s, e in ranges)
            print(f'    CANDIDATE {fid} ({flens}, {sev}, {verdict}) cites {cited}')
            print(f'      {claim[:110]}')
        print()
    print(f'seeds with at least one finding on the line: {covered}/{len(ss)}')
    print('Read each candidate before calling it a hit.')


if __name__ == '__main__':
    sys.exit(main())
