# X164-F5 dry-run triage

Triage of the F5 footprint dry run (`f5_dry_run.py`, PR head `/tmp/x164/f5impl` against its
merge base). Scratch outputs are in `/tmp/x164/triage/` (`out/`, `out50/`, `t1/`, `scripts/`).

## What can move, and when

| fit | resolved bound | estimates vs main | status that can fire |
| --- | --- | --- | --- |
| explicit `g_bounds`, any n | as declared | bitwise identical | T1 only (clip > 5%) |
| `"auto"`, n_eff <= 3,702 | exactly 0.01 | bitwise identical | T1 only: a bounded g is never below 0.01, so T2 cannot fire |
| `"auto"`, n_eff > 3,702 | < 0.01 | change iff some raw cumulative g < 0.01 | T1, T2 |

The status applies only to `LTMLE`/`SDR` with `msm=None` (`_truncation_mode`). `SurvivalDRTMLE`,
`SurvivalCTMLE`, `msm=` fits (so every `BlipProjection` inner fit), IPSI, ICE, gcomp and
`ParametricGFormula` take `"off"`. Withholding changes only the status: `reported_inference`
reads `plugin_std_error`/`plugin_interval`. A status therefore moves a committed artifact only
where a study reads `.std_error`, `.ci`, `.inference` or `require_status`, or where the library
refuses on it (`StructuralNestedMeanResult.check_model`).

So the dry run's `min_g < 0.0125` rule is a test of estimate identity, and it means something
only for `"auto"` fits at n_eff > 3,702. Everywhere else the question is T1, which is read from
the clip share (`clip_bound`) at the full replicate count.

## A. The corrected script and verdicts

Under pandas 3, `astype(str)` keeps NaN, so `NaN != NaN` counted every row whose status is empty
as a status move. The fix blanks the status column on both sides before comparing (`summarize`
and `new_status`). After the fix, every study shows 0 status moves, 0 rows off main, and
`max_abs_d_est_main = max_abs_d_se_main = 0`.

| verdict (5 reps; 50 where marked) | studies |
| --- | --- |
| failed | parametric-gformula (4 keys, `StatusMismatch`, see B); deep-ltmle-stack (torch missing here) |
| moves (`min_g < 0.0125`) | hazard-time-varying-multinode 0.0110, learned-regimen-ltmle-three-node-adaptive 0.0124, longitudinal-repeated-crossfit 0.0, point-treatment-survival-crossfit 0.0, point-treatment-survival-policies 0.0062, structural-nested-mean 0.0027, survival-ctmle 0.0030, survival-dr-tmle 0.0119; at 50 reps: blip-projection-ladder 0.0098, learned-regimen-ltmle-three-node 0.0120 |
| borderline at 5 reps | blip-projection 0.0241, hazard-msm 0.0281, hazard-time-varying 0.0242, point-survival-curve 0.0130, refuter-calibration-longitudinal 0.0250 |
| unmoved | categorical-incremental, learned-regimen-ltmle, longitudinal-incremental, longitudinal-incremental-dropout, option-ratio-trim-hazard, point-survival-curve-crossfit, point-survival-hazard, point-treatment-survival, refuter-calibration-band, replicate-weight-ltmle; at 50 reps: continuous-time-longitudinal, option-stopping-ltmle, sequential-baselines |
| no-mechanism | point-mtp-tuning (reason, for `NO_MECHANISM_REASONS`: fits the point-treatment `cleverly.estimators.TMLE`, which builds no `RegimenFit`; F5 changes no file under `estimators/`, and its edit to `utils/bounds.py` only moves the point rate into `_auto_rate`) |

Side finding, not F5: for blip-projection (0.435) and blip-projection-ladder (0.049),
`max_abs_d_est_committed` is nonzero on main as well as on the PR. Main does not replay those
committed rows bit for bit. PR and main agree exactly.

## B. parametric-gformula

**What the shared LTMLE arm feeds.** `fit_set_rows` (shared branch) fits NICE and LTMLE on one
draw. A `StatusMismatch` on the LTMLE arm is re-raised as `DataError`, so the whole replicate is
recorded as a fitting failure, and the NICE rows of every cell in the fit set are lost with it.
`shared_target` is in `REPORTED_FAMILIES`, so `passed` is forced to True and no rule in
`PROPERTY_RULES` reads it. The arm is a reported comparator with no verdict.

