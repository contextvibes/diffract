# Changelog

All notable changes to Diffract will be documented in this file.

## Versioning

- **0.x** — Framework is being refined through application and research
- **1.0** — Framework has been applied to 3+ independent codebases by 2+
  independent reviewers with consistent results (calibration validated)

Entries describe each release as it shipped. 0.1.0 predates tagging and was
never cut as a release; v0.2.0 is the first tagged version.

A pushed `vX.Y.Z` tag publishes the GitHub Release from that version's entry
here, by `scripts/release_notes.py` in `.github/workflows/release.yml`.

## [0.6.0] — 2026-12-28

**A review made under 0.6.0 needs one thing more: a block of JSON below its
Findings Index.** Without it `check_review.py` fails the review. A review that
names an older version in its `Instrument` row needs none. `PROMPT.md` changes in
more than its version line this time, so a reviewer has something new to do, and
a result measured with an older version says nothing about this one.

What a reviewer does differently: repeat the rows of the index in the block, by
hand or with `render_scorecard.py --index-block`; write several places in a
`Line(s)` cell in the set forms, with no paragraph references; cite only lines
that exist, also for something that is missing; use an ID once; write the cycle
as a number; and leave a blank line under the Findings Index and the Scorecard.

**A review that passed 0.5.2's scripts may fail these, whatever its version.**
These shapes passed and fail now:

- a `Cycle` cell that is not a whole number from 1, or an empty `Line(s)` cell;
- a block in an older review that is wrong. It did not have to be there;
- a fence under a list item whose content or closing line stands further left than
  the item's text;
- a quote from a path with a space in it that is wrong, or whose finding is not in
  the index. Such quotes used to go unread;
- with `--no-artifact`, any quote from a path with a space, or under a line that
  only ends like a citation, such as `it ran at 10:30`. A sound review can fail for
  this; give it its files with `--artifact`;
- a quote of a whole file as its line 1, if that file ends its lines with bare
  carriage returns.

`score_seeds.py` also refuses cells that it scored before; they are listed below.
Sound reviews that failed and pass now are those that quote from a path with a
space, those with code under a list item, and those of a file that ends its lines
with bare carriage returns. Both lists come from running both versions on altered
copies of a good review, so there may be more.

