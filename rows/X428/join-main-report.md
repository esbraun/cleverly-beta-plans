# X428 join on X426

## Questions and scope

No open rule question. No registered seed or study run. No registered cell needs a change on this evidence.
The pinned plans tree has no rows/X385. I substituted a level-count mutation and the landed X385 tests.
The static and targeted failures left after reruns all need omitted data. Details below.

## Resolution

First parent 26331aca3fe9b28ec08add14b3bb33258473ab84, second e5ca7ea6dda454056bcf3330925eae77459942f0.
Commit 023860c64e7a7e5e71a33e02cb8c51b5fa70bbbb. Paths below are relative to src/cleverly unless noted.
X424 supplied policy comparisons. X399 and X426 had already joined on the incoming branch.
BASE adds X385 level screening, the current X426 resolution and X427 arm leverage. The later X428 repair
uses the absolute signed average for empty PAR and retains the slope floor. No numeric rule changed.

- docs/development/releases.md:47 keeps the small-panel bootstrap note and the clustered interval warning.
  The incoming MAR paragraph already appears above the tilt note, so it appears once.
- estimators/tmle.py:12709 keeps X428 unit IDs, giving replicate groups priority, and distinguishes repeated IDs.
  At :12717 pass X385 eligible hits and pre-screen arms plus units and grouped status, with one fold switch.
- inference/influence.py:3098 activates delayed bounds on stamping. At :3111 resolve BASE level loss first,
  else apply grouped credit only when inference exists. Keep the independent skew path, adaptive path and
  the complete BASE ratio check. The conflict reached into its arm loop, where no stamp logic belongs.
- At :3444 preserve BASE risk units, exact node subtraction at other spacings and the X385 payment switch.
  Read node variance directly at unit spacing. Pass net explicitly so mixtures never pay credit twice.
  Initial failures in replacement, stratum credit and spacing caught assumptions about node and contrast fields.
- Clean merges checked at estimators/tmle.py:13718, inference/results.py:1140, inference/_hidden.py:1077,
  the fold and mixture methods on _PolicyInterval and sensitivity/_tilt_targeting.py:954.
  Grouped PAR and PAF use both surfaces, aligned IDs and curves, with scalar observed variance.
  Zero tilt restores grouped records. Nonzero clustered tilt remains outside both tilt and grouped allowances.
  The incoming test_policy_ratio_interval.py:912 now requires a grouped contrast on clustered fits.
  No shared test edited in resolution.

## Joint readings

The fit checks respondent support and constant cells before attaching the grouped record.
At estimators/tmle.py:12542 the recorded arm reads determine inheritance. At :12634 X385 restoration
excludes clustered and replicate designs. No PAR or PAF here can receive both additions.
The screen can preclude a grouped interval. X428 cannot revive that status or cancel a restored pair.
See evidence/join-main/overlap.txt for each fit, load, tilt, retarget and bootstrap.

- With no respondent anywhere in either required arm the fit raises DataError before intervals.
- With all observed reference outcomes zero both estimates keep constant_arm_cell_plugin and zero addition,
  including after load, retarget, bootstrap and tilts 0 and 1. With the nonreference arm constant instead,
  both remain readable, adding 0.00000357853 and 0.01894639 to variance on the original solve.
- A missing A=1,W=1 cell within a mixed arm adds 0.00272307 and 1.56188577. A common outcome
  in that cell gave zero extra width in this example. A qualifying cut depends on fitted ordering.
- Load preserves the result. Retarget rebuilds the checks. Bootstrap point draws keep the original
  analytic interval on the fit and all six fitted examples had zero failed draws. Zero tilt reuses the
  allowance but its reference can yield different limits. Nonzero tilt added zero on these clustered fits.

## Evidence and commands

Scripts and outputs live under evidence/join-main. Run run.sh from the work root with the locked environment.
- On BASE the incoming cluster file copied outside both suites gave 16 failed, 3 passed. See red.txt.
- x428_mutations.py rejected missing empty noise, row counts, row credit, missing Gram noise, zero bound,
  omitted PAR noise and absolute fold moves. The witnesses are empty_noise, agreement, signed_credit,
  fold_noise and signed_par_empty_folds.
- mutations.py rejected initial surfaces, fitted receipt, omitted missing rows, one side, wrong gradient,
  omitted cross term or credit, pole equality, row counts and fold composition, plus both linear cross terms.
  more_mutations.py rejected separate mean and difference omissions, old gradient, raw move and negative noise.
  levels.py rejected omitted level counts at both separations. All 26 red then restored green.
- smoke.py called one(j,i,True) for i=0..39. compare.py and limits.txt give each cell and endpoint.
  X428 versus incoming, 17 cells, 2720/2720 equal. MAR versus BASE, 16 cells, 7680/7680 equal
  plus 7680/7680 control limits. Zero moves or unavailable limits at 1e-12. Serialized rows matched exactly.
- artifact.py checked the three manifest hashes and rescored 152000 rows. All 35 verdicts matched and cleared.
  No module, manifest, criteria, gates, evidence label, run commit or provenance declaration changed.
- side.py and parity399.py matched BASE byte for byte including status, support and warnings.
  checks.sh compared 20 configurations across all three trees. All 224 original and 420 tilt readings
  matched, using incoming for 52 grouped original or zero-shift PAR/PAF readings and BASE elsewhere.
  The matrix includes weights, strata, missing responses, clustering, repeats, saved fits and retargets.
  group_routes.py passed 15 routes including jackknife, bootstrap, fold pooling and singleton IDs.
- docs/development/releases.md links to the incoming clustered section. Kept tests/docs_map.py:355
  and tests/tiers.py:140. No new test group in resolution or budget adjustment. No site build.
- tests.sh unit initially gave 1168 passed, 15 failed, 3 deselected. The suite had imported the tree
  before the node fixes. Rerunning cluster_attributable, level_bound and study_provenance gave 344 passed.
  Three rule_widened_interval source mutations missed their anchors during editing and passed on both
  BASE and the settled join. The two remaining test_committed_results failures lack X399 and X424 parquet.
- tests.sh static gave 12489 passed, 1 skipped, 4 deselected, 2 failed. Both test_red_cell_ledger
  cases lack continuous_time_longitudinal/longitudinal-rows.csv.gz. No full-suite claim.
  Skipped the three specified substrings, paired registered draws and the real loky executor with helpers.
  Search found 629 candidate files. selected.txt lists 27, static_hits.txt 15 and deferred.txt 592 outside
  those runs. The static tier covers reviewed sites. Tests ran serially within the process cap.
- ruff check . passed, ruff format --check . reported 4169 formatted, mypy src passed 412 files.
  git diff --check on the resolved paths was clean. No push.
