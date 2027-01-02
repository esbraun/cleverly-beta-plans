# X426 join

## Open questions and limits

No unresolved rule conflict. No new Google run is needed for this join.
The registered rows are supplied separately. I did not replay them or infer a new coverage verdict.
The existing study reading reports that all gates passed. Cell 14 treated risk (89.6%) and
cell 13 with the wrong response model remain limitations. No label, gate, seed or law changed.

## History and departures

- Merge 7894495283d793eebf4918f8e0889e67bcd4a3a2 has first parent 9fc81c0c12519358c35642ac1b2f32c95ac223d6 and second parent 5c391905f006c9b32ab710b8ed0866f695aa2fd7.
- 59cebf732c8a01dd626565f9914be866975043cc applies only the X435 seed diff from c5e4a971 in tests/unit/test_missingness_tilt_targeted.py:661,669,774.
- Applying the entire file first brought back 11 failures from older continuity and withholding checks. The final commit retains the reviewed X426 checks and uses the independent test key.
- Common ancestor 77aa2aa2. X424 movement and X399 tilt work are already shared in part. BASE adds X385 constant levels, X404 spacing, X427 retarget leverage, X419 overlap warnings and X373 thread handling. See evidence/join/anchors.txt.
- The old X428 report and evidence supplied the integration decisions. The named short revision 661e052e did not resolve. The fetched X428 branch contains 5e7669c0a. No X428 or X433 code was merged.
- X385 was archived at the plans pin. I read its mutation sources from the parent of the closure 2b8ee3c59. Only the witness adapters described below changed.

## Conflict resolutions

Paths in this section start at src/cleverly unless specified.

- inference/_hidden.py:89 keeps X385 final score, route and natural flags together with X426 surfaces. At :947 the empty-group check and full-level counts remain. At :1034 X399 returns one bound. The removed tilt withholding fields stay absent.
- estimators/tmle.py:12633,12703 records the X385 score on observed rows and the X426 substitution including missing rows, with separate eligibility checks. At :13710,13767 keep public and private means tied to the same record. At :13812,13842 carry the allowance into the candidate before checking the public pair.
- inference/influence.py:3762 converts MOVER limits to the reported units before union with the missing-outcome interval. The clean merge at :3886 also needed the inverse conversion on the grid. At :4770 the general private-field filter covers both sets of records.
- inference/results.py:2826 attaches X426 to a named ratio before the ordinary contrast and X385 private retry. At :1828 later differences read the two records. At :2045 a mapped variance follows the squared slope.
- Other clean merges checked include scalar readers at influence.py:2434 and results.py:1182, level validation at influence.py:3232,3384 and zero tilt in sensitivity/_tilt_targeting.py:950. Nonzero tilts retain X399's solve.
- tests/canonical/recorded-before.md:175,256–257,299–302 combines the default bands, deep stack, adaptive strata and derivative histories, keeping the distinct fold, arm-indexed and composite entries. No hash or recorded commit changed.
- The first static run found two notes for one derivative ledger row. BASE passed. docs/technical-reference/method-evidence/ctmle-derivative.md:3,164 now has one marker covering X426 and X427, with both explanations.
- docs/technical-reference/inference.md:402 explains the interaction. evidence.md:86 records the pending row delivery. docs/development/releases.md:38 carries the X426 paragraph from the earlier join.
- tests/unit/test_policy_ratio_interval.py:2183 needed a gradient and loading function for BASE's node interface. The original expected credits .02 and .03 and tolerances are unchanged. No other shared test edit beyond the requested X435 change.

## Which allowance decides

- inference/influence.py:3042 runs the existing status and restoration checks first. With inference available, use the larger of the existing addition and the MAR amount less node variance. The two amounts never sum. MAR neither removes a restored interval nor revives a refusal.
- joint.py compares BASE and the join on a known rule versus a fixed arm, with missing outcomes. The shared readings are regime means, the fitted and later differences, RR and OR. The natural course alone and PAR/PAF have their own routes.
- No responder in the rule's exposed group gives no observed value for X385 to mark. MAR adds .06507944 to the mean variance. One observed zero withholds the rule mean despite .06184499 of possible MAR variance. Both differences and ratios are restored.
- Three observed zeros leave the restored limits unchanged. Three ones raise RR's variance addition from .106676 to .129049. With 240 zeros both differences rise from .00001424 to .00002004 and both ratios widen. See join_check.txt and the two joint transcripts.
- Save/load retained all five fits and their derived readings. Retargeting repeated the fitted order. All 15 bootstrap replicates succeeded. The bootstrap point and curve-spread pairs matched BASE. Resampling does not pay the analytic allowance a second time.

## Checks and mutations

All 57 deliberate mutations failed their focused checks and were removed. Details and outputs are in evidence/join.

