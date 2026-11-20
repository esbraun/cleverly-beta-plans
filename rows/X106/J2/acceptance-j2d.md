# X106 J2d acceptance: the longitudinal memory guard

Outcome: every acceptance item passes on the final candidate. The first packet (on `98082ffa5`)
was reviewed REVISE (`acceptance-review-j2d.md`). That review found that the guard counted a
binned density for fits that never build one, and that the registered-cell probe had missed
studies. Rev 11d and rev 11e fixed both, and the implementation review then found the uncounted
simultaneous band and the uncalibrated mixed nodes. No registered study is above either machine's
per-worker share any more, so the local `--jobs` question no longer arises.

- Baseline: main `8e339be`.
- Candidate: `claude/x106-part-j2d` at `f795f65ba`. The runs used `6a6e88589`. The three later commits change docs, tests and one code comment (`git diff --stat 6a6e88589 f795f65ba -- src`).
- Plan, all in `comparison-plan.md`:
  - "Rev 11" and "Rev 11b";
  - "Rev 11c" with three amendments;
  - "Rev 11d";
  - "Rev 11e" with one amendment.
- Machine: cloud class, 4 cores, 15 GiB, threads at 1.

| review | file | verdict |
| --- | --- | --- |
| design, rev 11 | `design-review-j2d-rev11.md` | READY WITH CHANGES, applied as rev 11b |
| design, rev 11c | `design-review-j2d-rev11c.md` | READY WITH CHANGES, applied in the third amendment |
| implementation, to `ac50f857e` | `review-j2d.md` | READY on the second pass |
| implementation, rev 11c to 11e | `review-j2d-rev11cd.md` | READY WITH CHANGES twice; the second pass's 1 should and 3 minor findings fixed in `5538321c6` and `957959db0` |
| acceptance, first packet | `acceptance-review-j2d.md` | REVISE, answered by rev 11d and this packet |

| item | measure | result | limit | verdict |
| --- | --- | --- | --- | --- |
| bitwise | the 48 configurations of the J2 harness, base `8e339be` against the candidate (`bitcompare-11e.out`) | 48 of 48 equal; the 2 refusals unchanged | all equal | pass |
| cost | `check_fit` at 100k, 1,000 calls for each of the 8 families (`cost-11e-1000.out`) | worst median 0.152 ms, largest single call 0.755 ms | median ≤ 1 ms | pass |
| registered cells | every study in `tests/canonical/` with a `regenerate.py` (170 studies), real guard on, isolated cache (`cells-all.jsonl`, `cellsall.log`) | 62 studies reach the guard; 518 fit records; 0 refusals | none refuses | pass |
| per-worker share | each study's largest prediction plus the rev 11e band bound, against 4 GiB (cloud) and 1.5 GiB (local) | largest 1.33 GiB (`long_horizon_sdr`) | within both | pass |
| fitted cells, rev 11c and 11d families | `rev9/fit.out` | binned continuous 1.35 to 2.19; index-only 1.35 to 2.39; classifier 1.35 to 1.56 | ≥ 1.35 and ≤ k 3.5 | pass |
| held out | `bins_check` and `dens_check` (`rev9/fit.out`) | 1.34 to 2.08 | ≥ 1.32 | pass |
| floor check | `extbox.py`: checked cells inside a fitted range or a box below 1.32 | none | none | pass |
| band | 280 cells with the band on and off (`rev9/band_check.out`) | band on 1.54 to 5.02; band off 1.349 and up; `hazard_one_node` at R 2 only (no R 4 harness case) | ≥ 1.32 | pass; above k, see below |
| RSS | RSS rise over the traced peak: binned B 320 at 2k (`rss11c.jsonl`); index-only B 320 at 20k (`rss11d.jsonl`) | 1.00; 0.90 | ≤ 1.32 | pass |
| cold workers | 92 parallel runs, 2,000 to 100,000 units (`rev9/coldterm.out`; ratios from j 2 and 4) | 1.29 to 1.94 | ≥ 1 | pass |
| fast tests | the memory-guard file, the H17 tests, the mixed-node tests, prose, links, refusals | 115, 36, 87, 25, 5,128 and 28 passed | all pass | pass |