**Why it withholds.** shared_g2 runs at n = 8,000, where auto resolves to 0.00622. That is T2,
not T1: refitting all 1,200 replicates gave a maximum clip of 1.18% under auto (1.88% at 0.01).

| shared_g2 estimate | withheld / 1,200 |
| --- | --- |
| treat_all | 255 |
| treat_none | 877 |
| contrast | 950 |

As the script stands, 950 of 1,200 replicates become recorded failures. Under an explicit
`(0.01, 1)` bound every status is `influence_curve` and the estimates equal the committed ones.

The withholding is intended. The committed G2 contrast plug-in interval under-covers (coverage
0.913, SE ratio 0.875, bias -0.0174), which is the case T2 exists to flag. The 7% clip in the dry
run is in calibration_g3, a NICE fit that the status never reads.

**New: shared_g1 also fires, through T1.** At n = 2,000 the bound stays 0.01, so the estimates
are identical. Refitting all 1,192 replicates found T1 on 18 of them (maximum clip 7.4%), on top
of the 8 known GLM failures. The 5-rep dry run missed this because its maximum clip there was
3.9%.

**Recommended change** (statistical, not a gate edit, and no threshold moves):

- Keep the shipped default (`"auto"`) on the LTMLE arm.
- In the shared branch, accept `truncated_cumulative_plugin` explicitly for the no-verdict LTMLE
  arm instead of raising. Keep the NICE arm strict.
- Write the arm's rows (they already carry `plugin_std_error`/`plugin_interval`) with a
  `withheld` flag, following the `SMALL_SAMPLE_COLUMNS` precedent.
- In the README and the evidence page, label the arm's interval columns as a plug-in diagnostic
  and report the withheld counts.

Rejected: pinning `(0.01, 1)`. It reproduces the old G2 rows, but it leaves shared_g1's 18 T1
draws as failures, and it keeps presenting an under-covering interval as inference.

**Regeneration.** Only fit sets shared_g1 and shared_g2 (1,200 replicates each), as an audited
targeted rerun (`testing-strategy.md`, "Targeted reruns"; `family_regen.py` is the model;
`tests.canonical.regenerate.main` has no fit-set filter).

| | value |
| --- | --- |
| cost (`SECONDS_PER_REPLICATE` 0.23 + 0.354) | 1,200 x 0.584 = about 701 s wall on 4 workers, about 47 CPU-min |
| full rerun, for comparison | 3.9 h wall, about 15.6 CPU-h |
| `property-replicates.parquet` | shared_g2 LTMLE estimates and SEs move (bound 0.01 to 0.0062); NICE rows reproduce; G1 rows reproduce; about 255 / 877 / 950 G2 rows and 18 G1 replicates' LTMLE rows flagged withheld |
| `properties.csv` | shared_g2 LTMLE cells recomputed; their coverage reads as a plug-in diagnostic |
| `property-failures.csv` | stays at 10 (2 paired_g1, 8 shared_g1) |
| red_cells, registry | unchanged: the reported family has no verdict |
| README, evidence page | statements on the LTMLE arm change |

## C. Low-min_g studies

Bound: "explicit" or "auto 0.01" means the estimates are bitwise identical (dry run d = 0 vs
main). "full" means every committed replicate of the clipped cells was refitted on the F5 head
(`t1/scripts/t1full.py`). The results are deterministic, so a full check is a proof.

