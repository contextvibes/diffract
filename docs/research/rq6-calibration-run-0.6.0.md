# Research: Calibration Run on 0.6.0 (RQ6)

> **Partly author-graded.** Models from three other vendors grouped and judged
> the claims, blind. The run was set up with the help of a Claude model, and the
> author of the instrument decided which planted defects were found. Both
> reviewers are Claude models. Issue #26 stays open.

## Research Questions

1. Do two analysts who apply the written rule for "the same claim" separately
   get the same counts (issue #22)?
2. What does the ledger with a blind judge say about a pair of reviewers (issue
   #23)?
3. How many planted defects does each run find?
4. Does the per-lens question "If I deliberately introduced a bug in this lens's
   domain, would my process have caught it?" change what a review finds (the last
   open part of issue #43)?

## Answers

1. **Nearly.** The analysts put the same findings together in 1,127 of the 1,203
   pairs that either of them made (94%). Their counts of stable claims differ by
   at most one.
2. **Not calibrated, by the strict rule.** The judge called three claims false that
   Opus or Sonnet kept making, and one is enough to fail the pair. It called the
   other 43 of the 46 stable claims of that pair true.
3. **All of them.** Each of the nine runs found all ten. The test was too easy to
   tell reviewers apart.
4. **No difference seen, and not settled.** The three runs without the question
   found as much as the three with it. Because every run found every planted
   defect, this run could not have shown a loss there.

## Method

| | |
|---|---|
| Instrument | `PROMPT.md` 0.6.0, sha256 `386b7e15…710da8` |
| Document | [`tool-library.md`](../../calibration/runs/2026-12-28-tool-library/tool-library.md), 199 lines, sha256 `b9c5421a…65c0c0` |
| Reviewer A | Claude Opus 5.6, three runs |
| Reviewer B | Claude Sonnet 5.6, three runs |
| Reviewer B, shorter prompt | Claude Sonnet 5.6, three runs [without the per-lens question](../../calibration/runs/2026-12-28-tool-library/analysis/without-per-lens-step.diff) and the paragraph that explains it |
| Compass | "New volunteers will run the tool library from this document alone. Where would it make them do the wrong thing, or two of them act differently: where does it contradict itself, miscalculate, or leave a case open?" |
| Analysts | OpenAI GPT-6.2 Sol and Google Gemini 4 Neon |
| Judge | xAI Grok 4.7 |

**The document.** Mistral Large 4 wrote the procedure of a fictional tool library,
corrected three mistakes in its own text, and then planted defects by changing
words inside single lines. It proposed twelve; ten were kept: three easy, four
medium, three hard, by its own rating. The same model confirmed that each is a real
defect. The [answer key](../../calibration/runs/2026-12-28-tool-library/seeds.md)
was encrypted at once and opened only after the reviews, the grouping and the
rulings were frozen by checksum.

**The reviews.** Each reviewer got one message: the prompt and the document with
numbered lines. It had no tools, no repository and no network. It was not told that
defects had been planted.

**The grouping.** All 369 findings were shuffled and stripped of names. Each
analyst grouped them separately under the
[equivalence rule](../calibration.md#clustering-claims). A claim is stable when it
occurs in at least two of a reviewer's three runs.

**The judge.** Grok ruled on every group that was stable in one of the three sets,
50 in all, by the first analyst's grouping. Seven claims known to be false were
mixed in. The judge saw no names and no counts. It was told that some claims are right and
some are wrong, not that some were controls.

## Results

### The two analysts

| | GPT-6.2 Sol | Gemini 4 Neon |
|---|---|---|
| Groups | 75 | 69 |
| Stable: Opus | 31 | 32 |
| Stable: Sonnet | 41 | 41 |
| Stable: Sonnet, shorter prompt | 41 | 41 |
| Stable for both Opus and Sonnet | 26 | 28 |
| Stable for Opus, in no Sonnet run | 3 | 2 |
| Stable for Sonnet, in no Opus run | 5 | 4 |

The last three rows compare Opus with the three Sonnet runs on the full prompt.

### The judge and the ledger

The judge called all seven controls false. Each quote it gave is in the document.

| Stable claims | Judged | True | False |
|---|---|---|---|
| Opus | 31 | 29 | 2 |
| Sonnet | 41 | 39 | 2 |
| Sonnet, shorter prompt | 41 | 38 | 3 |

| Ledger, by the first analyst's grouping | Opus | Sonnet |
|---|---|---|
| Coverage misses: true, stable for the other, never raised here | 5 | 2 |
| Stable claims ruled false | 2 | 2 |

One of the false claims is shared, so the pair has three: that the Coordinator
reviews their own decisions (Opus), that a ban on extending a reserved item is
stated twice (Sonnet), and that Class D machines get no test on return (both). In
each the judge found the text correct as described but not a defect. Another judge
could rule otherwise.

### The planted defects

| | Runs | Findings per run | Planted defects found |
|---|---|---|---|
| Opus | 3 | 37, 38, 27 | 10, 10, 10 |
| Sonnet | 3 | 44, 43, 47 | 10, 10, 10 |
| Sonnet, shorter prompt | 3 | 50, 44, 39 | 10, 10, 10 |

One run on the shorter prompt reported one planted defect as two findings. It is
counted as found.

### The per-lens question

The Sonnet runs with and without it both have 41 stable claims, and share 36 (first
analyst) or 37 (second). One claim that is stable with the question occurs in no run
without it: that the fee schedule repeats amounts set elsewhere. No claim stable
without it is missing from all runs with it.

## Limits

- **Too easy.** With every score at ten out of ten, the planted defects say that
  these reviewers find contradictions, wrong sums and wrong references in a short
  document. They say nothing about harder defects or about who is better.
- **A model planted the defects,** and rated and confirmed them itself. Nobody else
  checked them before the reviews.
- **The document had other defects.** The judge called 46 of the 50 claims true, and
  only ten of those match a planted defect.
- **Shared blind spots.** Two Claude models can miss the same thing, which makes
  their agreement look better than it is.
- **One judge, one grouping.** The judge ruled on the first analyst's groups only.
- **One document.** These results hold for these configurations on this text.
- **Not a measure of novelty.** Nothing here compares Diffract with a review made
  without it.

## Deviations

- The plan was that a person would plant the defects. A model did.
- The plan was to judge only the claims that one reviewer kept making. The judge got
  every stable claim, and the controls. This was decided before it ran.
- One Sonnet review reached an output limit set for the run and continued in a
  second message. The two parts are joined at the cut and otherwise unchanged.
- Claude Code adds some context of its own to each run, such as the date, the
  operating system and the account's email address. None of it names the instrument
  or the document.
- Two trial reviews of another document came first, by the two analyst models, to
  see whether they could follow the prompt. They are not part of these results. One
  of them led to issue #93.

## Files

Everything is in
[`calibration/runs/2026-12-28-tool-library/`](../../calibration/runs/2026-12-28-tool-library/README.md):
the document, the nine raw reviews, the answer key, both groupings and the rulings.