## Registered cells

`cellsall.sh` ran every directory in `tests/canonical/` with `--primary-only --skip-properties
--allow-failures`. Each run had a 20-minute timeout, and `HOME` pointed at an isolated cache. The
hook (`hook/sitecustomize.py`) records each guarded fit's counts and prediction and then runs the
real guard. After two records of a fit shape, it skips that shape's later fits with a recordable
`DataError`.

Studies with a reference prefix ran at 100 replicates. The two parity studies ran at their 500
(`cellsparity.sh`). The long-horizon studies take the union of this run and the earlier
scenario-major pass (`cells3.sh`, in `cells.jsonl`), because their 20-minute runs stopped before
the last scenarios.

A non-zero exit code comes from the harness after the fits. Examples are a coverage gate on two
replicates, a missing parity file, and a Docker reference build. A search of every log found no
guard refusal. The 108 studies with no guarded fit are listed in `cellsall.log` with their exit codes. The
probe runs `--primary-only --skip-properties`, so fits in property phases are outside it. Three
studies build `LTMLE`, `SDR` or `IPSI` only there: `default_bands`, `parametric_gformula_study`
and `refuter_calibration_band`.

The probe ran on `5001e1808`, before the band term. The "with band" column adds the band bound
`1.35 · 2 · block(n) · 8n` to each study's largest fit, which is at most 86 MiB. For a study that runs with the band off, that column is an upper
bound, not the prediction.

