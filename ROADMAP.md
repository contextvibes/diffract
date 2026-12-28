# Roadmap

## Vision

Diffract's 10 lenses start as human/AI judgment. Over time, the deterministic
parts should be offloaded to tools — freeing the reviewer to focus on what
only judgment can assess.

## Automation Potential

The tools that cover each lens's deterministic part, and what judgment adds
on top, are mapped once, in [`docs/lenses.md`](docs/lenses.md#automation-tools-first)
("Automation: Tools First"). This file does not restate that mapping.

## Open

As of 0.7.0. The order within a group is not a priority, and no item has a version
or a date.

### Calibration

- [ ] **A reference set with defects of graded difficulty.** It is needed to assign
      reviewer tiers on demand (`docs/calibration.md`) and to fill tiers 2 and 3,
      which RQ3 defined and left empty. `calibration/` holds two documents with
      planted defects, four in one and ten in the other. Only the model
      that planted the second set rated its difficulty, and that set was too easy: in
      [RQ6](docs/research/rq6-calibration-run-0.6.0.md) every run found at least nine
      of the ten
- [ ] **Decide on the nearest-miss quote,** a pilot in calibration runs only: adopt it
      or drop it (`calibration/README.md`)
- [ ] **Automated calibration:** a second reviewer with fresh context, started by the
      agent
- [ ] **A signal for the kind of Major,** next to the count in the done-rule. The 0.2.4
      self-reviews went from contradictions between files to gaps at the margins, and
      a count cannot show that. It needs a defined class for each Major first, and
      would change `PROMPT.md` (from #29)

### The instrument and its checks

- [ ] **An executable way to split a large review** (mechanism 10). It needs a trigger,
      a precedence rule over kinds of boundary, a hand-off with fresh context, and a
      procedure to remove duplicates at CHECK. One draft was rejected in review on all
      four
- [ ] **A check that README and `PROMPT.md` explain the verdicts and the done-rule the
      same way.** The words themselves are checked since 0.5.0: verdicts, severities,
      Confidence values, tags and config values (#39, #51). A paraphrase that says
      something else is still found only by a reader
- [ ] **Findings in a standard format** such as SARIF, or in a file apart from the
      review. Since 0.6.0 a review carries its Findings Index as JSON in a form of its
      own (#43). The rest of a review is still read as Markdown

### More kinds of work to review

- [ ] **Guidance for API specs and schemas.** `PROMPT.md` covers documents, designs and
      processes in general, with no guidance of their own for these two
- [ ] **More example reviews,** in other languages and architectures. `examples/` has
      one of a web service and one of a specification

### Tools and installing

- [ ] **`gh skill install` straight from GitHub.** GitHub CLI 2.108.0 does not find a
      skill at the root of a repository. A copy in a folder of its own would be a
      second `PROMPT.md` to keep in step, so it has to be generated from a release, not
      kept by hand
- [ ] **A whole review started by name from an installed copy, in a second client.** In
      Claude Code on macOS it was done a few times, each time by an agent
- [ ] **A first review by a person who does not know Diffract.** So far only an agent has
      played that part
- [ ] **A shorter report.** The summary in the chat is easy to follow. The file is long
      and full of terms that only `PROMPT.md` explains
- [ ] **Claude Code adapter** (`.claude/CLAUDE.md`), for setups where `CLAUDE.md`
      shadows `AGENTS.md`
- [ ] **Cursor adapter** (`.cursor/rules/diffract.md`)
- [ ] **Output of common linters and scanners as Diffract findings.** The example rules
      per lens in `docs/lenses.md` are the basis: each check of a tool belongs to the
      lens whose rule it enforces
- [ ] **IDE extension** that shows findings in the text, with the lens icons
- [ ] **A PLAN drafted from the project** (language, CI config)

## v1.0 — Calibration Validated

- [ ] Applied to 3 or more independent codebases. One is on record here: the web
      service in `examples/`
- [ ] Calibration validated across 2 or more independent reviewers. The run on 0.6.0,
      [RQ6](docs/research/rq6-calibration-run-0.6.0.md), did not reach it: by the rule
      in `docs/calibration.md`, its two reviewers are not a calibrated pair
- [ ] Deterministic lenses produce identical results regardless of runner

## Done

| Since | What |
|---|---|
| 0.2.0 | Calibration test across 4 models, 10 runs on one document ([RQ3](docs/research/rq3-calibration-reproducibility.md)) |
| 0.2.4 | `AGENTS.md`, the file most coding agents read on arrival |
| 0.3.0 | Confidence as probabilities that can be scored afterwards (Brier), with a worked example in `docs/calibration.md` |
| 0.3.0 | Low-Confidence findings are weighed against competing explanations before the verdict |
| 0.3.0 | The done-rule counts Majors only (#29) |
| 0.3.0 | A CI check of links, anchors, fences, version numbers and the lens table |
| 0.4.0 | `check_review.py` and `render_scorecard.py` check some anti-dishonesty mechanisms from outside; `docs/anti-dishonesty.md` says which |
| 0.4.0 | Planted defects in a frozen document, to measure what a review misses. It is a separate procedure, not a step within a review (#24) |
| 0.5.0 | Installable as an Agent Skill, by the root `SKILL.md` |
| 0.7.0 | First calibration run graded blind by models from other vendors: nine reviews, with defects planted by a model instead of the maintainer ([RQ6](docs/research/rq6-calibration-run-0.6.0.md)) |

## Dropped

- **Antigravity skill driver.** Never shipped. The root `SKILL.md` took its place.
- **Wrapper scripts for the tools of each lens.** Those tools are run directly;
  `docs/lenses.md` says which tool belongs to which lens.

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
