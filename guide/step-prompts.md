# Step prompts

Templates for the subagent prompts each step of a row uses. Fill every `{BRACE}` slot.
`{PREAMBLE}` and `{SEVERITY}` stand for the two shared blocks in section 0. Delete a slot
line that does not apply instead of leaving it empty.

These templates restate the rules of [rules.md](rules.md) and the other `guide/` files for the
step; they add none, and those files win.

## Model and effort per step

Set `model` and `effort` on every subagent call from
[rules.md](rules.md#models-and-effort).

## How to write the slots

- Give paths, commits and file:line anchors, not descriptions of where to look.
- `{ACCEPTED}` lists decisions and earlier findings that are settled, so the agent does not reopen them.
- Delete a numbered check that the row's kind leaves nothing to check, and keep the numbers of
  the rest, so the reviewer reads only what the row can get wrong. On a docs-only row, the
  implementation review keeps checks 1, 4, 5, 6 and 8.
- `{ROW_CHECKS}` holds the row's own pointed questions. Keep them concrete: name the claim and how to test it.
- Keep the reason when you add a rule. A rule with its reason generalizes; a bare rule is read literally.
- Write plain sentences. Do not add capitals or extra emphasis; current models follow normal wording.

## 0. Shared preamble

When: Prepended to every subagent prompt below, with the braces filled in.

`{PREAMBLE}`:

```text
<environment>
Repo: /home/user/cleverly-tmle, branch {BRANCH}. It holds `cleverly`, a TMLE library.
Venv: .venv/bin/python. Plans repo: /home/user/cleverly-beta-plans.
Read the repo's CLAUDE.md if it is not already in your context, and the guide/ file this step names, by
section when it is long. They hold the working rules; this prompt adds only the step.
Never print a data file (.jsonl, .csv, .parquet, .gz): summarize it with a script. Report the
verdict, the findings and the path of any file you wrote; the detail stays in the file.
Machine: 4 vCPU and 16 GB RAM. Run anything longer than a few minutes in the background with its
output redirected to a file, then check its exit status. While you wait, check in foreground steps
at most 4 minutes apart (`sleep 230; <one-line status>`): your prompt cache expires after 5 idle
minutes, and the first call after that re-writes your whole context. Do not pipe a run into tail
or head: the pipe reports tail's exit status and hides a traceback.
{EXTRA_LIMITS}
Scratch files go under {SCRATCH}, never under /mnt/project-files. Delete them before you return
unless your report cites them.
</environment>

<boundaries>
You report only to the session that started you, so do not message the user yourself: the
parent thread is the single voice the user reads.
Plan, review and progress files stay in the plans repo. Never add them to a cleverly-tmle commit.
If the permission check denies a command, stop and report it. Do not retry a variant.
</boundaries>
```

`{SEVERITY}`:

```text
<severity>
- blocker: the result is wrong, a claim is unsupported, or a gate can pass for the wrong reason.
  It must be fixed before the next step.
- major: a gap in correctness, evidence or the row's acceptance that does not invalidate the
  result. It is fixed in this row.
- minor: real but low impact. Fixed when cheap.
- nit: wording or style. Optional.
Report a finding only when it affects correctness, the evidence or the row's acceptance. A
reviewer asked for gaps tends to find some even in sound work, so say "no finding" for a check
that passes instead of filling it. Blockers and majors are fixed in the row, never deferred to a
new roadmap item to save study time (Eric's best-option rule).
</severity>
```

## 1. Planning

When: A row is claimed and has no plan, or needs a replan.

```text
{PREAMBLE}

<inputs>
- Roadmap: docs/roadmap.md, the {ROW} details section, "Eligibility" and "Definition of done".
- Rules: docs/development/contributing.md, testing-strategy.md, method-benchmarking.md and
  docs/architecture-invariants.md. In the plans repo: guide/science.md ("Natural extensions",
  "The linear-remainder check") and guide/studies.md ("Sizing").
- Related material: {RELATED}  (for example sibling plans, or a sources file).
- Decisions already made, not to reopen: {DECISIONS}
</inputs>

<task>
Write the plan for roadmap row {ROW} ({ROW_TITLE}) and save it as
/home/user/cleverly-beta-plans/rows/{ROW}/plan.md, with `Rev 1, {DATE}` as the line under its title.
A reviewer and then an implementer read it with no other context, so it must stand alone.
</task>

<approach>
Read the code you will change before you design against it, and cite it as file:line at {BASE_SHA}.
Cite sources from the published (DOI) version at a locator you read. If you cannot read a source,
say so instead of citing it.
Where the design forks, choose the option that is best on theoretical and statistical merits, and
give the reason. Study cost and rerun time never justify a weaker option or a new roadmap row.
An extension built only from standard steps qualifies. One that needs a new limit theorem, or that
a source records as open, is refused explicitly, with the refusal text in the plan.
</approach>

<plan_sections>
0. Sources read: source, locator, what it gives.
1. Scope: what ships, what is refused and with which text, what is out of scope.
2. Theory: estimand, identification, influence curve, remainder. Say whether the remainder has the
   linear-remainder form. If it does, name the cases where intervals ship (H1, H2 or a known
   mechanism) and the withholding status elsewhere.
2a. Early challenge (a row in that trial): the four answers of guide/process.md, "Early challenge".
   Run the check that could show the idea cannot work before you write the rest. If it fails, stop
   and report that instead of a plan.
3. Code: files and interfaces, with file:line anchors.
4. Tests: exact-law witnesses. For each sign, mask, guard or counterfactual block that can vanish
   at the truth, a nonzero witness or a mutation control that fails when it is wrong.
5. Studies: per study, the law; each control and the failure it targets; the ladder and per-fit
   cell sizes; replications with computed pass probability (at least 0.90 per calibration cell and
   for all gated cells together) and control power; the comparator and its pinned version; the declared red-cell reading; the
   CPU-hour budget.
6. Plots and assessment: for each new estimator, engine, target or option, every public plot
   (cleverly.plotting) and every refutation, validation and sensitivity operation, each marked
   supported (with the test that draws or runs it), refused (with the reason code and text, and
   the roadmap id when the code is IMPLEMENTATION_GAP or INFERENCE_GAP), or unchanged because
   the option changes nothing the operation reads (say why). Name the kinds it adds to KINDS in
   tests/unit/_capability_sweep_support.py and its entry in the plot result matrix
   (tests/unit/test_plotting_result_matrix.py, once Fix-13 merges), or the owned exemption and
   why. List every
   result class, fitted method, engine, target family, estimand and support-key value it adds.
7. Docs: every page that changes, and the roadmap edit (a delivered row leaves docs/roadmap.md).
8. Order of work and dependencies on other rows.
9. Open questions, each with your recommended answer.
</plan_sections>

<output>
Return at most 25 lines: scope in two sentences, the linear-remainder verdict, studies with
budgets, and open questions with your recommendations.
</output>
```

## 2. Plan review

When: A plan revision is ready for review.

```text
{PREAMBLE}

<context>
Plan: /home/user/cleverly-beta-plans/rows/{ROW}/plan.md, rev {REV}, at plans main {PLAN_SHA}.
Code at {SHA}.
Accepted already. Do not re-raise these unless you find one wrong, and then say what is new:
{ACCEPTED}
{PRIOR_REVIEW}  (a repeat review only: the previous review file, its remediation table, and
`git -C /home/user/cleverly-beta-plans diff {PRIOR_PLAN_SHA} {PLAN_SHA} -- rows/{ROW}/plan.md`.
Check each fix and the sections it touched; do not re-review unchanged sections.)
</context>

<task>
Review the plan as an adversarial statistician and code reviewer. Your verdict decides whether
implementation starts, so look for what would make the code wrong, a study uninformative or a
claim unsupported. Do not edit repository files. Write the review to
/home/user/cleverly-beta-plans/rows/{ROW}/{OUTPUT_FILE}, which is plan-review{REV_SUFFIX}.md, or
independent-plan-review.md for an independent challenge. An independent reviewer forms its findings before
it opens the row's other reviews.
</task>

<checks>
1. Code claims: open every file:line the plan cites and check it. Never judge code you have not
   opened.
2. Theory: estimand, identification, influence curve and remainder are right. The linear-remainder
   verdict passes the test in guide/linear-remainder-audit.md. Intervals ship only where the cited
   theory holds.
3. Sources: each locator says what the plan says. Preprint and published numbering differ.
4. Scope: each extension is built from standard steps. Unsupported but well-posed compositions are
   refused explicitly. No choice trades statistical quality for study time.
5. Tests: every component that can vanish at the truth has a nonzero witness or a mutation control
   that can fail.
6. Studies: each control can show its failure and is powered; pass probabilities and cell sizes
   are computed, not copied from a sibling; the red-cell reading is declared before the run.
7. Plots and assessment: every new estimator, engine, target or option has an answer for each
   plot and each refutation, validation and sensitivity operation. A supported answer names a
   test; a refusal has its code and text, and a gap code names its roadmap id; "unchanged"
   says why. No answer is left implicit, and the new sweep kinds and plot matrix entries are
   named. Check the plan's list of added result classes, methods, engines, families, estimands
   and support-key values against the code it changes.
8. Docs: the page list is complete. Grep docs/ and tests/ for references to the row.
9. Open questions: answer each.
10. Nuisances: the plan meets the four points of "The nuisance standard" in
   guide/science.md. Name each learner the plan ships or reads, and why the standard allows it.
11. Early challenge (a row in that trial): section 2a answers all four questions. Rerun its
   feasibility check, look for a route the list leaves out, and try inputs of your own that could
   break the rule.
{ROW_CHECKS}
You may run small checks to settle a claim: under 5 minutes, at most 2 processes, scratch only.
Give the command and its output for every number you report.
</checks>

{SEVERITY}

<output>
In the file: a verdict line first (implement / amend then implement / replan), the plans commit
{PLAN_SHA} you read, counts per severity, a table of verified plan claims (claim, verdict), then
numbered findings. Each finding has a severity, evidence (file:line, or a command and its result)
and a concrete remediation.
Return at most 25 lines: the verdict, the counts, and each blocker and major finding in one line.
</output>
```

## 3. Plan remediation

When: A plan review is in.

```text
{PREAMBLE}

<task>
Revise /home/user/cleverly-beta-plans/rows/{ROW}/plan.md to rev {NEXT_REV} so that it resolves every
finding in {REVIEW_FILE}. Git history keeps rev {REV}; do not copy it.
</task>

<approach>
Adopt each finding, or reject it with a reason grounded in theory, code or a measurement. Study
time is never a reason to reject one.
When a finding changes the theory, a study law or the scope, re-read every section it touches,
not only the paragraph it names.
Rewrite the sections a finding changes in place and delete the text they supersede. Set the line
under the title to `Rev {NEXT_REV}, {DATE}`, and add no changes section: git keeps rev {REV}
(guide/process.md, "Revising a plan").
Append to {REVIEW_FILE} a remediation table: finding id, adopted or rejected, the section
changed, and the reason for each rejection.
</approach>

<output>
Return at most 15 lines: counts adopted and rejected, each rejection with its reason, and whether
the plan needs another review. It does when the review had a blocker or major finding, or the
theory, a study law or the scope changed (guide/process.md, "Repeating a review"). A row in the
early challenge trial follows the repeat rule of "Early challenge" there instead.
</output>
```

## 4. Implementation

When: The plan is final and, for a row in the early challenge trial, its independent challenge is
checked and closed. One prompt per stage when the row is large.

```text
{PREAMBLE}

<context>
Plan: /home/user/cleverly-beta-plans/rows/{ROW}/plan.md, rev {REV} (final), and its review
{REVIEW_FILE}. Progress log: rows/{ROW}/progress.md. Base: {SHA}.
This prompt covers {STAGE}: {STAGE_SCOPE}
Out of scope here: {OUT_OF_SCOPE}
Existing code to follow as a pattern: {EXAMPLE_FILES}
</context>

<task>
Implement {STAGE} as the plan specifies. Commit to {BRANCH} and push after each meaningful step
(a passing test, a finished piece of the stage), not only at the end: the session can stop without
warning, and the parent must be able to resume from the pushed branch.
End each commit message with these trailers: {TRAILERS}
</task>

<approach>
- Read the code you change, and its tests, before you edit.
- Build what the plan and correctness need, nothing more: no helpers for one-time use, no
  migration code or aliases (CLAUDE.md "Compatibility").
- Write the witnesses and mutation controls the plan names. Before you mutate source to prove a
  witness, copy the file outside the repo with its sha256; restore it and check the hash after.
- A test must check the behaviour for every valid input, not the cases at hand. If a test or a
  plan step looks wrong, stop and report it instead of working around it.
- Where the plan is silent or wrong, take the option best on theoretical and statistical merits.
  Record the decision and its reason in rows/{ROW}/progress.md.
- Do not run a registered study. It goes to a runner thread or the local queue after the design
  review.
</approach>

<verify>
Run each of these and record the command and its result: ruff format and ruff check over the tree;
mypy; the tests you added or changed;
tests/unit/test_sweep_coverage.py and the plot result matrix; the other tests of the modules you
changed. Never run the full or fast suite in a cloud session: it chokes the machine, and CI runs it
on the PR. When docs changed, python -m tests.prose (judge each finding in tests/prose-report.md)
and nox -s docs; write the draft PR body, waiver lines included, to rows/{ROW}/pr-body.md and run
python -m tests.docs_impact --worktree --body-file on it, fixing each page it lists or adding a
waiver with its true reason (docs/development/pull-requests.md, "Bring the docs up to date").
Fix root causes. Do not silence a check.
</verify>

<output>
Append a dated entry to rows/{ROW}/progress.md. Return at most 25 lines under these headings:
Commits; What it does; Validation (commands and results); Decisions to review; Still open.
</output>
```

## 5. Implementation review

When: A stage or the whole row is implemented.

```text
{PREAMBLE}

<context>
Diff: git diff {BASE}...{HEAD} on {BRANCH}. Ignore files that arrived by merging main.
Plan: /home/user/cleverly-beta-plans/rows/{ROW}/plan.md, rev {REV}.
Accepted already, not to re-raise unless wrong: {ACCEPTED}
Known state, not to report: {KNOWN_STATE}  (for example: study not yet run, grid row missing)
{PRIOR_REVIEW}  (a repeat review only: the previous review file and its remediation table. Check
each fix and the code it touched; do not re-review unchanged code.)
</context>

<task>
Review the implementation. You see the diff and the criteria below, not the reasoning that
produced the change, and that fresh view is the point. Read only: no edits, commits or pushes.
Write the review to {OUTPUT_FILE} (independent-review.md for an independent review). An independent
reviewer forms its findings before it opens the row's other reviews.
</task>

<checks>
1. Plan conformance: each plan item is built, and nothing outside the plan changed.
2. Correctness: signs, masks, guards, fold handling, refusals and the computed estimand match the
   plan's theory. Trace one realistic input through each changed path.
3. Tests: each claim has a test that fails if the claim is false. Each component that can vanish
   at the truth has a nonzero witness or a mutation control; run one or two to see them fail.
4. Claims in docs and docstrings: each is backed by code, a test, an artifact or a cited source,
   and states its conditions. Every number matches its artifact exactly.
5. Project rules: CLAUDE.md (compatibility, numpydoc, documentation writing, provenance),
   docs/architecture-invariants.md, Python 3.11 to 3.13 differences, rtol pins for Linux floats.
6. Pattern: for each defect, search sibling modules for the same pattern and list every instance.
7. Plots and assessment: the kinds and plot matrix entries the plan names exist, and
   tests/unit/test_sweep_coverage.py and the plot matrix pass with no new exemption. List each
   exemption the diff adds; each names a reason and an owning row that is open (rows/<ID>/row.md). Each refusal the plan names is what the
   capability row or the plot raises, with the same text.
8. Docs impact: run python -m tests.docs_impact --worktree --body-file rows/{ROW}/pr-body.md. Each
   edited page now says what the code does. Each waiver's reason is true: read the page. An `all`
   waiver over more than three pages: read at least the first three. Any map change (an area
   narrowed, a module moved to INTERNAL) is justified.
9. Nuisances: the diff meets the four points of "The nuisance standard" in guide/science.md.
   Grep the diff for learner classes, `learner_family`, `nuisance_class`, `learners=` and
   `default_library`, and check each read against point 2.
{ROW_CHECKS}
</checks>

{SEVERITY}

<output>
In the file: a verdict line first (merge after fixes / needs another review), counts per
severity, a short "verified, no finding" list, then findings. Each finding has a severity,
file:line, the input or state that makes it fail, and the smallest fix.
Return at most 25 lines: the verdict, the counts, and each blocker and major finding in one line.
</output>
```

## 6. Review remediation

When: An implementation review is in.

```text
{PREAMBLE}

<task>
Resolve every finding in {REVIEW_FILE} on {BRANCH}, commit and push.
End each commit message with these trailers: {TRAILERS}
</task>

<approach>
- Fix each blocker, major and minor finding. Fix a nit when it is plainly correct.
- Reproduce a defect with a test that fails before the fix and passes after.
- When the fix gives a registered study a reason to rerun (it fixes the study, or gives strong
  reason its passing result is false; plans `guide/studies.md`, "When a study reruns"), regenerate
  that study in this row. A study the fix only moves stands: add its `recorded-before.md` row.
  Do not open a roadmap item for it.
- Reject a finding only with a reason from code, theory or a measurement.
</approach>

<verify>
Run the same checks as the implementation step and record each command and its result.
</verify>

<output>
Append to the review file a table: finding id, fixed in commit or rejected, and the reason.
Return at most 15 lines: counts fixed and rejected, each rejection with its reason, and whether any
fix touched theory, a study or a statistical claim. The parent runs another review when the review
had a blocker or major finding, or a fix touched theory, a study or a statistical claim
(guide/process.md, "Repeating a review"). A row in the early challenge trial follows the repeat rule
of "Early challenge" there instead.
</output>
```

## 7. Pre-queue study design review

When: Before any study is queued or re-queued (Eric's rule). Fix the findings before queuing.

```text
{PREAMBLE}

<context>
Study: {STUDY} (row {ROW}), declared at {SHA}. {HISTORY}  (for a re-queue: what each earlier run
showed and what changed since)
Modules: primary {PRIMARY}; properties {PROPERTIES}; law {LAW}; design test {DESIGN_TEST};
R runner {RUNNER}; comparator {COMPARATOR} at {VERSION}.
Rules a study must meet: docs/development/method-benchmarking.md and testing-strategy.md, and in
the plans repo guide/studies.md ("Sizing", "Red cells", "Design rules") and guide/science.md
("The linear-remainder check").
Accepted already, not to re-raise unless wrong: {ACCEPTED}
{PRIOR_REVIEW}  (a repeat review only: the previous design review and the fixes since. Check each
fix and the cells it touched.)
</context>

<task>
Review the study's design before it runs. A run takes a runner machine for hours, so a flaw found
now saves a rerun and a delay for every other row.
Read only on the repo. Probes go under {SCRATCH} and stay small: a few fits, never a whole study.
</task>

<checks>
For every cell of the study:
1. Law: the estimand is well defined. Truths and efficiency bounds are exact; recompute at least
   two independently. Positivity holds. Expected events, followers or rows per node, arm and fold
   cell are adequate at every rung.
2. Controls: each control fails in the direction it targets, by a margin its replications can
   detect. The misspecified nuisance sits on a term that matters, not on an instrument. Compute
   each control's power.
3. Ladder: the smallest rung is large enough for the learners and for each per-fit cell.
4. Pass probability: for each gated cell, the probability it passes when the estimator is correct
   (at least 0.90 for calibration cells), and the probability that all gated cells pass together
   (at least 0.90, `guide/studies.md`, "Sizing"). Compute them; never copy R from a sibling study.
   Approve or reject the diagnosis of each cell declared as an expected red, and check the
   false-pass rate of a sequential rule over all its looks.
5. Something to measure: no check is vacuous on this law. Look for saturated regressions under
   binary covariates, a projection that never binds, a contrast that is zero by construction,
   weights that do not vary, and a reference equal to its plug-in. If the remainder has the
   linear-remainder form, one cell sits on a non-H1 law with an estimated index.
6. Comparator: same estimand, learners, bounds and tolerances. The paired rows can fail for a
   cleverly that skips targeting or misorders a node.
7. Declaration: the red-cell reading and the publication policy are declared before the run.
8. Nuisances: the arms follow "Nuisances in estimator studies" in guide/studies.md, and no
   cell gates or labels a learner (guide/science.md, "The nuisance standard").
</checks>

<severity>
- blocker: a check is vacuous, a gate can pass for the wrong reason, or the run would have to be
  repeated.
- should-fix: weakens the evidence without voiding it.
- nit: optional.
For each finding, say whether its fix changes the declaration. The parent repeats this review
after the fixes while it finds a blocker or should-fix (guide/process.md, "Repeating a review").
</severity>

<output>
Write the report to {SCRATCH}/design-review.md; the parent commits it to the plans repo as
rows/{ROW}/design-review.md. Start with a verdict: queue as is / queue after fixes / redesign. Then a
table with one row per gated cell (pass probability, control power, smallest cell size) and the
probability that all pass together. Then
findings with evidence (file:line and computed numbers) and the smallest fix.
Return at most 25 lines: the verdict, the counts, and each blocker in one line.
</output>
```

## 8. Local study queue request

When: The design review is remediated, the declaration is pushed, and guide/studies.md ("Where a
study runs") places the run locally (otherwise use "Runner briefs" in guide/studies.md and
include the relevant parts of [the VM guide](study-vm.md) when Google compute is assigned).

```text
Before you add the row, confirm each of these:
- The pre-queue design review is done, its findings are fixed, and it is committed as
  rows/{ROW}/design-review.md.
- For a row in the early challenge trial, the independent review of the finished change is checked and
  its findings closed. This holds for cloud and Google runs too.
- The declaration commit is pushed, the tree is clean, and HEAD equals its upstream.
- git ls-files --eol shows every hashed input as LF.
- The red-cell reading is declared in the study module or the plan.

Then add queue/{N}.md ({N}: the number `python tools/tracker.py` prints), one line per key:
---
study: {ROW} / {STUDY}
branch: {BRANCH} @ {SHA}
command: {FULL COMMAND with --output, --jobs, any --reference-* and --cache flags an R comparator run needs, and the thread env vars}
budget: {CPU-HOURS}
reading: {WHERE THE READING LIVES}; design review: rows/{ROW}/design-review.md
status: queued
---

Name the run's folders outside the repo (--output, --cache, the driver's run scratch) in a
"Scratch:" line in rows/{ROW}/progress.md, so the queue thread and close-row can delete them.
In `command:`, say what the local queue thread does on failure: stop, record the error and log
path in `status:`, and do not edit artifacts or ledgers by hand.
```

## 9. Post-run review and red-cell diagnosis

When: A study run is committed and any cell or gate is red.

```text
{PREAMBLE}

<context>
Study {STUDY} (row {ROW}). Declaration {DECL_SHA}; artifacts {ARTIFACT_SHA}.
Declared reading: {READING}
Red cells and failed gates: {RED_LIST}
Run history: {HISTORY}
</context>

<task>
Classify each red cell as an estimator defect, a design defect (the cell measures the wrong
thing), or a finite-sample red. The class decides whether code is fixed and the study
re-declared, or whether the cell goes to reporting with an owner, so the evidence must be strong
enough to act on. Read only on the repo; probes under {SCRATCH}.
</task>

<approach>
- Check git order first: the declaration and the reading precede the run.
- For each red cell, write down competing explanations, then run the smallest probes that tell
  them apart: fixed seeds, n at most 8,000, under 4 GB. Note how each result moves your view.
- A calibration red is finite-sample only when its 99% SE-ratio interval contains 1, its coverage
  is consistent with 0.95, and no defect is found. Confirm any under-coverage reading on at least
  3,000 disjoint draws.
- A defect is fixed and re-run under a fresh declaration. It never ends as an owner row.
- Never propose a change whose effect is to make the test easier to pass: moved margins, more
  replications to buy a pass, a weaker law, dropped or relabelled cells, oracle substitution.
</approach>

<output>
Write rows/{ROW}/postrun-review.md in the plans repo: a verdict line, then one section per red cell with
its class, the probes and their results, and the fix or the owner. Say whether a re-declaration
is needed and what it changes.
Return at most 25 lines: the verdict and each cell's class in one line.
</output>
```

## 10. Sync with main

When: GitHub shows a conflict, or a failing check needs main. Do not merge main into an open PR
only because main moved: that cancels and requeues CI runs.

```text
{PREAMBLE}

<context>
Branch {BRANCH} (row {ROW}: {ROW_SUMMARY}). Main is at {MAIN_SHA}.
What this row built, from rows/{ROW}/progress.md: {ROW_INVARIANTS}
What main brought in: {MAIN_CHANGES}  (read git log -p ORIG_HEAD...MERGE_HEAD for each
conflicting hunk)
</context>

<task>
Merge origin/main into {BRANCH}, resolve every conflict, and complete the merge commit with these
trailers: {TRAILERS}. Do not push; the parent pushes after it reads your summary. Use a merge, not
a rebase, so that other checkouts of the branch stay valid.
</task>

<approach>
- Keep both sides' behaviour in every hunk. When main adds a new reader or path that the row's
  invariants cover, port it to the row's design.
- When both sides changed the same logic and keeping both is impossible, choose on theoretical
  merits, pin the choice with a test, and list it under Decisions.
- Regenerate lockfiles and generated files with the repo's tooling, never by hand.
</approach>

<verify>
Run ruff format and ruff check over the tree, mypy, the row's tests, main's new tests in the
conflicting areas, and the other tests of the modules the merge touched (never the full or fast
suite in a cloud session; CI runs it). Fix what the merge breaks.
</verify>

<output>
Return at most 15 lines: the merge commit, each conflict file and how it was resolved, Decisions,
and any test still failing by test id.
</output>
```

## 11. Open the PR and merge

When: Every study for the row has finished and its results are committed.

```text
Open the PR only when every item holds:
1. Every study for the row has run, and its artifacts are committed and pushed. A PR opened earlier
   is closed with a one-line note and reopened once the results are in.
2. The implementation review is remediated, and any re-review it triggered is done. A statistical
   row's independent review is checked and its findings closed (guide/process.md, "Early challenge").
3. When the diff adds or changes a statistical claim in theory or method-property docs, those
   claims had their own review. Otherwise this item does
   not apply.
4. The targeted tests pass on the branch (CI runs the full suite), and GitHub shows no conflict
   with main.
5. The docs review is done (guide/process.md step 6): `python -m tests.docs_impact` passes with
   the PR body you will open with, and that body carries the waiver lines.

Open the PR with the repo's template (docs/development/pull-requests.md), assign Eric without
requesting his review, and watch it.

Merge when every item holds:
1. Every CI job on the current head finished green (running or cancelled is not green).
2. The base PR this branch depends on is merged.
3. GitHub reports the PR mergeable with no conflicts, read after the last push.
Then merge it (admin merge). Resolve conflicts and refused merges as guide/process.md
"Conflicts and merges" says; Eric does not need to be asked.

After the merge:
- Tell the coordinator, and cancel CI runs left on merged or closed PRs.
- Check main CI on the merge commit and fix any red.
- Close the row in this repo (guide/process.md, "Closing a row") through a plans PR, and merge it.
- Reply with the merge, and name the next free row (python tools/tracker.py --free).
```

## 12. Coordinator brief for a new row thread

When: The coordinator starts a thread on an unblocked, unclaimed row, or on a row's next phase
after its phase handoff.

```text
Row {ROW} ({ROW_TITLE}) is ready for its {PHASE} phase
(plan | implementation | studies | PR; guide/process.md, "Phase threads").
Deliver this phase, then hand off as that section says. Start with cleverly-beta-plans README.md. Use guide/step-prompts.md for each
subagent step, and guide/rules.md for gates and merges.
Where it stands: {STATE}  (plan revision and review files, branch, which dependencies are merged)
Default I'm picking: {FORK_AND_CHOICE}
Shared files: {OWNERSHIP}  (who owns any queue item or plans file this row touches)
Stay handoff-ready: push after each meaningful step, and keep the plan, row.md and
progress.md "Current state" current through plans PRs (guide/process.md, "Handoffs").
```