| study | fit records | family | n | T | plans | folds | bins | MiB, probe | MiB, with band | in range |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `long_horizon_sdr` | 110 | sdr | 116,000 | 5 | 4 | 1 | 0 | 1,244.9 | 1,330.9 | no |
| `long_horizon_categorical_ltmle` | 99 | ltmle | 128,000 | 4 | 5 | 1 | 0 | 812.5 | 896.9 | no |
| `long_horizon_ltmle` | 47 | ltmle | 76,000 | 5 | 6 | 1 | 0 | 592.8 | 674.2 | no |
| `longitudinal_incremental_dropout` | 10 | ipsi | 80,000 | 3 | 3 | 5 | 0 | 462.2 | 547.9 | no |
| `mtp_policy_variance` | 16 | sdr_continuous_index | 6,400 | 2 | 2 | 1 | 695 | 494.9 | 528.7 | no |
| `npcausal_longitudinal_incremental` | 4 | ipsi | 96,000 | 3 | 3 | 5 | 0 | 388.2 | 467.3 | yes |
| `mtp_boundaries` | 8 | sdr_continuous_index | 5,000 | 2 | 5 | 1 | 590 | 317.5 | 343.8 | no |
| `separable_effects` | 4 | hazard_separable | 16,000 | 3 | 4 | 2 | 0 | 254.6 | 338.9 | no |
| `survival_dr_tmle` | 11 | hazard_one_node | 16,000 | 5 | 2 | 10 | 0 | 59.4 | 143.8 | yes |
| `sdr_repeated` | 4 | sdr | 12,000 | 3 | 3 | 5 | 0 | 64.4 | 127.6 | no |
| `eliminated_competing_events` | 6 | hazard_one_node | 16,000 | 3 | 3 | 1 | 0 | 40.9 | 125.3 | no |
| `longitudinal_repeated_crossfit` | 10 | sdr | 8,000 | 2 | 3 | 5 | 0 | 59.2 | 101.4 | no |
| `long_horizon_ltmle_parity` | 4 | ltmle | 12,000 | 5 | 4 | 1 | 0 | 33.5 | 96.8 | no |
| `ipsi_repeated` | 4 | ipsi | 8,000 | 3 | 3 | 5 | 0 | 47.9 | 90.1 | no |
| `hazard_multinode` | 6 | hazard_paths | 2,000 | 4 | 3 | 1 | 0 | 60.6 | 71.2 | no |
| `longitudinal_sdr` | 10 | sdr_continuous_index | 2,000 | 2 | 4 | 1 | 320 | 60.3 | 70.9 | no |
| `longitudinal_mtp` | 8 | ltmle_continuous_index | 2,000 | 2 | 4 | 5 | 320 | 59.5 | 70.1 | no |
| `vector_mtp` | 6 | ltmle_continuous_index | 2,000 | 2 | 3 | 1 | 320 | 58.1 | 68.7 | yes |
| `mtp_tuning` | 4 | ltmle_continuous_index | 2,000 | 2 | 1 | 1 | 320 | 57.3 | 67.8 | no |
| `categorical_incremental` | 4 | ipsi | 8,000 | 2 | 3 | 5 | 0 | 23.8 | 66.0 | no |
| `long_horizon_lmtp_parity` | 12 | sdr | 8,000 | 5 | 1 | 5 | 0 | 22.7 | 64.9 | no |
| `mtp_pricing` | 12 | sdr_continuous_classifier | 5,000 | 5 | 3 | 1 | 0 | 26.9 | 53.3 | yes |
| `lmtp_ltmle_competing_crossfit` | 2 | ltmle | 4,000 | 2 | 3 | 5 | 0 | 12.6 | 33.7 | no |
| `lmtp_ltmle_competing` | 2 | ltmle | 4,000 | 2 | 3 | 1 | 0 | 12.1 | 33.2 | no |
| `lmtp_clustered_ltmle` | 2 | ltmle | 4,000 | 2 | 3 | 5 | 0 | 5.9 | 27.0 | no |
| `ltmle_repeated` | 2 | ltmle | 3,000 | 3 | 3 | 1 | 0 | 8.9 | 24.7 | no |
| `hazard_time_varying` | 6 | hazard_one_node | 2,000 | 4 | 2 | 1 | 0 | 10.0 | 20.6 | no |
| `point_survival_hazard` | 4 | hazard_one_node | 2,000 | 4 | 2 | 1 | 0 | 9.7 | 20.2 | no |
| `hazard_msm` | 4 | hazard_one_node | 2,000 | 4 | 2 | 1 | 0 | 9.7 | 20.2 | no |
| `point_survival` | 4 | ltmle | 2,000 | 4 | 2 | 1 | 0 | 8.5 | 19.0 | no |
| `hazard_time_varying_multinode` | 2 | hazard_backward | 2,000 | 3 | 4 | 1 | 0 | 8.5 | 19.0 | no |
| `hazard_mtp` | 8 | hazard_one_node | 2,000 | 5 | 2 | 1 | 0 | 8.3 | 18.9 | no |
| `lmtp_ltmle_msm` | 2 | ltmle | 2,500 | 2 | 4 | 5 | 0 | 5.2 | 18.4 | no |
| `mtp_pricing_censored` | 4 | sdr_continuous_classifier | 2,400 | 3 | 2 | 1 | 0 | 5.7 | 18.3 | no |
| `point_survival_curve_crossfit` | 2 | hazard_one_node | 2,000 | 5 | 2 | 5 | 0 | 7.8 | 18.3 | no |
| `point_survival_curve` | 2 | hazard_one_node | 2,000 | 5 | 2 | 1 | 0 | 7.8 | 18.3 | no |
| `option_stopping_ltmle` | 4 | hazard_one_node | 2,000 | 5 | 2 | 1 | 0 | 7.8 | 18.3 | no |
| `evalue_limit_coverage` | 2 | hazard_one_node | 2,000 | 5 | 2 | 1 | 0 | 7.8 | 18.3 | no |
| `survival_node_bounds` | 4 | hazard_one_node | 2,000 | 5 | 2 | 1 | 0 | 7.7 | 18.2 | no |
| `ltmle_msm` | 2 | ltmle | 2,500 | 2 | 4 | 1 | 0 | 4.8 | 18.0 | no |
| `point_survival_policies` | 4 | ltmle | 2,000 | 5 | 2 | 1 | 0 | 6.8 | 17.3 | no |
| `point_survival_crossfit` | 4 | ltmle | 2,000 | 5 | 2 | 5 | 0 | 6.7 | 17.2 | no |
| `categorical_ltmle_crossfit` | 2 | ltmle | 2,000 | 2 | 5 | 5 | 0 | 4.9 | 15.4 | no |
| `categorical_ltmle` | 2 | ltmle | 2,000 | 2 | 5 | 1 | 0 | 4.4 | 15.0 | no |
| `learned_regimen_ltmle` | 2 | ltmle | 2,000 | 2 | 4 | 10 | 0 | 4.3 | 14.9 | no |
| `lmtp_ltmle_survival` | 2 | ltmle | 2,000 | 2 | 3 | 5 | 0 | 4.3 | 14.8 | no |
| `ltmle_survival` | 2 | ltmle | 2,000 | 2 | 3 | 1 | 0 | 4.0 | 14.6 | no |
| `survival_ctmle` | 12 | hazard_one_node | 2,000 | 2 | 2 | 1 | 0 | 3.6 | 14.2 | no |
| `weighted_lmtp_ltmle` | 2 | ltmle | 2,000 | 2 | 3 | 5 | 0 | 3.2 | 13.7 | no |
| `lmtp_ltmle` | 2 | ltmle | 2,000 | 2 | 3 | 5 | 0 | 3.2 | 13.7 | no |
| `stochastic_categorical_ltmle` | 2 | ltmle | 2,000 | 2 | 3 | 1 | 0 | 3.1 | 13.6 | no |
| `weighted_ltmle` | 2 | ltmle | 2,000 | 2 | 3 | 1 | 0 | 2.9 | 13.5 | no |
| `ltmle` | 2 | ltmle | 2,000 | 2 | 3 | 1 | 0 | 2.9 | 13.5 | no |
| `option_markov_order` | 2 | ltmle | 2,000 | 4 | 2 | 1 | 0 | 2.9 | 13.5 | no |
| `isotonic_binding` | 2 | ltmle | 2,000 | 2 | 2 | 1 | 0 | 2.9 | 13.4 | no |
| `full_refit_bootstrap` | 2 | ltmle | 2,000 | 2 | 3 | 1 | 0 | 2.8 | 13.3 | no |
| `known_node_mechanisms` | 3 | ltmle | 2,000 | 2 | 2 | 1 | 0 | 2.1 | 12.7 | no |
| `option_ratio_trim` | 2 | ltmle | 2,000 | 2 | 1 | 1 | 0 | 1.5 | 12.0 | no |
| `refuter_calibration_longitudinal` | 4 | sdr | 1,000 | 2 | 2 | 5 | 0 | 3.1 | 8.3 | no |
| `few_cluster_crossfit_ltmle` | 2 | ltmle | 800 | 2 | 3 | 5 | 0 | 1.5 | 5.8 | no |
| `boundary_node_ltmle` | 2 | ltmle | 200 | 4 | 2 | 1 | 0 | 0.9 | 2.0 | no |
| `ltmle_few_cluster` | 2 | ltmle | 225 | 1 | 2 | 1 | 0 | 0.6 | 1.8 | no |
Most studies are outside the calibrated range only because n is below 5,000, which is the fitted
floor of every family except the continuous ones. Outside the range the prediction still applies,
and the refusal and the preview add a clause that says so.

