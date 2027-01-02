# X387 build at 3433b5da7

## Open before release

- **Google only.** Run the declared level_means study after independent build review and a pushed declaration. See runner-brief-level.md. Stop on a red gate or a missing or mismatched fit.
- Full stored masks, property-only cells and the massless diagnostic still need review before merge. The lean tree cannot establish which registered results move. Record confirmed changes and assess uncertain gates in pairs before release.
- The two requested branch heads were available. No separate X426 or X401 ref or identifiable X399 change on X424 was present. Compare those changes again when supplied.

## Anchors and scope

The plan read ce2f794c. The X385 ratio repair and the double-count repair changed interval_reference, X372 changed the hazard walk and X379 changed parametric learning. None edited the original planned functions. Anchors and counts are in evidence/build/anchors.md and anchors.out. The source imports resolved to their respective trees.

The library patch contains two changes. The complete first change against BASE is evidence/build/first.diff. It contains only the fallback hunk at longitudinal/sequential.py:5586, test_level_loading.py:11 and the diagnostic line at docs/development/releases.md:9. The capped spread leaves the decision and reported hazard bound intact. The second release line and all other hunks are the rule mean.

## Implementation

Library references below start at src/cleverly. Test references start at tests/unit.

- inference/_hidden.py:874,888 computes the constrained maximum and plan mass from one final group. longitudinal/estimator.py:7344 freezes the first clever covariate on reachable histories and replaces eligible means after pairs. Fit and replay share the assembly.
- estimators/tmle.py:12585 restores known rules after component assembly. The retarget copy at 10066 remembers repeated splits. The score check and fold propagation read the original refusal at 1531 and 14009.
- inference/influence.py:3247–3347 checks the original record and ordinary mean on replacement and carries the extra variance. estimators/serialize.py:248 repeats the check on same-version load. estimators/_arm_leverage.py:1106 avoids a second correction that moved the reference variance. The public support stamp at inference/influence.py:1552 keeps the original label and reason.
- inference/results.py:321,846,1221,1813,2500,3209 keeps joint covariance, combinations, transformations, ratios and bootstrap on the original inputs. validation/refute.py:4076,7177, validation/_refute_checkpoint.py:487 and sensitivity/missingness.py:1007, sensitivity/omitted_variable.py:1514,3786,5147 keep diagnostics on those inputs too.
- Point and longitudinal fit warnings name each restoration. The ineligible message for retained level hits is in _summary/_estimates.py:213 so unchanged routes keep their warning bytes. No new support label, threshold or floor. The four-caution export awaits X413.
- docs/technical-reference/inference.md:373, longitudinal-tmle.md:1965, evidence.md:33 and method-evidence/level-means.md:1 give the assumptions, width cost, checks and limits. docs/roadmap.md:2857 narrows F41. The two user guides link the exception.
- tests/canonical/level_means/study.py:169,206,268,285 implements the reviewed probe in one module with an explicit root for the smoke. README.md declares the gates. The pending page links from evidence.md until outcome registration. tests/tiers.py:282 puts the design test in once. The other new tests run on every interpreter. The 1500-second CI group budget needed no exception. Use the full-ci profile for the library change.

## Tests and deliberate faults

On BASE the new tests had 17 failures and four passing controls. The seven edits below replaced live functions one at a time. Each witness failed and passed again after reversal. See mutations.py and mutations.out.

| Test | Fault or control | Result |
| --- | --- | --- |
| test_level_loading.py, fallback | remove cap with one independent unit | detected. Five and six units, shared clusters and no carriers checked |
| test_level_mean.py, seven | add in quadrature | detected. SE .02487648 and limits .368968 to .466183 |
| seven | weight twice | detected at weight 40. Limits .260433 to .540031. Mirror, reversed rows, zero weight and rescaling passed |
| counts | set h to one | detected at 1992 followers, D .00092673 |
| counts | delete a coefficient | detected with five folds and weight 27. Single follower and mirror passed |
| retention | omit P, then omit first retention | both detected. P .132638 and upper .522811 |
| budget and drift | permutations, ties, inactive coefficient, two alphas, signed error at both visits | passed |
| off_score_and_vetoes, exclusions | frozen off-score flip, empty, constant, cost, failed solve, truncation branch, estimated weights, repeats, jackknife and replicates | passed. A tight bound alone did not cause a veto, so the test forces the existing veto predicate |
| report, retarget_from_repeats | saved fit, frame, summary, plot, inversion, replay, both orders, band exclusion | passed |
| test_level_means_design.py | coverage just below the gate, excess width, too few rescues, a loss and excessive ordinary coverage | all rejected |