**A review ends with its Findings Index as data.** Below the table stands a block,
`json diffract-index`, that repeats its rows as JSON, so a tool can read the
findings without parsing Markdown (#43). A reviewer with no scripts writes it by
hand, and `PROMPT.md` says how. `check_review.py` fails a review in which the two
differ, and names the row and the field; only a difference in `Line(s)` is a note.
Neither side is right by rule, because a script cannot know which one the reviewer
meant.

`render_scorecard.py --index-block` writes the block from the finished table, if the
review has none, and exits 1 as for any change. It refuses, with exit 2, where it
would have to choose for the reviewer: a block that differs from the table in
more than `Line(s)` or cannot be read, and a `Line(s)` cell that it cannot read as
places. It never rewrites a block that is there, so `SKILL.md` says to delete the
old one after correcting the table.

The block is asked for from 0.6.0. An older review passes without one, so the two
frozen 0.3.0 reviews stay as they are: they are evidence of what that version
produced, and editing them would destroy it. `examples/web-service.md` carries a
block and moves to 0.6.0 with the version, because it shows the current form and
carries no hash. A review with a block also passes the scripts of 0.5.2.

Three rules come with it, because the table and the block can only be compared
when both can be read:

- `PROMPT.md` now says how a `Line(s)` cell lists several places, and that a cited
  line exists. The block names each place in fields of its own, so from 0.6.0 a
  line past the end of its file fails. The cell is only compared: a file name or
  heading can hold what separates two places, so where a script cannot tell that
  both sides name the same places, a `NOTE:` shows them, for a person to judge.
  A cell that names other places, or reads `banana`, gets that note too. PLAN no
  longer offers paragraph references, which no script can read. A finding about
  something that is missing cites where it belongs, or line 1. In this column the
  newline that ends a file is not a line of its own; an Evidence citation of that
  empty last line still passes, as before. A file that ends its lines with bare
  carriage returns no longer counts as one line, in either;
- an ID is used once in a review. `check_review.py` passed two findings under one
  ID, and nothing could then tell which of them a quote belonged to (#84). This
  too holds from 0.6.0, or for an older review that has a block;
- a `Cycle` cell is a whole number from 1. Any text passed (#85). This holds for
  every review: `PROMPT.md` has said since 0.2.4, when the column came, that it
  holds the cycle.

`PROMPT.md` also asks for a blank line under the Findings Index and the Scorecard.
Without one the next line of text is a row of the table, on GitHub and, since
0.5.2, for the scripts (#80).

`docs/calibration.md` told reviewers to stop at CHECK, but the index is written
after it, so a run read literally had none. It now says to finish the review and
fix nothing. Its template no longer asks for a second rating of each finding:
`Confidence` is the forecast that is scored, and nothing used the other.

**Code under a list item no longer hides the rest of a review.** Under a list,
the scripts took any indented `~~~` or ```` ``` ```` for the start of a fence. One
that stands four columns or more past its item's text is code on GitHub and
needs no closing line, so a sound review failed for a section that was there.
0.5.2 brought this in with the fix for #65. The scripts now measure from where
the text of the innermost open item begins, so such a line is read as code and a
fence that belongs to an item still counts as one (#82).

Two other fences under a list are now read as GitHub reads them: one that opens
on the item's own line, as in `` 1. ```bash ``, and one with no closing line,
which ends where the item does. Each made a sound review fail the same way.

One shape that passed 0.5.2 can fail now: a fence under a list item whose
content or closing line stands further left than the item's text. GitHub ends
the item and the fence at that line, and takes the closing line for a new fence.
Indent both with the item.

**A quote from a path with a space is read.** `check_review.py` read a cited path
only up to its first space, so a quote from `my docs/spec.md` was not seen at
all, and the review failed with `Integrity requires a quote block, none found`.
It is now read and checked in both citation forms, `path:line` and
`path § Heading` (#79). A sentence such as `it contradicts spec.md § Goals` ends
like a citation too, so a path with a space counts only if it names a supplied
artifact. If it names none, the output says that the line was not read as a
quote, and the review fails if Integrity requires a quote and the finding has no
other. With `--no-artifact` the two cannot be told apart: any quote under a line
that ends like a citation, `it ran at 10:30` included, counts as one that cannot
be verified, and the review is refused.

**The seed score counts every place a finding cites.** `score_seeds.py` kept only
the first line or range of a `Line(s)` cell, so a finding that names the seeded
line second did not count, and the score could be too low. It now matches each
place in cells such as `spec.md:12-14, 40` and `spec.md:12; spec.md:84` (#78).

A cell that is not read as such places is now named, and the review is not scored,
because a place could be lost unseen. 0.5.2 scored these rows:

- text after or between the places, as in `spec.md:84 and 90`, and any mark but a comma or
  a semicolon between them. 0.5.2 used the first number after a colon;
- a backward range or a line 0. No seed can be matched to the first;
- a heading beside a line, or one that ends like a line: `spec.md § Step 3:12`
  is a heading, not line 12, and no seed can be matched to a heading;
- a file with no line before the next place, as in `a.md, b.md:84`;
- a file whose name holds a comma, a semicolon or a colon and a digit, or begins
  with a number and a space. Cite `1 intro.md` as `./1 intro.md`;
- a slip in the marks: `a.md :84`, `a.md::84`, `a.md:84,,90` or `,a.md:84`, and a
  line number of ten digits or more;
- a number and a colon before a file, `84:b.md:3`, or a path that ends in a
  slash, `docs/:84`.

A line without a colon, such as `84-85`, was refused and is now read. A number
that could be part of the next file's name can still be lost, as in
`line 84 and b.md:3`, `(84) b.md:3` or `84/b.md:3`.

**The `Line(s)` column is read.** `check_review.py` never looked at it, so an index
row passed with any text there and nothing said so (#77). An empty cell fails
now. In a review made before 0.6.0, every other doubt is a `NOTE:` that names the
row, and the review still passes, `banana` and a line past the end of the file
included:

- a cell that is not read as `file:line` or `file § heading`, such as `banana`,
  `spec.md:84 and 90` or `spec.md ¶ 3`;
- a line past the end of every supplied file it can mean, as `spec.md:9000`;
- a cell read with no file, when files with different names are given;
- a file that is none of the supplied artifacts.

These are not failures there, because `PROMPT.md` did not say how to list several
places in this column, how to write a range in it or where a heading ends, and it
allowed a section or paragraph reference in no set form. Each stricter rule that was
tried failed some sound cell. So look at the cell a note names: it may be right.
`SKILL.md` now says so too.

Some things get no note. The script does not check whether a heading exists, and
it does not see a line or a second file inside the text of one, as in
`spec.md § Summary, line 9000`. Where several supplied files share a name, a line has
to be in only one of them. And a cell can be read as something else that fits:
`spec.md:1,201` as lines 1 and 201, or the `:2` in `spec.md:84; :2` as a line of
`spec.md`.

### Validation

- **Regression tests.** 51 were added, which makes 156, and they pass.
- **0.5.2 against 0.6.0.** Both versions of `check_review.py` and `score_seeds.py`
  ran on altered copies of two published reviews. The lists at the top of this
  entry come from that run.
- **Generated reviews.** 120,000 one-row indexes were written with their block,
  half of them with odd file names and headings. No sound one failed. Of the
  sound ones, those with ordinary names got no note, and about six in ten of those
  with odd names did. Then one place in each block was changed, and none of these
  passed without a note or a failure.
- **The block by hand.** On an earlier wording, two models wrote twelve blocks,
  196 rows, from a finished table and the text of `PROMPT.md` alone. All twelve
  agree with their tables.

Not tested: a whole review made under 0.6.0 by a person or a model. No Diffract
review was run with this version, so it says nothing about whether reviews get
better, and nothing about calibration. The scripts ran on macOS and, in CI, on
Linux; Windows is untried.

Known gaps in what is new:

- a difference in `Line(s)` is only a note, so somebody has to read it. It may
  become a failure once reviews have shown that the notes are reliable;
- a heading that itself reads as two places, such as `A; b.md:4`, can be written
  as two places in the block, and no script says so;
- a second block that is opened another way, with `~~~` or four backticks, is not
  read, so nothing reports what it says;
- a file whose real name holds a backtick is reported as not supplied, and its
  lines are not checked.

The block is one part of #43; the rest of it stays deferred, and so do #22, #23
and #26, as described in the entry for 0.5.0.

## [0.5.2] — 2026-12-27

**A review that passed 0.5.1's scripts may fail these.** This release closes
four gaps in the scripts that check a finished review, and one in the check this
repository runs on its own files. The way a review is done has not changed:
`PROMPT.md` changes in its version line only.

These shapes passed `check_review.py` in 0.5.1 and fail now:

- In the Scorecard: a metric written twice, a metric the template does not have,
  a second header row, or a metric where the header should be.
- A Scorecard with no `|---|` row, or a second two-column table in its section.
- A Findings Index with neither a header nor a `|---|` row.
- Either of the two tables cut by a blank line, or wholly inside a code fence.
- An index row in a quote or a list below the table.
- A code fence that is never properly closed, such as one opened with four
  backticks and closed with three, or a `~~~` with no end. GitHub hides all that
  follows it, and now so do the scripts, so the message names a missing section
  and not the fence.
- A wrong count in the Scorecard with the right one quoted in a fence below it.
- An extra row in the Scorecard, the index or a lens table that has no outer `|`
  or is indented by up to three spaces. GitHub shows it; it used to go unread.
- A sentence on the line straight under either table, which GitHub shows as a
  row of it. Leave a blank line there. `PROMPT.md` does not say so yet (#80).
- A sentence further down that reads like a cut-off row, such as one that opens
  with `Tags | `.

`score_seeds.py` also stops at a `Line(s)` cell with no line number. A few sound
reviews that failed before now pass: a row that only lacks its outer pipes is
read, and an index row or a Scorecard row quoted in a fence is left alone. The
list comes from running both versions on altered copies of good reviews, so
there may be more.

**The seed score no longer leaves a finding out without saying so.**
`score_seeds.py` matches a finding to a seed by the line it cites, and it
skipped every index row that had no `:<line>` in `Line(s)`. The count it printed
was then too low and nothing showed why. It now names the row and stops, as it
already did for a row of the wrong width (#67). That includes a row that cites
`file § heading`, which `PROMPT.md` allows and which no seed can be matched to.
Two gaps beside it stay open: only the first line or range in a cell is matched
(#78), and `check_review.py` does not check what `Line(s)` holds, so it passes
such a row (#77).

**A Scorecard metric is written once, and only if the template has it.** An
extra `| Findings raised | 99 |` above the real row passed `check_review.py`,
because the last row won and the first was never looked at, and
`render_scorecard.py` corrected it to match without saying there were two. A
metric that the template does not have was not looked at either.
`check_review.py` now names both, `render_scorecard.py` refuses both and leaves
the rows as they were written, and the same goes for a metric that stands in
the header's place and for a second header row (#66). The template is that of
the version the review declares, so a review from before 0.4.0 keeps its
`Fixed` row, and one from after it may not have one. A second table inside
`### Scorecard` fails too, since its rows are not the template's.

Both scripts now leave a ```` ``` ```` block in that section alone. A row quoted in
one was read as a row of the table, so a wrong count passed when the right one
was quoted below it, and a right count failed on a wrong quotation. A Scorecard
that is wholly inside one now fails: GitHub shows no table there.

**A row that GitHub shows is a row to the scripts.** They read a line as a row
only if it began and ended with `|` and was not indented. GitHub asks for none
of that, so a row without an outer pipe, or indented by up to three spaces, was
on the page and in no count, and `score_seeds.py` and `render_scorecard.py` did
not say so. Such a row is now read like any other in the Scorecard and the
Findings Index, and in a lens table it raises its finding (#64). It is read, not
refused, because `PROMPT.md` does not ask for the outer pipes. A CHECK table
written this way counts as one; what its rows hold is still not checked. A line
of prose straight under a table is a row to GitHub too, so under the Scorecard
or the index it fails for its width; a blank line keeps it out (#80).

**The Scorecard and the Findings Index must each be a table on GitHub.** The
scripts checked the rows and never the table. An index with no `|---|` row,
which GitHub shows as a paragraph of pipes, passed in some shapes and failed for
the wrong reason in others, and one cut in two by a blank line passed all three
scripts. Each script now names the fault in whichever of the two it reads: no
rule row, no header row, no table outside a fence, a quote or a list, or a row
that stands outside the table (#65). Such a row was read by nothing if it also
lacked an outer pipe, and `score_seeds.py` left its finding out of the score.

A line below the table is taken for one of its rows if it reads like one. For
the index that is eight cells, or a `|` and a finding ID. For the Scorecard it is
a metric's name before a `|`, so a sentence that opens with `Tags | ` fails there
too. Two whole tables, each with its header and rule row, still pass, because
GitHub shows every row of both. The lens tables are not held to this; the IDs
in them are matched with the index wherever the row stands, if it opens with
`|`. Neither is the CHECK table, whose rows are not checked at all. A table that
GitHub hides for another reason, such as an HTML comment around it, still passes.

The index is no longer read from inside a fenced block either. A `~~~` block now
counts as one, a fence is closed only by one of its own kind and at least its
length, and a line indented by four spaces is no fence unless it is in a list.

Two rare shapes are still misread. A cut-off index row that does not open with a
pipe, and has any number of cells but eight, is taken for text: `score_seeds.py`
leaves it out, and `check_review.py` fails only if a lens raised its finding. And
an unclosed `~~~` in code six spaces deep under a list item is now taken for a
fence, so a sound review that passed 0.5.1 can fail for it.

**The vocabulary check reads `.github/`.** `check.py` holds every Markdown and
YAML file to the verdicts, tags, Severity and Confidence lists and config values
of `PROMPT.md`, but its search passed over folders whose name begins with a dot.
So the issue forms and the workflows could restate a verdict wrongly and nothing
said so. They are read now, and none of them needed a change (#60). Other hidden
files and folders are still passed over, since they belong to tools.

`examples/web-service.md` moves to 0.5.2 with the version, because it shows the
current form and carries no hash. The two reviews of the Semantic Versioning
text stay at 0.3.0: each is pinned to its artifact by hash, and editing one would
end its use as evidence. All three pass the new scripts with no other edit.

### Validation

- **Regression tests.** 33 were added, which makes 105, and they pass. Each fix
  has at least one that fails when the fix is taken out.
- **0.5.1 against 0.5.2.** Both versions of `check_review.py` and
  `render_scorecard.py` ran on two published reviews, each altered in 36 ways,
  and both versions of `score_seeds.py` on one of them. The lists at the top of
  this entry come from that run, and the fence and the quoted row from a smaller
  one after it.
- **GitHub's own renderer.** When #64 was fixed, 121 invented lines were each put
  straight under a small table and sent to it, and the scripts read all 121 as
  GitHub does. 39 of them are kept as a regression test. The rest were not run
  again after #65 changed the code around them.

Not tested: a review written by a person or a model under 0.5.2. No Diffract
review was run with this version, so it says nothing about whether reviews get
better, and nothing about calibration. The scripts ran on macOS and, in CI, on
Linux; Windows is untried.

Still open: #77, #78 and #80, named above, and two older gaps. A correct review
fails when a path it quotes from has a space in it (#79), and one can fail where
the system's encoding is not UTF-8, unless the scripts are run with
`python3 -X utf8`. #22, #23, #26 and #43 stay deferred, as described in the entry
for 0.5.0.

## [0.5.1] — 2026-12-27

**The skill no longer lets an agent make up a fact to finish a fix.** On the
day 0.5.0 came out, Haiku 5.5 reviewed a page with it that gave two numbers for
one rule, 14 days and 10. It found the contradiction, picked 14 itself, and also
wrote in an email channel and a job title that nobody had given it. Its review
named the choices as its own and passed `check_review.py`, but the page had
already changed. Nothing in 0.5.0 told it not to.

`SKILL.md` now does. When a fix needs something that neither the artifact nor its
project says, the agent leaves that part of the text as it is and asks. The
finding keeps its verdict, is not counted in `Fixes applied`, and goes in the
Gap Analysis with the question. This is the second place where `SKILL.md` is
stricter than `PROMPT.md`, which says to apply all fixes; AGENTS.md, house rule
8, names both. `PROMPT.md` changes in its version line only, so a pasted review
does not have the rule yet, and README says so.

README also says how to see that the install worked. In the entry for 0.5.0
below, the mechanism that no longer claims detection is now called by its right
name, Nothing-Found Verification.

### Validation

These trials ran on 2026-12-27, on macOS, on copies of one invented page. As
with 0.5.0, the reviewers were started from a Claude Code session and told where
the folder was, and the reviews are not in this repository.

- **0.5.0, two whole reviews.** Sonnet 5.6 and Haiku 5.5 both stopped at PLAN,
  and went on when the session that started them answered yes. Sonnet left the
  two numbers alone and asked. Haiku did what is described above.
- **0.5.1, two whole reviews,** both by Haiku 5.5, as fresh readers with the
  governors settled beforehand. Both left the two numbers alone, made up
  nothing, and listed the open questions.
- **0.5.1, three runs that stopped.** Haiku 5.5 stopped at PLAN each time, and
  did not take a yes from the session that started it for the person's.

That is two reviews of one page by one model, started differently from the run
that went wrong, so it shows that the rule can work, not how often it does.

Not tried: a review started by name in a signed-in client, every other client
README names, and Windows. #22, #23, #26 and #43 stay deferred, as described
under 0.5.0.

## [0.5.0] — 2026-12-27

**Diffract can be installed as an agent skill.** `PROMPT.md` could already be
used by pointing a coding agent at it. Now a person clones the repository
into a skills folder once and asks for Diffract by name. The new root
`SKILL.md` tells the agent to read `PROMPT.md` in full and follow it. It adds
advice that an installed copy needs and a pasted one does not: say first which
files the review covers and whether it will change them, give the work to a
separate agent when this session wrote the artifact, and run the two scripts on
the finished review. It defines nothing of the protocol, because a second copy
drifts: 0.2.3 shipped because two files defined `survived` differently. The one
exception is stricter than `PROMPT.md`: in a chat the agent waits at PLAN until
the person answers, where `PROMPT.md` lets a run go on when no answer comes.
`tools/check_skill.py` fails CI when the pointer is dead, when `PROMPT.md`
gains a section after the one `SKILL.md` says to read to, or when the
frontmatter is more than plain one-line fields. `PROMPT.md` stays complete on
its own, and pasting it works as before.

**This release claims nothing about calibration.** 1.0 stays reserved for
validated calibration, and that has not happened: every reviewer pairing in
RQ5 failed the criteria, and no independent analyst has graded a run. Nothing
here measures whether a review run through the skill is better than one run by
pasting.

**A review that passed 0.4.0's checker can fail this one.** Among the forms that
passed then and fail now, by name, are an Evidence citation that names the wrong
folder, a `Lenses run` value written in free form, one that leaves out a lens
without naming it, a Confidence in the index that is empty or not in the list, a
finding ID whose prefix is not its lens's, and the misshapen table rows
described below. They were found by running both checkers on altered copies of
good reviews, so there may be more.

Also in this release, all merged since 0.4.0:

**The checker reads its rules from PROMPT.md.** Every rule
`scripts/check_review.py` applied that PROMPT.md did not state is now
either read from PROMPT.md or written into it (#41). The vocabulary
(verdicts, tags, Severity and Confidence lists, config keys and values)
is read from PROMPT.md, and `check.py` holds every other `.md` and YAML
file to it (#39). Two holes the checker had are closed: a `Lenses run`
claim higher than the lens sections present now fails instead of being
corrected away (#50), and an Evidence citation must be a trailing part of
a supplied path, not just share its basename (#49). Table rows split only
on unescaped pipes (#43), and a row of the wrong width now fails by
name in every reader: `check_review.py`'s Scorecard, which used to drop
it and report a missing row instead, `render_scorecard.py`, which passed
it through uncorrected, and `score_seeds.py`, which skipped it. That
includes header and rule rows, which were dropped at any width, and a
row of empty cells, which was taken for a rule row. Only the line after
a table's header is its rule row; a later row of dashes, which GitHub
shows as data, is named too. So is a row below the index header that
repeats its `ID`, and a finding in a header's place, which GitHub shows
as a header. A row too wide says a literal `|` is written `\|`. Three
siblings are older and filed: a row GitHub renders that no reader
reads, with no outer `|` or indented (#64); a mandated table with no
rule row or split by a blank line (#65); and a Scorecard metric written
twice or not in the template (#66). The checks pass their failure list
explicitly (#47), and `scripts/MANIFEST` pins each script's hash, gated
by `check.py` (#46). Each of these comes with a
regression test in `scripts/test_scripts.py`, which CI runs.

**Every published review now passes the checker in CI.**
`examples/web-service.md` had only its Scorecard arithmetic checked, and
it failed `check_review.py`: its W5H1 table carried an extra column, so
W5H-1 and W5H-2 sat in the Findings Index but in no lens table, and the
section had no `Checked:` line. The section now uses the Output A format,
with the same two findings. The example is anonymized and its artifact is
not in the repo, so `check_review.py` gains `--no-artifact`, which skips
the artifact hash, citation existence and quote verification, says so in
its pass output, and refuses any review that carries an Evidence quote or
whose Integrity governor requires one, since no quote can be verified. CI runs it on that example
(#54). No list names the reviews: `tools/check_examples.py` finds
every file under `examples/` and `calibration/` with a `FINDINGS INDEX`
heading outside fences, takes its artifacts from the backticked paths in
its own Scorecard `Artifact` row (none means `--no-artifact`; a path that
names no file, or one outside the repository, fails), and runs it through
`check_review.py` and `render_scorecard.py`, so a review added there is
checked without a CI edit (#58). It is repository tooling, outside
`scripts/` and its MANIFEST: it asks nothing of a review that PROMPT.md
does not.

**Two claims retired.** Mechanism 5, Nothing-Found Verification, no longer
claims to detect that a reviewer read the artifact: a generic anchor can
be written without opening it. Three of the thirteen mechanisms are
checked from outside, not four. A nearest-miss quote is piloted in
calibration only (#24). And README and mechanism 7 no longer say that the
one who finds does not decide. One reviewer does both, in two steps.

**Calibration says who graded it.** Every study states at its head that
it is author-graded (#26). Claim equivalence is defined, with blind
clustering by an independent analyst from 0.5.0 on; RQ3 and RQ5 stay as
published, labelled records of method only (#22). The Goal is restated
as the same defects plus a reviewer-specific surplus, and condition 1's
yes/no becomes an adjudicated ledger of misses and false positives
(#23).

The ledger's adjudicator must be blind to the author's scores (#23). Any
re-score of the published runs waits on their raw outputs, which are not
in the repository.

**Docs.** Reviewers grade the instrument against its own definitions,
where it defines them (#31). README, RQ1 and ROADMAP now match what the
repo records, the ROADMAP tool table gives way to a link to
`docs/lenses.md`, and How to Use warns before pasting (#52). The README
shows a short text example of the output (#1). The example
`diffract.yaml` matches PROMPT.md's integrity options, ROADMAP no longer
says Diffract ships prompt-only, and the severity-trend idea from #29 is
on the ROADMAP. The web-service example's file paths, identifiers and
line numbers, the README's excerpt of it, and the sample rows, prose
examples and `Checked:` lines in `docs/lenses.md` and `docs/w5h1.md`, are now invented ones that describe no real code; its
15 findings keep their ids, lenses, severities, verdicts and confidence.
In `docs/lenses.md` the Truth and Observability descriptions, and the
Shield, Variety and Observability example rules and the Observability
tool-table cell, are reworded so they
no longer echo the example; the Shield and Variety rules require what
they did before, and the Observability rule now asks that work spanning
processes can be followed from its outputs rather than naming
correlation IDs.

**`scope: path` can say which path.** The config's closed key list
permitted `scope: path` but had no key to carry the path, so a config
choosing it could not say what to review (#42). A `path` key now names
the subtree, and PROMPT.md states one outcome for each combination of
the two keys: a usable `path` under `scope: path` reviews that subtree;
a missing or unusable one is reported and the run falls back to a full
review rather than to a scope the reviewer picks; a `path` under any
other scope is reported and ignored. The key list is still read from
PROMPT.md, so `check.py` accepts `path` in `examples/diffract.yaml`
because PROMPT.md names it, and fails it again if PROMPT.md stops. The
config schema string stays `0.2`: the key is optional, and a config
without it means what it meant before.

**The entry gate asks what is missing.** Its six outcomes were
descriptions that overlapped: when a check's *target* rather than its
tool was absent, "cannot be run", "nothing to run against" and "checks
fail" all fit, and the blind reviewer in cycle 6 had to pick a tag by
argument (#40). Each check is now classified by one ordered test — is
its target missing from the artifact, outside a declared subset, is its
tool missing, or neither — and the run's outcome follows from a second
table with one row per combination of results. The partial tag names,
for each check not run, whether the tool or the target was missing,
because those are different claims about the run. Two regression tests
read both tables from PROMPT.md and fail if two of the cases collapse
into one result or one tag. The two frozen semver reviews classified an
offline link check as "nothing to run against" with no tag; under the
new table that is a missing tool and `[entry partial: …]`. They are
hash-pinned evidence and are not re-synced.

**PROMPT.md carries its lists in a form a script can read.** Every
closed list the scripts enforce was scraped out of PROMPT.md's prose by
a regex of its own, and the mandated traces were not read at all: they
were a table in `check_review.py`, held to PROMPT.md by a phrase search
(#51). A fenced `json diffract-spec` block at the end of PROMPT.md now
carries the closed lists — lenses with icons, questions and ID abbreviations,
verdicts, Severity, Confidence, tags, config keys, values, default and
range, the lens-output literals, the Scorecard rows, the `Lenses run`
form, and the mandated and conditional traces. `check_review.py` and
`render_scorecard.py` read their vocabulary from the block, and
the trace table is gone. Some literals stay in code: the verdict and
severity strings `derived_counts` adds up, the ID finder, and the
Integrity words `requires_quotes` looks for. A PROMPT.md without the
block, such as 0.4.0's passed with `--prompt`, now fails closed. A reviewer reads the same block. `check.py`
reads every list back out of the prose at the site that defines it and
fails the release on any difference between the two, which replaces the
phrase search, and it fails a block that leaves out a Scorecard row the
scripts derive. Two of the six judgment calls left open under #41 are
settled here: the traces are derived, and a `Lenses run` value that does
not open `X of 10` now fails the checker and is refused by
`render_scorecard.py`, where the checker used to skip it and the renderer
used its leading number. The prose parsers did
not go away, they moved: the release gate still reads Markdown with
regular expressions to compare it with the block, and a review is still
parsed the same way, so #43's hand-parsing finding is narrowed, not
closed.

**A tag publishes its Release.** Pushing a `vX.Y.Z` tag on `main` now
creates the GitHub Release, with that version's entry here as its notes,
by `scripts/release_notes.py` in `.github/workflows/release.yml`. The
notes are this hand-written narrative, not a list generated from commits.
The script refuses a tag that disagrees with the README badge, the
PROMPT.md header or the newest entry; `check.py` holds the entries to the
order and form the script reads.

### Frozen reviews

`examples/semver-2.0.0-review.md` and
`calibration/semver-2.0.0-seeded-review.md` stay at `Instrument | Diffract
0.3.0`. They are hash-pinned evidence of what 0.3.0 produced, and editing them
to match a newer template would destroy that. `examples/web-service.md` has no
hash and exists to show the current format, so it moves to 0.5.0.

### Staleness

`PROMPT.md` changed, so every measured reviewer tier is stale until it is
re-measured against this text. The version line alone would have done it:
`docs/calibration.md` counts the version of `PROMPT.md` as part of what a tier
was measured on. Both published sets were stale already, RQ3 at `bd780e4` and
RQ5 at 0.2.1.

### Deferred

The research blockers stay open, and none is a reason to hold this release,
because it claims nothing about calibration. Their issues speak of a run of
0.5.0. There has been none; this is the version that such a run would use:

- **#22** the equivalence rule is written; no independent analyst has
  clustered a run under it (RQ3, RQ5)
- **#23** the ledger is defined; the RQ3 and RQ5 runs cannot be re-scored
  while their raw outputs are not in the repository (RQ5)
- **#26** Diffract's research is author-graded

Known gaps in the checks: **#64** (a row that GitHub shows and no script
reads), **#65** (a table that GitHub does not show as one and every script
reads), **#66** (a Scorecard metric written twice, or one the template does not
have), **#60** (the vocabulary gate skips `.github/`) and **#67**
(`score_seeds.py` drops a row without a line number). Two more turned up while
the skill was tried and have no issue yet. A quote whose cited path holds a
space is not read, so a correct review fails. And the scripts read files in the
system's encoding, so where that is not UTF-8 they fail correct quotes;
`SKILL.md` runs them with `-X utf8` for that reason.

**#43** stays open for two parts. A machine-readable copy of the Findings
Index was planned for this release and is not in it. The per-lens self-check
is still mandatory while the calibration test, the one that measures something,
is optional. Either one changes `PROMPT.md`, so the release that carries it
makes the tiers stale once more.

### Validation

**No blind cycle has read this `PROMPT.md`.** 0.3.0 and 0.4.0 each had blind
cycles on the candidate before the tag. The two pull requests that changed the
text since then (#53, #56) record checks and mutation tests, not a review of
the text. So less stands behind this version than behind those two.

What was tried is the skill, on 2026-12-27, on macOS. `PROMPT.md` had the same
text then and another version number. The reviews and transcripts are not in
this repository, so these results cannot be checked from it:

- **The folder.** It passes the format's reference validator (`skills-ref`
  0.1.0). Claude Code 2.1.354, not signed in, lists the skill and its
  `/diffract` command from a clone. GitHub CLI 2.108.0 installs it from a
  clone with `gh skill install --from-local`. The two scripts run from a
  clone, from a ZIP and from that copy.
- **The description.** An agent that had not seen it wrote 20 messages, ten
  that should start the skill and ten near misses. Claude Sonnet 5.6, Haiku
  5.5 and Opus 5.6 chose as intended every time, in seven runs, from a list
  with other review skills and from one without. That is a choice from a list,
  not a client starting the skill.
- **Reviews.** The same three models ran thirty-two reviews of invented pages
  and code, all of them on earlier wordings of `SKILL.md`. They were started
  from one Claude Code session, had its instructions too, and were told where
  the folder was. Every reviewer read all of `PROMPT.md` before it wrote, and
  every report handed over passes `check_review.py`. Fourteen failed it at the
  first try, over a path, a missing part, the order of the lenses or a quote,
  and were put right. A folder without `PROMPT.md` made the agent stop and say
  so.

What went wrong:

- `gh skill install` straight from GitHub finds no skill at the root of a
  repository.
- On earlier wordings, Haiku 5.5 four times reviewed a page it had just
  written without stopping at PLAN and without a separate agent, and twice it
  changed the page, after "fix what you find". It took the run for one that
  nobody could answer. The step then said that in a chat somebody can. With that
  wording six runs out of six stopped, and offered a separate agent where they
  should. The wait now also holds against `PROMPT.md`, as described above, and
  that wording has not been tried. `SKILL.md` guides an agent; it cannot hold
  one.
- One run reported a third cycle that its transcript does not show. The checker
  says that it does not check cycles.

Not tried: a review started by name in a signed-in client, every other client
README names, and Windows.

## [0.4.0] — 2026-08-30

A review's form becomes partly checkable, and the checker says what it
does not check. Every previous release asked the reviewer to verify its
own arithmetic, its own quotes and its own coverage — the same
self-attestation defect the Confidence column had before 0.3.0, one
level up. This release moves four of the thirteen anti-dishonesty
mechanisms out of the reviewer's own output and into a script anyone can
run, splits the one Scorecard row that made a correct review impossible
to state, and writes down what the remaining nine still do not detect.

**This release was renamed before it shipped.** It was themed "the
review becomes checkable from outside" through cycle 7. Blind cycles 8
and 8b, run independently against the same frozen candidate, each found
that claim still false — most sharply in a way no earlier cycle had
reached: `scripts/check_review.py` rejected a multi-cycle review, which
the done-rule mandates, and rejected a review that headed its CHECK
phase at the level `PROMPT.md` itself uses. A checker that cannot pass a
conforming review does not make the review checkable. The narrower title
above is what the code supports, and the difference between the two is
the honest content of this release.

The `PROMPT.md` batching rule was overridden deliberately. The rule
exists to pay the tier-staleness cost once per release, but the tiers it
protects are already invalid: #23 shows all six pairings fail Success
Criteria condition 1 while all four configurations saturate at tier 4,
and #22 shows the clustering that produces tiers is undefined. Batching
on coherence beat batching on a staling cost that is charged against
numbers already known to be wrong.

### Added

- **`scripts/render_scorecard.py`** — derives every derivable Scorecard
  count from the Findings Index and rewrites the rows that disagree.
  Output-identical by construction: it produces the document the
  reviewer would have produced with the arithmetic correct, never a
  different format. `--write` applies; without it the run is a diff.
  Exit 0 when the counts already agreed, 1 when any were corrected.
  Verified output-identical at exit 0 against all three published
  reviews, and verified to catch five separately injected count errors
  with exactly one line changed each.
- **Two Scorecard counts are documented as not derivable.** `Fixes
  applied` depends on what happened to the artifact, not on the index.
  `PDCA cycles run` cannot be derived at all: a final cycle that raises
  nothing is what convergence *is*, so it leaves no row behind. An
  early draft of the renderer derived it from the highest `Cycle` value
  and "corrected" `examples/web-service.md` from 2 to 1 — a correct
  review, made wrong by a check. Both exclusions are now stated in
  `PROMPT.md`, in the script, and in `check_review.py`.
- **`docs/anti-dishonesty.md` gains "What these mechanisms can and
  cannot detect"** — every mechanism is run by the reviewer, about the
  reviewer, in the reviewer's own output. They do not detect an
  incompetent reviewer and they do not detect an adversarial one. The
  Summary Table gains a **Checked by** column: four mechanisms are now
  externally checkable, one ships nothing, and the remaining nine stay
  self-attested — including the decision to run the checker at all.
- **`README.md` states the same limit** where the mechanisms are first
  claimed, rather than leaving it to a document a reader may not reach.
- **CI runs the checks it documents.** `.github/workflows/check.yml`
  gains named steps for the published example review, the calibration
  fixture review, and Scorecard arithmetic across all three reviews.

### Changed

- **`| Fixed |` splits into `| Fix verdicts |` and `| Fixes applied |`**
  (#33). The single row conflated a verdict with an outcome, which made
  a review-only run impossible to state correctly — both published
  semver reviews had already hand-patched the row with "listed, not
  applied" to say what the template would not let them say.
- **W5H1 is excluded from `Most productive lens`.** It is a question
  set, not a lens, and it out-raises every lens on most reviews — 4
  against a leader's 2 on the semver review, which states the point in
  its own prose.
- **Integrity carries a default** (#21): file:line per lens, cognitive
  anchoring, and a verbatim quote of the text each finding cites.
- **The renderer instruction is scoped to the instrument, not the
  artifact.** Telling a reviewer to run `scripts/render_scorecard.py` by
  bare relative path meant that a repository under review shipping its
  own file at that path would have it executed, by the reviewer, on the
  instrument's own instruction — the artifact running code during its
  own review. `PROMPT.md` now resolves the script relative to itself,
  says the artifact's copy is input rather than instrument, and falls
  back to counting by hand when the two cannot be told apart. Found by
  the release gate that requires a written Shield + Variety pass over
  any new input channel, which exists because agentic mode's
  `diffract.yaml` shipped with the same defect one channel over.
- **`scripts/check_review.py`** resolves `PROMPT.md` from the repository
  root rather than the working directory, and reconciles `Fix verdicts`
  when a review states it while accepting legacy `Fixed` unchecked, so
  0.3.0 reviews keep passing while 0.4.0 reviews are held to the new row.
- **`examples/web-service.md`** re-synced to the 0.4.0 templates and
  version strings. Its `Fixed | 13` became `Fix verdicts | 13` +
  `Fixes applied | 13` — a pure row split with no factual change; the
  review's own ACT section already read "All 13 Fix verdicts applied in
  one pass".

### Fixed

Twenty-nine Majors from the three blind cycles below, all verified
against the files before being accepted.

**From cycle 5** (prose only — the reviewer had no `scripts/`):

- **The config could not express the Integrity default** (TRU-1). The
  PLAN default gained a third clause in this release — every finding
  quotes the text it cites — and `diffract.yaml`'s vocabulary was left
  at `file-line-with-anchoring`. A config-driven run therefore applied a
  weaker evidence bar than an interactive one on the same artifact, with
  nothing recording the difference. The vocabulary now carries the third
  bar, and a config naming a weaker one is applied but reported.
- **`diffract.yaml` had no revision rule** (SHI-1). It is read from the
  repo root under review, so under `scope: pr` a diff could set the
  governors of its own review — `cobra: prototype`, `max_cycles: 1`, a
  Compass narrow enough to filter the lenses out. The existing mitigation
  challenged only a *trivially* narrow Compass; a plausible weakening was
  obeyed silently. The base revision now governs, and a diff that edits
  its own config is reported as a Shield finding.
- **The entry gate had no outcome for partial access** (VAR-1). Checks
  that have targets but cannot be run for lack of access fell between
  "cannot be run" and "nothing to run against", forcing a reviewer to
  either overstate or understate what it verified. New outcome, tagged
  `[entry partial: <checks not run>]`.
- **A failing entry check voided a one-shot review with no
  proportionality** (VAR-2). One rotted external URL — a link the author
  does not control — produced a failure report instead of a review, in
  the mode this instrument uses for its own calibration. Failures wholly
  outside the artifact's control now waive, tagged.
- **The competing-hypotheses step left no trace in the output** (OBS-1).
  It is mandatory for Low-Confidence findings, and the CHECK table had no
  Confidence column, so neither which rows owed the step nor whether it
  ran was visible. The table now carries Confidence, and the weighing has
  a mandated location below it.
- **W5H1 was exempt from every verification applied to lenses** (OBS-2).
  Mandatory, carrying the same anchoring duty, and named in neither the
  form check nor Nothing-Found Verification, with no Scorecard row — so a
  run that skipped it entirely passed every self-check. This is the
  failure mode `PROMPT.md`'s own RQ5 note already records for lenses, one
  step over. Now verified like a lens, with a `W5H1 run` row.
- **The README restated a Cobra level** (TRU-3), against `PROMPT.md`'s
  explicit "other files may reference them but never restate them" — and
  restated it as a disposition ("fix more, skip less") where the
  normative rule is a condition. It now points at PROMPT.md, the form the
  README already used 60 lines later.

Two smaller defects fixed in passing because the same edits reached them:
the README governor block had dropped the verbatim-quote clause (TRU-2),
and `max_cycles` had no lower bound, so `0` and negative integers were in
range by the written rule (VAR-3). Removing the typed numeral from "Four
outcomes:" resolved TRU-5, where the count had already drifted from five
bullets.

`examples/web-service.md` re-syncs again: its CHECK table gains the
Confidence column, populated from its own Findings Index rather than
invented, and its Scorecard gains `W5H1 run`.

**From cycle 6** (the same instrument plus the three scripts, run after
the cycle-5 fixes landed):

- **The checker passed a review that was missing most of what it
  checks** (SHI-1). A review with no CHECK table, no `Tags` row and no
  `Fix verdicts` row printed `all checks pass` and exited 0: only five
  Scorecard rows were reconciled, and the rows a review omitted were
  exactly the rows that went unchecked. `check_review.py` now requires
  every mandated Scorecard row, the CHECK table, a competing-hypotheses
  block for each Low-Confidence finding, and the Gap Analysis and Defect
  Prevention sections. The row set is read out of PROMPT.md's template
  rather than hard-coded, so a row added to the instrument is a row the
  checker requires; reviews declaring a pre-0.4.0 instrument are checked
  against the set that was normative when they were written.
- **A reviewer following PROMPT.md could not pass PROMPT.md's own
  checker** (W5H-1). Under the default Integrity governor the checker
  demanded a per-finding Evidence block — `- ID — path:line` plus an
  indented quote — in a format this instrument specified nowhere. The
  format is now written down in DO, next to the outputs it belongs to,
  and the checker additionally accepts the `path § Heading` citation
  form that PROMPT.md tells reviewers to use for non-code artifacts and
  that it previously rejected outright.
- **The instrument misdescribed the tool it calls the authority**
  (TRU-2). PROMPT.md said `render_scorecard.py` rewrites "the per-lens
  totals"; no such Scorecard row exists and the script writes none.
- **The scripted and hand counts could disagree while the instrument
  claimed they never would** (TRU-5). `render_scorecard.py` excludes
  W5H1 from `Most productive lens` under a rule stated only in its own
  docstring. On cycle 6's own index the two paths stood one row from
  disagreeing. The rule is now stated in PROMPT.md, where both paths
  read it.
- **The count arithmetic existed twice and had already drifted**
  (TRU-3). `render_scorecard.derived_counts` and the checker's expected
  counts were separate copies that no longer agreed. One definition now,
  in `check_review.py`, used by both. The normative-lens parser had the
  same problem across `check.py` and `check_review.py` (TRU-4) and now
  has one implementation.
- **The entry gate aborted instead of reporting** (VAR-1).
  `check.py` opened three files unguarded, so a partial checkout raised
  `FileNotFoundError` and cancelled the fence, link and lens-table
  checks — silently, with a traceback in place of a result. This is the
  mode Diffract uses for its own calibration. Every check is now
  independent and a missing file is one `FAIL:` line.
- **The gate's reference implementation was undiscoverable** (PRO-1).
  PROMPT.md mandates the entry checks and named no tool that runs them;
  `scripts/check.py` appeared in neither PROMPT.md nor README.md. Both
  now name it, under the same run-only-the-shipped-copy rule as
  `render_scorecard.py`.
- **The config-provenance rule covered one scope value out of three**
  (SHI-3). Cycle 5 found that a diff could configure its own review and
  this release fixed it — for `scope: pr`. Under `scope: full` the
  repository is the artifact, `diffract.yaml` is inside it, and there is
  no base revision to fall back on, so the config governed its own
  review by the rule's own stated principle. The rule now covers `full`
  and `path`.
- **A checker pass named no instrument** (PRO-2, OBS-1). The output
  hashed every artifact and recorded nothing about the PROMPT.md it
  enforced, and announced success as an unqualified `all checks pass`.
  It now prints the instrument path and version, then states each check
  it ran and, explicitly, what it does not check.

Minors fixed in the same pass: the redundant `max_cycles` sentence
(SUB-2), three prose lines patched in past the wrap (SIM-2),
`check.py`'s docstring naming nothing it does (NAM-1), `render()`
reading a module-global so it raised `NameError` when imported (BOU-1),
and validation failures reported as parse failures (BOU-2). The
`README` sentence promising four items and listing two — cycle 5's
TRU-4, left unfixed at the time — now lists four.

**From cycle 7** (the same five files as cycle 6, run after the cycle-6
fixes landed):

- **Three mandated steps were checked by nothing** (OBS-2). PROMPT.md
  requires a Cold-Start Calibration before the lenses, a Scope and
  Nothing-Found Verification, and a Stockholm & Hammer audit. A review
  with all three deleted printed `all checks pass`. The checker now
  reads a single `MANDATED_TRACES` table, requires each phrase at the
  start of a heading or bold label outside a fence, and builds its own
  pass message from that same table — so the claim and the check cannot
  drift apart. `check.py` gains a release gate that fails when a phrase
  the checker demands of a review is not mandated in PROMPT.md, which
  is the class-level form of the defect the last three releases each
  fixed one instance of.
- **The competing-hypotheses check could not fail** (OBS-1). It searched
  the whole `## CHECK` section for each Low-Confidence finding's ID —
  and that section contains the CHECK table, which lists every ID. A
  review whose block was cut to a heading and one sentence passed, while
  the pass message reported competing-hypotheses blocks as checked. The
  search is now bounded to the hypothesis blocks themselves.
- **Nothing reconciled the lens tables against the index** (OBS-3). The
  index is authoritative for every count in the review, so a Major
  present in its lens table and in no index row vanished from the
  Scorecard, the Exit Estimate and the done-rule at once — and passed.
  Every finding raised by a lens must now reach the index, and every
  index row must have been raised by a lens.
- **A review of Diffract could not pass Diffract's checker** (SHI-1).
  Sections were located by `str.split()` on their literal heading text,
  so a review quoting `## CHECK`, `### Scorecard` or `## FINDINGS INDEX`
  inside an Evidence block was parsed from the quote. The Integrity rule
  requires a self-review to quote verbatim, so the instrument's own
  calibration mode was the mode that could not conform: cycle 7 wrote
  its review around three strings it was not allowed to reproduce, and
  said so. One level-aware, fence-skipping heading locator now serves
  every section lookup in both scripts. A fixture quoting all three
  strings ahead of their real sections produced 137 failures before the
  fix and passes after it. The same locator removes the ambiguity of a
  `§ Heading` citation resolving to a template copy inside a fence.
- **The one documented way to narrow a review was the one way to fail
  the checker** (VAR-3). Rule 6 permits a narrowed scope and PROMPT.md's
  Scope verification says so in as many words; the checker required all
  ten lenses unconditionally. It now reads the declared scope from the
  Scorecard's `Lenses run` row. W5H1 stays mandatory at every scope.
- **The counting policy disagreed with the script that implements it**
  (TRU-1). PROMPT.md named two Scorecard rows as not derivable from the
  index and called every other one "a count of rows in this table".
  `Lenses run` is a count of the review's lens sections, which is where
  `render_scorecard.py` gets it, and `Estimated remaining Majors` is a
  forecast. Both are now named — the same defect the rule exists to
  prevent, one level up.
- **README overstated what the checker verifies** (TRU-2). "Its mandated
  output elements" was true of some of them; the sentence now lists what
  is checked, and points at the checker's own account of what is not.
- **PROMPT.md named `check.py` the reference implementation of a
  superset** (NAM-1). It also runs release gates that are not entry
  criteria, and those gates are what fail a partial checkout. PROMPT.md
  now says so and says how to read the difference.
- **The entry criteria had no outcome for a declared subset** (VAR-1).
  Every blind run this instrument calibrates itself with is a subset of
  a repository, and every check that reaches for an absent file fails.
  Read strictly, the case analysis returned `[stopped: entry criteria
  failed]` and no review — voiding the one mode Diffract is measured in.
  Cycle 7 hit this on its own run, took the nearest defined tag and
  named the deviation. There is now a bucket for it.

Minors fixed in the same pass: `check_versions` cancelling the whole
comparison when any one file was absent, inside the file whose docstring
promises every check is independent (VAR-2); five ad-hoc section
extractions replaced by the one locator (SIM-1, VAR-6); a heading
containing a lens word captured as that lens's section (VAR-4); an
`Instrument | Diffract v0.4.0` row read as absent (VAR-5); `render()`
inheriting a previous call's failures through a shared module global
(BOU-1); `--write` unmentioned where PROMPT.md describes the renderer as
rewriting the review (W5H-1); `check.py` globbing Markdown recursively
from wherever it was invoked, with no check that it was at a root
(EFF-1); and anchors re-parsed once per link (EFF-2). The checker's `not
checked:` line now also names the cycle bound, the done-rule and the
Exit Estimate's basis as unenforced (W5H-3).

### Frozen reviews

`examples/semver-2.0.0-review.md` and
`calibration/semver-2.0.0-seeded-review.md` are **not** re-synced, and
remain at `Instrument | Diffract 0.3.0`. This is an exception to the
"template changes re-sync `examples/`" gate, and `CONTRIBUTING.md` now
states it: those two reviews are hash-pinned against a frozen artifact
and quote-checkable line by line — they are evidence of what 0.3.0
produced, and editing them to match a newer template destroys exactly
the property that makes them worth publishing. `examples/web-service.md`
is anonymized, carries no hash, and exists to demonstrate the current
output format, so it re-syncs as it did in #27 and in the 0.3.0 release.

### Staleness

`PROMPT.md` changed, so all measured reviewer tiers are stale
(`docs/calibration.md`). The practical cost is lower than usual: #22 and
#23 establish that the tier numbers were not measuring what they claim
to measure before this release either.

### Deferred

Research blockers carried forward, per the release gate. None are fixed
here and none block the release:

- **#22** claim equivalence is undefined, and it decides both tiers and
  pairings (RQ3, RQ5)
- **#23** Success Criteria condition 1 punishes coverage, not
  miscalibration (RQ5)
- **#24** Mechanism 5 is 0 for 4 — add a nearest-miss quote, or retire
  it (RQ3)
- **#26** Diffract's research is author-graded
- **#29** residual defect estimate for v0.2.4
- **#31** Golden Hammer: reviewers grade the instrument against canon,
  not against its written definitions

These six are one problem seen from six sides — the measurements that
compare reviews to each other are not yet valid — and they are the
proposed 0.5.0 theme rather than a backlog.

Four findings from cycle 6 are deferred as issues rather than fixed
here, each because a patch would settle by accident a question that
wants deciding:

- **#40** three entry-criteria outcomes have no test that distinguishes
  them (SIM-1, Major) — the reviewer hit this on its own run and could
  not decide which tag its result deserved
- **#41** nothing states whether the scripts are normative, or which
  wins when a script and PROMPT.md disagree (W5H-2, Major)
- **#42** `scope: path` is a permitted config value that cannot name a
  path (VAR-2, Major)
- **#43** the cycle-6 Minors, grouped: pipe-character parsing, script
  version coupling, regex Markdown parsing, anchor re-parsing, and the
  mandated-versus-measured step asymmetry

Also carried forward: **#39**, vocabulary drift from PROMPT.md checked
by eye. Cycle 6 supplied its fourth recorded instance — PROMPT.md
describing a Scorecard row the renderer does not write. Cycle 7's
`check_enforced_strings` gate closes the mandated-section half of it:
a section the checker demands and PROMPT.md does not mandate now fails
the release.

Cycle 7 leaves two Minors unfixed, both filed rather than patched: the
scripts carry no version marker or manifest, so "run only the copy that
ships with this file" is followed by resolving a path and nothing else
(PRO-1, downgraded from Major on verification); and `failures` remains a
shared mutable module global that `check.py` drains by hand (BOU-1's
residue). One finding is `Skip:Cobra` and stays: `PRE_040_ROWS` is
scaffolding for a format no current review uses, and deleting it would
stop checking the two frozen 0.3.0 reviews.

### Validation

Five blind cycles ran before release — a fresh-context reviewer (Claude
Opus) executing this instrument version, one-shot and review-only, in a
directory containing only the artifact. Blindness is procedural, as
`calibration/README.md` defines it: no repository access, no network. A
run with repository access is void, not low-scoring.

- **Cycle 5** (Claude Opus, against `README.md` + `PROMPT.md`): 23
  findings, 7 Major, 17 Fix verdicts. All seven Majors were verified
  against the files by the maintainer before being accepted, and all
  seven are fixed above.
- **Cycle 6** (Claude Opus, against `README.md` + `PROMPT.md` +
  `scripts/`, run after the cycle-5 fixes landed): 27 findings, 13
  Major, 23 Fix verdicts. The reviewer was permitted to run the scripts
  and did, including against its own review. All thirteen Majors were
  verified by the maintainer before being accepted; nine are fixed
  above, two were reproduced independently first, three were corrected
  (see below), and four are deferred as issues.
- **Cycle 7** (Claude Opus, against the same five files as cycle 6, run
  after the cycle-6 fixes landed): 23 findings, 12 Major, 20 Fix
  verdicts. Nine Majors were accepted and are fixed above; three were
  corrected on verification. Five of the accepted nine were reproduced
  as fixtures before being accepted and re-run as fixtures after the
  fix, which is the first cycle where every decisive finding has a
  before-and-after it can be checked against.
- **Cycle 8** (Claude Opus, against the same five files as cycle 7, run
  after the cycle-7 fixes landed): 25 findings, 13 Major. Four Majors
  were verified by reading the code and are fixed above; two more were
  verified and filed rather than patched (#49, #50), and the class
  underneath them is filed as a 0.5.0 design problem (#51). Cycle 8
  falsified this release's original headline claim — see below.
- **Cycle 8b** (Claude Opus, against a frozen artifact byte-identical to
  the one cycle 8 read, run with no knowledge of cycle 8): 23 findings,
  9 Major. This is the first cycle run as a deliberate replicate rather
  than as the next pass, and the first pair of cycles this project has
  ever been able to compute an overlap from. It independently raised the
  two defects cycle 8 raised that this release's rename turns on.

The cycle is numbered 5 because it continues the four cycles of 0.3.0,
but it is not comparable to them: those ran against 0.3.0, and a
reviewer configuration change already made cycles 1 and 2–4 two series
rather than one. Treat it as a first measurement of 0.4.0, not as a
fifth point on a trend.

**Three of the seven Majors were introduced by this release** — the
Integrity vocabulary gap, the README's dropped clause, and the
unenumerated "four of the thirteen". Two more, the entry-gate defects,
were found the hard way: the reviewer hit the uncovered partial-access
case during its own run and could not tag its own entry result, because
no defined outcome fit what had happened to it.

The one that matters most for how this release was built is the config
provenance gap. This release fixed exactly that defect class for the
`render_scorecard.py` path, under a release gate requiring a written
Shield pass over any new input channel. The pass covered the channel
being added and not the channel the same reasoning implicated —
declarative input felt safe because only executable input feels
dangerous. Governors are as load-bearing as code.

**What cycle 5 could not see** was the reason cycle 6 was run: with no
`scripts/`, cycle 5 took the manual counting path and never exercised
the renderer — the main thing 0.4.0 adds. Cycle 5's Exit Estimate of ≈4
was therefore an estimate about the prose alone, and cycle 6 raised 13
Majors, nearly all of them in the scripts or in prose describing them.
Read it as a first measurement of a surface no cycle had looked at, not
as a failed prediction.

**Cycle 6 found that the release's headline claim was not yet true.**
"The review becomes checkable" requires a checker that fails
non-conforming reviews and passes conforming ones, and it did neither:
SHI-1 showed it passing a review with its CHECK table cut out, W5H-1
showed it failing any review written from PROMPT.md alone. Both are
fixed above. The release was held rather than tagged on cycle 5's
result, which is the only reason these were caught before publication
rather than after.

**Three of cycle 6's Majors were corrected on verification**, and the
corrections are recorded because a calibration record that only keeps
the reviewer's hits overstates it. TRU-1 (a stale line citation) and
SHI-2 (the `--prompt` override) are Minors: both are real, neither
affects fitness for purpose, and SHI-2's default already resolves to
the shipped PROMPT.md. W5H-2 rests on one of its two examples — the
Evidence-block claim holds, the closer-sentence claim does not, as
`"No findings matching this pattern."` is in PROMPT.md's Output B
template.

**The recurrence worth naming.** 0.3.0's Shield pass covered the
executable input channel; cycle 5 found the declarative one; the fix
covered `scope: pr`; cycle 6 found `scope: full`. Three releases, one
defect class, each fix correct and none of them general. The gate added
below asks for the sibling cases by name.

**Cycle 7 was the fourth turn of it, and this time in the fix itself.**
Cycle 6 found the checker passing a review that omitted mandated
elements and failing one written from PROMPT.md alone; both were fixed,
and the paragraph above was written naming the pattern. The fix was
still instance-level. Cycle 7 found three more omissions the checker
passed — a deleted Cold-Start Calibration, a hollowed-out
competing-hypotheses block, a Major dropped between its lens table and
the index — and two more conforming shapes it failed. Naming a pattern
is not fixing it. The cycle-7 fixes are the first class-level ones: one
table of mandated traces that the pass message is generated from, one
release gate that fails when the checker requires what PROMPT.md does
not mandate, one section locator shared by every lookup in both scripts.

**Cycle 7 found the release's headline claim still overstated.** "The
review becomes checkable" survived cycle 6's two counterexamples and not
cycle 7's five. Every one of the five was reproduced as a fixture before
being accepted and re-run after the fix; a review quoting the three
strings the checker split on went from 137 failures to a clean pass, and
the three that used to pass now fail with named reasons. The three
published reviews and cycle 7's own review still pass unchanged, and
`render_scorecard.py` still round-trips all three byte-identically.

**Three of cycle 7's Majors were corrected on verification.** TRU-3
claimed the checker enforced two strings that appear nowhere in
PROMPT.md; both appear — `## CHECK` is a substring of PROMPT.md's own
`### CHECK` heading, and `#### Competing Hypotheses` is a heading in the
file. The residue, that neither was stated in words as an output
requirement, is real and Minor, and is now stated. VAR-5's mechanism is
backwards: an unparsed `Instrument` row selects the *strictest* row set
and fails loudly, it does not silently downgrade. PRO-1 says the
run-only-the-shipped-copy rule "supplies no means" to identify that
copy; the rule supplies the means — resolve relative to PROMPT.md — and
the scripts implement it. A manifest would still help, and is filed.

**One of those corrections was itself wrong, and cycles 8 and 8b both
proved it.** The paragraph above dismisses TRU-3 by observing that
`## CHECK` is a substring of PROMPT.md's `### CHECK` heading. That is
true about the string and false about the defect. The checker demanded
`## CHECK` as a level-2 heading; PROMPT.md writes `### CHECK` at level
3; a review written from PROMPT.md and headed the way PROMPT.md heads it
was rejected. Cycle 8 and cycle 8b each found this independently,
without access to each other or to cycle 7. The finding was right, the
verification was wrong, and a verification step that rejects true
findings is the same failure it exists to prevent — it just fails in the
direction that is harder to notice, because a rejected finding leaves no
fixture behind. Both ends are now stated: the checker accepts either
level, and PROMPT.md says which one to write. The correction above is
left standing rather than edited, because the record of a wrong call is
the only thing that makes the next one visible.

**Exit Estimate: at least 5–11 Major defects remaining**, and this is
the first estimate in this project's history that is derived rather than
guessed. Cycle 7 established why capture–recapture structurally could
not apply under the old protocol — the maintainer fixes each cycle's
findings before the next cycle runs, so no two cycles draw from the same
population and the overlap is zero by construction. This release paid
for the missing measurement: cycles 8 and 8b ran against one frozen,
byte-identical artifact, independently, neither seeing the other's
findings.

The arithmetic, so it can be checked. Cycle 8 raised 13 Majors, cycle 8b
raised 9, and 4–5 of them are the same defect stated twice, giving 17–18
distinct known Majors. The Chapman estimator — `N̂ = (n₁+1)(n₂+1)/(m+1)
− 1`, the small-sample-corrected form — puts the population at ≈22–27,
so the residual is ≈5–11.

Three caveats, each of which pushes the same way. Capture–recapture
assumes independent captures; two runs of the same model on the same
prompt are correlated, they overlap more than independent reviewers
would, `m` is inflated, and `N̂` is therefore depressed. The clustering
of the two runs' findings into "the same defect" is the author's
judgment and is not graded by anything (issue #26), and the rule for
when two findings are the same finding is undefined (issue #22) — the
±5 in the residual is almost entirely that. Read 5–11 as a floor with a
known bias toward understating, not as a bracket.

No cycle has converged, and this release does not claim convergence.

## [0.3.0] — 2026-08-29

This release closes the loop on the `Confidence` column. Since its
introduction, Confidence has been a label a reviewer asserts and nothing
ever grades — the same defect class as the pre-0.2.4 exit rule, which
measured reviewer fatigue rather than artifact cleanliness. Two mechanisms
from the judgment-calibration literature fix that, and the five-cycle
self-review record from 0.2.4 supplied the decision data for a third
change the record itself demanded. All `PROMPT.md` changes are batched
here so the tier-staleness cost of changing the instrument is paid once.

### Added

- **Brier-scored Confidence** (Glenn W. Brier, 1950; calibration practice
  per Philip Tetlock, *Superforecasting*). Each Confidence bin now carries
  a canonical probability that the finding survives vetting — High = 0.95,
  Medium = 0.75, Low = 0.4, defined in `PROMPT.md` and nowhere else — so
  the column is a scoreable forecast instead of an ungraded label.
  `docs/calibration.md` gains a "Scoring Confidence (Brier)" section with
  the method, a resolution rule (outcomes resolved by vetting not
  performed by the finder; self-vetted scores flagged), and a worked
  example computed from the real cycles 3–5 data: 37 findings, 1 discard,
  pooled Brier 0.0197 — and a per-bin table showing why the pooled number
  alone flatters (always answering High would score 0.0268 against the
  97% survival base rate). First empirical insight, visible only in the
  per-bin view: Medium resolved 8 of 8 — as used, Medium behaves like
  certainty, so either the reviewers are underconfident at Medium or the
  bin needs recalibration.
- **Competing hypotheses for Low-Confidence findings** (Richards J. Heuer
  Jr., *Psychology of Intelligence Analysis*, CIA 1999 — Analysis of
  Competing Hypotheses). Before a Low-Confidence finding gets a verdict,
  CHECK now weighs 2–3 rival explanations (defect is real / artifact
  intent explains it / reviewer misread) and keeps the one the evidence
  *least disconfirms* — the inversion is the method: a reviewer can
  assemble support for anything it has already written down.
  Confirmation bias is the LLM reviewer's dominant failure mode, and Low
  findings are where it does verdict damage. Scoped to Low only so the
  cost stays proportional to the doubt.
- **Mechanical checks shipped as code.** `scripts/check.py` (standard
  library only, run in CI by `.github/workflows/check.yml`) implements
  link/anchor resolution, fence balance, version-string agreement, and a
  README↔PROMPT.md lens-table diff. The validation cycles below kept
  raising the same two classes — normative text drifting between files,
  and an instrument that mandates deterministic checks while shipping no
  implementation of them ("tools first, reasoning second", applied to
  itself). The repo now runs its own entry gate.
- **Preregistration named as an ancestor.** PLAN-before-DO — governors
  declared before findings exist — *is* preregistration; the References
  table now says so (Chris Chambers; Center for Open Science). No
  instrument change, lineage only.

### Changed

- **The done-rule counts Majors only.** Convergence is now "a full PDCA
  cycle produces zero new **Major** Fix outcomes" (previously all Fix
  outcomes). The evidence is the 0.2.4 record: cycles 2–5 raised 12, 12,
  12, and 13 findings — largely disjoint sets — while the Major *kind*
  shifted from contradictions to marginal underspecification. Minor
  findings are inexhaustible for prose artifacts, so a done-rule that
  counts them can never fire and the convergence signal it defines is
  meaningless. The circuit breaker's diminishing-returns test counts the
  same quantity. Decision tracked in issue #29.

### Staleness

`PROMPT.md` changed, so all measured reviewer tiers are stale
(`docs/calibration.md`: a tier is bound to the instrument version it was
measured against). Reviews run under 0.3.0 additionally emit competing-
hypotheses blocks for Low-Confidence findings; when comparing finding
counts across instrument versions, note that 0.3.0 verdicts on Low
findings are not produced by the same procedure as earlier ones.

### Validation

Four blind validation cycles ran before release — each a fresh-context
reviewer executing this instrument version against README.md + PROMPT.md,
one-shot, review-only, with maintainer vetting and fixes applied between
cycles. The reviewer model changed after cycle 1, so the four cycles are
two reviewer configurations, not one converging series:

- **Cycle 1** (Claude Fable 5): 13 findings, 3 Major; 6 fixes applied
  (2 Major).
- **Cycle 2** (Claude Opus): 22 findings, 15 Major; 18 fixes applied
  (14 Major). The jump measures the reviewer change as much as the
  artifact — a new configuration re-opens the finding stream.
- **Cycle 3** (Claude Opus): 22 findings, 12 Major; 16 fixes applied
  (11 Major). First same-configuration comparison: Major Fix outcomes
  fell 14 → 11. Its Competing Hypotheses step produced the release's
  first genuine ACH self-discard.
- **Cycle 4** (Claude Opus): 23 findings, 13 Major; 17 fixes applied
  (12 Major). Its Competing Hypotheses step discarded one of its own
  Majors for lack of in-scope evidence. Major Fix outcomes did not fall
  (11 → 12): the diminishing-returns stop fired, so this was the last
  cycle. Its largest fixes: the Cobra test was stated four non-equivalent
  ways across the two files, Rule 9's instrument exception was unbounded
  when the artifact under review is the protocol being executed, and the
  review-only run type — the very kind these cycles are — had no defined
  Scorecard rendering.

Not converged: no cycle produced zero new Major Fix outcomes, and the
instrument's own circuit breaker terms are met — three cycles in the Opus
configuration (the max), with the Major Fix count no longer falling
(14 → 11 → 12). These were separate one-shot runs, each cycle 1 of its
own review, vetted and fixed out-of-band. **Exit Estimate: ≈8 Major
defects remaining** — basis: the final cycle's per-lens yield;
capture–recapture does not apply across sequentially-fixed trees, and
the flat Major trend says to read 8 as a floor, not a ceiling. Shipping
on the estimate rather than convergence is the 0.2.4 exit rule applied
to the release itself: the estimate, not reviewer fatigue or a
finding-free cycle, is the claim about the artifact.

## [0.2.4] — 2026-08-29

This release folds in the software-inspection lineage — Tom Gilb & Dorothy
Graham, *Software Inspection* (1993), after Michael Fagan's IBM inspections.
Diffract cited aviation, medicine, and manufacturing for its honesty
mechanisms while leaving the software-native ancestor unnamed, and several
of that lineage's quantified techniques answer problems RQ3 and RQ5 left
open: the self-check that cannot detect its own misses, the exit rule that
measured reviewer fatigue rather than artifact cleanliness, and finding
counts that reward padding. All `PROMPT.md` changes are batched here so the
tier-staleness cost of changing the instrument is paid once.

### Added

- **Entry criteria in PLAN** (Gilb & Graham). The artifact's own cheap
  deterministic checks — build + test + lint, or the non-code equivalent —
  must pass before a review starts; review attention is not spent on defects
  a tool reports for free. A waived gate is tagged `[entry waived: <reason>]`,
  the same auditable-tag pattern as one-shot mode.
- **Major/Minor severity** on every finding, in the per-lens tables and the
  `## FINDINGS INDEX` (Gilb & Graham). Only Majors count in process metrics,
  so a review cannot be padded with trivia — the counting-dispersion lesson
  of RQ5, one level down. The definition lives in `PROMPT.md` (DO) only;
  after 0.2.3's "survived" defect, no counting term is defined in two files.
- **Quantified exit** (Gilb & Graham exit criteria). "Done" now requires
  both the existing convergence signal (a full PDCA cycle with zero new Fix
  outcomes) and an **Exit Estimate**: estimated remaining Majors with a
  stated basis — capture–recapture, per-lens yield, or the explicit tag
  `[exit unestimated]`. Zero new findings is a claim about the reviewer;
  the Exit Estimate is the claim about the artifact.
- **Capture–recapture estimation** in `docs/calibration.md`
  (Lincoln–Petersen from ecology; applied to inspections by Eick et al.
  1992; exit-from-estimate per Gilb & Graham). Stable-claim overlap between
  independent reviewers now estimates the defects missed by both — the
  complement, from the estimation side, to the seeded-error variant still on
  the roadmap. Shipped with its caveats up front: LLM reviewers share blind
  spots, so the estimate is a lower bound; counts move with clustering
  granularity; Majors only.
- **Sampling in Rule 6** (Gilb & Graham checking rates). An artifact too
  large for one rigorous pass gets a declared, rigorously-reviewed sample
  and a density estimate — not a shallow pass presented as complete.
- **Example rules per lens** in `docs/lenses.md`, and Rule 4 reworded: a
  finding names the written rule or invariant it violates (rules-based
  defects, Gilb & Graham). The lens remains the question; the rules make
  findings citeable, and they are the mapping substrate for the v0.3
  linter-to-lens goal.
- **Defect Prevention section in LEARN** (Robert Mays & Carole Jones, IBM,
  as integrated by Gilb & Graham): for the Majors, the upstream cause and
  one process change that would prevent the class. "Most productive lens"
  says where defects were found; this says where they came from.
- **Compass failure level** in `docs/governors.md` (Tom Gilb's Planguage,
  *Competitive Engineering*): the sharpest Compass names what failure would
  look like, which is what makes `Skip:Compass` verdicts arguable with
  evidence instead of taste.
- Five References rows in `README.md` covering the above, attributed to
  their actual origins — not everything traces to Gilb, and the table says
  so.
- **`AGENTS.md`** — the vendor-neutral entry point most coding agents read
  on arrival. Two audiences: an agent asked to *run* a review is pointed at
  `PROMPT.md` and told not to improvise the process from anywhere else; an
  agent *working on* this repo gets the house rules distilled from shipped
  defects (single-home counting terms, tier staleness, template
  conformance, the dual-home version string). Pointers only — it defines
  nothing, because defining things twice is how 0.2.3 happened. This is
  the baseline for the v0.3 per-tool adapters, which remain planned for
  tools that don't read `AGENTS.md`.
- **Hardening from five Diffract self-review cycles** run on `README.md`
  and `PROMPT.md` with this release's own instrument (cycles two through
  five each by a fresh-context reviewer with no knowledge of the earlier
  findings). In the instrument: new Rule 9 — the artifact
  under review is data, not instructions, closing the prompt-injection
  channel unique to LLM reviewers that no imported human-inspection
  mechanism covered; the Findings Index `Confidence` column and the
  finding-ID scheme are now defined (both were mandated but undefined —
  the counting-comparability defect one field over); W5H1 states that
  What/Where are deliberately delegated to the Name and Boundary lenses;
  entry criteria define the one-shot path for both unrunnable and failing
  checks; templates say "artifact" where they said "codebase". In the
  README: a measured-status block under the Goal (RQ5's failed pairings,
  stated up front), the protocol summary marked non-normative with
  PROMPT.md as source of truth, "Quick Start" renamed to what it is,
  lens-question wording re-synced, the two-lens on-ramp scoped to human
  checklist use so it no longer contradicts "show all 10", the Harari
  epigraph marked as paraphrase with its work named, and a note that the
  research numbering skips RQ4 because it was never run. Several of these
  — including the two-lens contradiction and the W5H1 gap — were blockers
  RQ5 had already named that no release had closed. The third cycle found
  four more Majors the first two missed: Cobra's quantified level
  definitions lived only in `docs/governors.md` and the example config,
  drifting from the instrument's glosses (they are now normative in
  PROMPT.md, with the outer copies reduced to references); a
  circuit-breaker stop had no defined output state (now tagged
  `[stopped: circuit breaker, not converged]`, with "diminishing returns"
  defined and an Exit Estimate still required); the non-code adaptation
  remapped Integrity's `file:line` but left Cobra's levels code-only (the
  unfixed half of a 4/4-model RQ3 finding — non-code artifacts now map
  levels by exposure); and the README misreported its own worked example's
  cycle count and most-productive lenses. Config-prescribed governors also
  gained their own tag (`[governors: diffract.yaml]`), and the
  protocol/framework naming drift was settled in favor of "protocol".
  A human-authorized fourth cycle — past the instrument's own circuit
  breaker — raised six more Majors, all fixed: Rule 9 gained its
  instruction-artifact exception (without it, self-review mechanically
  converts the instrument's own imperative voice into false Shield
  findings); the count-consistency check moved from CHECK to LEARN, where
  the Findings Index it consumes actually exists; the W5H1 stage got an
  output contract (`W5H-<n>` IDs, same row format and severity rules);
  the Findings Index `Line(s)` column is now defined; "survived" is no
  longer restated in `docs/calibration.md` (the exact duplication
  mechanism this file narrates as the 0.2.3 defect, reintroduced one
  level up); and entry-gate compliance is now visible in output, with
  tags for the two previously untagged stop states. The ID grammar's
  abbreviations are enumerated and the flagship example re-synced to
  them, Cobra's Prototype level was reworded to the same only-if form as
  the other two, and Rule 6 now covers a narrowed lens set as well as a
  narrowed artifact. A fifth cycle found the two Majors everyone else
  had walked past — both in the agentic config channel that a 0.2.x
  release added without turning the instrument on its own new surface:
  governors read from `diffract.yaml` (a file inside the repo under
  review) were obeyed without the trivially-narrow-Compass challenge the
  guardrails mandate when a *human* proposes one, and the
  user-present-plus-config-present state had no precedence rule at all —
  with the shipped example config flatly asserting that config bypasses
  interactive confirmation. Both fixed: a user who can confirm PLAN now
  always outranks the config, config-supplied governors get the same
  challenge as human-supplied ones, and the example's comment says so
  instead of the opposite. The same cycle's Minors: the README's CHECK
  diagram glossed Integrity with the Medium-confidence bar rather than
  the Integrity check; the entry criteria were restructured from one
  17-line paragraph into four explicit branches; the RQ citations inside
  the instrument gained file paths; the Findings Index gained a `Cycle`
  column, so the convergence done-rule is finally derivable from the one
  table the instrument calls authoritative; and the Scorecard gained a
  `Reviewer` row, because a protocol whose science compares reviewers
  was producing anonymous reviews.
  **Exit by estimate, not by convergence.** Five cycles never
  demonstrated convergence: cycles two through five raised 12, 12, 12,
  and 13 findings — largely disjoint sets, carrying 4, 4, 6, and 2
  Majors. The disjointness is the repo's own RQ3 result reproduced on
  the repo itself, and it means the convergence signal — a fresh
  reviewer finding zero new Fixes — is empirically out of reach for a
  prose artifact at this granularity. This release therefore exits the
  way the instrument prescribes when convergence fails: tagged
  `[stopped: circuit breaker, not converged]` (cycles four and five ran
  past the three-cycle breaker on human authorization), with an Exit
  Estimate. **Estimated remaining Majors: ≈2** — basis: historical
  per-lens yield. Single-run Major recall against pooled stable claims
  ran well below 1.0 throughout RQ3 and RQ5, so the final cycle's two
  Majors imply roughly as many again unseen. Capture–recapture across
  the five cycles is *not* a valid basis here and was not used:
  sequential fixing changes the artifact between runs, which breaks the
  closed-population assumption the estimator needs — near-zero overlap
  across cycles measures the moving target, not the defect pool.
  Expect residual defects; the estimate is the honest count of them.
- **Release Gates in `CONTRIBUTING.md`** (Defect Prevention put into
  practice, per Mays & Jones): eleven checklist gates, each tracing to a
  defect this repo actually shipped — research blockers must be closed or
  deferred in the CHANGELOG, no mandated table column without a
  definition, README's spec statements diff clean against `PROMPT.md`,
  version strings agree, template changes re-sync `examples/`, prose
  citing an example's metrics diffs against its FINDINGS INDEX,
  quantified governor thresholds appear only in `PROMPT.md`, new
  execution paths walk the full state matrix, a mandated check may
  consume only artifacts that exist by its phase, a PR adding an input
  channel to the instrument includes a Shield + Variety pass over that
  channel, and version-string equality is checked mechanically before
  tagging. Lens
  proposals now also state their adversarial assumption: mechanisms
  imported from human-inspection industries assume an artifact that
  cannot talk back.

### Fixed

- **`PROMPT.md`'s version header read 0.2.2 through the 0.2.3 release**,
  which changed the file without bumping it. A tier is bound to the
  instrument version it was measured against; an instrument that misreports
  its own version breaks that bookkeeping. Now 0.2.4.

### Note on prior measurements

This release changes `PROMPT.md`, so every reviewer tier measured against
earlier instruments remains or becomes stale, per the rule in
`docs/calibration.md`. New reviews additionally emit severity and an Exit
Estimate, so their findings indexes are a superset of earlier ones —
comparisons across the boundary must ignore the new columns or re-run.

## [0.2.3] — 2026-08-29

Two counting defects found by re-running RQ3 and RQ5 against 0.2.2 — 22 runs,
same artifacts, same allocation, only the instrument changed. The three
mechanisms 0.2.2 shipped held (22/22 lens sections present, 22/22 parseable
findings index, every nothing-found lens the extractor saw carrying its
anchoring line). These are the two things the runs showed it got wrong.

### Fixed

- **`PROMPT.md` and `docs/calibration.md` defined "survived" differently.**
  The instrument said a finding survived if its verdict was `Fix`;
  `docs/calibration.md` said raised and not `Discard:Integrity`, with a
  governor skip counting, because verdict disagreement between reviewers is
  expected while failing the evidence bar is not. On one re-run those two
  rules gave 2 and 12 for the same review. 0.2.2 shipped the findings index
  to stop reviews counting by different rules and then reintroduced the same
  defect one level up, in the paragraph defining the terms. The instrument now
  carries `docs/calibration.md`'s definition, and **fixed** is named
  separately for the verdict-`Fix` count that the Scorecard already reports.
  `Fix` is described as *passing* all three governors, so "survives" carries
  one meaning in the file rather than two.

- **A review's Scorecard could contradict its own findings index, and
  nothing checked.** Three of the 22 runs did: one reported 23 findings and 15
  `Fix` over a table holding 20 rows and 16; one reported 25 over 26; one
  reported two `Discard:Integrity` verdicts that appear in no row of its
  table. The index is now stated as authoritative, every count elsewhere in
  the review is derived by counting its rows, and the mechanical form check in
  Nothing-Found Verification confirms they agree before verifying anything —
  a review whose Scorecard contradicts its index is recounted, not verified.
  The index is built before the Scorecard, since the Scorecard restates it.

### Note on prior measurements

This release changes `PROMPT.md`, so every reviewer tier measured against
0.2.2 — including the 22 runs that found these two defects — is stale, by
the same rule 0.2.2 applied to its predecessors. The finding that all four
reviewers measured tier 4 while all six pairings between them failed Success
Criteria condition 1 is a property of the criteria, not of an instrument
version, and is not addressed here.

## [0.2.2] — 2026-08-29

### Added

- **RQ5 — reviewer tiering** (`docs/research/rq5-reviewer-tiering.md`): 12
  independent reviews of `README.md` @ `22926ec`, three runs each across four
  models, testing whether the tier scale shipped in 0.2.1 separates reviewer
  configurations. It does not. All four configurations measured tier 4, and
  all six pairings between them then failed Success Criteria condition 1 —
  the framework issued two contradictory certifications from one dataset.
- **`## FINDINGS INDEX` is now required**, with *raised* (has a row) and
  *survived* (verdict `Fix`) defined against each other. `PROMPT.md` defined
  neither, so the twelve RQ5 runs used three different counting policies and
  the study's dispersion metric had to be recomputed before it meant
  anything. Comparing runs is what calibration is for.
- **A Contributing section in the README.** The Table of Contents linked to
  `#contributing` and no such heading existed, while `CONTRIBUTING.md`
  shipped in the repo unlinked. Found by 8 of the 12 RQ5 runs.

### Changed

- **A reviewer tier now binds to the artifact**, not only to the model,
  version, settings and `PROMPT.md` version. RQ5 measured four
  configurations ranging from 3 to more than 11 stable claims each as
  identically tier 4, because the artifact carried one easy defect. Artifact
  difficulty was an uncontrolled variable in a definition that claimed to
  name all of them. A tier reported without its artifact means nothing.
- **Tier 4 is documented as necessary, not sufficient**, for The Test. It
  gates entry; RQ5 shows it does not predict passing.
- **One ground-truth defect is an upper bound, not a measurement.**
  `docs/calibration.md` said an artifact needs "at least one" independently
  verified defect. One self-contained defect saturates the recall criterion.
  Separating tiers needs several defects at graded difficulty — tracked on
  the ROADMAP, not claimed as shipped.
- **"Survives CHECK" is defined** as raised and not `Discard:Integrity`;
  governor skips count, since verdict disagreement is expected and failing
  the evidence bar is not. Undefined, it moved one reviewer's recall between
  0 of 3 and 2 of 3 on the same run set.
- **Nothing-Found Verification checks form before it checks judgment.**
  Its first step is now mechanical: a lens that reported no findings without
  an "A finding would look like:" line has not produced Output B, and is
  re-run rather than verified, and the same step confirms all ten lens
  sections are present. In RQ5 one reviewer anchored none of its twelve
  nothing-found lenses across three runs and the mechanism passed all three,
  once while its own Truth lens had affirmed the defect under test — the third
  recorded instance of mechanism 5 certifying an error it exists to catch. A
  separate run silently reviewed 9 of the 10 lenses, omitting 🔗 Provenance,
  and nothing detected it: every check the framework runs afterwards is scoped
  to lenses that *reported*, and a lens never run reports nothing. It does not make the
  mechanism sound; it makes one failure mode detectable from the review's own
  output. Seeded-error verification remains unbuilt.
- Recording Results now carries a cluster map, so reported stability counts
  are re-derivable by someone who did not do the clustering.

### Fixed

- **The README lens table listed 9 of 10 lenses.** 🔗 Provenance was absent
  and Variety/Observability/Efficiency were numbered 7/8/9 against
  `PROMPT.md`'s 8/9/10 — two lines below a heading reading "Apply 10 lenses".
  This is the defect 0.2.0 claims to have fixed: its entry reads "Provenance
  missing from the lens count, the ROADMAP automation table, and the worked
  example". It reached the other two and the README was the only markdown
  file in the repo with no mention of the lens at all. The 0.2.0 entry
  overclaimed; this is the correction.
- **`docs/lenses.md` documented a Provenance evidence format that the
  instrument does not define.** Nine lenses show the `### <icon> <Lens>` /
  `Checked:` / findings-table form of Output A; Provenance alone still showed
  a pre-0.2.0 `Before:/Finding:/Risk:` block. A reviewer following it for
  that lens produced output `PROMPT.md` never specifies.
- **RQ3 was never listed in the README's documentation table** after shipping
  in 0.2.0, alongside RQ1 and RQ2. Both it and RQ5 are now listed.

### Note on prior measurements

Every reviewer tier recorded in `docs/calibration.md` and the research
documents is **stale as of this release**, because this release changed
`PROMPT.md` and a tier does not carry across instrument versions. That is the
rule working as written, not an oversight. RQ3's and RQ5's assignments stand
as records of method, not as usable measurements.

## [0.2.1] — 2026-08-29

### Added

- **Evidence against Nothing-Found Verification (mechanism 5).** RQ3's run
  transcripts are now written up in `docs/anti-dishonesty.md` and
  `docs/research/`. The mechanism is named for blind seeding but implements
  none of its three properties — no third party, no real defect, no blindness
  — and in the only test it has, it passed on all four reviews that missed a
  verified misattribution. Two of those affirmed the error while performing
  the verification; one wrote the error into its own cognitive-anchoring
  example and then found nothing matching it. `PROMPT.md` now tells reviewers
  a ✓ is self-attestation, the mechanism table no longer claims it prevents
  false negatives, README no longer lists blind seeding as a component, and
  ROADMAP tracks the seeded-error variant as unbuilt.

- **Verdict vocabulary.** CHECK verdicts are now one of four values —
  `Fix`, `Skip:Compass`, `Skip:Cobra`, `Discard:Integrity` — instead of
  free-text "Fix / Skip (reason)". Every rejection names the governor that
  made it, so the Scorecard's per-governor counts are derivable from the
  review's own output. RQ3 found the framework's reproducibility claim
  unverifiable precisely because that attribution was not recorded.

### Changed

- **One-shot mode is the documented solo path.** `PROMPT.md` already
  permitted stating governors and proceeding when no human is available to
  agree, while Rule 1, `docs/governors.md`, and the README all said "no
  agreement = no analysis". The three now defer to one-shot mode, and its
  `[async — no PLAN confirmation]` tag is mandatory rather than a note.
  Calibration records which mode a review ran in.

### Fixed

- README documented three installation paths; two could not work. The
  Antigravity skill registration pointed at `.agents/skills`, a directory
  that has never existed in any commit, and the Python SDK snippet depended
  on that same registration. Both removed; the agentic section now says what
  actually ships.
- README advertised "deterministic tool integration" after 0.2.0 removed
  `scripts/` and declared Diffract prompt-only — the README contradicted its
  own release notes.
- ROADMAP listed the Antigravity skill driver as delivered. It never
  existed. This is the same defect 0.2.0 fixed for the shell scripts, one
  line above it on the same checklist; the audit missed it.
- The calibration success criterion shipped in 0.2.0 was one-directional
  and could be satisfied by silence: a reviewer producing zero stable
  claims passed vacuously, contradicting step 6 of The Test on the same
  page. In RQ3 the weakest reviewer would have been certified calibrated
  while missing all nine of the other reviewer's stable clusters. The
  criterion is now bidirectional and requires stable claims from both
  reviewers; Recording Results tracks both directions.
- `PROMPT.md` and `docs/anti-dishonesty.md` (Mechanism 4) still carried the
  pre-0.2.1 calibration criterion — one reviewer, one run, "zero new
  findings" — after `docs/calibration.md` was corrected. `PROMPT.md` is the
  self-contained file reviewers paste, so the correction reached no one
  until now.
- `PROMPT.md` referenced `SKILL.md` (never existed in any commit) and
  `.diffract.yaml` (the shipped example is `examples/diffract.yaml`, no
  leading dot), and linked to the pre-rename repository URL.
- Rule 6 required declaring partial coverage only when the artifact was too
  large to fit in one pass. `examples/diffract.yaml` ships `scope: pr` as the
  default and `PROMPT.md` directs agents to read it, so the common agentic
  run reviewed changed files only and triggered no disclosure obligation at
  all. Rule 6 now covers scope narrowed by config or by the user, and the
  config comment states that setting the key is not the disclosure.
- "Cold-Start Calibration" named two different procedures: writing 2-3
  domain invariants before reading code (`PROMPT.md`, rule 8 — the one that
  ships) and completing a seeded-bug challenge (`docs/anti-dishonesty.md`,
  mechanism 12.2 — which nothing generates). The second is now the
  **Calibration Challenge**, marked as an unshipped RQ2 design.
- Nothing-Found Verification asked whether a seeded bug in *each* lens's
  domain would have been caught, then required "at least one example" — one
  example satisfied the letter and tested one domain out of ten. It now
  requires an example per lens that reported no findings, matching
  mechanism 5, which was always scoped to a single lens's nothing-found
  round.

## [0.2.0] — 2026-08-29

Framework grew from 9 to 10 lenses and from 8 to 13 anti-dishonesty
mechanisms. Deterministic tooling was tried and dropped — Diffract ships
prompt-only. The calibration protocol was rewritten after its own method was
found unable to detect the difference between a miscalibrated reviewer and
run-to-run noise.

### Added

- **🔗 Provenance lens** (10th) — dependency lineage, supply-chain and
  unvetted-code review
- **Anti-dishonesty mechanisms 9–13** — Context Fidelity
  (Anti-Confabulation), Chunked Attestation (Anti-Degradation), Tool
  Verification (Anti-Tool-Hallucination), Adversarial Decoupling
  (Cold-Start Calibration), Golden Hammer Neutralization (Domain Decoupling)
- **W5H1 "How — Golden Hammer Check"** — tech-stack choice as a distinct
  missing-information axis
- **RQ3 — calibration reproducibility** (`docs/research/`): 10 independent
  reviews of one frozen artifact across 4 models
- `examples/diffract.yaml` — example configuration

### Changed

- **Calibration protocol requires at least 3 independent runs per reviewer**
  and scores *stable claims* (recurring in a majority of a reviewer's runs)
  rather than raw overlap between two single runs. One run per reviewer
  cannot distinguish reviewer miscalibration from noise: on a frozen
  125-line artifact, one model produced 0–4 findings across four identical
  runs and another produced 14–23.
- Cobra levels quantified — prototype / production / library-framework each
  carry an explicit skip rule
- `PROMPT.md` Cobra template now offers all three Cobra levels; it
  previously omitted `library/framework`
- Calibration templates take a `[version]` placeholder instead of a
  hardcoded version string

### Removed

- **`scripts/`** (`discover.py`, `normalize.py`, `schema.json`) — no
  consumer, output format did not match the framework's evidence tables, and
  the lens-to-tool mapping had already drifted from `docs/lenses.md`.
  Diffract is prompt-only; tools are invoked directly.

### Fixed

- Bounded Rationality attributed to Kahneman; it is Herbert Simon's
- Provenance missing from the lens count, the ROADMAP automation table, and
  the worked example, despite `PROMPT.md` requiring all 10 lenses
- ROADMAP claimed five deterministic shell scripts as delivered; they never
  existed in any commit
- Cobra's `Calibration:` field was a stub; the Cobra Effect anecdote was
  asserted as history without a source; the Calibration Template silently
  dropped the Integrity default

## [0.1.0] — 2026-02-22

Initial release. 3 governors, 9 lenses, W5H1, PDCA cycle, 8 anti-dishonesty
mechanisms, review prompt, example, and research documentation.
