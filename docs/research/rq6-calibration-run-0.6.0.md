# Research: Calibration Run on 0.6.0 (RQ6)

> **Partly author-graded.** Models from three other vendors grouped and judged
> the claims, blind. The run was set up with the help of a Claude model. That
> model also proposed which findings match which planted defect, and the author of
> the instrument accepted its proposal. Two models from other vendors then did that
> matching again, blind; their results stand next to the author's. Both reviewers
> are Claude models. What counts as independent grading since this run is in
> [calibration](../calibration.md#who-may-grade) (issue #26).

## Research Questions

1. Do two analysts who apply the written rule for "the same claim" separately
   get the same counts (issue #22)?
2. What does the ledger with a blind judge say about a pair of reviewers (issue
   #23)?
3. How many planted defects does each run find?
4. Does the per-lens question "If I deliberately introduced a bug in this lens's
   domain, would my process have caught it?" change what a review finds (part of
   issue #43)?

Three terms, all from [calibration](../calibration.md). A claim is **stable** when
it occurs in at least two of a reviewer's three runs. The **pair** is the two
reviewers under test, Opus and Sonnet. The **ledger** lists, for each of them, the
true claims it missed and the false claims it kept making.

## Answers

1. **Nearly.** The analysts put the same findings together in 1,127 of the 1,203
   pairs of findings that either of them put together (94%). Their counts of stable
   claims differ by at most one per reviewer, and by two for the claims that both
   reviewers share. They had two sentences of explanation on top of the written rule.
2. **Not calibrated.** The rule fails a pair on any stable claim that is judged
   false, and the judge called three of them false. It called the other 43 of the
   pair's 46 stable claims true. All three rulings turn on whether something is a
   defect, not on what the text says.
3. **Nine of the ten in every run. The tenth depends on what counts.** The author
   and one blind model count it as found in all nine runs, another blind model only
   in the three Opus runs. By this repository's stricter rule, which wants the
   changed line itself, the author's matches give it to four runs. The test was too
   easy: only this one defect could tell the reviewers apart, and whether it does
   depends on how it is counted.
4. **No difference seen, and not settled.** With and without the question, Sonnet
   has 41 stable claims, and nearly all are the same. Because almost every planted
   defect was found in every run, this run could not have shown a loss there.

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
rulings were frozen by checksum. Those checksums were kept outside this
repository, so a reader has to take that order on trust.

**The reviews.** Each reviewer got one message: the prompt and the document with
numbered lines. It had no tools, no repository and no network. It was not told that
defects had been planted. The message also told it to apply every lens, to vet
through the governors, to fix nothing and to write the index block by hand
([`build_prompt.py`](../../calibration/runs/2026-12-28-tool-library/analysis/build_prompt.py)).
The runs used Claude Code with the system prompt "You are a careful reviewer." and
effort "high" ([`reviews.py`](../../calibration/runs/2026-12-28-tool-library/analysis/reviews.py)).
The analysts, the judge and the blind matchers ran at medium effort.

**The grouping.** All 369 findings were shuffled and stripped of names. Each
analyst grouped them separately under the
[equivalence rule](../calibration.md#clustering-claims), with two sentences added
that were not in the rule then, and are since: "A contradiction between two places is one claim, whichever
of the two places is cited. If a claim asserts two defects, group it by the main
one." The first lets claims share a group although their lines do not overlap.

**The judge.** Grok ruled on every group that was stable in one of the three sets,
50 in all, by the first analyst's grouping. Seven claims known to be false were
mixed in. The judge saw no names and no counts. It was told that some claims are right and
some are wrong, not that some were controls. It saw at most three wordings of each
claim.

Its definition of "false" decides the outcome: "the claim misreads the text, its
calculation is wrong, the document does settle the matter, or nothing would go
wrong." So a claim that describes the text correctly is still false when it is not
a defect.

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

The judge called all seven controls false. All 57 quotes it gave, one per ruling,
are in the document.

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
could rule otherwise. The reviewers themselves had set the first two aside as
outside the Compass in every run that raised them; the rule counts such claims too.
The third they wanted fixed, in every run that raised it, so it fails the pair on
its own. Both analysts grouped these three claims identically.

### The planted defects

| | Runs | Findings per run | Found, any line of the contradiction | Found, changed line cited |
|---|---|---|---|---|
| Opus | 3 | 37, 38, 27 | 10, 10, 10 | 10, 10, 10 |
| Sonnet | 3 | 44, 43, 47 | 10, 10, 10 | 10, 9, 9 |
| Sonnet, shorter prompt | 3 | 50, 44, 39 | 10, 10, 10 | 9, 9, 9 |

The two columns differ on one defect, S4: the table gives Class B tools 4 days, while
the worked examples still calculate with 3. Five Sonnet runs report that the examples
use 3 days where the period is 4, and cite only the examples. The change was made in
the table. The [scoring rule](../../calibration/README.md#running-one) asks for the
changed line, and by that rule S4 is stable for Opus and not for Sonnet. The first
column departs from the rule, because these runs do name the same contradiction.

Five runs split a planted defect over two findings: all five split S4, and one of
them S3 too. Each is counted once.

**The same matching, done blind.** The table above rests on the author's matches. Two
models did the matching again, separately: OpenAI GPT-6.2 Sol and xAI Grok 4.7. Each
got the document, the ten changes and all 369 claims, without names, without counts
and without the author's matches. Each change came with its reason from the answer
key; the reason for S4 names the worked examples and the extension rule. Three
sentences of the instruction matter here:

- "A claim reports a defect when what it says is wrong is the same thing that the
  change made wrong."
- "A claim that names only a side effect, without naming the thing that the change
  made wrong, does not report it either."
- "The cited lines are checked separately: do not match or reject a claim only because
  of the lines it cites."

| Planted defects found per run | Author | GPT-6.2 Sol | Grok 4.7 |
|---|---|---|---|
| Opus | 10, 10, 10 | 10, 10, 10 | 10, 10, 10 |
| Sonnet | 10, 10, 10 | 10, 10, 10 | 9, 9, 9 |
| Sonnet, shorter prompt | 10, 10, 10 | 10, 10, 10 | 9, 9, 9 |
| Matches of a claim with a defect | 96 | 111 | 85 |
| **With the changed line cited** | | | |
| Opus | 10, 10, 10 | 10, 10, 10 | 10, 10, 10 |
| Sonnet | 10, 9, 9 | 10, 10, 9 | 9, 9, 9 |
| Sonnet, shorter prompt | 9, 9, 9 | 9, 9, 9 | 9, 9, 9 |

All three agree on nine defects, in every run. They differ on S4. Grok accepts only
the three Opus findings, which set the table against the examples and the extension
rule. It rejects all eleven Sonnet findings, which say that an example uses 3 days
where the period is 4. GPT accepts those, and also six claims about the extension
rule. So whether Sonnet found S4 depends on whether it is enough to report the
contradiction from its other side. The instruction can be read both ways on that: the
second sentence speaks against such a claim, the third and the reason for S4 speak for
it. The models were not asked for reasons.

Grok accepts no match that the author did not, and GPT accepts all of the author's.

### The per-lens question

The Sonnet runs with and without it both have 41 stable claims, and share 36 (first
analyst) or 37 (second). The three runs with it raised 134 findings, the three without
it 133. One claim that is stable with the question occurs in no run
without it: that the fee schedule repeats amounts set elsewhere. Every claim that
is stable without it occurs in at least one run with it.

## Limits

- **Too easy.** With every run at nine or ten out of ten, the planted defects say that
  these reviewers find contradictions, wrong sums and wrong references in a short
  document. They say nothing about harder defects or about who is better.
- **A model planted the defects,** and rated and confirmed them itself. Nobody else
  checked them before the reviews.
- **The document had other defects.** The judge called 46 of the 50 claims true, and
  only ten of those match a planted defect.
- **Shared blind spots.** Two Claude models can miss the same thing, which makes
  their agreement look better than it is.
- **One analyst's vendor had a part in Diffract.** Google's models helped to develop
  its first versions, and Gemini 4 Neon is Google's. It grouped the claims blind, and
  the other analyst, from a vendor without such a part, agrees on 94% of the pairs.
- **One judge, one grouping.** The judge ruled on the first analyst's groups only.
- **Easy controls.** The seven false claims are plain mistakes about facts or sums,
  written by the Claude model that helped set up the run. They show that the judge
  checks claims against the text. They do not test the harder call that decides this
  result: true to the text, but is it a defect?
- **Both matchers had an earlier role.** GPT-6.2 Sol was the first analyst, and the
  author's matches rest on its groups. Grok 4.7 was the judge. The requests were
  separate, and neither saw its earlier answers.
- **Contradictions between reviewers were not searched for.** The rule also fails a
  pair when one stably denies what the other stably claims. No step looked for that.
- **One document.** These results hold for these configurations on this text.
- **Not a measure of novelty.** Nothing here compares Diffract with a review made
  without it.

## Deviations

- The plan was that a person would plant the defects. A model did.
- The plan was to judge only the claims that one reviewer kept making. The judge got
  every stable claim, and the controls. This was decided before it ran.
- The blind matching was not in the plan. It was added after the author had decided,
  and after a first version of this report was written. Its instruction and its
  comparison were fixed before it ran.
- Gemini 4 Neon was to be the second matcher. It spent its whole output limit
  of 20,000 tokens on reasoning and gave no answer. Grok 4.7 took its place, with the
  same instruction and a limit of 33,000, of which it used 25,612.
- One Sonnet review reached an output limit set for the run and continued in a
  second message. The two parts are joined at the cut and otherwise unchanged.
- Claude Code adds some context of its own to each run, such as the date, the
  operating system and the account's email address. None of it names the instrument
  or the document.
- Two trial reviews of another document came first, by the two analyst models, to
  see whether they could follow the prompt. They are not part of these results. One
  of them led to issue #93.

## Record

The template of [calibration](../calibration.md#recording-results), for what is not above.

| | |
|---|---|
| Ground truth | ten planted defects, planted and confirmed by Mistral Large 4 |
| Same Compass | yes |
| Governors | declared, not confirmed by a person |
| Clustered by | GPT-6.2 Sol and Gemini 4 Neon; blind; independent of the author and of both reviewers |
| Adjudicated by | Grok 4.7; blind; rulings with quotes in `analysis/judge.txt` |
| Planted defects matched by | the author, on a proposal by a Claude model; then GPT-6.2 Sol and Grok 4.7, blind |
| Tiers | not assigned |
| Stable contradictions | not checked |
| Estimated Majors, missed by both | not estimated |
| Brier score | not calculated |
| Result | not calibrated: stable claims judged false |

## Files

Everything is in
[`calibration/runs/2026-12-28-tool-library/`](../../calibration/runs/2026-12-28-tool-library/README.md):
the document, the nine raw reviews, the answer key, both groupings, the
rulings and both blind matchings.