The old binary assertions in test_constant_level.py:47,2317 and test_level_bound.py:105 failed here and passed on BASE. They required a withheld public mean. They now require the restored mean, positive addition and original refusal where the transformed result or ratio reads it. All pair checks remain.

## Comparisons and registered cells

compare.py and read.py compared 32 live and saved reports, 344 records. They check numerical bytes, status, support, warning text and band eligibility. Point and iterated examples, five folds, weights, costs, empty groups, clusters including singletons, repeats, SDR, stochastic and no-hit examples, both subtraction and ratio orders and rescaling were included. Only the planned marginal readings and their warnings differed. These examples do not exhaust all supported configurations.

options.py checked 19 configurations and 22 replays with both engines and two visits. Three bootstrap draws per nonrepeat fit had zero failures. Repeats were checked separately because combined requests are restricted. Baseline strata apply only to point fits. The pooled mean qualified and embedded stratum estimates retained their refusal because their subset records do not align with the embedded curve.

Of 253 registered records, 52 have regime-mean summaries. All 143 historical entries in seven nearby studies had zero flags. The 90 positive entries across 15 other studies do not establish a changed registered cell. No confirmed moves, total unknown. No study, registered key or reserved timing key was drawn. smoke.py used root 918268 on ten fits. This is a driver check only.

## Branch overlap

Relative to the respective merge bases, X413 part 3 at 37bf3f394 also changes with_arm_leverage, TMLE._estimates_for, ParameterEstimate.__post_init__, stamp_inference, attach_bootstrap, ratio_contrast, smooth_contrast and _estimates. X424 at 12affa5ef shares files but no changed function. See overlap.py and overlap.out.

## Commands and coverage

The script paths below are relative to evidence/build. checks.sh records pytest filters. K excludes whole_family and level_pair_reader on every run of test_constant_level.py. search.sh found 665 files. nearest.txt lists 22 files exercised in whole or in part. omitted.txt names the 638 other nonstatic matches outside the cut.

- `uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project` used CPython 3.13.5 and installed 116 packages. The package remained uninstalled.
- `python -m pytest -q` on the shared constant file with K gave 4 failed, 185 passed, 2 deselected. On BASE those four passed. After updates 18 affected cases passed, 173 deselected. The level bound group went from 4 failed and 53 passed to 57 passed. The four failed cases passed on BASE.
- The last level and serialization selection gave 62 passed, 45 deselected. The memory group gave 363 passed, 1 skipped for Torch and 1 deselected to avoid spawning a separate executor with its own tracking processes.
- `CLEVERLY_TEST_TIER=static python -m pytest -q tests/unit -k "$K"` gave 3 failed, 12435 passed, 1 lean skip. The placement failure led to moving the pending page out of the registered results grid. Placement, reference sites, docs map and tier reruns gave 23 passed. The two red_cell_ledger cases for the gated hook and failed probe lack continuous_time_longitudinal/longitudinal-rows.csv.gz in the lean checkout.
- `python -m tests.docs_impact --base HEAD --worktree --body-file waivers.md` passed with eight documented waivers. Prose review flagged long sentences in existing text. Offline Sphinx stopped at the unavailable myst_nb extension. No additional dependencies installed.
- `python mutations.py` gave seven failures and seven restored passes. `python read.py base.jsonl tmle.jsonl` ended PASS. options.py and smoke.py outputs are beside their scripts.
- `git fetch origin codex/x413-part3 codex/x424` returned both heads. No commit or push.
- `mypy` found no issues in 418 source files. The final run overlapped the fallback local rename. Ruff and the targeted tests checked the renamed source.
- `ruff check` passed. `ruff format --check` reported 3304 files already formatted. `git diff --check` gave no output. `git apply --check` on first.diff at BASE succeeded.

## Implementation details for review

- The two release lines are separate. Item 0 uses a local named capped. Reusing the other cap's exact source text broke test_boundary_node_reach.py:226, whose mutation needs a unique match. It was the only failure alongside 394 passes in the boundary and hidden variance run. That test passed on BASE. After renaming, it and all six fallback cases passed together. No change to that shared test.
- A first point fit failed because a second leverage adjustment changed the ordinary variance. The final point path preserves it. Repeated retargeting needed the original split flag. A separate saved refusal and frozen prefix retain the original inputs for later functions. No threshold, gate, registered law or seed changed.
- The timing root remains unused. Fill HEAD_PIN, BRANCH and RUN after review. The brief calls for eight Google shards. The static page placement and the reason for each docs waiver are recorded above and in waivers.md.