Some registered shapes behind rev 11d also lie outside the new families' ranges (review finding 2):

- `longitudinal_mtp`, `longitudinal_sdr`, `mtp_tuning` and `vector_mtp` at width 4;
- `mtp_boundaries` at B 590;
- `mtp_policy_variance` at B 695 and in its tail at n 104,400.

Calibrating width 4 and more than 320 bins is left for later.

The acceptance reviewer traced `longitudinal_mtp`'s own fits on `98082ffa5` at 37 to 49 MiB
(`review-trace.jsonl`). The guard then predicted 2.2 GiB for them, through the binned family. On
the final candidate the index family predicts 58.5 to 59.5 MiB. This study runs with the band off,
so the "with band" column is an upper bound for it, not the prediction. Against the 49.1 MiB
traced peak of its one-fold fit the ratio is 1.19: above 1 but below the 1.32 floor. Width 4 on
the index route is a known shape below the floor. It lies outside the fitted range, so the
refusal and the preview carry the extrapolation clause.

## The density route (rev 11d)

The density step has three routes:

| route | when | traced peak at n 2,000, T 2, R 4, B 320 (`bins.jsonl`, `dens.jsonl`) |
| --- | --- | ---: |
| binned | the default | about 1,600 MiB |
| index-only | the treatment learner sets `bin_design = "index"` | 43 MiB |
| classifier | `ratio="classifier"` | 3.5 to 3.9 MiB |

