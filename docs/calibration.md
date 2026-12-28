# Calibration

> **Author-graded.** Every measurement this page cites — RQ3, RQ5, the Brier
> worked example and the `calibration/` fixture run — was designed, run and
> graded by the party that authored the instrument under test. The
> judgment-dependent results (which claims are the same claim, stability,
> tiers, condition-1 witnesses, which vetting outcomes resolved true) have
> not been checked by anyone independent of that party (issue #26). The
> exception, in part, is [RQ6](research/rq6-calibration-run-0.6.0.md): models
> from other vendors grouped and judged its claims.

Calibration is how Diffract validates itself. The framework's Goal is that
the same artifact + same lenses + different reviewer = the same defects,
plus a surplus specific to each reviewer. This claim must be testable.

It is not "the same findings". On an artifact large enough to hold many
defensible findings, two competent reviewers each hold true claims the other
never raised, so a test that demands identical findings fails every pairing
for coverage, not for miscalibration (issue #23). What must agree is the
defects; the surplus is adjudicated, below.

## The Test

1. **Freeze the artifact** (git tag or checksum) — every run must see the
   exact same bytes
2. **Reviewer A** completes at least **3 independent runs** (same prompt,
   same Compass, identical instructions)
3. **Reviewer B** — a different human or AI model — completes the same
   number of independent runs of the same artifact using the same PROMPT.md
4. No run sees any other run's findings, and neither reviewer sees the
   other's
5. Within each reviewer, cluster equivalent claims across runs. A claim is
   **stable** for a reviewer when it recurs in a majority of that reviewer's
   runs. Equivalence and the clustering procedure are defined under
   Clustering Claims, below
6. Compare **stable claims**, not single runs:
   - **Overlap:** Both reviewers' stable claims match → framework is calibrated
   - **Stable for one reviewer, absent in all of the other's runs:**
     adjudicate it against the frozen artifact (Success Criteria) — a
     coverage miss for the reviewer that never raised it, or a false
     positive for the reviewer that holds it
   - **Same stable claim, different verdict:** governor calibration differs

**Why multiple runs:** one run per reviewer cannot distinguish "Reviewer B
is miscalibrated" from run-to-run noise. Measured on a frozen 125-line
artifact (`docs/governors.md` @ `bd780e4`): the same model, same prompt, and
same Compass produced 0–4 surviving findings across four runs of one
reviewer, and 14–23 across four runs of another. In the same experiment a
one-run comparison (3 vs 18) read as a reviewer effect — yet the low
reviewer's own range (0–4) could produce that split with no reviewer
difference at all. Raw overlap of a single pair measures noise; recurrence
across runs measures the reviewer. See
[RQ3](research/rq3-calibration-reproducibility.md) for the full experiment.

**Important:** Calibration tests are review-only. Finish the review, the
Scorecard and the Findings Index with its block included, but fix nothing.
Fixing changes the artifact, which invalidates the comparison. Both reviewers
must see the exact same artifact in the exact same state.

### Clustering Claims

Stability, tiers and Success Criteria condition 1 all turn on whether two
claims are *the same claim*. Before 0.5.0 nothing here said when they were,
and an analysis that clustered without a written rule did it inconsistently
in both directions, each time in the direction of its own predictions
(issue #22). From 0.5.0 on, this rule applies:

> Two claims are **equivalent** iff (a) their cited lines overlap or cite
> the same section, and (b) they assert the same defect predicate about that
> text — the same thing wrong, not the same remedy. Wording, lens assignment,
> and verdict differences do not separate claims; a different predicate at
> the same lines does. A contradiction between two places is one claim,
> whichever of the two places is cited. A claim that asserts two defects is
> grouped by the main one. Rows with any verdict count toward clustering,
> `Discard:Integrity` included.

The sentences on contradictions and on two defects were added after the first run
clustered under this rule, whose analysts had been given them as an explanation.
Because of the first, two claims about one contradiction are equivalent even when
their lines do not overlap.

Clustering is done **blind**: pool all rows from all runs of both reviewers,
strip them of reviewer and run labels, cluster, then unblind. A reviewer that
clusters its own runs is attesting to itself, and an analyst who can see the
labels can cluster toward what they expect, as the analysis above did. From
0.5.0 on, the clustering is done by an **independent analyst** — someone who
did not write the instrument version under test and is not a reviewer in the
test. The first run clustered this way is
[RQ6](research/rq6-calibration-run-0.6.0.md).

### Who May Grade

Three steps of a calibration rest on judgment: clustering the claims,
adjudicating the ledger, and deciding which planted defects a review found. A
grader in any of them is one of these:

- a person who did not write the instrument and is not a reviewer in the test; or
- a model from a vendor that has no reviewer in the test.

The grader works **blind**: it sees the claims and the frozen artifact, and for the
planted defects also what was changed and why that is wrong. It never sees
who made a claim, how often it occurred, or what anyone else decided. Two graders
cluster separately, and two decide on the planted defects. Where they differ, the
report shows both results. The instructions they got are published with their
answers, because the party that sets up the run still writes them, and a sentence
there can decide a close call: RQ6 has one.

A run graded this way is not author-graded (issue #26). Where the author decided
something as well, the report says so and puts the blind result next to it. The
studies before RQ6 were not graded this way and keep their notes.

A model's vendor may have had a part in the instrument: Google's models helped to
develop its first versions, and Claude models help to write it now. That does not bar
a grader, but the report names it.

Results from before 0.5.0 — RQ3's and RQ5's clusters, stability counts,
tiers and pairing results — were produced under no written rule. They are
left as published and are records of method only: no one can reproduce them,
and they are not re-derived under this rule.

## When to Run

- Before publishing a review as final
- When adopting Diffract in a new team (establish baseline)
- After major framework updates (validate changes didn't break calibration)

## Smoke Test (before calibration)

Before running a full calibration test, the **original reviewer** re-reads
PROMPT.md and follows it literally — as if seeing it for the first time.

This is NOT calibration (same person = same biases). It catches a different
class of problems:

- **Ambiguous instructions** — if the author can't follow their own prompt,
  no one else can
- **Prior-knowledge dependencies** — if you need to use knowledge you have
  from building the artifact (not from the prompt text), the prompt is
  incomplete. Flag it.
- **Missing steps** — the prompt says "do X" but doesn't say how

The smoke test answers: *"Is this prompt self-contained?"*
Run the smoke test first. Fix any gaps. Then freeze and calibrate.

## How to Run (AI)

Copy PROMPT.md into a different AI model's context along with the artifact
to review. Use the same Compass. Repeat with an identical prompt until each
reviewer has at least 3 independent runs — a single run cannot be told apart
from noise (see The Test). Compare stable claims.

For large codebases, scope the review to a specific module or set of files.
Both reviewers must review the **same scope** — calibration requires
identical inputs.

**Important:** Both reviewers must see the exact same artifact. If the
artifact changes between Reviewer A and Reviewer B (e.g., during PDCA
cycles), freeze a snapshot (git tag, copy) before the calibration test.

### Template

```
Read the review framework below and follow it exactly.

This is a calibration test: a previous reviewer has already completed a full
review using the same framework. Your findings will be compared to theirs.
Keep reviews independent — don't share findings beforehand.

[PASTE PROMPT.md HERE]

---

Artifact to review:

[PASTE CODE / DOCS HERE]

---

Use this Compass: "[SAME COMPASS AS REVIEWER A]"
Do not wait for confirmation — proceed directly (async review).
Apply all 10 lenses + W5H1. Vet through governors. Provide retro.
This run is review-only: fix nothing, and end with the Findings Index and its
block.
```

## Success Criteria

The result of The Test is a **ledger**, not a yes/no. Every stable claim of
one reviewer that appears in none of the other's runs is **adjudicated
against the frozen artifact** before any verdict on the pair. Check A against
B *and* B against A — a one-directional check certifies a reviewer who found
nothing.

- Claim is **true** → record a **coverage miss** for the reviewer that never
  raised it. That reviewer re-runs the owning lens with the claim as a probe.
- Claim is **false** → record a **false positive** for the reviewer that
  holds it: its Integrity process failed, not the other's coverage.

Adjudication is judgment, so each ruling is recorded with its evidence —
the artifact text, quoted, at its line — the same bar a finding meets.
The adjudicator is blind: a reviewer that sees the two reviewers' claims and
the frozen artifact, and never the author's scores or rulings. A ledger
adjudicated by someone who has seen them is author-graded, and says so. The
ledger is the per-reviewer count of coverage misses and false positives, with
those rulings attached.

A pair is calibrated when **both** conditions hold:

1. **No stable contradiction and no stable false claim.** The pair fails
   outright when one reviewer stably asserts what the other stably denies, or
   when adjudication rules any stable claim false. Coverage misses alone do
   not fail the pair; they are the ledger, and they say who misses what.
2. **Both reviewers produced stable claims.** A reviewer whose own claims
   never recur across its own runs has not been shown to agree with anyone;
   it has been shown to be unreliable. Zero stable claims is a failed run
   set, not a passing score. Re-run, or replace the reviewer.

Disagreements on governor *verdicts* (fix vs skip) are expected — Compass
calibration is inherently subjective. But a *stable* disagreement on
findings (whether something IS an issue) indicates a framework problem. A
claim that appears in only one run of several is noise, not a calibration
failure — record it, but do not cycle on it.

**Why condition 2 exists.** The criterion shipped in v0.2.0 tested one
direction only: calibrated when B produced zero stable claims absent from
A's runs. Replay [RQ3](research/rq3-calibration-reproducibility.md) against
it. Reviewer B produced *zero stable claims at all* — nothing recurred in a
majority of its four runs — while nine of Reviewer A's stable claims were
absent from every single B run, including a verified factual error B never
raised once. The one-directional rule returns **calibrated**. Step 6 of The
Test, as it then read, returned **B's process failed**. A criterion that
contradicts its own comparison table, and that the weakest reviewer passes
by finding nothing, measures nothing.

## Estimating What Both Reviewers Missed

The Test measures *agreement*, and agreement cannot say how much both
reviewers missed — two reviewers sharing a blind spot agree perfectly (see
Reviewer Tiers, tier 3 on both sides). Capture–recapture turns the same
overlap data into an estimate of the total defect population. The method is
Lincoln–Petersen estimation from ecology, applied to software inspections by
Eick et al. (1992); driving the exit decision from an estimate of *remaining*
defects, rather than from the reviewer running dry, is the exit discipline of
Gilb & Graham, *Software Inspection* (1993).

With Reviewer A raising `n_A` stable claims, Reviewer B raising `n_B`, and
`m` of them shared:

```
estimated total    N̂ ≈ n_A × n_B / m
missed by both       ≈ N̂ − (n_A + n_B − m)
```

For small counts, prefer the Chapman correction, which is less biased when
`m` is in the single digits:

```
N̂ = ((n_A + 1)(n_B + 1) / (m + 1)) − 1
```

**Illustration** (numbers chosen for arithmetic, not measured — RQ5's
published tables record claims *absent from all* of the other reviewer's
runs, which is not the same quantity as stable-claim overlap, so `m` cannot
be recovered from them): with `n_A = 8` and `n_B = 11` stable Major claims
and `m = 6` shared, N̂ ≈ 14.7 — the pair together raised 13 distinct claims,
so roughly 2 Majors are estimated to have been missed by both. That number,
not zero-new-findings, is what the Exit Estimate in `PROMPT.md` (LEARN)
reports when calibration data exists.

**Caveats — each one biases the estimate, and each is checkable:**

1. **Independence is assumed and never holds between LLM reviewers.** The
   estimator assumes finding a defect in run A says nothing about finding it
   in run B. Models sharing training data share blind spots, which inflates
   `m` and drives N̂ *down*. Treat N̂ as a **lower bound** on the total, and
   prefer maximally different reviewer configurations (see Reviewer Tiers
   for what a configuration is).
2. **Counts depend on clustering granularity.** `n_A`, `n_B`, and `m` all
   move with how claims are clustered (RQ5 notes its stable-claim counts do
   exactly this). The cluster map in the recording template below is what
   makes an estimate auditable; an estimate without its cluster map is a
   number without an instrument.
3. **Estimate Majors only.** Severity is defined in `PROMPT.md` (DO) — that
   definition is authoritative and is not restated here. Without the
   severity split, minor-flooding dominates both `n` values and the estimate
   measures verbosity, not defects.
4. **Single-digit `m` has wild variance.** Read such an estimate as an
   order-of-magnitude signal, not a measurement.

Capture–recapture and the planted defects in
[`calibration/`](../calibration/README.md) attack the same gap — RQ3's finding that
the self-check cannot detect its own misses — from opposite sides: estimation
says *how many* defects remain, ground truth says *which one* was missed.
Neither substitutes for the other.

## Where Diffract Deviates from Canon

Every component of Diffract is well represented in model training data, so a
reviewer arrives with the canonical version of each concept already in mind.
Wherever the instrument deliberately departs from canon, that prior pulls the
other way, and reviewers grade the instrument against the concept they know
instead of the definition written in it (issue #31). These are the known
departures. Expect finding-noise to cluster at them when clustering
calibration claims. Each definition is normative where the last column
points, and is not restated here.

| Concept | Canon | Diffract | Defined in |
|---------|-------|----------|------------|
| W5H1 | Journalism's 5W1H asks six questions | Asks four; What and Where are left to the 🏷️ Name and 🧱 Boundary lenses | `PROMPT.md`, DO (W5H1) |
| *Survived* | Read as "passed vetting" or "was fixed" | Not the same as a `Fix` verdict | `PROMPT.md`, Findings Index |
| Convergence | A pass that finds nothing new | Counts Major `Fix` outcomes only | `PROMPT.md`, LEARN (done-rule) |
| Capture–recapture | Lincoln–Petersen over two samples of one closed population | Valid only across independent runs on a frozen artifact, never across cycles with fixes in between: each fix changes the population | `PROMPT.md`, LEARN; this page, Estimating What Both Reviewers Missed |
| Confidence probabilities | A forecast's stated probability | The bins' canonical probabilities are initial priors, not measurements | `PROMPT.md`, Findings Index |

`PROMPT.md` carries a point-of-use warning only where reviewers have
repeatedly collided with the prior and the finding was rejected each time
(currently the W5H1 name). This table is for human readers and calibration
analysis.

## Scoring Confidence (Brier)

The Findings Index's `Confidence` column is a forecast: each bin carries a
canonical probability — normative in `PROMPT.md` (Findings Index section),
not restated here — that the finding **survives** vetting, with *survives*
as defined there: raised and not `Discard:Integrity`. That makes Confidence
scoreable. The **Brier score** (Glenn W. Brier, 1950; the judgment-calibration
practice of Philip Tetlock's forecasting work) is the mean squared error of
those forecasts:

```
BS = mean((p − outcome)²)     outcome: 1 = survived, 0 = discarded
```

0 is perfect; 0.25 is what always answering 50% earns; lower is better.

**Resolution rule.** An outcome counts as resolved when the vetting was not
performed by the finder — the counterpart reviewer in a calibration pair, or
maintainer vetting of a fresh-context run. Self-vetted outcomes are
scoreable but must be flagged as such: a reviewer grading its own forecasts
can inflate its score.

**Report the per-bin table, not just the score.** Discards are rare (1 in
37 findings across the v0.2.x self-review cycles), so the base rate is
heavily skewed and a single pooled number rewards answering High every
time. The per-bin resolution table is what exposes mis-calibration.

### Worked example — v0.2.x self-review, cycles 3–5

Three fresh-context reviewer runs against the instrument repository, all
outcomes resolved by maintainer vetting (not the finder — the resolution
rule above holds). 37 findings raised; 1 discarded.

| Confidence | canonical p | n | resolved true | rate | per-bin Brier |
|------------|-------------|---|---------------|------|---------------|
| High       | 0.95        | 28 | 28 | 1.00 | 0.0025 |
| Medium     | 0.75        | 8  | 8  | 1.00 | 0.0625 |
| Low        | 0.40        | 1  | 0  | 0.00 | 0.1600 |

The `canonical p` values are inputs copied from `PROMPT.md`, where they are
normative; this table does not define them. Pooled Brier: **0.0197**
(per cycle: 0.0125 / 0.0256 / 0.0210).

What the table says that the pooled score hides:

- **Medium resolved 8 of 8.** As used, Medium behaves like ~1.0, not 0.75 —
  the reviewers were underconfident at Medium, or the bin's probability
  needs recalibration. The Medium bin alone contributes more total error
  (0.50) than the other two bins combined.
- **The pooled score barely beats the degenerate strategy.** Answering High
  on all 37 findings would score 0.0268 against the actual 0.0197 — with a
  97% survival base rate, the pooled number can barely distinguish
  calibration from flattery. The per-bin table can.
- **Low has n = 1.** Its 0-of-1 resolution is directionally consistent with
  p = 0.4 and evidentially nearly worthless.

**Caveats:** n is small; the base rate is skewed (see above); and
resolution-by-vetting measures evidence quality, not ground truth — a wrong
finding that survives vetting still scores as a success. The frozen-tag
capture–recapture runs queued in
[issue #29](https://github.com/contextvibes/diffract/issues/29) will
provide stricter resolution when they exist.

## Reviewer Tiers

A **reviewer tier** is a measured property of a *reviewer configuration*, not
a vendor's product name. A configuration is the model, its version, its
settings, the version of `PROMPT.md` it ran, and the artifact it was measured
against (identity + checksum). Change any of the five and the tier must be
re-measured — a tier assigned against one instrument does not carry to the
next, and a tier assigned against one artifact does not carry to another.

A tier is a statement about a configuration *on an artifact*, never a
property of a model. Reported without its artifact, a tier number means
nothing.

Tiers are assigned from two criteria, both already defined on this page:

- **Stability** — the reviewer produces at least one stable claim across at
  least 3 of its own runs (Success Criteria, condition 2).
- **Ground-truth recall** — on an artifact containing an independently
  verified defect, the reviewer raises that defect *and* the claim survives
  CHECK, in a majority of its runs. **Survives** is defined in
  [PROMPT.md](../PROMPT.md)'s Findings Index section and is used here
  unchanged — deliberately not restated, because this file once defined it
  differently from PROMPT.md and the two disagreed by an order of magnitude
  on the same run set.

|  | Recall passes | Recall fails |
|---|---|---|
| **Stable** | **Tier 4** — qualified as a calibration counterpart | **Tier 3** — repeatable, and repeatably wrong: it misses the same defect every run |
| **Unstable** | **Tier 2** — sees the defect, cannot be relied on to see it again | **Tier 1** — output is noise; unusable on either side of a calibration pair |

Tier 4 is the only tier qualified to serve as Reviewer A or Reviewer B in
The Test. Tiers 2 and 3 each fail one criterion; which failure is worse has
not been measured, so the numbering between them is a slot label, not a
ranking.

**Tier 4 is necessary, not sufficient.** It gates entry to The Test; it does
not predict passing it. In [RQ5](research/rq5-reviewer-tiering.md) all four
configurations measured tier 4 on the same artifact, and every one of the six
pairings then failed Success Criteria condition 1 as it then read (both
directions clear, before adjudication replaced it). Qualifying two reviewers
does not mean they will agree.

**Why Success Criteria does not already cover this.** Those criteria measure
*agreement*, not correctness. Two stable reviewers that share a blind spot
agree with each other perfectly and are certified calibrated, while both miss
the same defect on every run — tier 3 on both sides. Ground-truth recall is
the axis that agreement cannot supply.

**What tiering requires.** Ground-truth recall needs an artifact carrying at
least one defect verified independently of the reviewers being tested. One
defect is a floor for *assigning* a tier, not for *trusting* one. A single
self-contained defect saturates: in [RQ5](research/rq5-reviewer-tiering.md)
four configurations ranging from 3 to more than 11 stable claims each — and
differing sharply in whether they followed the instrument at all — cleared the
same two-line contradiction, and all four measured tier 4. Read a
tier measured against one defect as an upper bound. Separating the tiers
needs several independently established defects at graded difficulty — the
reference artifact set on the [ROADMAP](../ROADMAP.md).
[RQ3](research/rq3-calibration-reproducibility.md) used a defect found after
the fact — sound, but not repeatable on demand, and a published ground truth
degrades as soon as reviewers can read it. A designed reference set is on the
[ROADMAP](../ROADMAP.md). Until one exists, tiers can only be assigned
against artifacts whose defects were established by some means other than the
review under test.

**Assignments measured so far:**
[RQ3](research/rq3-calibration-reproducibility.md) placed two reviewers and
left two unplaced, bound to `PROMPT.md` @ `bd780e4`.
[RQ5](research/rq5-reviewer-tiering.md) placed four at tier 4, bound to
`PROMPT.md` v0.2.1 @ `9cb9cf2` and to `README.md` @ `22926ec`. Both sets were
clustered under no written equivalence rule and are records of method only
(see Clustering Claims). Both are also **stale**: this release changed `PROMPT.md` again. Every tier on this page
must be re-measured before it is relied on — which is the rule in the
definition above doing its job, not an oversight.

## Recording Results

Document calibration results in your retro:

```markdown
### Calibration Test
- Reviewer A: [name/model + version] — [N] runs — tier [1-4 / unplaced] on [artifact]
- Reviewer B: [name/model + version] — [N] runs — tier [1-4 / unplaced] on [artifact]
- Instrument: PROMPT.md [version] + checksum
- Ground-truth defect in artifact: [yes, verified by X / no — tiers not assignable]
- Same Compass: [yes/no]
- Governors: [agreed (human-confirmed) / declared (async, tagged)]
- Artifact frozen at: [tag/commit + checksum]
- Findings per run: A [n₁, n₂, …] / B [n₁, n₂, …]
- Stable claims (majority of runs): A [X] / B [Y]
- Cluster map: [cluster → the run-local finding IDs it groups, per reviewer]
- Clustered by: [analyst] — blind: [yes/no] — independent of the instrument's
  author and of both reviewers: [yes/no]
- Stable-claim overlap: [count]
- Stable claims of A absent from all B runs: [count]
- Stable claims of B absent from all A runs: [count]
- Adjudication ledger: coverage misses A [x] / B [y]; false positives
  A [x] / B [y]; stable contradictions [count] — each ruling with its
  quoted evidence
- Estimated total Majors (capture–recapture, Majors only): [N̂ / n/a — see
  Estimating What Both Reviewers Missed]
- Estimated missed by both: [count / n/a]
- Brier score (per-bin table attached): A [x] / B [y]
- Result: [calibrated — ledger attached / not calibrated — stable
  contradiction or stable false claim]
```
