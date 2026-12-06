# X172 promises (C1)

Pinned cleverly-tmle commit: `7fec4e78` (main, 2026-12-06). Surface: the `## X172` section of
[symbol-map.md](../../external-review/library-audit-2026-12-06/symbol-map.md). Sources:
`docs/user-guide/refutation.md` (UG), `docs/technical-reference/validation-methods.md`
"Refutation operations" and its subsections (TR), the `refute()` / `planned_refits()` /
`RefutationResult` / `RefutationCheckpoint` / `BootstrapMeasurementError` docstrings (DS), the
`refute` capability row (`assessment.py`, TR "Which operations each result family runs"), and
`VERDICT_EVIDENCE` (`validation/_interpretation.py`). No tutorial is assigned to X172 (roster);
the tutorials' refutation cells belong to their rows.

Each line: id, promise, source, check (probe in `probes/`), exact (E) or asymptotic (A).

## Defaults and the report

| id | promise | source | check | kind |
| --- | --- | --- | --- | --- |
| P1 | `refute()` with no arguments runs `placebo`, `random_common_cause`, `subset`, 20 refits each, on `ate` | UG "Run the default checks", DS | p01, p03 | E |
| P2 | the UG example fit prints the numbers shown (ate 1.2864; placebo -0.0320 / 0.2372, t -0.603 p 0.5534, ratio 0.660; noise 0.004 / 0.073; subset rho 0.870 p 0.4760) and 0.93 at `n_replicates=200` | UG "Read the report" | p01 | E |
| P3 | `random_state=None` uses the fit's seed (or draws one), records it, and passing it back repeats the report bit for bit; facade and `cleverly.validation.refute` agree | UG "Use the report in code", DS | p01 | E |
| P4 | `passed` is tri-state (False if any failed, None if any descriptive, else True); `bool(report)` raises `TypeError` on None | UG, TR "Verdicts and evidence" | p01, p08 | E |
| P5 | placebo statistic: one-sample t of deviations from the exact null on R - 1 df; ratios on log scale, geometric mean reported | TR table, TR "two no-effect operations" | p02, p06 | E |
| P6 | subset statistic rho = sd / (SE sqrt((n/m - 1) n/(n - 1))), (R - 1) rho^2 ~ chi2(R - 1), two-sided p; clusters counted as units | TR, `_readings.py` | p02, p06 | E |
| P7 | random_common_cause: paired shift against the original fit (refit reuses the fit's seed and folds), in SE units; `seed_spread=True` adds R seed-only baselines | TR "Verdicts and evidence", UG | p02 | E |
| P8 | placebo, subset, noise are descriptive (passed None) on every point fit outside the registered placebo/NCO configurations; scalar subset is reading-only on point and longitudinal fits | TR verdict table | p01, p06, p07 | E |
| P9 | placebo prints `passed`/`failed` on the registered point configurations (TMLE Gaussian/binary ATE, CTMLE, DRTMLE; five folds; n >= 2000) and longitudinal ones | TR verdict table | p07 | E (label) |
| P10 | no global state changes, no frame mutation, no warning spam on the default path | plan C7 | p01, p08 | E |
| P11 | `summary()`, `to_frame()`, `draws_frame()` (generated and measurement tests only) agree with the records | DS | p01, p05, p08 | E |

## Placebo

| id | promise | source | check | kind |
| --- | --- | --- | --- | --- |
| P12 | `placebo_mode="permute"` permutes recorded codes; `"draw"` draws i.i.d. keeping every arm; missing treatment keeps NaN pattern; two-phase permutes within phase two, case-control within outcome strata or matched sets | DS `_permuted_treatment`, UG | p06 | E |
| P13 | a known-mechanism fit keeps a known mechanism equal to the arm shares on the placebo law | TR | p06 | E |
| P14 | placebo level: on a law where the null holds, rejection rate within its MC bound of 0.05 (registered configs); detects an estimator leak (mutation control) | plan T10 | p09 (smoke) | A |
| P15 | refuses on levels/means (`no_effect_null`) before any refit; MSM coefficient: exact-0 case reads t, others descriptive | TR | p06 | E |

## Random common cause

| id | promise | source | check | kind |
| --- | --- | --- | --- | --- |
| P16 | the noise column is appended last; CTMLE with explicit ordering puts it last; DRTMLE drops a companion lacking it | TR | p06 | E |
| P17 | `noise_nodes=True` refused on point fits; adds a column per node on longitudinal fits | UG, DS | p04, p07 | E |

## Subset and the ladder

| id | promise | source | check | kind |
| --- | --- | --- | --- | --- |
| P18 | `subset_fraction` in (0, 1); a tuple refits each share, reading only; ladder runs on TMLE fits only; refused on two-phase, case-control, mediation, continuous-time survival, blip, trial-with-external-data | UG, DS | p04, p06 | E |
| P19 | each subset refit keeps original fold labels; clustered fits draw whole clusters; panels keep whole people | TR | p06 | E |
| P20 | replicate-weight fits refuse the ladder and the subset ratio; a sampling design runs the single share | UG | p06 | E |
| P21 | `learners(checks=("subsample",))` ladder `(0.7, (b + 0.5)/n)`, `b = max(200, ceil(n^(2/3)))` when `4b <= n` (`_subsample_ladder.py`) | TR "The subsample ladder" | p10 | E |

## Negative-control outcome

| id | promise | source | check | kind |
| --- | --- | --- | --- | --- |
| P22 | needs an array (ValueError before any refit); one value per row; survival/competing-risk refuses | UG, TR | p04, p06 | E |
| P23 | `pre_treatment`: refuses a control equal to an adjustment column, or residual share below `negative_control_floor` (2-fold cross-fitted linear, fixed seed) | UG, TR | p04 | E |
| P24 | the control fit's own Wald z of 0; bounds: binary none, continuous observed range on cross-fit or `q_bounds` fits; detail names the learner and family | TR "Negative controls" | p06, p08 | E |
| P25 | power: a control sharing an unmeasured confounder with treatment gives a large z; a clean control |z| small | plan T10 | p09 | A |

## Bootstrap stability and measurement error

| id | promise | source | check | kind |
| --- | --- | --- | --- | --- |
| P26 | `bootstrap_stability`: copies keep the unit's fold and the fit's seeds; >= 2 draws; refuses `split_plan=` and replicate weights; default 100 draws | UG, TR | p04, p05, p06 | E |
| P27 | `bootstrap_measurement_error`: resample, perturb declared adjustment variables (relative Gaussian, categorical change), refit; strata held; default 100 draws; refuses split_plan and replicate weights | UG, TR, DS | p04, p05, p06 | E |
| P28 | `EmpiricalInclusionRule` "adds a tail probability to the report", needs 40 draws; DS: "the tail probability the report prints" | UG, DS | p05 | E |

## Counting, checkpoints, sampling

| id | promise | source | check | kind |
| --- | --- | --- | --- | --- |
| P29 | `planned_refits` takes refute's keywords, runs the same preflight, raises the same refusal, fits nothing; counts exact or upper as tabled | UG, TR "Counting the refits" | p03, p04 | E |
| P30 | checkpoint: resume equals uninterrupted bit for bit; mismatched seed, draws, declaration, estimator refuse naming the part; lambdas refuse; `planned_refits` reports `stored` | UG, TR "Checkpoints and progress" | p05 | E |
| P31 | `progress` gets `RefutationProgress` after each draw; an exception it raises stops the call | TR | p05 | E |
| P32 | `sample_limit`: SRS of units or clusters, sampled baseline refit, every reference from the sample; equals `refute()` of a fit on the sampled rows; limit >= N is a no-op; refusals listed | UG, TR "Refuting a sample" | p04, p06 | E |
| P33 | argument checks (`ValueError`) precede refusals (`CapabilityError`) precede every refit | DS Raises | p04 | E |

## Families and scale

| id | promise | source | check | kind |
| --- | --- | --- | --- | --- |
| P34 | `refute` runs on point, longitudinal, structural and continuous-time survival fits, and reads `unavailable` (with a reason) on blip, augmented trial, continuous longitudinal, effect modification, dose response and mediation | TR "Which operations each result family runs", UG "Refutation of a mediation fit" | p06, p07 | E |
| P35 | each default refit costs what one fit costs (60 refits); the subset refit at 0.7 n | UG, plan section 4 | scale cells (wait for X145) | A |
| P36 | "the test holds one draw at a time" (subset, band-rank placebo) | TR, code comments | scale cells | E |