Each route is now its own family for LTMLE and SDR, which adds four families fitted on 340 cells (344 counting `dens_check`):

- index-only: n 2,000 to 100,000, B 20 to 320;
- classifier: the same n range.

The guard reads `bin_design` from both the learner and its clone, so a learner that loses the
attribute on cloning falls back to binned, which over-counts. Of the other nine families, seven
have constants byte-identical to rev 11b, and `ltmle_continuous` and `sdr_continuous` match rev
11c (`98082ffa5`).

## Rev 11c: refit of the binned continuous families

Rev 11c measured 238 binned cells and refit `ltmle_continuous` and `sdr_continuous`:

- `bins`: n 2,000 and 5,000, B 40 to 320;
- `bins_low`: n 2,000, B 5 and 20;
- `bins_check`: held out.

The first refit, with the sum-of-predictions objective, read 3.99 on a 3.8 MiB cell, above k
(`fit11c-sum.out`). The two families, and later the four route families, minimise the sum of
prediction over peak instead. That objective was chosen after the data. The guarantee on fitted
cells comes from the constraint and MARGIN, so the objective moves only the held-out cells. The table gives both readings where both exist. `fit-sum-objective.out` refits only the binned
families, so the four `dens_check` cells have a reading under the relative objective only; rev
11d declared that objective before those runs.

| cell | sum | relative |
| --- | ---: | ---: |
| `mtp` B 20 at n 2,000 (later fitted by `bins_low`) | 1.39 | 1.26 |
| `bins_check` (six cells), on the final cell set (`fit-sum-objective.out`, a record only) | 1.35 to 2.19 | 1.38 to 2.08 |
| largest fitted cell, final cell set | 3.49 (`sdr_continuous`, n 2,000) | 2.19 |

The rev 11b constants under-covered an interior cell, `sdr_mtp` at F 5, B 40, which read 1.20. It
now reads 1.46, and a fast test fails on the old constants. A leave-one-shape-out refit by the
rev 11c design reviewer found interior shapes in other families at 1.19 to 1.29, never below 1.
The technical reference records this as a limit of the box predicate.

## The band and mixed nodes (rev 11e)

Every calibration cell had run with `simultaneous=False`, but the estimators default to `True`.
With the band on, in-range fits had read 0.49 to 0.82. The term `2 · block(n) · 8n` is the
multiplier band's reused draw buffer plus its intermediates. It is about 7.8 MiB at 2,000 units
and 64 MiB at 100,000 units.

Declared outside MARGIN, the term read down to 1.30 (`band_check-outside.out`), below the floor.
The amendment moved it inside MARGIN. Band-on cells now read 1.54 to 5.02. Three
`hazard_separable` cells at T 2 with traced peaks under 20 MiB read above 3.5:

| n | R | reading | in that family's range |
| ---: | ---: | ---: | --- |
| 2,000 | 2 | 5.02 | no |
| 2,000 | 4 | 4.08 | no |
| 5,000 | 2 | 3.58 | yes |

The refusal states this: "At one worker it can exceed the true peak by up to 3.5 times, more on
fits under about 20 MiB with the simultaneous band on, and more with n_jobs > 1."

Mixed treatment nodes were never calibrated, and they read 1.07 to 1.51. They are now outside the
range, and the prediction is unchanged.

## Not done

- `nox -s docs` was not run in the cloud. The `docs` CI job builds with `-W` on the PR.
- The default-library cells stay as rev 10 recorded them: `gap`, at 0.94 to 1.40. The two
  continuous `gap` cells read 0.94 and 0.97.
- 28 run directories that the first acceptance reviewer's probe left in this container's study
  cache (`/root/.cache/cleverly/runs/`) were not removed, because the permission layer blocked
  their deletion. They affect only regenerations in this container that use the default cache.