| Witness | Faults detected |
| --- | --- |
| mar_direct RR and natural | Initial surface, missing rows omitted, stale gradient, no credit, fitted chance, one side only |
| mar_arithmetic, prefixes, signed_folds | Missing cross term, pole equality, row count, first fold only |
| empty_linear_reach, mar_direct ey1 | Missing cross term for each kind and each production branch, subtracting noise |
| empty_interior_logit_reach | Original gradient or raw movement |
| full_group, contained_once, level_pair_overlap, event, limit, excluded | Lose maximum, double count, unsigned mass, count inactive event, suppress payment, admit unsupported pair |
| adaptive_equal_chances, mixed_adaptive_median, early_group_and_last_level_overlap | Wrong denominator, zero adaptive payment, discard restored split, replace union with maximum |
| course, derived, learned | Skip scored moves, override inherited refusal, skip learned levels |
| level_pair_reach, records, limit | Drop or double payment, require positive bound, check left record alone, accept empty group or unpaid bound |
| level_pair_veto, folds, saved, family | Bypass status, publish fold, lose or rederive loss, include in band or bootstrap |
| level_pair_transform and separate, saved, retarget, draws, band, embedded, split_mean | Grant or deny permission incorrectly, lose mapped addition, use public status, omit restamping |
| Direct restamp, empty-group and unpaid controls | Later guards masked three original mutants. Test the restamped split directly and isolate the empty comparison and missed payment in memory. No repository test was weakened. |

## Numerical evidence

- red.py gave four failures against BASE and four passes after joining. The RR assertion failed and three endpoint checks lacked the surface type.
- smoke.py used only 42682137, indices 0–39 in each of 16 cells. CPU seconds were 70.258 before and 76.449 after. compare.py ended “byte identical True”. The 96 cell/output rows in comparison.txt each have 40 equal and 0 moved per endpoint at absolute 1e-12, including the off controls.
- No registered cell is known to move because of the join. X426 itself can change means, differences and ratios in cells 0–4 and 8–14 relative to the old rule. Cells 5–7 and 15 retain their controls. No change to the module, criteria or provenance.
- side.py matched BASE on 42 readings covering constant and varying groups, deterministic, stochastic and longitudinal policies, both ratio orientations, saved readings, statuses, labels, warnings and curve hashes.
- parity426.py matched the driver on 17 routes. BASE matched 16. The empty-group fixture now gets X426. parity399.py matched all 505 driver lines. All 48 PAR and PAF tilt readings matched BASE. Of 138 tilt rows, 123 matched exactly, nine changed at zero for eligible means, differences and ratios and six changed only the plug-in diagnostic inherited from the fit at nonzero tilt. See other_limits.txt.
- matrix.py matched the driver byte for byte on 224 estimates and 420 tilt readings. It checked loaded replays and split retargets on clustered and independent fits with strata, weights including zeros, five folds, repeats and bootstrap. routes.py ended “bands PASS” after 15 cases, including calibration, missing treatment and multiple arms.

## Commands and limits

- Both filtered clones and the four-branch fetch succeeded. The initial shell exited during setup and lost its temporary files. The replacement holds both pinned clones, the worktrees and the environment. No push.
- `uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project` resolved 173 packages and installed 116. Imports were checked against the matching source roots.
- `bash docs.sh` ended with impact PASS. Prose findings were outside the new paragraphs. The existing once-tier and documentation mappings apply at tests/tiers.py:140, tests/docs_map.py:355 and tests/ci-budget.json:17. No new exception. No Sphinx build or extra network install.
- `bash lint.sh` ran Ruff check and format across the tree excluding canonical, then mypy src. All checks passed, 3,491 files already formatted, no issues in 412 source files.
- `bash checks.sh required` covered all 11 requested files. 599 passed, 2 deselected, 1 failed. test_x399_design.py::test_committed_results lacks rows.parquet here and on BASE.
- `bash base.sh` on the initial static failures and X399 gave 3 failed, 1 passed. The ledger-note failure was unique to the join and was repaired.
- Final `bash checks.sh static` gave 12,474 passed, 1 skipped, 4 deselected and 2 failed. The two continuous-time-longitudinal cases in test_red_cell_ledger.py also failed on BASE for missing longitudinal-rows.csv.gz.
- `bash extra.sh` gave 260 provenance passes. No edited existing study source required an entry. None of these failures depended on the deferred X426 rows.
- `bash verify.sh` verified the parent order and X435 patch identity. The scoped diff check was clean. Automatic tree 0b0857610fb2844f8c26602ed923f68577bdf01c. HEAD tree ee1f67a552f16c413ce1aee7c7ce3327e054329b.
- The pytest runs excluded whole_family, level_pair_reader and shared_follower_difference. The paired-study draws and X334 independent stream enumeration were excluded for key safety. The real two-worker executor check was excluded for the process ceiling.
- `bash checks.sh near` ran the 42 files in near.txt from the source search. 2,010 passed, 4 skipped, 7 deselected, 5 expected failures and 4 failures. All four test_x334_design.py::test_ladder_survivors_and_adverse_fills cases also failed on BASE for missing hazard_time_varying_multinode/property-replicates.parquet.
- The skips were optional Torch and three external pilot tables. The five existing expected failures concern X410, X421, X422 and X423. The static tier includes the reviewed call sites. No unexpected failure remains unique to the join.
- The resolution patch from the automatic tree to HEAD is 43,157 bytes. SHA-256 `08673dac25b83bac95c7c896a181251db9b285af15c7ea21c353462f7d56b0d8`.
