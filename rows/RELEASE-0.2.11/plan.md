# Release 0.2.11: the adversarial-audit release

Rev 3, 2026-12-14 (plan review 1 remediated: `plan-review-1.md`). Owner: cloud thread "Plan release after audit work". Eric asked on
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

**Later release direction, 2026-12-13 23:06 UTC.** Eric authorized shipping without the
in-flight reruns and registering them after release. See the [X151 handoff](../X151/progress.md)
and the 12 pinned manifests below. The release does not wait for those runs, the X138 laptop
calibration or work paused outside the release. This narrows G1, G2 and G5. It does not waive
review, failed jobs, unexplained changes to results or a new release-blocking defect.

## 2. Gate status

**Hold the tag.** At 16:48 UTC #1154 moved to `7cee077138`. CI run 49339378346,
verification 49339378345 and docs-impact 49339442616 were outstanding. See the
[release handoff](progress.md) for the current head and the twelve authorized deferrals
that supersede the blanket regeneration claim in #1152.

**Earlier snapshot, 2026-12-14 16:45 UTC.** The opened release
[PR #1154](https://github.com/esbraun/cleverly-tmle/pull/1154) is also repairing red main.
Its head was `1bf82eec35`. The separate integration branch `codex/x151-release` at
`62211848e5` had not reached that PR. The handoff's statement that main was green is superseded
by the job results below. No release SHA has been accepted.

| Gate | Finding and remaining work |
| --- | --- |
| G1 | Partial under the original archive rule. X157, X161 and X164 have archive entries. The release work of the remaining rows and the named deferrals are separated below. X147 and X168 have their requested fixes on main. Their administrative closeouts remain with the row owners. |
| G2 | Main contains the implemented fixes in the merge ledger below. X163-F10, X169-F1 pricing and X171-F5 remain open with the cost work. No completed warning calibration may be advertised. The X151-F5 validation study is a 0.2.12 item. |
| G3 | No new unresolved theory-dependent claim identified in the narrowed findings. X151-F4 stays experimental, X151-F12 labels unmeasured weighted two-phase fits experimental (#1102) and X164-F5 identifies truncated cumulative products (#1148). Keep the limits in the notes and support rows. |
| G4 | The X150-F5 alarm was read in [X151 S1](../X151/studies/S1-cluster-mass/result.md). [D2](../X151/fixes/F1/d2/result/d2_select-output.txt) selected `lead` under the recorded decisions. Its `ct_equal40` EY0 coverage passed while X151-F6 retains the conservative ATE reading. The X158 A1 alarm led to F6. [Acceptance](../X158/fixes/F6/acceptance/results.md) selected floor 60 and #1151 registered the changes. |
| G5 | Conditional on #1154. The [pending ledger at the integration commit](https://github.com/esbraun/cleverly-tmle/blob/8df9d039a6/tests/canonical/reruns-pending.md) pins 12 manifests with explicit post-release permission. Its reader and runtime disclosures must land. X151-F5 owns the conservative reds, including heavy known weights. The adaptive IPTW comparison has 77 of 82 judged keys passing. Five SE disagreements await the corrected comparison. Verify the final ledger, red owners and disclosure checks. Missing PR declarations and the evidence used in their place are recorded below. |
| G6 | X145, X155, X156, X157, X162, X180 and X181 are archived. The [X151 coverage record](../X151/coverage.md) routes C5 to X182-F8 (#1099). X158 owns its remaining audit closeout. X153 and X166, including the X146-F9 referral, stay in the deferred scope. |
| G7 | **Failed.** [Main push 49197866213](https://github.com/esbraun/cleverly-tmle/actions/runs/49197866213) at `608d54be0a24faa0d121275fe9775cd5fd017498` had 8 successes and 33 failures across all 41 jobs. Failures included typecheck, slow-tests, all 23 interpreter shards, six differential shards and both aggregates. PR [CI 49223761920](https://github.com/esbraun/cleverly-tmle/actions/runs/49223761920) had 9 successes and 26 failures. [Verification](https://github.com/esbraun/cleverly-tmle/actions/runs/49223761894) failed. The later docs-impact run 49224227840 passed. Check every job of the replacement PR head and the merged main SHA before tagging. |
| G8 | Scoped minors have merged fixes or owners. X151 #1038, X158 #1043, X161 #1091, X164 #1101, X168 #1146, X169 #1133 and X171 #1144 cover the minor batches. X151 owns the D13 and T13 support reassessments. Both registered checks now pass, with remaining SE or coverage shortfalls disclosed. |

### Merge ledger for the narrowed scope

Numbers in this table are cleverly-tmle PRs. The main history and first-parent diffs were
checked through #1153, including changed `tests/canonical/*/manifest.json` paths. A changed
manifest is evidence of a changed record, not proof of passing verdicts. Several PRs lack
the literal study-moved declaration. The release owner should reconcile any unaccounted
result change with the row owner before the tag.

| Row | Merged evidence and remaining ownership |
| --- | --- |
| X138 | #1098 (`909efea757`) ships cost machinery with an empty price table. X138 retains X163-F10 and the paused laptop calibration. |
| X151 | #1012, #1024, #1023 and #1102 address F2, F11 and F12. #1152 (`2e742e6a90`) carries F1 and provisional F5, changing 74 study manifests. The F4 and F6 readings are retained with X151. #1153 (`608d54be0a`) re-executed learner-choice. |
| X158 | #1030, #1122 and #1151 (`14ca3dc2d8`) address F1, F2 and F6. #1122 changed the stratified incremental record. #1151 changed that record and both dose-response records. |
| X161, X164 | #1091, #1094, #1093, #1101, #1143 and #1148. The last changed the cumulative-bound-rate and parametric g-formula records. X136 owns the parallel memory follow-up for X164-F6. |
| X169 | #1134 counts selection work. #1150 (`eaae9225e8`) addresses F2 with the survival C-TMLE record. F1 items 2 and 3 remain with X169 after X138 calibration. |
| X171 | #1144 (`8d4d538640`) includes F6, F8 and the continuous-time longitudinal regeneration. F5 remains on `claude/x171-f5` outside the release. |
| Small fixes | X147-F13 #1069 and #1147, X157-F7 #1149 and X168 minors #1146. X182-F8 #1099 added the clustered in-sample record and T12. Its X151 rerun is deferred. |

### Twelve pending records

Each registered study has one entry, even when it has several runner shards. Register each
replacement in its own records PR on post-release main. Remove the corresponding manifest
pin and disclosures together. Do not restart paused runners as part of publication.

| Work | Manifest directories |
| --- | --- |
| C2R, P5R and P8R | `few_cluster_floor_tmle`, `few_cluster_point_estimands` |
| S3R | `learner_assessment_point`, `ctmle_oat_per_arm_parametric`, `ctmle_oat_per_arm_parametric_crossfit`, `ctmle_oat_per_arm_parametric_extensions` |
| L-D3R | `two_phase_tmle`, `ltmle_few_cluster` |
| L-A2R, L-A1 | `adaptive_iptw_pairing`, `few_cluster_adaptive_learners` |
| IW, T12 | `inverse_weight_calibration`, `clustered_in_sample_tmle` |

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

**Resume the existing PR.** The branch creation and opening steps below are historical
for #1154. Finish remediation and the implementation review there. Verify all 28 notebook
stamps and refits, notes against the merged diff, docs and package gates. After the PR
is green and merged, check the full main push run for the exact merge SHA. A failure,
cancellation or incomplete job blocks tagging. A different main head requires a new
review of the cut. The local queue thread owns the authorized publication steps in 6.2.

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
- When the scoped release work is complete, the thread re-checks the gate (6.1 step 1) and starts the
  release without a new go-ahead (standing permission), telling Eric in the thread when the PR
  opens and when PyPI has it.
- If this thread is gone, any cloud thread resumes from this file and `progress.md`.
