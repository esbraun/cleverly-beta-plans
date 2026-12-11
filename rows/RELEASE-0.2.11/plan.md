# Release 0.2.11: the adversarial-audit release

Rev 2, 2026-12-07 (plan review 1 remediated: `plan-review-1.md`). Owner: cloud thread "Plan release after audit work". Eric asked on
2026-12-07 04:19Z: "lets prioritize all audit/remediation rows. plan the next pypi release for
when all audit related work is finished." This plan says when the release may be cut (the gate),
what it ships, and the steps. It is not cut until the gate in section 1 holds. The thread that
owns it keeps section 2 current as audit rows close (section 7).

## 1. The gate

The release PR opens only when every line below holds on cleverly-tmle `main`. Each line is checked
from git and GitHub, not from TRACKER alone (TRACKER can lag; README "Git and GitHub are the final
word on state").

| # | condition | how it is checked |
| --- | --- | --- |
| G1 | Every audit row X145 to X183 is closed: its audit phase ended (audit plan [section 5](../../external-review/library-audit-2026-12-06/README.md#5-how-an-audit-row-runs) "Done"), its minors PR merged or its minors handed to a named owner (audit plan section 5), and `close-row` moved it to `archive/INDEX.md` | each ID appears in `archive/INDEX.md` and not in TRACKER's open rows |
| G2 | Every blocker and major `<ID>-F<n>` has its fix **merged on main**, including those handed to another owner: a scaling row (for example X150-F8 to X136, X168-F5 to X137) or another audit row. A fix handed to an open feature row whose branch is paused more than 3 days goes to main through the fix flow (audit plan section 5), so no feature row holds the release. A hand-off closes the audit row (G1) but not this line | list every blocker and major from the `Severity:` lines in `findings/` (TRACKER's fix table can miss one: X182-F5 was absent on 2026-12-07); for each `<ID>-F<n>`, find its merged cleverly-tmle PR by title or body with `gh api` search; the finding's disposition and the fix table must agree |
| G3 | A finding whose fix needs new theory became an F item: its refusal is merged (the refusal is the fix, audit plan section 6) | the F item's line names the merged refusal PR |
| G4 | Every smoke alarm filed as a declared study (for example X150-F5) is run, read, and its verdict applied or the alarm cleared on the record | the study's reading file and registration PR |
| G5 | Every registered study an audit fix moved is regenerated and registered on main, and no validation-grid row an audit fix turned red is open without its owner's acceptance in the roadmap's Red-cell owners table | each audit fix PR states `study moved: none` or `study moved: <study> regenerated in #N` in its body (rule in audit plan section 6; fix PRs merged before 2026-12-07 05:00Z predate it, so the release thread reads their diffs for study files instead) (the fast suite's verdict recomputation re-reads committed artifacts, so it cannot see a study that should have been regenerated and was not); the release thread reads those lines for every fix PR, asks the owner where one is missing, and checks the Red-cell owners table |
| G6 | The X145 fuzz observations routed to later rows (X153, X155, X156, X157, X158, X162, X166, `rows/X145/progress.md`) and the coordinator's routed items (X180, X181 open figures, X166 X146-F9) were filed or cleared by the owning rows | covered by G1 for the owning row; listed here so none is dropped |
| G7 | `main` is green at the cut commit: every check `success`, none `cancelled` or skipped by failure. No accepted red exception carries over unless Eric names it | the workflow runs on the cut SHA and `actions/runs/<id>/jobs` (the check-runs endpoint returns nothing for main from the cloud) |
| G8 | No minor or nit is left without a merged fix or a recorded owner. Minors may be handed to a named owner (audit plan section 5); handed minors do not hold the release | each audit row's coverage and minors PR |

What does **not** gate the release:

- The scaling rows' own 1M x 500 work (X136 to X143 confirmations and comparison plans beyond the
  audit-filed fixes in G2). Those are priority rows but not audit fixes.
- Rows outside the audit: X94 part D (#1016), X131 Parts B and C, X132 Part C, X54 (l) S-l2 and
  S-l3, X133, X144, the remaining X6, X11 and X5 work. Whatever of these has merged at the cut
  ships, with its notes; none is waited for and none is hurried.
- R comparator runs (never block; guide/science.md). Docs keep the "Python property evidence,
  comparator runs pending" label until they land.
- A minor or nit filed after the gate first holds: it goes to the fix flow and the next release.
  A blocker or major filed before the tag holds the release until its fix merges, as Eric asked
  for all audit work to be finished first.

**Scope cut (Eric, 2026-12-11 19:47Z, decision card "In-flight rows plus fixes").** G1 and G2
apply to the rows with active work: X138, X151, X158, X161, X164, X169 and X171. They also apply
to these small fixes, which get threads now: X147-F13, X157-F7, X168 minors and X182-F8. These rows
move to 0.2.12 and do not hold this release: X153, X166 and X179, whose audits never ran, and X154,
which waits on X141. X148-F11 also moves to 0.2.12. It is a rerun on the local queue, and the local
queue item stays as it is. The rows that move stay open in TRACKER.

## 2. Gate status (keep current)

Snapshot 2026-12-07 10:00Z, from TRACKER on plans main fe7e664 and the open PRs.

| wave | rows | state |
| ---: | --- | --- |
| 0 | X145 | closed (plans #1416) |
| 1 | X146 (closed, plans #1415), X147, X148, X149, X150, X163, X168, X172, X182 | audits filed; fixing. X146 fixes all merged (#1018, 43bc455a; C4/C5 reading left). X163 fixes all merged (#1014, #1009, #1020; two scale runners left). X148 minors merged (#1015); F7 in #1025. X147 #1013 green, merge waits on Eric. X168-F6 merged (#1021). X168's default-learner 100k x 100 survival cell timed out at 5 h (possible finding). Merged: X146-F1/F2/F3/F8 (#1006, #1008), X147-F1/F2 (#1007), X147-F3 (#1004), X151-F2 (#1012), X163-F1 (#1014), X163-F4/F6/F7 (#1009). Open PRs: #1005 X149-F1, #1010 X182-F5, #1011 X172-F2, #1013 X147 minors, #1017 X149 minors, #1019 X150 minors, #1023 X151-F12, #1024 X151-F11, #1025 X148-F7 |
| 2 | X156, X158, X159, X175, X176, X177, X178, X180, X181 | all staffed (09:37Z); X180 audit done, 7 minors (plans #1430) |
| 3 | X151 (auditing early: F1 blocker open), X152, X153, X154, X155, X157, X160 | X151 auditing; the rest not started |
| 4 | X161, X162, X164, X165, X170, X173, X179, X183 | not started |
| 5 | X166, X167, X169, X171, X174 | not started |

Blockers and majors (from the `Severity:` lines in `findings/`, 2026-12-07 10:00Z; wave-2 rows from their threads, files not yet on main):

| finding | severity | state |
| --- | --- | --- |
| X147-F1 | blocker | merged #1007 |
| X151-F1 | blocker | open (X151 thread; D2 shards done, reading next); X150-F5's alarm is this finding |
| X151-F2 | blocker | merged #1012 |
| X151-F6 | blocker (raised from minor) | open, X151 |
| X151-F12 | blocker | PR #1023 in CI, X151: weighted two-phase reads `supported` with no registered evidence |
| X182-F5 | blocker | PR #1010 open; added to the fix table with F7 (plans #1412) |
| X146-F1, F2, F3, F8 | major | merged #1006, #1008 |
| X146-F9 | major | open, owner X166 |
| X147-F2 | major | merged #1007 |
| X147-F3 | major | merged #1004 |
| X149-F1 | major | PR #1005 open |
| X151-F11 | major | PR #1024 in CI, X151: `keep_learners` crash on two-phase, case-control and replicate refits |
| X150-F8 | major | handed to X136 (plan rev 1, plans #1408) |
| X163-F1 | major | merged #1014 |
| X163-F4 | major | merged #1009 (b90d68cc) |
| X168-F4 | major | open, after X163-F4 |
| X168-F5 | major | handed to X137 (plans #1409) |
| X168-F6 | major | merged #1021 (519ab466) |
| X172-F1 | major | open |
| X172-F2 | major | PR #1011 open |
| X172-F10 | major | open |
| X158-F1 | blocker | X158 fixing: stratified dose MSM slopes read `supported` at 0.83 to 0.86 coverage |
| X158-F2 | major | X158 fixing: dose MSM plug-in and influence function disagree |
| X159-F1 | blocker | X159 fixing: EP learner reads `supported` on outcome types never measured |
| X175-F1 | major | open: stratum benchmark crash |
| X175-F2 | blocker | handed to X143 (new thread): `simulated_confounding` memory at 100k |
| X176 (2 majors) | major | open: gamma license beyond the measured study; `tipping_gamma` on a ratio searches the wrong null |
| X176 (scale) | major | handed to X143: continuous marginal bounds unusable at 100k |

## 3. Version

**0.2.11.** `docs/development/releases.md` keeps the `0.2.N` series with patch-only increments,
and Eric confirmed the series on 2026-11-30 (no 0.3.0). The audit changes many results (new
refusals, relabels, corrected intervals), but the library promises no backward compatibility, so
the version number does not mark it; the Upgrade notes do. If Eric chooses to end the series, the
version is his call (releases.md "The maintainer chooses the next policy").

## 4. X2 (#951, #979): included

The X2 code is already on main: #951 merged 2026-11-30 23:00Z, before the 0.2.10 release commit
(1dce53c1), so it is in the 0.2.10 wheel; it was left out of the 0.2.10 notes. #979 (PR 2:
LTMLE, SDR, IPSI and binned-survival replicate variances) merged 2026-12-02. Nothing can be held
back without a revert, and both PRs' Python studies are registered (S1 `replicate-weight-tmle`,
S2 `replicate-weight-ltmle`). So 0.2.11 announces `ReplicateDesign` and the replicate variances
under "Added", once these audit pieces are in (they are inside the G1/G2 gate anyway):

- X151-F2 (JK1 columns declared BRR, refused by deletion pattern): merged #1012.
- X151's replicate-variance checks at R0 and its remaining findings; X149's replicate plumbing;
  the replicate cells of X163, X164, X157 and X168 (roster "Survey replicate-weight variances").

The bullet states the estimand (the variance of the tilted estimand, roadmap X2), the supported
designs and their floors as the registered rows give them, and "R comparator runs pending" until
X2's comparators land.

## 5. Release-notes skeleton

File: cleverly-tmle `docs/development/release-notes-0.2.11.md`, built from the template in
`docs/development/release-notes-template.md`. Every bullet is written from the merged diff at the
cut and checked against it; the list below is the candidate set as of this revision (PRs merged
since v0.2.10's commit 1dce53c1), not text to paste. Process-only PRs (CI time, red-main fixes
with no shipped behavior, comparator registrations that change only evidence pages) are left out
or folded into one line.

```markdown
# cleverly 0.2.11

This release fixes the findings of an adversarial audit of every estimator, refutation,
sensitivity analysis and plot, and adds survey replicate-weight variances.

## Upgrade notes

- Results saved by an earlier release load with a `VersionMismatchWarning`, and the load does not
  migrate them. Fit each analysis again with this release.
- Calls that earlier releases accepted and now refuse, each with what to do instead (from the
  audit fixes: named column selection in learners (#1008), missing cluster identifiers of any
  dtype (#1004), replicate columns whose zero pattern contradicts the declared type (#1012), a
  band over clustered estimates without cluster codes (#1005), ... one bullet per refusal).
- Results whose label or number changes for the same call (for example a fixed `g_bounds`
  narrower than every covered bound now reads experimental (#1010); the case-control placebo is now
  a null (#1011)); refit and recheck.

## Added

- `ReplicateDesign`: survey replicate-weight variances for point TMLE (#951) and for LTMLE, SDR,
  IPSI and binned survival (#979).
- Incremental (IPSI) mediation effects (X5 PR 2, #983).
- Clustered interval floors for every point estimand (X54 (l), #1001).
- Learner checks: continuous-dose fits (#982), longitudinal fits (#997), the remaining result
  families (#999); survival and censoring calibration of continuous-time fits (#991);
  inverse-weight calibration and tested balance, point (#998) and over time (#1003).
- The reassignment refutation (#990).
- History-dependent effects: `BlipProjection` (X99, #974); the nested Riesz engine,
  `method="riesz_tmle"` (R1, #973); the Deep LTMLE joint learner, experimental (X94 C, #969).
- Anything else merged before the cut (X94 D, X131 B/C, X132 C, ...).

## Changed

- Continuous-time survival scale: exact fast Cox information, linear memory guard, threaded
  nuisance fits (#992); the longitudinal walk streams over row blocks (#994).
- Memory and scale fixes from the audit and the scaling rows it fed (X136, X137, ...).
- Method and capability tables link every row, grouped by data shape (#970).

## Fixed

- One bullet per audit blocker and major, grouped by area (learners, study API, results, inference,
  point TMLE, sampling designs, longitudinal, survival, refutation, sensitivity, plots, ...), each
  saying what earlier versions did wrong and when it mattered.
- Pre-audit fixes since 0.2.10: Cox convergence flag on large event counts (#981), atmle lasso
  fallback on near-duplicate columns (#980), counterfactual survival underflow (#986, #989), the
  survival walk's held pair on retry (#996), beta quantiles (#995).
- Minor audit fixes as one bullet per area, not one per finding.

## Packaging and compatibility

- (only if a dependency floor or extra changes before the cut)

## Contributors

- (new contributors only; drop the section if none, template step 6)

**Full diff:** [`v0.2.10...v0.2.11`](https://github.com/esbraun/cleverly-tmle/compare/v0.2.10...v0.2.11)
```

Release notes skip the examples (decisions 2026-11-23).

## 6. Steps

### 6.1 When the gate holds (cloud release thread)

These steps carry out releases.md "Review a release" steps 1 to 5 (notes, version, notebooks,
checks, merge); 6.2 carries out steps 6 to 8 (tag, both publishing environments, GitHub release).

1. Re-check G1 to G8 from git and GitHub; record the cut SHA and the check in `progress.md`.
2. Ask the coordinator for a merge freeze on cleverly-tmle `main` from the release PR's opening to
   its merge (a few hours). A PR that merges anyway means the release PR takes `main` once and
   re-executes every notebook again; do not repeat that merge for later PRs (project rule against
   merging main into an open PR repeatedly).
3. Branch from the cut SHA. Set `__version__ = "0.2.11"` in `src/cleverly/_version.py`; commit.
4. Write the notes (section 5) from the diff of `1dce53c1..<cut>`; add
   `release-notes-0.2.11` to the history list and the toctree in `docs/development/releases.md`;
   commit.
5. Re-execute all 28 example notebooks from that commit, one at a time, committing each:
   `python scripts/execute_notebook.py docs/examples/<stem>.ipynb`. TWINS needs
   `--timeout 5400` on 4 cloud cores (its refutation cell passes the 900 s default); the other 27
   take about 30 minutes together. If TWINS's data host is down, run it on Eric's laptop or wait;
   do not skip it. Read every changed output; update prose that quotes a number that moved (audit
   fixes change some numbers on purpose; each moved number is checked against the fix that moved
   it). Push after each notebook.
6. Targeted local checks only (never the full suite in the cloud): the fast tests of the notebook
   stamps and tutorial semantics for each notebook, the slow refit check of each notebook
   (`pytest -q tests/unit/test_documentation_runtime.py -k <stem> -m slow`, CLAUDE.md), `nox -s docs`, and
   `python -m tests.docs_impact --worktree --body-file <draft body>`.
7. Open the release PR "Release 0.2.11: the adversarial-audit fixes" (attribution header, assign
   esbraun, no review request). Implementation review (Opus medium) compares the notes with the
   full diff, bullet by bullet (template step 7); remediate until clean.
8. Green CI (all checks success, package gates included): admin-merge as a **merge commit** (never
   squash). Record the merge SHA.

### 6.2 Tag and publish (Remote Control session on Eric's laptop)

Cloud sessions cannot push tags (the proxy cuts the push), create tag refs, or create GitHub
releases (403). Start a Remote Control session on `C:\Users\erics\Documents\Projects\cleverly-tmle`
(eudaimonia). Eric's standing release permission (decisions 2026-11-23) covers these steps. The
laptop's auto mode refuses some PowerShell steps; where it does, the thread posts the exact
commands for Eric to run.

1. `git fetch origin main --tags`; check `origin/main` is the merge SHA and
   `git show <sha>:src/cleverly/_version.py` reads 0.2.11.
2. `git tag -a v0.2.11 <sha> -m "cleverly 0.2.11"`; `git push origin v0.2.11`.
3. Watch `publish.yml` for the tag: validate, build and TestPyPI run without approval (as in
   0.2.10's run 46591647317); then the `pypi` environment's pending deployment.
   Approve it: `gh api repos/esbraun/cleverly-tmle/actions/runs/<run>/pending_deployments -X POST`
   with the `pypi` environment id and `state=approved`.
4. After PyPI shows 0.2.11 (wheel and sdist): `gh release create v0.2.11 --latest --title
   "cleverly 0.2.11" --notes-file <notes without the H1>`.
5. Confirm the `pages` deploy from the tagged commit succeeded (a stalled deploy blocks retries of
   the same SHA; dispatch from a newer main commit).

### 6.3 After

- Plans PR: close this row (`close-row RELEASE-0.2.11`) with the log line (PR, merge SHA, tag,
  publish run); update project memory; tell the coordinator; cancel CI runs left on merged or
  closed PRs; lift the merge freeze.

## 7. Keeping this plan current

- The coordinator wakes this thread when an audit row closes or a blocker or major is filed or
  merged. The thread updates section 2 and the notes candidates in a plans PR, at most once a day
  unless the gate changes.
- When the last audit row closes, the thread re-checks the gate (6.1 step 1) and starts the
  release without a new go-ahead (standing permission), telling Eric in the thread when the PR
  opens and when PyPI has it.
- If this thread is gone, any cloud thread resumes from this file and `progress.md`.
