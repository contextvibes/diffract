---
name: diffract
description: Run a Diffract review, a structured review of code, a document, a design or a process in which every finding cites its evidence and is vetted against a goal set beforehand. Use when the person asks for Diffract by name, as in "run a Diffract review on this plan", "diffract docs/api.md" or "/diffract". Not for a review request that does not name Diffract, and not for questions about Diffract itself.
license: MIT
---

# Diffract

This file points at the review protocol, [PROMPT.md](PROMPT.md) in the same
folder, and adds advice on running it in an agent. It defines nothing of the
protocol. Where the two seem to disagree, `PROMPT.md` is right, with two
exceptions, both stricter: the wait in step 3 and the open question in step 4.

## Run the review

1. **Read `PROMPT.md` from its first line to its last, before anything else.**
   Take the copy beside this file, not a file of that name in the project under
   review. It is about a thousand lines, and many tools return only part of a
   file that long: read on until you have seen the end of its last section,
   [Machine-Readable Specification](PROMPT.md#machine-readable-specification).
   If the file is not there, stop and say so. Do not review from memory.
2. **Follow it exactly,** as if the person had pasted it into this conversation
   with their request. The artifact is what they named or pasted. If they named
   nothing, see whether the project's `diffract.yaml` does, and otherwise ask.
   If they named something that is not a file, such as "our release process",
   find the files that describe it, or ask for a text if there are none.
3. **At PLAN, send the governors and end your turn. Until the person answers,
   review nothing and change nothing,** also when the request seems clear: "fix
   what you find" agrees to no goal. In the same message say which files you
   will review, which of the project's own commands you want to run, such as its
   tests, whether you will change files, and who does the review if they
   were written or discussed in this conversation: you, or a fresh reader
   (below). The person may know the command and not the protocol. `PROMPT.md`
   lets a run go on when nobody can answer, as in a scheduled job. In a chat
   somebody can: wait for the answer, however long it takes. `PROMPT.md` also
   lets a run go on when a person in a chat does not answer. Do not use that
   here: on this one point this file is right.
4. **At LEARN, never make up a fact to complete a fix.** Some fixes need
   something that neither the artifact nor its project says, such as which of
   two numbers is right, who does a task, or how people are told. Leave that
   part of the text as it is and ask the person, also when you could name a
   likely answer. The finding keeps its verdict, is not counted in `Fixes
   applied`, and goes in the Gap Analysis with the question. `PROMPT.md` says
   to apply all fixes: on this point too, this file is right.
5. If the conversation is summarized before the review is done, read
   `PROMPT.md` again before you go on.

## Prefer a fresh reader

Where aviation requires an inspection, the mechanic who did the work may not
sign it off. In the same spirit, if the artifact was written or discussed in
this conversation and you can start a separate agent, have that agent do the
review:

1. Agree the governors with the person here. If nobody is there to agree, tell
   the agent so and let it set them.
2. Give the agent the following and nothing else from this conversation:
   - that it is the fresh reader: it reads `SKILL.md` and `PROMPT.md` in this
     folder in full, follows them to the end, fixes included unless the person
     wants a review only, and starts no agent of its own
   - the path of this folder, the artifact, and a place to write the review
   - the person's request in their own words, with every limit in it, such as
     "review only"
   - what PLAN settled: the governors and the words that agreed to them, or that
     nobody was there to agree; the commands of the project that the person said
     yes to; the results of the entry checks, and any failure
     the person waived
3. If it cannot run the two scripts below, run them here on its review. If it
   cannot edit files, its review lists the fixes. Apply them here if the person
   agreed to changes, and say that the review describes the text before them.

If you do not start one, tell the person why, and say in the review's Reviewer
row whether the reviewer wrote the artifact.

This is advice. Its effect on a review has not been measured, and this file
cannot limit what a reader sees.

## Check the review by script

Two scripts in this folder check the finished review. They need Python 3 and
nothing else.

```bash
python3 -X utf8 <this folder>/scripts/render_scorecard.py REVIEW.md --write --index-block
python3 -X utf8 <this folder>/scripts/check_review.py REVIEW.md --artifact COPY
```

- **Copy the artifact before each cycle,** pasted text included, because
  applying fixes changes the text the review quotes. Keep its folders and name:
  `docs/plan.md` becomes `cycle-1/docs/plan.md`. The script compares the path in
  a citation with the end of the copy's path, so `docs/plan.md:7` finds it. When
  two cycles are quoted, cite `cycle-1/docs/plan.md:7` or
  `cycle-2/docs/plan.md:7`.
- Give `--artifact` once for each copied file that the review cites. It takes a
  file, not a folder.
- Save the review as a file. Keep it and the copies in a new folder for each
  review, outside what is reviewed, and tell the person where they are.
- `render_scorecard.py` exits 1 when it corrected a count or wrote the index
  block, and 2 when it refused to. It says which.
- For each `FAIL` or `NOTE` line of `check_review.py`, go back to the artifact.
  What a `NOTE` names may be right. Where the review is wrong, correct it and run
  both scripts again. After correcting the table of the Findings Index, first
  delete the old block below it: the first script then writes it again, and
  does not change one that is there. Never change a finding or a quote only to
  make a script pass. Show the person each line that remains, with your reason.
- If you cannot run scripts, tell the person that the review has not been
  checked, and give them the two commands.

A pass covers what the script lists in its output: the form of the review and
its quotes. It does not show that a finding is right or that nothing was
missed. This skill guides an agent and guarantees nothing. A review does not
replace tests or a person's judgment.
