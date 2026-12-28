# Instructions for Coding Agents

Two reasons an agent is in this repo. Find yours.

## Running a Diffract review

Read [PROMPT.md](PROMPT.md) and follow it exactly. It is self-contained:
governors, lenses, verdicts, severity, and every counting term are defined
there and nowhere else. Do not improvise the process from this file or from
the README — they describe the instrument; PROMPT.md *is* the instrument.

- PROMPT.md's PLAN checkpoint and its one-shot tagging rules apply to
  autonomous agents too — being an agent does not exempt you from them.
- Repo-level configuration, if present, lives in `diffract.yaml`
  (see [examples/diffract.yaml](examples/diffract.yaml)).
- [SKILL.md](SKILL.md) is this same pointer for clients that load the
  repository as an agent skill.

## Working on this repo

House rules, learned from shipped defects. Each rule points at its source
of truth — never restate a definition here or anywhere else.

1. **Counting terms are defined in PROMPT.md only** (`raised`, `survived`,
   `fixed`, `Major`/`Minor`). Other files reference them. Release 0.2.3
   shipped because two files defined `survived` differently.
2. **Changing PROMPT.md stales every measured reviewer tier**
   ([docs/calibration.md](docs/calibration.md)). Batch instrument changes
   into one release; never edit PROMPT.md casually.
3. **A PR that touches PROMPT.md's templates re-diffs `examples/` in the
   same PR** — checklist in [CONTRIBUTING.md](CONTRIBUTING.md).
4. **The version string is set in three places** — the README badge, the
   PROMPT.md header and the newest numbered CHANGELOG entry — and repeated
   three times in `examples/web-service.md`. Change them together; a release
   once shipped with the first two disagreeing. `check.py` compares the first
   three and not the example. SKILL.md carries none.
5. **CHANGELOG.md is narrative** — prose explaining why, not bullet-only
   lists. Match the existing entries.
6. **In any review output, `## FINDINGS INDEX` is authoritative** — every
   count stated elsewhere is derived by counting the rows of its table. The
   block below the table repeats them and has to agree. The rule and
   the counting definitions live in PROMPT.md.
7. **Attribute honestly.** No component of Diffract is original; new ideas
   enter with their sources named in README's References table. Overclaiming
   is this repo's cardinal sin — its research docs publish its failures.
8. **SKILL.md defines nothing of the protocol, with two exceptions, both
   stricter.** In a chat it makes the agent wait at PLAN until the person
   answers, where PROMPT.md lets a run go on when no answer comes. And at LEARN
   it leaves a fix open when the fix needs a fact that nobody has given, where
   PROMPT.md says to apply all fixes. For the rest it says when
   to load Diffract, tells the agent to read PROMPT.md, and advises on running
   it in an agent: what to tell the person first, who should read, and how to
   run the scripts. Any other rule or definition of the review goes in
   PROMPT.md. `tools/check_skill.py` holds the pointer; a restated rule is
   caught by reading.
