# Calibration run of 2026-12-28 on 0.6.0

The report is [RQ6](../../../docs/research/rq6-calibration-run-0.6.0.md).

| Path | What it is |
|---|---|
| [`tool-library.md`](tool-library.md) | the document under review, with ten planted defects; the library is fictional |
| [`seeds.md`](seeds.md) | the answer key; **opening it spoils the fixture** |
| `reviews/` | the nine raw reviews, three per set |
| `analysis/grouping-prompt.txt`, `analyst-1.txt`, `analyst-2.txt` | what both analysts got, and their answers: GPT-6.2 Sol, then Gemini 4 Neon |
| `analysis/pool-with-names.json`, `compared.json` | which run each claim came from, and the groups with their counts |
| `analysis/judge-prompt.txt`, `judge.txt`, `judge-items-with-names.json` | what the judge got, its rulings, and which items were controls |
| `analysis/matching-prompt.txt`, `matcher-1.txt`, `matcher-2.txt` | what both blind matchers got, and their answers: GPT-6.2 Sol, then Grok 4.7; the defects are listed there as D1 to D10, in another order than in the answer key; the prompt **spoils the fixture** too |
| `analysis/without-per-lens-step.diff` | what the shorter prompt leaves out |
| `analysis/*.py` | the scripts, as they ran; their paths are those of the run's own folder |

The raw reviews and answers are `.txt`, so that nothing re-formats or edits them.
Each review passes the checker. From the root of the repository:

```
python3 scripts/check_review.py calibration/runs/2026-12-28-tool-library/reviews/opus-1.txt --artifact calibration/runs/2026-12-28-tool-library/tool-library.md
```

These files are frozen. The document, the reviews and the answers are not to be
edited: the counts in the report rest on them.
