# Roadmap

## Vision

Diffract's 10 lenses start as human/AI judgment. Over time, the deterministic
parts should be offloaded to tools — freeing the reviewer to focus on what
only judgment can assess.

## Automation Potential

The tools that cover each lens's deterministic part, and what judgment adds
on top, are mapped once, in [`docs/lenses.md`](docs/lenses.md#automation-tools-first)
("Automation: Tools First"). This file does not restate that mapping.

## Roadmap

### v0.2 — Prompt-Only + Calibration
- Antigravity skill driver — **never shipped.** No `.agents/` directory has
  existed in any commit. The root `SKILL.md` takes its place, for clients
  that read skills from a folder (v0.5, below); per-tool adapters are
  tracked under v0.3.
- Deterministic tool scripts (per-lens tool wrappers) — **dropped.** Lens
  tools are invoked directly rather than through wrappers; the lens-to-tool
  mapping lives in `docs/lenses.md` ("Automation: Tools First"). Diffract
  is not prompt-only: `scripts/` ships checkers for the instrument and for
  reviews (see v0.3 and v0.4 below), not wrappers for lens tools.
- [x] Execute calibration tests across 3+ AI models — see
      [RQ3](docs/research/rq3-calibration-reproducibility.md) (4 models,
      10 runs, one frozen artifact)
- [ ] Add guidance for reviewing non-code artifacts (API specs, schemas)
- [ ] Add more example reviews (different languages, architectures)

### v0.3 — Confidence Calibration + Multi-Tool Adapters
- [x] Vendor-neutral adapter: `AGENTS.md` (shipped in 0.2.4) — the
      convention file most coding agents read on arrival; points review
      runs at `PROMPT.md` and contributors at the house rules
- [x] Brier-scored Confidence (shipped in 0.3.0) — canonical bin
      probabilities in `PROMPT.md`, scoring method + worked example from
      real self-review data in `docs/calibration.md`
- [x] ACH-style vetting for Low-Confidence findings (shipped in 0.3.0) —
      competing hypotheses weighed before the verdict, per Heuer
- [x] Majors-only done-rule (shipped in 0.3.0) — five self-review cycles
      showed Minor findings are inexhaustible for prose artifacts; see
      issue #29
- [x] CI gate, first slice (shipped in 0.3.0): `scripts/check.py` runs
      link/anchor resolution, fence balance, version-string agreement, and
      the README↔PROMPT.md lens-table diff in
      `.github/workflows/check.yml` — recommended by the 0.3.0 validation
      cycles after the drift class recurred
- [ ] CI gate, remaining slice: mechanical README↔PROMPT.md spec diff for
      verdict glosses, the done-rule, and tag strings
- [ ] Define a machine-readable output format for findings (JSON/SARIF).
      First part done: a review carries its Findings Index as JSON too, in a
      form of its own. SARIF, or a file apart from the review, is open
- [ ] Claude Code adapter (`.claude/CLAUDE.md`) — for setups where
      `CLAUDE.md` shadows `AGENTS.md`
- [ ] Cursor adapter (`.cursor/rules/diffract.md`)
- [ ] Map popular linters/scanners to lenses so existing tool output can be
      presented in Diffract format — the per-lens example rules in
      `docs/lenses.md` are the mapping substrate: linters are rule engines,
      so each tool check maps to the lens whose rule it enforces

### v0.4 — Calibration Automation
- [ ] Automated calibration via subagent (second reviewer with fresh context)
- [ ] Executable partitioning spec for mechanism 10 — needs an operational
      trigger, a precedence rule over boundary kinds, fresh-context hand-off,
      and a deduplication procedure at CHECK. A draft was rejected in review
      on all four counts
- [x] External checks for the anti-dishonesty mechanisms (shipped in
      0.4.0) — `scripts/check_review.py` and `scripts/render_scorecard.py`
      move 4 of the 13 mechanisms out of the reviewer's own attestation
      and into CI. The remaining nine, and the decision to run the checks
      at all, stay self-attested; `docs/anti-dishonesty.md` says which is
      which. Since then mechanism 5 has been retired as a detection claim
      (#24), so 3 of the 13 are checked from outside
- [ ] Reference artifact set carrying independently verified defects at
      **graded difficulty** — required to assign reviewer tiers on demand
      (`docs/calibration.md`) and to populate tiers 2 and 3, which RQ3
      defined but left empty. RQ5 showed a single easy defect saturates the
      recall criterion: four configurations ranging from 3 to more than 11
      stable claims each all measured tier 4 against one two-line
      contradiction. **Substrate landed in 0.4.0**: `calibration/` holds one
      fixture with four seeds and a published scored run. The seeds are not
      difficulty-graded and one fixture is not a set, so tiers 2 and 3 are
      still empty
- [~] Seeded-error variant of Nothing-Found Verification — **partially
      shipped in 0.4.0.** `calibration/` plants known defects in a frozen
      public artifact and scores a blind run against them, which is what
      RQ2's designs asked for and answers RQ3's finding that the self-check
      cannot detect its own misses. Two gaps remain before this is closed:
      the seeds are planted by the maintainer rather than a third party, so
      the author-graded problem (#26) applies to the fixture too; and it is
      a separate procedure run against a fixture, not a variant of the
      in-review Nothing-Found Verification mechanism, which is retired as a
      detection claim (#24) and whose question was removed in 0.7.0 (#43). A nearest-miss quote is being piloted in
      `calibration/` runs only (see `calibration/README.md`). Complemented since 0.2.4 by capture–recapture
      estimation in `docs/calibration.md` (Lincoln–Petersen; Eick et al.;
      Gilb & Graham), which attacks the same gap from the other side:
      estimation says *how many* defects remain, seeding says *which one*
      was missed
- [ ] Severity-trend signal alongside the done-rule's count signal — the
      v0.2.4 self-review cycles stopped finding contradictions between
      files and started finding underspecification at the margins, a shift
      in the *kind* of Major that the zero-new-Majors count cannot see.
      Needs a defined class for each Major before it can be a signal; a
      `PROMPT.md` change if adopted (moved here from #29)
- [ ] IDE extension: highlight findings inline with lens icons
- [ ] Auto-generate PLAN from project context (language, CI config)

### v0.5 — Installable as an Agent Skill
- [x] Root `SKILL.md` (shipped in 0.5.0) that points at `PROMPT.md` and
      defines nothing of the protocol but two stricter rules, a wait at PLAN
      and, from 0.5.1, no made-up facts in a fix. Its form and its pointer are
      held by `tools/check_skill.py`
- [ ] `gh skill install` straight from GitHub. GitHub CLI 2.108.0 does not
      find a skill at the root of a repository; a copy under `skills/` would
      be a second PROMPT.md to keep in step, so any such copy has to be
      generated from a release, not kept by hand
- [ ] A whole review started by name from an installed copy, in Claude Code
      and in one other client

### v1.0 — Calibration Validated
- [ ] Framework applied to 3+ independent codebases (currently: 2)
- [ ] Calibration validated across 2+ independent reviewers
- [ ] Deterministic lenses produce identical results regardless of runner

## Design Principle

> **Three kinds of reviewer: tools, agents, humans.**
>
> **Tools** run deterministic checks — dead code, security, duplication.
> They execute the same way every time.
>
> **AI agents** apply judgment — naming, boundaries, simplification.
> They reason, challenge, and collaborate. They are not tools.
>
> **Humans** set the Compass. They decide what matters, what to fix,
> and what to ship. Governors are always human-set.