| study | estimator, bound, n | T1 possible | clip evidence | verdict |
| --- | --- | --- | --- | --- |
| structural-nested-mean | `check_model`'s nonparametric LTMLE, auto, 2,000 (bound 0.01) | yes, and `check_model` raises on it | full: check_sp_f2 600 reps max 4.02%, check_sp_f10 1,200 reps max 2.42%; other cells clip 0 | no regeneration (proof) |
| survival-ctmle | SurvivalCTMLE (off) + hazard LTMLE comparators, explicit `(g_lower, 1)`, 1,000-2,000 | comparators only, and the study reads only their `.psi` (`_comparator_estimate`); the property phase reads through `reported_inference` | n/a | no regeneration (proof: identical estimates, status read nowhere) |
| point-treatment-survival-policies | LTMLE, auto, 2,000 | yes | full: mtp_t5 1,600 reps max 0.34%; other cells clip 0 | no regeneration (proof) |
| point-treatment-survival-crossfit | LTMLE, auto, 2,000 | yes | full: three_arm_t3 1,600 reps max 1.48%; other cells clip 0 | no regeneration (proof) |
| hazard-time-varying-multinode | LTMLE, auto, 1,000-2,000 | yes (reads `.std_error`) | 100 reps of the 5 lowest cells: max 0.18% (28x under 5%) | no regeneration (argument; full count of the 15,600-rep calibration cell would cost about 8 CPU-h) |
| survival-dr-tmle | SurvivalDRTMLE (off) + LTMLE, explicit `(0.01, 1)`, up to 16,000 | LTMLE comparator only | 5 reps: clip 0, min_g 0.0119 | no regeneration (argument: identical estimates; T1 would need 5% of rows below 0.01 where none occur) |
| learned-regimen-ltmle-three-node-adaptive | LTMLE, auto, 3,200 (bound 0.01) | yes | 100 reps: clip 0, min_g 0.0124 | no regeneration (argument) |
| learned-regimen-ltmle-three-node | LTMLE, auto, 3,200 | yes | 50 reps: clip 0, min_g 0.0120 | no regeneration (argument) |
| longitudinal-repeated-crossfit | LTMLE/SDR/IPSI/msm, explicit `(0.01, 1)`, 8,000 | yes (reads `.std_error`, `.inference`) | 60 reps of band_s and law_s: max 0.82%; clipped rows are isolated always-regimen horizon-3 rows | no regeneration (argument); optional full band_s check, 2,400 reps x 2.4 CPU-s = about 1.6 CPU-h |
| blip-projection-ladder | BlipProjection (inner LTMLE has `msm=`, off), auto, 1,000-2,000 | no status path | 50 reps clip 0.33% | no regeneration (proof: bound 0.01, no status) |

Newly borderline: hazard-msm, hazard-time-varying, point-survival-curve and
refuter-calibration-longitudinal are LTMLE/SDR at n <= 2,000 (bound 0.01) with clip 0 at 5 reps.
Their estimates are identical and T1 has no witness, so no regeneration. The borderline label
comes from the identity margin, which does not apply below n_eff 3,703.

The n > 3,702 studies:

| study | n | bound | min_g | verdict |
| --- | --- | --- | --- | --- |
| categorical-incremental | 8,000 | explicit `(0.01, 1)`, IPSI (off) | 0.655 | unmoved (proof) |
| sequential-baselines | 8,000 | explicit `(0.01, 1)` | 0.0153 (50 reps), clip 0 | unmoved |
| longitudinal-incremental | 96,000 | explicit `(0.01, 1)` | 0.200 | unmoved (proof) |
| longitudinal-incremental-dropout | 80,000 | explicit `(0.01, 1)` | 0.617 | unmoved (proof) |
| blip-projection | 4,000 / 16,000 | auto at Kish n (0.00954 / 0.00408); status off | 50 reps over the 5 lowest cells: 0.0197 (k_cf) to 0.0261 | no regeneration (argument: estimates change only if raw g < 0.01; a lognormal fit to the per-replicate minimum puts the 1/4,400 quantile at 0.017 or above in every cell) |

deep-ltmle-stack (LTMLE, auto, 2,000, so bound 0.01) could not run without torch. Run
`f5_dry_run fit deep-ltmle-stack --replicates 50` on a torch host. Only a nonzero clip there
calls for a full-count T1 check.

## Regeneration list

| study | scope |
| --- | --- |
| parametric-gformula | fit sets shared_g1 and shared_g2 only, after the study change in B (about 47 CPU-min) |

No other study needs regeneration. hazard-time-varying-multinode, which plan PR 3 expected,
does not move: its bound resolves to exactly 0.01, and its clip stays far below 5%.

## deep-ltmle-stack (added 2026-12-10)

The dry run could not fit it: 5.5 h on one process without finishing one key. It does not need a fit:

- Every arm fits `LTMLE(...)` at n = 2,000 (`PRIMARY_N`) with the default `g_bounds`, so `auto` resolves to exactly 0.01 and estimates are bitwise identical to main. T2 does not apply at this n (as for every n_eff ≤ 3,702 study above). Only T1 (more than 5% of a regimen's followers clipped) could change a status.
- On the S-c law (`deep_ltmle_crossfit.sample`, 20 draws at n = 2,000), the true cumulative treatment probability among horizon-5 followers has a minimum of 0.047 (never) and 0.087 (always), and a 5th percentile of at least 0.119. T1 would need the fitted network's cumulative probability to be about 12 times too small on 5% of followers. Arm KS declares the true probabilities.
- Verdict: **unmoved**, by argument. No regeneration.
