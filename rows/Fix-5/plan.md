# Fix-5 plan: heavy inverse weights (`X40-sdr-heavy-ratios`, `mtp-pricing-calibration`)

Rev 5, 2026-11-13: the sizing rule, pilot rounds and the two LTMLE pilot readings (new 6.6), with
the counts carried into 6.1, 6.3 to 6.5, 8 and 9. Rev 5 reads cleverly-tmle branch
`claude/project-thread-rjlmr8` at `7dac79b` (screen and pilot rows committed). The rev 4.1 amendment still applies to the option rows. Rev 4,
2026-11-13:
section 6 rewritten from the tail sizes computed in stages 2 to 4, and the
numbers carried into sections 1, 2.6, 4.6, 7 and 8. The rev 3.1 to 3.3 amendments and Eric's
decision at the end still apply. Rev 3, 2026-11-12. Planner: Opus (cloud thread "Fix heavy
inverse-weight intervals", rjlmr8). Code read at cleverly-tmle `1136744` (origin/main). Every
`file:line` below is at that commit, except that rev 4's tail sizes, per-fit times and study-module
lines are at branch `claude/project-thread-rjlmr8` head `817d5d5`.
Reviews: [plan-review.md](plan-review.md) (rev 1, replan),
[plan-review-2.md](plan-review-2.md) (rev 2, amend then implement: 2 blocker, 4 major, 4 minor) and
[plan-review-3.md](plan-review-3.md) (rev 3, implement). Implementation:
[progress.md](progress.md), [impl-review.md](impl-review.md).

Probe scripts and outputs are in `rows/Fix-5/probes/`. Rev 1 probes keep their names
(`committed.py`, `varratio.py`, `kappa_b_quad*.py`, `kappa_p.py`, `k*.log`, `probe_ic_boot.py`,
`primary.parquet`, `property.parquet`, `fullrefit.py`, `fullrefit.parquet`, `probe_proj.py`,
`analyze.py`, `timing.py`). Rev 2 probes start `b1_` (section 2.6, probe 5). `b1_runall*.sh` ran
them from a scratch directory, so their paths need editing to rerun. `b1_diag_learners.parquet` came
from the first version of `b1_diag_learners.py` (the d3, d5 and depth-8 learners, with and without
gap features), and `b1_diag_learners2.parquet` from the saved version (the `Q_5 (1 - Q_5)`
variants). The routes labelled `exact` and `learned` in the parquet files are d3. Rev 3 probes start
`r3_`. `r3_maxstats.py` reads the `b1_` parquet files; `r3_screen.py` imports `b1_comvar.py` under
the name `comvar`. The `.parquet` files are gitignored, so they live on the planning VM only.
Section 4.7 commits a diagnostic that rebuilds every reading the docs cite. Probe compute: about
3.7 CPU-hours for rev 2, 0.6 of it lost to oversubscribed threads, and about 1.1 for rev 3
(section 2.7).

## Changes from rev 4 (rev 5)

Stage 5 stopped on the sizing rule (`progress.md`, 2026-11-13 later). Rev 5 replaces rev 4's
sizing and settles the two LTMLE pilot readings. Every number comes from the committed screen and
pilot rows at `7dac79b` and from one new probe. Rev 5 probes start `r5_`. `r5_sizing.py` (output
`r5_sizing.csv` and `.log`) reads the committed pilot through the branch's `pilot_cells` and
`pass_table`. `r5_diagnosis.py` (summary `r5_diagnosis_summary.py`, outputs
`r5_diagnosis_summary.txt` and `r5_diagnosis_rows.parquet`, the last gitignored) fits paired
`LTMLE` and `SDR` arms on fresh `diagnostic`-stream draws. Both scripts import the branch's study
modules, so they run from a `git archive` extract of `7dac79b` with that extract and its `src` on
`PYTHONPATH`. Compute: 1.2 CPU-hours on 2 processes. No margin, law, cell or reading
rule changes. Section 6.6 holds the detail.

| finding (stage 5) | rev 5 |
| --- | --- |
| family-wise 6e-5 at the planned counts and 0.03 at R = 40,000: each row predicted over its own 400-draw pilot has a pass probability capped below 1 at any R (pilot SD of the SE ratio about 0.037, half the band) | **sizing model: at target, with a plug-in raise.** S1: each gated positive row passes with probability at least `0.95^(1/33)` = 0.9985 at its target value (SE ratio 1, coverage 0.95, bias 0), so a study with every row at target reads a false red with probability at most 0.05. S2: where the pilot point lies inside the passing region with margin, R rises until the plug-in pass probability there is at least 0.99, up to 8,000. The predictive product is published as a description only (6.6) |
| which rows the product covers, and the target | the 33 gated positive rows (option rows, Wald calibration twins, truth and coverage twins). Target 0.95 at target values: **0.976 at `R_target`, 0.984 at the planning counts**. Controls are out of the product and each needs power at least 0.95, predictive over its pilot (S4) |
| pilot sizes and rounds | **S3:** a row whose plug-in pass probability at `R_target` is below 0.90 is flagged, and its pilot is extended on the `diagnostic` stream to 2,000 draws (SE-ratio rows) or 3,000 (coverage rows). Round 2 flags `p4_twin`, `p5_twin`, `p5_sdr_twin`, `pricing_ltmle_tau2` and `pricing_ltmle_tau3_tail`. A departure the extended pilot confirms is diagnosed with paired arms before the declaration commit, and its expected reading is declared |
| `pricing_ltmle_tau2` option 0.929 and 0.966, coverage 0.918; `pricing_ltmle_tau3_tail` Wald 0.92, coverage 0.91 | **diagnosed: draw noise, no defect.** On 3,000 fresh paired draws, `LTMLE` reads 1.017 and 1.029 (option) and 0.980 and 0.979 (`tau3` Wald), coverage 0.944 to 0.957, every 99% interval containing 1. `LTMLE` and `SDR` agree to 0.0017 in the estimate on the same draws, while the round-1 pilots drew each estimator separately. The rows stay gated, as declared (6.6) |
| Wald calibration twins read 1.008 to 1.034, and the band's 1.07 end binds | checked: the band [0.93, 1.07] and the coverage band [0.92, 0.98] apply to Wald calibration twins, where an upper excursion fails. The clause (`hi > 1.07` reads `conservative`) applies to option rows only. The branch implements both as written (`side="band"`, `side="clause"`). The twins' R comes from S1 and S2: 4,000 to 8,000 |
| the guide's arm-pooled rule (`replicates_from_pilot`) | not used for the five Wald calibration twins: it returns no R up to 40,000 and flags a perfectly calibrated five-arm family on three laws about 38% of the time at P = 400. **Departure from `guide/studies.md`, for Eric (open question 7)** |
| coverage-floor control on the Wald twins (factor 0.70) has power 0.856 on `pricing_ltmle_tau5_tail` ate | the twins' factor follows rev 4.1's rule and becomes **0.65** (power 0.989 at R = 1,800, every other twin row at least 0.999). The option rows keep 0.55 |
| primary twins need R = 24,800 under the predictive rule | **R = 1,800** (S1 floor 1,000; S2 raise set by `pricing_ltmle_tau5_tail` ate at pilot coverage 0.935) |
| replication counts | `pricing_*_tau5` 6,000 (S1 with c = 1.35; Wald control power 0.997 or more); `pricing_*_tau2` 4,000; `boundaries_*_p4` 3,600; `p4_*` option calibration 3,600; `p4_twin`, `p5_twin`, `p5_sdr_twin` up to 8,000 after round 2; `p4_sdr_twin` 4,800; `up_oracle_tau5_twin` and its reporting sibling 4,000; primaries 1,800 (6.1, 6.6) |
| budget | measured about 62 CPU-hours with round 2 and the twins at the cap, **about 78 with the 25% margin** (implementer's 49, rev 4's 59). The local 16-core queue needs about 4 to 5 hours of wall time (6.5) |

## Changes from rev 3 (rev 4)

Rev 4 probes start `r4_`. `r4_timing.py` (output `r4_timing.jsonl`) times the shipped code at
`817d5d5` and imports that branch's modules. `r4_passprob.py` (output `r4_passprob.csv` and
`.log`) resamples the committed `probe5_rows.csv.gz`. `r4_power.py` (output `r4_power.log`)
computes the normal-theory and binomial figures. Compute: about 0.2 CPU-hours.

| finding (implementation, `progress.md` 2026-11-13) | rev 4 |
| --- | --- |
| law P `tau5` `price_down` `n_kappa` 34,737 to 36,629, so the rev 1 range 43,600 to 118,000 is replaced | twins `pricing_ltmle_tau5_tail` at 72,800 and `pricing_sdr_tau5_tail` at 73,600. Each is the least multiple of 400 at or above twice the larger `n_kappa` of the two quantities it gates (`law_p_moments.csv`, 6.0) |
| `tau5` `price_up` `n_kappa` 1,908 to 2,464, gated at 5,000 | the conditional `price_up` truth twins are dropped; the 72-row margin is stated (6.0, 7.2) |
| `tau3` `price_down` 2 `n_kappa` up to 5,324 > 5,000 | **decided: twinned.** `pricing_{ltmle,sdr}_tau3_tail` at 5,600, Wald rows gated, option rows reporting, because `tau3` is a held-out screen configuration. The tutorial branch of 7.4 applies, and `G39.*.tau3` gain a first note (7.3) |
| law B' `p5` contrast rows and the `p5`, `p5_sdr` calibration cells below the rule (`n_kappa` 3,120, `quadrature.csv`, `law_b_own_moments.csv`); 6.1 gave them no twin | **decided: twinned at 6,400** on the committed density route. The law-B `OracleRatio` cannot read the atom. `tail_coverage/atom_{ltmle,sdr}_tail` (R = 1,600) and `interval_calibration/p5{,_sdr}__twin` (R = 3,600). Notes on `G10.continuous` and `G24.mtp.in_sample` (6.0, 6.1, 7.3) |
| `up_*_tau5` calibration twin at 4,000, not 5,600 | `up_oracle_tau5__twin` at 4,000. **Decided:** `up_learned_classifier_tau5` has only a lower bound, so its 4,000-row twin is reporting, with a lower-bound note on `G39.ltmle.tau5`. `up_learned_density_tau5` is a conservative red cell under its own owner and gets no twin (6.0) |
| check 2 had no home | check 2 and a mutation control go in the study's design test; every twin size is derived there from the three CSVs (6.1, 8) |
| replications and pass probabilities to recompute | **Option rows:** the SE-ratio clause's 0.93 floor fails a calibrated option (ratio 1.00) with probability 0.29 at R = 1,000, so R is set per row to P(non-red) ≥ 0.99: `tau5` 2,600 (also needed by the Wald control), `tau2` 4,400, `p4` calibration 2,800, `boundaries_*_p4` 1,000 (0.995 to 1.00 by resampling). **Wald control:** averaged over the 1,000 committed draws, R = 1,800 gave 0.900 on SDR `ey`; R = 2,600 gives 0.954 to 0.992. **Truth twins:** R 1,000 → 1,600 (floor 1,471; Jeffreys pass at 0.945 from 0.916 to 0.964). **Calibration twins:** R about 2,800 → 3,600 (0.995 per cell at a ratio of 0.99). The product at planning values is about 0.95 (6.3, 6.4) |
| (consequence of the above) | **twin option rows become reporting**: gating them needs R of about 2,800 at 73,600 rows, the option's large-n validity follows from nesting, and the license comes from the user-n cells. The option runs on 400 replicates of the two large twins (6.4) |
| budget from measured per-fit times | the implementer recorded none, so rev 4 timed the shipped code at `817d5d5` (one core): measured 47 CPU-hours plus a 25% margin, **about 59** (rev 3: 63) (6.5) |
| where it runs | local 16-core queue: about 3 to 4 hours wall. A 4-core cloud runner needs 12 to 15 hours, so it is not faster (6.5) |
| law-B probes 5 and 6 read the binned density at the policy dose (max SE ratio 1.105 against 1.10) | 2.6 records the committed reproduction. 6.3 and 6.4 cite 1.04 to 1.105, and the docs cite the reproduction |
| 50-draw route pilot skipped | confirmed: no route-tolerance test is in rev 3 or 4; the route is pinned by 4.6's helper (4.6, 8) |

## Changes from rev 2

| finding (plan-review-2.md) | rev 3 |
| --- | --- |
| B1: a fixed-capacity variance learner cannot meet 3.3's consistency condition | **The option's variance is `σ̂² = max(σ̂²_IC, σ̂²_pw)`** (3.3). Its interval contains the default Wald interval in every sample. So its coverage is at least the default's at every n, and asymptotically at least nominal, with no condition on the variance learner. Remedy (b), a growing-capacity learner, is not taken, because no consistency result for one has been read first-hand. The max on the probe draws (`r3_maxstats.py`): law B coverage 0.947 to 0.980, lowest SE quartile 0.955 to 0.995, SE ratio 1.04 to 1.10. Law P, d5: 0.982 to 0.986, 0.944 to 0.960, 1.13 to 1.17. Law P, d3: 0.993 to 0.995, 1.24 to 1.27. On laws the study does not gate (`r3_screen.py`), the max costs little: SE ratio 0.96 to 1.05 under d5, against 0.95 to 1.01 for Wald (2.6, probe 6) |
| B2: no gate fails when the option is too wide | Every gated option row now has a declared SE-ratio clause on the 99% bootstrap interval of the SE ratio. A lower end below 0.93 reads red. A lower end above 1.25 reads red, too wide to license. An upper end above 1.07, with the floor met, reads `conservative`. Anything else reads calibrated. The license text is taken from the gated reading (6.4, 7.3), and the design test computes each reading's probability. On the probe numbers the expected readings are conservative on law P `tau5` and conservative or calibrated on law B. Law P `tau2` was not probed, and its pilot sets its expectation. The new `__inflated_se_control` (option SE × 1.40) shows the clause reading red-too-wide (6.3) |
| M3: learned ratio with a misspecified outcome model | 3.3 states the condition: the coverage claim needs an exact or known ratio, or, with a learned ratio, a consistent outcome model. The `pricing_learned_*` cells become reporting, measuring the option outside the condition. The `G39` license text names the condition, because the key cannot tell a learned classifier from `OracleRatio` (7.3) |
| M4: the shipped full form was never measured; no rule for a non-positive variance | Under the max, validity no longer rests on `σ̂²_pw`, so the shipped `σ̂²_pw` is the **diagonal form**, the one probe 5 measured. The full form stays in 3.2 as the representation and is not shipped (2.6, reasoned change). A non-positive or non-finite `σ̂²_pw`, or a non-positive quadratic form for a contrast, takes `σ̂²_IC`. The estimate records which variance won (4.2). Witness 4 forces that path. Measured: 0 non-positive contrast variances in 5,800 probe 5 draws and 1,800 probe 6 draws |
| M5: the screen tuned on the gated laws | The screen now runs on configurations the study does not gate with the option: law P `price_down` at three nodes and `price_up` at five, and law B `p2` and `p3`. The gated laws (law P `price_down` at two and five nodes, law B `p4`) are held out. The `tau3` option cells leave the gated set. The screen's rule uses the band and caps of 6.4 (6.2). A preview on 300 and 150 draws picks d5: its worst-cell SE ratio under the max is 1.05, against 1.09 for d3 |
| M6: consumers that recompute an SE from the curve | 4.9 lists each one by `file:line`, with its rule. Contrasts, ratios and transforms carry the max of the two quadratic forms. `covariance()`, `simultaneous_bands()` and the bootstrap refuse. The repeats median carries the stored variance. Diagnostics read the curve and say so. Each path gets a witness (5) |
| m7: M2 reading not declared | Declared in 6.4: if the 99% RMS-ratio interval of the default Wald on `boundaries_*_p4` at R = 1,000 contains 1, the committed 0.93 is chance. If it excludes 1, the shortfall is confirmed, and the `G10` and `G24` Wald notes quote it |
| m8: default-pseudo-learner cell decides on coverage alone | Fix-9 is filed if the default Wald's coverage upper bound is below 0.95 **or** its 99% SE-ratio interval lies wholly below 0.93, declared before the run (6.3, 7.3) |
| m9: the warning edit silences a signal and over-advises | Under the option a short warning stays: "the estimate is driven by few rows; see result.diagnostics.influence()". The advice names the option as validated only on the rows the support label names (4.4) |
| m10: the closure is a change of criterion | Open question 6 now asks Eric to change `mtp-pricing-calibration`'s criterion, with the facts. The owner text would read "closed by the option; the default Wald rows remain red standing records" |

## Changes from rev 1 (history, kept from rev 2)

| finding | rev 2 |
| --- | --- |
| B1: a low-dispersion variance was rejected without a probe, and the refusal text was false | Probe 5 measured a change-of-measure sequential plug-in of `Var D` on the committed `tau5` draws (exact and learned ratio) and on law B `p4` (section 2.6). It removes the dispersion and the coupling: the SE's CV falls from 0.22–0.28 to 0.03–0.05, and on law P lowest-SE-quartile coverage rises from 0.70–0.80 to 0.94–1.00. On law B it is calibrated, with SE ratio 0.97 to 1.04. On five-node law P it errs wide, by an amount the variance learner sets: SE ratio 1.08–1.11 (depth 5), 1.21–1.25 (depth 3), and 1.34–1.39 on the learned ratio. **Fix-5 is replanned as this correction**, shipped as the named option `variance="policy_weighted"` on `LTMLE` and `SDR`. It gets its own registered study, `mtp-policy-variance`, and the tail-size twins become that study's large-n checks (sections 1, 3, 4, 6). The rev 1 refusal text is gone. The text for the default interval now states measured numbers (section 1). Tran et al. (2023) is cited from the first-hand reading in [sources.md](sources.md). The plan says what a Tran-type targeted variant needs before it can replace the plug-in (section 3.4). |
| M2: "unbiased on average" overstated; `ey[p4]` rows omitted | The rows are added to 2.1, and the reading is restated: the pricing and calibration cells show no bias, while the committed primary-learner `p4` rows read RMS 0.93 to 0.94. A fresh 300-draw probe of the same configuration reads Wald RMS 0.998 to 1.016 and the option 0.990 to 0.999 (2.6). The new study runs these rows at R = 1,000 with both variances (6.1). A jackknife needs 5,000 refits per draw, and a cross-fitted variance belongs to a different estimator, so neither is run (2.6, disagreement). |
| M3: G39 `tau5` relabelled supported at 0.04–0.11 of the rule | Dropped. The default Wald kind of `G39.ltmle.tau5` and `G39.sdr.tau5` stays experimental. Only the new kind `wald_policy` can be licensed, and only if its cells pass (7.3). The stated-limit alternative goes to Eric as open question 5, with the facts. |
| M4: classifier twin cannot validate `G24.mtp.in_sample` | `G24.mtp.in_sample` gets only a measured note on its Wald kind. The option's law-B cells run on the density route with the oracle hazard, the key `G24` reads, and they license `wald_policy` there with the learners named (7.3). The classifier twin is cited for `G39.*.tau2` only. |
| M5: "not SDR-specific" and the `X40` retirement contradict probe 4 | Added reporting cell `sdr_default_pseudo/p4_sdr__superlearner`: `SDR` under `p4` at n = 4,000 with the unclipped `SuperLearner` regression pseudo learner as the default builds it, R = 600 (6.1). The caveat in `longitudinal-tmle.md` stays, qualified to unprojected pseudo learners. If the cell confirms the shortfall, a new fix row (next free **Fix-9**) is filed at the rank of "interval below level on an output labelled supported", and `X40-sdr-heavy-ratios` stays open until that row closes (7.3, open question 1). |
| m6: page and test list | Added: `tests/unit/test_longitudinal_repeats.py:831-838`, `tests/unit/test_long_horizon_design.py:690-708`, `mtp-pricing.md:301`, `canonical_mtp_pricing.py:61`, `support_cases.py:2726-2747`, `red-cells.md:232-240`, and `docs/user-guide/longitudinal.md:374-395`, which the warning edit touches (sections 4, 7). |
| m7: citations | `TRUTHS` at `mtp_pricing_common.py:340-363`; the two `p4` branches at `mtp_boundaries_common.py:592-594` (6.1, 5). |
| m8: Wald control power, budget | The Wald control shares its fits with the option's cells at R = 1,800. Its power is 0.9945 at a true coverage of 0.920 and 0.9815 at 0.923, and the design test recomputes it from the pilot. The BCa control cells (48 CPU-hours) are dropped, because probes 1 and 2 already measured BCa (2.6). Section 6.5 recomputes the budget from per-fit times measured in this round, including law B at n = 104,400. |
| m9: `SparseInfluenceWarning` edit deferred | Done in this row (4.4). For an in-sample end-of-study MTP fit, the warning advises `variance="policy_weighted"` in place of BCa, quoting the measured BCa number. The edit is conditional on the option's cells passing. |
| m10: `tau3` reaches the tutorial | The branch is stated in 7.4. The option is measured at three nodes as well (6.1). If `tau3` `price_down` classifies below the rule, the plan names the label and text changes for `G39.ltmle.tau3`, and the reader review runs on the tutorial. |
| coordinator: Fix-8 reserves T52–T54, C12, G55–G57 | This plan adds no support row. It adds a kind and notes on existing rows (7.3). |

## 0. Sources read

| source | locator | what it gives |
| --- | --- | --- |
| [sources.md](sources.md), first-hand reading of Tran, Petersen, Schwab and van der Laan (2023), *J Causal Inference* 11: 20210067, doi:10.1515/jci-2021-0067, published version | §1 "What is targeted" (paper §3.1, displays (5)-(6), p. 6); §1 bullets (pp. 7-8); §1 "Closed form" (§3.1.2, pp. 8-9); §2 (Theorem 1, Appendix B, p. 26; no theorem for `σ̂²`); §3 "Not covered"; §4 "Variance", "Dispersion", "Coverage" (Figures 2-4, pp. 14-16) | for static and dynamic regimes, `σ² = Var D` is a sum over nodes of means under the intervened law with weight `1/g`, displays (5)-(6). The variance TMLE targets that representation with a weighted logistic submodel. No consistency theorem exists for it. Modified treatment policies and density ratios are not covered. At n = 500 under severe violation the robust variance is about 1.4 times the Monte Carlo variance, over-covers at 0.99 or more, and has a sampling variance about 30 times smaller than the empirical IC variance. The printed point-treatment closed form evaluates residuals at the observed `Y` for every unit |
| cleverly-tmle `docs/technical-reference/longitudinal-tmle.md` | 2180-2222 ("rate condition", "exact or known ratios", "The interval under heavy cumulative density ratios"), 2226 (SDR pseudo learner) | the shipped contract for MTP under `LTMLE` and `SDR`: product remainder, remainder 0 under an exact ratio, the SDR caveat, the unclipped default pseudo learner |
| cleverly-tmle `docs/roadmap.md` | 36-60, 455-485, 517, 533, 535, 536 | the owners' texts and the tail-size rule |
| `tests/long_horizon_sampling_sd.py` | 403-412 | `kappa = E D^4 / (E D^2)^2`, `n_kappa = ceil((kappa - 1) / C_KAPPA^2)` |
| `tests/discrete_law_longitudinal_horizon.py` | 55-57 | `C_KAPPA = 0.25` |
| `tests/long_horizon_design.py` | 63-68, 355-382 | `WALD_REGIME_FACTOR = 2`; Wald gated only at `n >= 2 n_kappa` |
| `tests/studies/longitudinal_sdr_properties.py` | 69-82, 222-225, 321-345 | the study-wide form of the rule (X4); `WALD_GATED_STEP = 400` |
| `src/cleverly/inference/sparse.py` | 1-41, 72, 219-246, 365-391 | `SparseInfluenceWarning`, the Edgeworth loss, the advice texts |
| `src/cleverly/longitudinal/sequential.py` | 646-760 (`SequentialStep`), 816-900 (`RegimenFit`) | `pseudo_outcome`, `targeted`, `clever` and `node_ratio`. Probe 5 checked that `sum_t clever_t (pseudo_outcome_t - targeted_t)` plus the first node's policy value minus `psi` reproduces `influence_curve_scaled` to 1e-14, for `LTMLE` and `SDR` |
| `src/cleverly/longitudinal/sdr.py` | 295-345, 852-876 | SDR's steps store `pseudo_outcome = Q^d_{t+1}` and `targeted = Q_t(A_t, H_t)`, so the same residuals serve both estimators |
| archived X4 plan, `git -C cleverly-beta-plans show 329f5d8:X4-finite-sample-plan.md` | sections 1-4 | the tail-size precedent |
| `band-finite-sample-sources.md` (plans root) | sections 3 and 3a | first-hand reading of Hall (1988), *Ann. Statist.* 16(3), and Hall (1986), *Ann. Statist.* 14(4). The percentile-t and normal intervals keep an `n^-1` two-sided error. Percentile-t intervals "fluctuate erratically ... unless the variance estimate σ̂² is chosen carefully" |

Sources not read, none blocking:

| source | why it would matter |
| --- | --- |
| Díaz, Williams, Hoffman and Schenck (2023), *JASA* 118(542) | the MTP definition and EIF. The plan cites `longitudinal-tmle.md`, which states them, not the paper. The change-of-measure identity of 3.2 uses only the definition of the intervened law as the law of `d(A)` |
| Hall (1988), *JRSS B* 50; Hall (1992), Sec. 3.6 | only if a symmetric bootstrap-t were proposed. It is not |
| Rothe, IZA DP 8758 | `sparse.py:20-25` cites it. 2.5 uses `edgeworth_loss` only as an order-of-magnitude check |
| the `ltmle` R package's `variance.method` | how Tran's estimator is coded. It is not a comparator for an MTP |

## 1. Scope

**Diagnosis in one line.** At the committed n, both owners' cells sit far below the exact-law
tail size: `n / (2 n_kappa)` is 0.04 for the `p4` contrast and 0.04 to 0.11 for the five-node
`price_down` quantities. The Wald SE is right in level (RMS ratio 0.965 to 0.990 on the red cells),
but it varies a great deal from sample to sample (CV 0.27) and moves with the error
(corr -0.75 on law P). A fixed SE of the right size covers 0.946 to 0.957 (review finding 1). A
variance that reads the tail through the known or fitted ratio, not through the rows the sample
happens to hold, removes that dispersion (section 2.6, probe 5).

**What ships.**

1. **`variance="policy_weighted"`**, a named option of `LTMLE` and `SDR` (default
   `"influence_curve"`, unchanged). For every level and contrast of the fit the option reports the
   standard error from `max(σ̂²_IC, σ̂²_pw)`, where `σ̂²_pw` is the change-of-measure sequential
   plug-in of section 3.2 in its diagonal form. The estimate never changes, and the option's
   interval always contains the default one (3.3). It applies to in-sample (`n_folds=1`),
   end-of-study fits without clusters, with plans whose nodes are static, dynamic, shift or modified
   treatment policies. Section 4.2 lists the refusals and 4.9 the downstream consumers.
2. **A new registered study, `mtp-policy-variance`** (gated). Paired cells at the user n put the
   option against the default Wald, which serves as the control: law P at two and five nodes
   (exact ratio; the learned ratio as reporting) and law B `p4` (calibration and primary rows).
   It adds the default-pseudo-learner reporting cell (M5), a variance-learner screen on held-out
   configurations, and the tail-size twins: in-regime checks of the default Wald interval for every
   below-rule cell, with the option reported beside them (section 6, rev 4).
3. **The tail-size rule in `mtp-boundaries` and `mtp-pricing`** as bookkeeping. The rev 1 constants
   `BELOW_TAIL_SIZE`, `WALD_GATED_CELLS` and `TAIL_SIZE_NOT_COMPUTED` and the declared `n_kappa`
   computations stay, so the twins have sizes and a guard. No committed artifact or verdict moves.
   The red rows keep their owners until Eric decides (open question 6).
4. **The `SparseInfluenceWarning` edit** (4.4) and a new support kind `wald_policy` on existing
   rows (7.3).
5. **A committed diagnostic** `tests/diagnostics/fix5_heavy_ratios/` (4.7) and one test helper, a
   law-B exact-ratio classifier for the twins (4.6).

**Default interval: why it stays the default, and the text it carries.** The option is not made
the default in this row, for three reasons. On heavy-ratio laws it errs wide by design (SE ratio
1.04 to 1.17 under the max with d5). On light-tailed fits it adds regressions and gains nothing.
And a default change would move the committed SE of every MTP study. The heavy-ratio section of
`longitudinal-tmle.md` replaces the rev 1 refusal with measured text:

> "The default interval reads its variance from the influence curve of the fitted rows. When a
> few rows carry very large cumulative ratios, that variance is right on average but varies from
> sample to sample with the error. On the five-node `price_down` plan at n = 5,000 it covers 0.916
> to 0.923, and 0.70 in the quarter of samples with the smallest SE. `variance="policy_weighted"`
> also reads the variance through the ratio at each row's policy dose, and takes the larger of the
> two. Its interval contains the default one. With an exact ratio on these fits it covers
> <study reading>, with SE ratio <study reading> (<gated reading: calibrated or conservative>)."

The probe numbers that stand in for `<study reading>` until the study runs are in 2.6. If an option
cell reads red, this text keeps the Wald numbers and states the option's measured reading in place
of the second half. The option then ships no license for that row, and the warning edit lands only
its BCa half (4.4).

**Refused, with the text the docs carry.**

| candidate | refusal text (docs, heavy-ratio section) |
| --- | --- |
| BCa, percentile or bootstrap-t intervals as the fix for these fits | "On the five-node `price_down` plan at n = 5,000 the linearized BCa interval covers 0.908 to 0.923 and the full-refit BCa about 0.92, no better than Wald (tail-size study diagnostic). The BCa interval is not validated for these fits." |
| weight truncation (`ratio_trim=`) as a fix | "Truncating the ratio changes the estimand; it is not a correction of the interval for the declared policy." |
| the option on a cross-fitted, clustered, survival, simultaneous-band, bootstrap or `ratio_trim=` fit | `CapabilityError` naming what is missing (4.2) |

**Out of scope.** `mtp-pricing-learned-density` (conservative, not fix work). The R comparator:
`lmtp` has no such variance, and a missing comparator blocks nothing
(`docs/architecture-invariants.md#theory-and-comparators`). Making the option the default, which
is open question 3. A Tran-type targeted variance (3.4). Any change to the margins, laws, budgets
or verdicts of committed cells.

## 2. Diagnosis

### 2.1 What the committed draws show (no new fits)

"RMS ratio" is `sqrt(mean(SE^2)) / SD(estimate)`, which reads the variance estimator's bias. The SE
ratio `mean(SE) / SD` also carries the Jensen gap of a dispersed SE. The 99% intervals come from a
percentile bootstrap over replications (`varratio.py`, `committed.py`).

| cell | R | coverage | SE ratio (99%) | RMS ratio (99%) | corr(error, SE) | misses above / below | coverage by SE quartile | CV of SE |
| --- | ---: | ---: | --- | --- | ---: | --- | --- | ---: |
| `pricing_ltmle_tau5` `ey[price_down]` | 1,000 | 0.917 | 0.948 (0.898, 1.005) | 0.983 (0.933, 1.039) | -0.77 | 0.078 / 0.005 | 0.70, 0.99, 1.00, 0.99 | 0.275 |
| `pricing_ltmle_tau5` `ate[price_down]` | 1,000 | 0.916 | 0.931 (0.881, 0.985) | 0.965 (0.916, 1.018) | -0.75 | 0.079 / 0.005 | 0.70, 0.98, 1.00, 0.98 | 0.272 |
| `pricing_sdr_tau5` `ey[price_down]` | 1,000 | 0.923 | 0.952 (0.905, 1.010) | 0.987 (0.939, 1.043) | -0.76 | 0.073 / 0.004 | 0.72, 0.98, 1.00, 0.99 | 0.273 |
| `pricing_sdr_tau5` `ate[price_down]` | 1,000 | 0.919 | 0.934 (0.888, 0.984) | 0.968 (0.921, 1.017) | -0.75 | 0.077 / 0.004 | 0.71, 0.98, 1.00, 0.99 | 0.271 |
| `pricing_*_tau5` `ey[price_up]` (passes) | 1,000 | 0.943 | 0.989 | 0.991 | -0.03 | 0.035 / 0.022 | 0.92 to 0.95 | 0.073 |
| `p4_sdr__correctly_specified` (n = 4,000) | 3,000 | 0.936 | 0.941 (0.907, 0.977) | 0.978 (0.947, 1.012) | +0.12 | 0.030 / 0.035 | 0.92, 0.93, 0.94, 0.96 | 0.283 |
| `p4__correctly_specified` (LTMLE, passes) | 26,400 | 0.939 | 0.957 (0.946, 0.968) | 0.990 (0.978, 1.001) | +0.11 | 0.030 / 0.031 | 0.91, 0.93, 0.95, 0.97 | 0.262 |
| `boundaries_ltmle` `ey[p4]` (n = 5,000) | 1,000 | 0.932 | 0.911 (0.860, 0.968) | 0.932 (0.880, 0.992) | +0.13 | 0.037 / 0.031 | 0.90, 0.92, 0.94, 0.96 | 0.216 |
| `boundaries_ltmle` `ate[p4]` | 1,000 | 0.929 | 0.917 (0.867, 0.976) | 0.942 (0.890, 1.001) | +0.14 | 0.036 / 0.035 | 0.90, 0.92, 0.93, 0.96 | 0.233 |
| `boundaries_sdr` `ey[p4]` | 1,000 | 0.936 | 0.911 (0.858, 0.970) | 0.934 (0.881, 0.996) | +0.13 | 0.034 / 0.030 | 0.92, 0.93, 0.95, 0.95 | 0.230 |
| `boundaries_sdr` `ate[p4]` | 1,000 | 0.937 | 0.916 (0.865, 0.978) | 0.944 (0.892, 1.007) | +0.15 | 0.035 / 0.028 | 0.92, 0.94, 0.94, 0.95 | 0.247 |

Readings:

- **No variance bias detected on the pricing and calibration cells.** Each RMS-ratio interval there
  contains 1. The SE ratio sits lower by the Jensen gap `1 - CV^2/2`, which is 0.962 to 0.964 here;
  the measured ratio of SE ratio to RMS ratio is 0.962 to 0.966. **The primary-learner `p4` rows
  read RMS 0.93 to 0.94**, and two of their intervals exclude 1. Every point estimate of the RMS
  ratio lies below 1. The data fit a small downward bias as well as none. Probe 5 re-reads the
  configuration on fresh draws (2.6), and section 6.1 measures it at R = 3,600 (rev 5).
- **Pricing: one-sided misses tied to the SE.** corr(error, SE) is -0.75, all but 0.4 to 0.5% of
  misses fall above, and the lowest SE quartile covers 0.70.
- **A fixed SE of the right size covers nominally** (review `oracle_sd.py`). The empirical SD gives
  0.952 to 0.957 on the pricing cells and 0.948 to 0.949 on `p4`; the fixed RMS SE gives 0.946 to
  0.952. The skew of the estimate costs at most 0.005 at these n. The cost is the SE's noise and its
  coupling with the error.
- **`p4`: SDR and LTMLE read alike on the projected learner** (0.941 against 0.957, within the SDR
  interval). That is a statement about this learner only (M5, 2.6 probe 4).

### 2.2 Exact-law tail sizes, law B (quadrature)

Unchanged from rev 1, and verified independently by the review (`review-probes/kq.py`).

| plan | quantity | SD | skewness | kappa | `n_kappa` | `2 n_kappa` | committed n | n / (2 n_kappa) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `p4` | `ate[p4 vs natural]` | 1.6949 | 8.68 | 3,260.86 | 52,158 | 104,316 | 4,000 / 5,000 | 0.038, 0.048 |
| `p4` | `ey[p4]` | 1.7708 | 7.42 | 2,764.97 | 44,224 | 88,448 | 5,000 | 0.057 |
| `p1` | `ate` | 0.3790 | -0.06 | 4.92 | 63 | 126 | 2,000 / 5,000 | gated |
| `p2` | `ate` | 0.6264 | -2.32 | 16.89 | 255 | 510 | 2,000 / 5,000 | gated |
| `p3` | `ate` | 0.4997 | -0.54 | 14.90 | 223 | 446 | 2,000 / 5,000 | gated |

### 2.3 Tail sizes, law P (Monte Carlo own curves)

Unchanged from rev 1 (`kappa_p.py`, `k*.log`). The five-node `price_down` quantities have kappa
1,362 to 3,682 and `2 n_kappa` from about 43,600 to 118,000. One 10^6-row fit is noisy
(chunk range 833 to 3,342), which is why 4.5 declares a 10^8-draw computation. The own-curve SD is
1.39 to 1.49, against an empirical `SD(error) * sqrt(n)` of 1.44 to 1.49 on the committed draws.
Border quantities are `price_up` at five nodes (`2 n_kappa` 4,700 to 5,500) and `price_down` at
three nodes (about 5,030).

### 2.4 The warning fires, with in-sample kurtosis far below the law's

On the 1,000 committed `tau5` draws the in-sample kurtosis has a median of 451 to 479, against
1,362 to 3,682 for the law. `SparseInfluenceWarning` fires on 99.4 to 100% of the fits, and its
advice is BCa (`sparse.py:367-377`).

### 2.5 Edgeworth order-of-magnitude check

Unchanged: the predicted loss is 0.029 to 0.062 at n = 5,000 and 0.003 at `2 n_kappa`. At
n/kappa ≈ 1, law B is outside the expansion's range.

### 2.6 Candidates weighed

**Probes 1 and 2 (bootstrap intervals; rev 1, verified by the review).** On the committed `tau5`
draws, linearized percentile, BCa, bootstrap-t and logit/atanh Wald intervals cover at most 0.937.
The lowest SE quartile stays at 0.70 to 0.81. The full-refit BCa (B = 199) covers 31 of 81 Wald
misses and misses 1 of 30 covered draws, and extrapolates to about 0.92. Being built from the same
sample, these intervals keep the coupling.

**Probe 3 (correct learners, rev 1).** Wald covers 0.936 to 0.944 with corr -0.71 to -0.74. The
coupling is a property of the law's tail.

**Probe 4 (SDR pseudo learner, rev 1).** 240 paired draws of law B at n = 4,000. The projected rich
basis gives SE ratio 0.982 and coverage 0.950. Unprojected, it gives 0.799 and 0.904. This measures
`RichPseudo`, not the default `SuperLearner` (M5).

**Probe 5 (B1: change-of-measure variance; `b1_comvar.py`, `b1_summarize.py`).** Each draw is
refitted exactly as committed, or on fresh seeds for law B. From the fit's own steps the probe takes
the residuals `e_t = Q^d_{t+1} - Q_t(A_t, H_t)` and the cumulative ratio `clever_t`, which
reproduce the influence curve. It then computes the **diagonal form** of 3.2: a backward recursion
of Poisson-loss boosted-tree regressions (`HistGradientBoostingRegressor`, l2 1.0, learning rate
0.1). Each regression is fitted at the observed dose and evaluated at the policy dose `d(A_t)`. The
ratio at the policy dose is the exact one, or on the learned route the stacked classifier refitted
on the fit's own stack (`QuadraticLogistic` on law P, which reproduces the fit's `node_ratio`
exactly). The contrast adds the power-one cross recursion. "d3" is depth 3 with 60 iterations and
leaves of at least 50; "d5" is depth 5 with 200 iterations and leaves of at least 20.

| cell (n) | R | coverage, Wald → option | lowest SE quartile | corr(error, SE) | SE ratio | CV of SE | width / Wald |
| --- | ---: | --- | --- | --- | --- | --- | ---: |
| law P `tau5` LTMLE `ate[price_down]`, exact, d3 (5,000) | 1,000 | 0.916 → 0.980 | 0.70 → 0.99 | -0.75 → -0.26 | 0.931 → 1.214 | 0.272 → 0.028 | 1.30 |
| same, `ey[price_down]` | 1,000 | 0.917 → 0.984 | 0.70 → 1.00 | -0.77 → -0.37 | 0.948 → 1.245 | 0.275 → 0.029 | 1.31 |
| law P `tau5` SDR `ate[price_down]`, exact, d3 | 1,000 | 0.919 → 0.985 | 0.71 → 1.00 | -0.75 → -0.27 | 0.934 → 1.210 | 0.271 → 0.028 | 1.30 |
| same, `ey[price_down]` | 1,000 | 0.923 → 0.986 | 0.72 → 1.00 | -0.76 → -0.36 | 0.952 → 1.242 | 0.273 → 0.028 | 1.31 |
| law P `tau5` LTMLE `ate`, exact, **d5** (first 500 committed draws) | 500 | 0.930 → 0.964 | 0.74 → 0.94 | -0.74 → -0.52 | 0.957 → 1.080 | 0.269 → 0.050 | 1.13 |
| same, `ey` | 500 | 0.932 → 0.968 | 0.75 → 0.96 | -0.76 → -0.60 | 0.982 → 1.110 | 0.272 → 0.052 | 1.13 |
| law P `tau5` SDR `ate`, exact, d5 | 500 | 0.928 → 0.966 | 0.73 → 0.94 | -0.74 → -0.53 | 0.962 → 1.080 | 0.269 → 0.049 | 1.12 |
| same, `ey` | 500 | 0.938 → 0.966 | 0.77 → 0.95 | -0.76 → -0.60 | 0.988 → 1.112 | 0.270 → 0.051 | 1.13 |
| law P `tau5` LTMLE `ate`, **learned classifier**, d3 | 300 | 0.940 → 0.987 | 0.79 → 0.96 | -0.74 → -0.22 | 0.991 → 1.336 | 0.268 → 0.034 | 1.35 |
| law P `tau5` SDR `ate`, learned classifier, d3 | 300 | 0.943 → 0.987 | 0.80 → 0.96 | -0.73 → -0.22 | 1.007 → 1.349 | 0.268 → 0.034 | 1.34 |
| (both `ey`, learned) | 300 | 0.933 → 0.990 to 0.993 | 0.76 → 0.99 to 1.00 | -0.76 → -0.30 | 1.02 → 1.38 to 1.39 | 0.27 → 0.03 | 1.35 |
| law B `p4` LTMLE `ate`, `CorrectOutcome`, oracle hazard, d3 (4,000) | 800 | 0.929 → 0.940 | 0.88 → 0.95 | +0.13 → +0.02 | 0.944 → 0.970 | 0.271 → 0.038 | 1.03 |
| same, `ey[p4]` | 800 | 0.931 → 0.938 | 0.90 → 0.96 | +0.12 → +0.03 | 0.949 → 0.971 | 0.252 → 0.035 | 1.02 |
| law B `p4` SDR `ate`, `UnitRangePseudo`, d3 (4,000) | 800 | 0.946 → 0.956 | 0.93 → 0.98 | +0.04 → -0.04 | 0.978 → 1.041 | 0.280 → 0.040 | 1.06 |
| same, `ey[p4]` | 800 | 0.939 → 0.956 | 0.92 → 0.97 | +0.03 → -0.03 | 0.977 → 1.034 | 0.261 → 0.037 | 1.06 |
| law B `p4` LTMLE `ate`, primary learners, d3 (5,000) | 300 | 0.960 → 0.957 | 0.95 → 0.97 | +0.12 → +0.07 | 0.968 → 0.990 | 0.251 → 0.035 | 1.02 |
| same, `ey[p4]` | 300 | 0.960 → 0.950 | 0.93 → 0.97 | +0.12 → +0.05 | 0.979 → 0.997 | 0.234 → 0.032 | 1.02 |
| law B `p4` SDR `ate`, primary learners, d3 | 300 | 0.940 → 0.940 | 0.87 → 0.96 | -0.15 → -0.01 | 0.989 → 0.999 | 0.238 → 0.034 | 1.01 |
| same, `ey[p4]` | 300 | 0.940 → 0.937 | 0.88 → 0.95 | -0.11 → 0.00 | 0.983 → 0.990 | 0.222 → 0.031 | 1.01 |

On the 500 draws, the d5 rows' Wald coverage (0.928 to 0.938) is higher than on all 1,000 (0.916 to
0.923). The two variants are compared within the same draws. The law-B ratio route is the oracle
binned hazard, which matches the exact ratio to a median relative 0.001. The probe evaluates the
exact ratio at the policy dose.

Readings:

- **Dispersion and coupling.** On every cell the option's CV is 0.03 to 0.05, against 0.22 to 0.28,
  and lowest-quartile coverage is 0.94 to 1.00. On law B the coupling disappears (|corr| ≤ 0.07).
  On law P it shrinks to -0.22 to -0.37 with d3 and -0.52 to -0.60 with d5.
- **Level.** On law B the option is calibrated: SE ratio 0.97 to 1.04 and RMS 0.97 to 1.04, with
  coverage equal to the fixed-SD coverage the review computed (about 0.948), which is the skew limit
  at this n. On five-node law P it errs wide. The size of the excess depends on the variance learner,
  1.21 to 1.25 with d3 and 1.08 to 1.11 with d5 on the exact ratio, and on the learned ratio 1.34 to
  1.39 with d3. Tran et al. report the same direction for their robust variance under severe
  violation: about 1.4 times the Monte Carlo variance and coverage of 0.99 or more at n = 500
  (sources.md §4, Figures 2 and 4).
- **Why law P errs wide, and the trade-off** (`b1_diag_bias.py` on one fresh 5,000-row draw,
  `b1_diag_learners.py` on 24 committed draws; LTMLE, exact ratio). On law P the variance is
  almost all the last node's term: per node 0.000, 0.001, 0.004, 0.028 and 0.877 of an empirical
  0.909 on the fresh draw. That term lives
  where the cumulative ratio is large: low prices, purchase probability near 1, `Var(Y | A, H)`
  small. A smooth variance regression borrows the larger variance of higher prices into that region,
  and the ratio multiplies it. Against the diagonal's truth, `n Var(error)` = 2.07, the mean
  estimates are 3.20 (d3), 2.39 (d5) and 1.50 (depth 8 with 400 iterations), with
  corr(estimate, error) of -0.26, -0.59 and -0.90. Gap features
  `A_s - c(L_s)` in the design give 2.71, 2.09 and 1.05. A learner flexible enough to be unbiased
  in that region memorizes the rare rows and brings the coupling back. Replacing the last node's
  regression with the outcome model's `Q_5 (1 - Q_5)` at the initial fit (correct here: law P's
  outcome is logistic-linear in the main terms, `mtp_pricing_common.py:84-92`) gives 2.36 with corr
  -0.47 under d5. At the targeted fit it gives 2.44 with corr -0.98, because targeting with the huge
  weights reintroduces the rows.
- **Hybrid variant** (empirical off-diagonal terms with the change-of-measure diagonal): equal to the
  diagonal form within 0.004 coverage on law P and on law B `LTMLE`. On law B `SDR` it went negative
  on some draws and its lowest quartile fell to 0.84 to 0.85. The shipped form estimates the
  off-diagonal terms with no empirical part: the shipped diagonal form drops them, and the full
  form is not shipped (probe 6, last reading).
- **M2.** On fresh draws the primary-learner `p4` configuration reads Wald RMS 0.998 to 1.016
  (R = 300, interval about ±0.08), so the committed RMS 0.93 to 0.94 is not reproduced. The option
  reads 0.990 to 0.999. **Disagreement with the jackknife or cross-fitted check:** a jackknife of
  one n = 5,000 fit is 5,000 refits, and a cross-fitted variance is the variance of a different,
  cross-fitted estimator. The study's R = 3,600 rows with both variances (6.1, rev 5) settle the
  question at better precision than the committed rows have.
- **M5 timing.** One `SDR` `p4` fit at n = 4,000 with `CorrectOutcome`, the oracle hazard and
  `SuperLearner(task="regression", clip=None)` as the pseudo learner took 39 s on one core under
  load (`b1_time_sl.py`). On that draw the contrast missed by 2.1 SE (estimate -0.069 against
  -0.111). One draw proves nothing; the cell of 6.1 measures it.

**Probe 6 (rev 3: the maximum, and a screen preview on held-out configurations;
`r3_maxstats.py`, `r3_screen.py`, `r3_screen_summary.py`).** The first table recomputes probe 5's
draws with `σ̂ = max(σ̂_IC, σ̂_pw)`. A non-positive `σ̂²_pw` would take `σ̂²_IC`; none occurred.
"share" is the fraction of draws where `σ̂_pw` was the larger.

| cell (probe 5 draws) | coverage: Wald / max / `σ̂_pw` alone | lowest SE quartile, max | corr(error, SE), max | SE ratio: Wald / max | CV of SE, max | share |
| --- | --- | --- | --- | --- | --- | ---: |
| law P `tau5` exact d3, four rows | 0.916–0.923 / 0.993–0.995 / 0.980–0.986 | 0.996–1.000 | -0.47 to -0.52 | 0.93–0.95 / 1.24–1.27 | 0.09 | 0.88–0.89 |
| law P `tau5` exact d5, four rows (500 draws) | 0.928–0.938 / 0.982–0.986 / 0.964–0.968 | 0.944–0.960 | -0.62 to -0.66 | 0.96–0.99 / 1.13–1.17 | 0.15 | 0.79 |
| law P `tau5` learned d3 (300) | 0.933–0.943 / 0.997–1.000 / 0.987–0.993 | 0.987–1.000 | -0.46 to -0.52 | 0.99–1.03 / 1.36–1.42 | 0.09 | 0.90 |
| law B `p4` `CorrectOutcome` d3 (800) | 0.929–0.946 / 0.951–0.971 / 0.938–0.956 | 0.955–0.995 | +0.07 to +0.13 | 0.94–0.98 / 1.04–1.10 | 0.19–0.20 | 0.69–0.76 |
| law B `p4` primary d3 (300) | 0.940–0.960 / 0.947–0.980 / 0.937–0.957 | 0.960–0.987 | -0.17 to +0.11 | 0.97–0.99 / 1.06–1.07 | 0.17–0.18 | 0.66–0.67 |

The second table reads fresh draws of configurations the study does not gate with the option,
one fit per draw with both learners, under the max. These are law P at n = 5,000 (exact ratio,
primary learners; 300 draws) and law B at n = 4,000 (`CorrectOutcome`, oracle hazard; 150 draws).
Each range covers `LTMLE` and `SDR` and both quantities.

| configuration | Wald coverage, SE ratio | max d3: coverage, SE ratio | max d5: coverage, SE ratio | `σ̂_pw` alone, SE ratio d3 / d5 |
| --- | --- | --- | --- | --- |
| law P `price_down`, three nodes | 0.920–0.950, 0.979–0.981 | 0.963–0.967, 1.083–1.092 | 0.947–0.960, 1.018–1.019 | 1.08–1.09 / 1.00 |
| law P `price_up`, five nodes | 0.937–0.943, 0.987–1.006 | 0.950–0.953, 1.029–1.041 | 0.950–0.953, 1.037–1.050 | 1.01–1.02 / 1.02–1.04 |
| law B `p2` | 0.913–0.953, 0.950–0.996 | 0.920–0.953, 0.966–1.009 | 0.913–0.953, 0.960–1.002 | 0.95–0.99 / 0.94–0.98 |
| law B `p3` | 0.947–0.953, 0.968–0.996 | 0.953–0.960, 0.977–1.009 | 0.953–0.960, 0.976–1.006 | 0.97–1.00 / 0.97–1.00 |

Readings:

- **The max keeps what probe 5 gained and drops the learner condition.** Lowest-quartile coverage
  stays at 0.94 to 1.00 on the heavy cells. On the light and moderate laws the max costs at most
  0.11 in SE ratio (d3) or 0.05 (d5), and it never lowers coverage, since it nests the Wald
  interval. It errs wide on the heavy cells: law P by 13% to 17% under d5. That is the price of a
  guarantee that needs no variance-learner consistency. The B2 clause reads it as `conservative`,
  not as calibrated.
- **The screen preview picks d5.** Its worst-cell SE ratio under the max is 1.05, against 1.09 for
  d3 (`price_down` at three nodes). The gated laws agree (1.13 to 1.17 against 1.24 to 1.27), but
  6.2's rule does not read them.
- **Non-positive variances.** None among 5,800 probe 5 contrast variances or 1,800 probe 6 draws.
  The rule of 4.2 still applies.
- **Full form not shipped (M4, reasoned).** Under the max, validity does not depend on `σ̂²_pw`
  converging to `σ²`. The full form's `M` terms only change which limit `σ̂²_pw` has under a
  misspecified outcome model. They add squared-loss regressions and double-shifted outcome
  predictions that can drive a variance negative, as the hybrid did on law B `SDR`. So the shipped
  `σ̂²_pw` is the measured diagonal form. Its limit `σ̃²` may differ from `σ²` either way, and the
  max takes care of a `σ̃²` below `σ²`.

**Committed reproduction (rev 4).** `tests/diagnostics/fix5_heavy_ratios/probes.py` at
cleverly-tmle `817d5d5` reproduces probes 1, 2, 4, 5 and 6 and the learner screen, pinned by
`tests/unit/test_heavy_ratio_probes.py`. On law B the shipped density route reads the binned oracle
density at the policy dose, where the planning probe read the exact ratio. So third decimals move:
probe 5's law-B `CorrectOutcome` SE ratio under the max reads 1.04 to 1.105 (above, 1.04 to 1.10),
the primary share 0.66 to 0.68 (0.66 to 0.67), and probe 6's `p2` coverage under the max with d5
0.920 to 0.953 (0.913 to 0.953). The docs and section 6 cite the committed reproduction.

**Verdict on each candidate.**

| candidate | merit | verdict |
| --- | --- | --- |
| (b1) `max(σ̂²_IC, σ̂²_pw)`, with `σ̂²_pw` the change-of-measure diagonal plug-in | nests the default interval, so it is valid wherever the default is, with no learner condition (3.3). It removes the low-SE failure (lowest quartile 0.94 to 1.00). It errs wide on heavy laws (SE ratio 1.04 to 1.17 under d5) and costs at most 0.05 on light ones. TMLE-first holds: the point estimator is unchanged, and the variance is an auxiliary functional | **chosen**, as a named option with its own study; variance learner fixed by a screen on held-out configurations (6.2) |
| (b1-alone) `σ̂²_pw` without the max | calibrated on law B, but its level on law P is set by a fixed-capacity learner whose limit is not `σ²`, so its validity would need a consistency result not in hand (review 2, finding 1) | rejected |
| (b1-growing) a variance learner whose capacity grows with n | would need a consistency theorem for that learner class, read first-hand; none has been read | not now |
| (b1') Tran-type targeted variance extended to density ratios | the source has no theorem for it and no density-ratio form (sources.md §2, §3) | not now; slots in under 3.4 |
| (a) tail-size rule only (rev 1) | changes no interval users get at n = 4,000 to 5,000 | kept as bookkeeping; its twins become large-n checks |
| (b2) BCa, percentile, bootstrap-t, logit/atanh | probes 1 and 2: at most 0.937, lowest quartile 0.70 to 0.81 | refused as the fix; the measured numbers go into the docs |
| (c1) estimator defect in the red cells | `LTMLE`, `SDR` and `lmtp` agree to 1e-8; the fixed-SD coverage is nominal | none found |
| (c2) unprojected SDR pseudo outcome | probe 4 on `RichPseudo`; the default `SuperLearner` is not measured | reporting cell in 6.1; Fix-9 if confirmed (7.3) |
| ratio truncation; more replications at the committed n | change the estimand; game nothing | refused |

### 2.7 Probe compute

| probe | fits | CPU |
| --- | --- | --- |
| rev 1 probes 1 to 4, quadrature, Monte Carlo moments | | 2.2 h |
| probe 5, law P exact d3, 1,000 draws × 2 | 2,000 | 0.37 h |
| probe 5, law B `CorrectOutcome` d3, 800 × 2 | 1,600 | 0.93 h |
| probe 5, law P exact d5, 500 × 2 | 1,000 | 0.65 h |
| probe 5, law P learned classifier d3, 300 × 2 | 600 | 0.20 h |
| probe 5, law B primary d3, 300 × 2 | 600 | 0.40 h |
| learner screen, 24 draws × 2 runs; timing at twin sizes; one Super Learner fit | | 0.5 h |
| lost: first start with 16 OpenMP threads on 4 cores, killed | | 0.6 h |
| probe 6: maximum over probe 5 draws (no fits) | 0 | 0 |
| probe 6: screen preview, law P 300 × 2 × 2 configurations, law B 150 × 2 × 2 | 1,800 | 1.1 h |
| total: rev 2 about 3.7 h, rev 3 about 1.1 h; with rev 1, about 7.0 h | | about 7.0 h |

## 3. Theory

### 3.1 Estimand, influence curve, remainder

Unchanged. `psi = E[Y^d]` for a modified treatment policy `d_t` applied at each node, identified by
the sequential g-formula with `r_t(a, h) = g_t^d(a | h) / g_t(a | h)`, where `g_t^d` is the law of
`A_t^d = d_t(A_t, H_t)` given `H_t` (`longitudinal-tmle.md`, "Modified treatment policies at a
node"). The cumulative ratio is `omega_t = prod_{s <= t} r_s`. The influence curve is
`D = b + sum_t omega_t e_t`, with `b = Q^d_1 - psi`, `e_t = Q^d_{t+1} - Q_t(A_t, H_t)`,
`Q^d_{t+1} = Q_{t+1}(A^d_{t+1}, H_{t+1})` and `Q_{tau+1} = Y`. The remainder is a sum of products of
the ratio error and the regression error (`longitudinal-tmle.md:2180-2186`). It is 0 under an exact
ratio, so then `psi_n - psi_0 = (P_n - P_0) D(Q_inf, r_0) + o_P(n^-1/2)`, and the target variance
is `σ² = Var D(Q_inf, r_0)`. This holds for `LTMLE` and for `SDR` (the analogous identity).

### 3.2 The change-of-measure representation of `σ²`

**Lemma (change of measure).** For `k >= 1` and integrable `f`,
`E[r_t(A_t, H_t)^k f(A_t, H_t) | H_t] = E[r_t(A^d_t, H_t)^(k-1) f(A^d_t, H_t) | H_t]`.
*Proof.* `g^d` is the push-forward of `g` by `d_t(., H_t)`, and `r_t = dg^d / dg` on the support,
which positivity (already assumed for identification) guarantees. So
`E_g[r^k f] = E_{g^d}[r^(k-1) f] = E_g[r^(k-1)(A^d) f(A^d)]`. This needs no invertibility of `d_t`.
`p4`'s two-branch map and `price_down`'s piecewise map are covered. □

**Full form.** Let `U_t = r_t (e_t + U_{t+1})`, `U_{tau+1} = 0`, so `sum_t omega_t e_t = U_1`. Let
`M_t(a, h) = E[e_t + U_{t+1} | A_t = a, H_t = h]` and `V_t(a, h) = E[(e_t + U_{t+1})^2 | A_t = a, H_t = h]`.
Iterated expectation and the lemma give, backwards from `M_tau = E[e_tau | .]` and
`V_tau = E[e_tau^2 | .]`:

- `M_t = E[ e_t + M_{t+1}(A^d_{t+1}, H_{t+1}) | A_t, H_t ]`
- `V_t = E[ e_t^2 + 2 ẽ_t M_{t+1}(A^d_{t+1}, H_{t+1}) + r_{t+1}(A^d_{t+1}, H_{t+1}) V_{t+1}(A^d_{t+1}, H_{t+1}) | A_t, H_t ]`
- `σ² = E[b^2] + 2 E[ b̃ M_1(A^d_1, H_1) ] + E[ r_1(A^d_1, H_1) V_1(A^d_1, H_1) ]`

where `ẽ_t` is `e_t` with `A_{t+1}` replaced by `A^d_{t+1}`, that is
`Q_{t+1}(d_{t+1}(A^d_{t+1}), H_{t+1}) - Q_t(A_t, H_t)`, and `b̃` is `b` with `A_1` replaced by
`A^d_1`. The cross terms come from
`E[e_t U_{t+1} | H_{t+1}] = E[e_t(A_{t+1}) r_{t+1}(A_{t+1}) M_{t+1}(A_{t+1}, H_{t+1}) | H_{t+1}]`,
to which the lemma applies with `k = 1`.

**Diagonal form.** When every `e_t` has conditional mean 0 given `(A_t, H_t)`, every `M_t` is 0.
That holds at the truth, and at any limit whose sequential regressions are exact. The full form
then reduces to `σ² = E[b^2] + E[r_1(A^d_1) S_1(A^d_1, H_1)]`, with
`S_tau = E[e_tau^2 | A_tau, H_tau]` and
`S_t = E[e_t^2 + r_{t+1}(A^d_{t+1}) S_{t+1}(A^d_{t+1}, H_{t+1}) | A_t, H_t]`. Probes 5 and 6
measured this form, and it is the `σ̂²_pw` that ships inside the max of 3.3. Under a misspecified
outcome model the `M` terms are not 0, and the diagonal form converges, at best, to a different
number `σ̃²`. The max of 3.3 keeps the interval valid when `σ̃² < σ²`. The full form is kept here as
the representation and is not shipped (2.6, probe 6).

**Contrasts.** For `D^d - D^{d'}`,
`Var = σ²_d + σ²_{d'} - 2 Cov(D^d, D^{d'})`. The covariance takes the same recursion with the
product `e^d_t e^{d'}_t`, with one ratio applied by the lemma (`k = 1` for `d`, the `d'` ratio
evaluated at `A^d_t`). With the natural plan as reference (`r ≡ 1`), the reference variance is the
same recursion with `r ≡ 1`.

**Static and dynamic plans** are the case `g^d = 1(A = d) / ...`, and the representation is Tran
et al.'s displays (5)-(6) (sources.md §1, "What is targeted"). The density-ratio form above is
derived here from the lemma. The source does not cover it (sources.md §3).

### 3.3 The shipped variance, its guarantee, and its conditions

**Shipped.** `σ̂² = max(σ̂²_IC, σ̂²_pw)`. Here `σ̂²_IC` is the default's influence-curve variance, and
`σ̂²_pw` is the diagonal form of 3.2 with each conditional expectation replaced by the declared
regression. Each regression is fitted on the observed `(A_t, H_t)` and evaluated at `A^d_t`, with the
fit's own `Q_n^*` (or SDR's `Q_n`) and `r_n`, and the outer expectation replaced by the sample mean.
For a linear functional `λ` of the fit's levels (a contrast, or the gradient of a smooth contrast
or ratio), the variance is `max(λᵀ Σ̂_IC λ, λᵀ Σ̂_pw λ)`, where `Σ̂_pw` holds the per-plan `σ̂²_pw` and
the pairwise change-of-measure covariances. A non-positive or non-finite `σ̂²_pw` or `λᵀ Σ̂_pw λ`
takes the IC value.

**Guarantee (no condition on the variance learner).** In every sample, `σ̂ ≥ σ̂_IC`, so the option's
interval contains the default Wald interval. Its coverage is therefore at least the default's at
every n. Wherever the default is asymptotically valid (`σ̂²_IC → σ²` and
`sqrt(n)(psi_n - psi_0) → N(0, σ²)`), the option's asymptotic coverage is at least nominal. That
needs no limit for `σ̂²_pw` at all, only the nesting. If `σ̂²_pw` has a limit `σ̃²`, the
interval is asymptotically exact when `σ̃² ≤ σ²` and conservative when `σ̃² > σ²`. Probe 5 shows
`σ̃²` above `σ²` on law P and close to it on law B. No new limit theorem is needed, and the
steps are standard (the lemma, iterated expectation, nesting, Slutsky). So this is a natural
extension under `guide/science.md`.

**What the max buys at finite n.** The default fails where `σ̂_IC` is small because the sample holds
none of the rare large-ratio rows (2.1). `σ̂_pw` reads those rows' contribution through the ratio at
every row's policy dose, so in exactly those samples the max lifts the SE. That is why the lowest
SE quartile goes from 0.70 to 0.94 or more (2.6). This finite-sample benefit is measured, not
proved. It is what the registered study tests, with the SE-ratio clause reading the cost in width
(6.4).

**Condition for the coverage claim (M3).** The guarantee inherits the default's own conditions.
Under an exact or known ratio the remainder is 0 for any outcome model (3.1), and the default is
asymptotically valid. With a **learned** ratio and a **misspecified** outcome model, the remainder
`Σ P_0[(r_0 - r_n)(Q_0 - Q_inf)]` is first order in `r_n - r_0`. The estimator's influence curve
then gains a ratio-estimation term that neither variance estimates. The coverage claim of the
option, like the default's, therefore needs an exact or known ratio, or, when the ratio is learned,
a consistent outcome model. The `pricing_learned_*` cells use the main-terms primary learners at
nodes 1 to 4, which are misspecified. They measure the option outside the condition and are
reporting (6.1).

**Linear-remainder verdict** (`guide/linear-remainder-audit.md`): **not exposed.** The point
estimator is unchanged ("Continuous and point MTP", "LTMLE ... longitudinal MTP", both "no"). The
variance regressions use the observed `(A_t, H_t)`, never an estimated index, and they enter only
the SE, through the max.

### 3.4 Tran et al. (2023), and when a targeted variant replaces the plug-in

The source supports two things: a variance that integrates over the intervened law has much lower
dispersion than the empirical IC variance (sources.md §4, "Dispersion"), and it errs wide under
severe violation (§4, "Coverage"). Probe 5 reproduces both on MTPs. The source gives no theorem for
its targeted `σ̂²` (§2), uses a weighted logistic fluctuation with `1/g` weights (§1, p. 13), and
leaves density ratios out (§3). A Tran-type variant extended to density ratios would need the EIF of
`σ²` under an MTP with `r_t` weights, its submodel and loss, and a consistency or
asymptotic-linearity argument. That is new derivation, not a standard step taken from the source.
The plan therefore ships the plug-in.

The option's code isolates the variance regressions behind one function (4.2). A targeted variant
replaces that function, under the same tests and study cells, if a later reading or derivation
confirms three things: (1) the EIF of `σ²` under a density-ratio weight; (2) a consistency theorem
for the targeted `σ̂²` with estimated `(Q_n^*, r_n)` inputs; (3) evidence at n in the thousands with
heavy ratios, where it is no wider than the plug-in. The source also flags that its printed
point-treatment closed form evaluates residuals at the observed `Y` for every unit (§1, "Closed
form"). The recursion here regresses each residual at its own observed dose and evaluates only the
regression at `A^d_t`. Witness 3 checks that (section 5).

## 4. Code

### 4.1 Files and the API

- `src/cleverly/longitudinal/estimator.py`: `LTMLE.__init__` and `SDR.__init__` (`:4382`, `:7310`)
  gain `variance: str = "influence_curve"`, validated in the init checks beside `ratio`
  (`:4487-4491`) and documented in both docstrings (numpydoc, `name : type`). The docstring says the
  option reports the larger of the two variances and that its interval contains the default one.
  `GComputation` and `SequentialIPW` do not take it, and the `CausalStudy.estimate` route does not
  pass it.
- `src/cleverly/longitudinal/policy_variance.py` (new): `policy_weighted_variance(data, fits,
  plans, mechanism, *, seed) -> PolicyCovariance`. The result holds, for the fit's levels in report
  order, the matrix `Σ̂_pw` of per-plan diagonal `σ̂²_pw` and pairwise change-of-measure
  covariances (3.2, "Contrasts"). The variance regressions sit behind one private function,
  `_fit_variance_regression(design, target, evaluate_at, loss)`, so that a targeted variant can
  replace it (3.4).
- `src/cleverly/inference/influence.py`: `CovarianceRule` (`:138`) gains `"policy_weighted"`.
  `make_estimate` (`:1349`) gains `policy: PolicyCovariance | None` and an index into it. Under the
  new rule, the stored `variance` (`:789`) is `max(influence_variance(curve), Σ̂_pw[i, i])`, with the
  fallback of 4.2. `ParameterEstimate` gains `policy` (the shared `PolicyCovariance`) and
  `variance_source`, which is `"influence_curve"` or `"policy_weighted"` and says which variance won.
  It keeps the influence curve, which the diagnostics read (4.9).
- `src/cleverly/longitudinal/estimator.py:4100-4165` (`_reported`): when the option is set, build
  each level with the new rule. Build each reference contrast with `λ = e_d - e_ref`, whose
  variance is `max(λᵀ Σ̂_IC λ, λᵀ Σ̂_pw λ)`. `summary()` and `to_frame()` print `variance_source`.
  Saved results and `serialize.dumps()` carry the new fields; no compatibility code is written.

### 4.2 What the variance function needs, the fallback, and the refusals

From each `RegimenFit` (`sequential.py:816-900`): `steps[t].pseudo_outcome` and `steps[t].targeted`
for `e_t`, `steps[t].clever` (checked equal to the cumulative product of `node_ratio`), and the first
node's policy value for `b`. From the mechanism: each plan's ratio at `A^d_t`, and, for a covariance
between two non-reference plans, the second plan's ratio at the first plan's `A^d_t`. On the
classifier route these are the fitted classifier's odds at the stacked rows. On the density route
they come from the fitted density evaluated at every preimage of the dose through each `Piece`'s
inverse and Jacobian, the computation `node_ratio` already makes at `A_t`. No outcome prediction at
a shifted dose is needed, because the diagonal form uses only the stored residuals.

**Variance learner.** It is fixed in code, with no parameter. A Poisson-loss
`HistGradientBoostingRegressor` fits the non-negative `S` targets, and a squared-loss one fits the
covariance targets. Both use learning rate 0.1, l2 1.0 and no early stopping, with depth,
iterations and leaf size set by the screen of 6.2 (d5 on the preview: depth 5, 200 iterations,
leaves of at least 20). `random_state` is the fit's. No `variance_learner=` is exposed: under the
max any learner is valid, but only the screened one is measured.

**Fallback (M4).** If a per-plan `σ̂²_pw` or a contrast's `λᵀ Σ̂_pw λ` is not finite, or is not above
`1e-12 · σ̂²_IC`, the estimate takes `σ̂²_IC`, with `variance_source = "influence_curve"`.
`diagnostics.influence()` reports the share of estimates where each source won. No warning is raised
for the fallback, because the reported interval is then exactly the default one.

`CapabilityError` (new codes, refusal texts beside the existing ones near `estimator.py:370-420`)
for `variance="policy_weighted"` with:

- `n_folds > 1`: "the policy-weighted variance needs fold-wise variance regressions, which no
  registered study measures";
- `cluster=`: "a cluster-level policy-weighted variance is not derived";
- a survival or competing-risk outcome: "the hazard recursion has no policy-weighted variance here";
- `simultaneous=True`: "a band needs a joint covariance matrix, and the option defines variances of
  linear functionals, not a matrix";
- `n_bootstrap`: "the bootstrap interval does not read the variance option";
- `ratio_trim=`: "a trimmed ratio changes the estimand the variance is read for".

The refusals run before any learner, as `_reject_plans` (`:7657`) does.

### 4.3 Support kind

`src/cleverly/_support.py:87` gains the kind `"wald_policy"`, with label "Wald interval, policy-weighted
variance" in the label table (`:1224`). `support_for` (`:1286-1290`) reads `kind="wald_policy"`
when the estimate's `covariance_rule` (`influence.py:796`) is `"policy_weighted"`, whichever
variance won, so a fallback estimate keeps the option's kind. A row licenses it only where 7.3 says
so. Everywhere else the existing machinery labels it experimental with "No registered study covers
this configuration" or the row's kind refusal.

### 4.4 `SparseInfluenceWarning`

`src/cleverly/inference/sparse.py:365-391` gains two texts, and `warn_sparse_influence` gains
`policy_variance: Literal["available", "in_use", None]`. The call site (`estimator.py:5330-5352`)
passes `"available"` for an in-sample, end-of-study, unclustered `LTMLE` or `SDR` fit with a policy
node and the default variance, `"in_use"` when the option is set, and `None` otherwise.

- `_POLICY_VARIANCE_ADVICE` (`"available"`): "For a modified treatment policy, variance=
  'policy_weighted' adds a standard error that reads the ratio at each row's policy dose and
  reports the larger of the two. It is validated only on the rows the support label names; on
  those rows it covers <reading>, where the BCa interval covers 0.908 to 0.923. See
  result.diagnostics.influence()."
- `_POLICY_IN_USE_NOTE` (`"in_use"`, m9): the warning still fires at the same threshold, with the
  text "The estimate is driven by few rows; the interval uses the larger of the influence-curve and
  policy-weighted variances. See result.diagnostics.influence()."

The other advice texts are unchanged. **Conditional:** the `"available"` text lands only if the
option's gated cells read non-red (7.3). If they do not, the in-sample advice for these fits still drops BCa and
quotes the measured BCa number, because probes 1 and 2 already show BCa no better than Wald here.

### 4.5 Tail-size machinery (from rev 1, unchanged in substance)

`tests/studies/mtp_tail_size_common.py` (new): `law_b_moments`, `law_p_moments` (10^8 draws, 99%
chunk-bootstrap upper bound), and `classify`, as rev 1 4.1. The constants `BELOW_TAIL_SIZE`,
`WALD_GATED_CELLS` and `TAIL_SIZE_NOT_COMPUTED` go in `mtp_boundaries_properties.py`,
`canonical_mtp_boundaries.py`, `mtp_pricing_properties.py` and `canonical_mtp_pricing.py`. Each
gets a docstring paragraph, and `canonical_mtp_pricing.py:61` gets its owner line. `GATING_CELLS`
(`mtp_boundaries_properties.py:182-191`) does not change; the committed verdicts and owners stay.

### 4.6 Law-B exact ratio on the classifier route (test helper)

`tests/studies/mtp_boundaries_common.py`: `OracleRatio`, the law-B twin of
`mtp_pricing_common.OracleRatio` (`:549-580`). The stacked column order is now read from the code:
node 1 `[A1, W1, W2]`, node 2 `[A2, W1, W2, L2, A1]` (probe with a spy classifier). It serves only
the law-B twins at n = 104,400, where the density route needs 4,471 bins. The law-B' `p5` twins at
6,400 keep the committed density route (6.0). The rev 1 tolerance test between the classifier and
density routes, which a 50-draw pilot would have sized, is not part of rev 3 or rev 4. The route is
fixed by this helper and pinned to the closed form at 1e-12, so the implementer skipped the pilot,
and rev 4 confirms that.

### 4.7 Committed diagnostic

`tests/diagnostics/fix5_heavy_ratios/` (`run.py`, `reading.csv`), the pattern of
`tests/diagnostics/x4_both_correct/`. It holds the readings of 2.1, the law-B quadrature, probes 1
and 2 (the BCa numbers the refusal quotes), probe 4, the probe 5 learner screen, and probe 6 (the
max over probe 5's draws, and the held-out screen preview whose d5 choice the docs cite).
`tests/unit/test_heavy_ratio_reading.py` (new) rebuilds the cited numbers from `reading.csv` and
the committed artifacts. `run.py` takes about 4 CPU-hours and runs once, outside the fast tier.

### 4.8 Tests that read the changed rows (m6)

- `tests/unit/test_longitudinal_repeats.py:831-838` assumes `G39.ltmle.tau5` has a Wald shortfall.
  It stays true (M3), and the test keeps passing; add a line asserting that `wald_policy` is
  licensed there only after the study registers.
- `tests/unit/test_long_horizon_design.py:690-708` iterates every truth row of `REPORTING_ROWS`
  through a long-horizon tag map. No row moves into `REPORTING_ROWS` in this plan. If open question
  6 moves them, the test's map must skip the `mtp-pricing` and `mtp-boundaries` slugs, or `KeyError`
  follows.
- `tests/studies/support_cases.py:2726-2747`: add `wald_policy` cases for each row that gains the
  kind.

### 4.9 Consumers that derive a variance from the curve (M6)

The new covariance rule `"policy_weighted"` is the hook. `covariance_rule()`
(`src/cleverly/inference/results.py:95-115`) already returns the one rule every selected estimate
declares and refuses a mix. Each consumer below branches on it.

| consumer | path | rule under the option | witness |
| --- | --- | --- | --- |
| reported levels and reference contrasts | `longitudinal/estimator.py:4100-4165` → `make_estimate` (`inference/influence.py:1349`) | carry: `max` of the two variances, fallback of 4.2 | 5.11 |
| `LongitudinalResult.contrast()` | `estimator.py:1983-2060` → `smooth_contrast` (`results.py:198`), which builds the joint covariance of the curves (`results.py:178-195`) and reads `_reported_curve` (`results.py:768-785`) | carry: with gradient `λ`, variance `max(λᵀ Σ̂_IC λ, λᵀ Σ̂_pw λ)`, `Σ̂_pw` read from the estimates' shared `PolicyCovariance`; refuse if the selected estimates do not share one | 5.12 |
| `LongitudinalResult.ratio()` | `estimator.py:2101-2250` → `ratio_contrast` (`results.py:795`) | carry, as `contrast()`, on the log or odds scale | 5.12 |
| `transform=` on a contrast or ratio | `transform_estimate` (`results.py:315-355`), which rebuilds the estimate from `slope · curve` | carry: both variances scale by `slope²`, so the max and `variance_source` carry over | 5.13 |
| repeated fits (`repeats > 1`) | the median rule (`influence.py:1690-1715`) reads each draw's stored `variance` (`_median_adjusted_variance`); `median_derived` (`results.py:373`) per draw | carry: each draw's stored variance is already the max | 5.14 |
| `LongitudinalResult.covariance()` | `estimator.py:1951-1981` → `estimate_covariance` (`results.py:178-195`) | **refuse**, `CapabilityError`: "under variance='policy_weighted' the fit defines the variance of each linear functional as a maximum, which is not a covariance matrix; use contrast()" | 5.15 |
| `simultaneous_bands()` on the fit's estimates | `inference/multiplier.py:576`, stacking curves at `:651`, `:710`, `:926`; also `study.py:2998` | **refuse**, beside the existing refusal texts at `multiplier.py:196-211` | 5.15 |
| bootstrap BCa acceleration | `results.py:1207` | unreachable: `n_bootstrap` is refused at fit (4.2) | 5.7 |
| `ParameterEstimate.wald_test()`, `.ci`, E-values | read `std_error`, which reads the stored `variance` (`influence.py:810-812`, `:949`) | carry automatically | 5.11 |
| `LongitudinalResult.influence_curves` | `estimator.py:1941` → `estimate_curves` (`results.py:89-92`) | diagnostic: returns the curves; the docstring says they do not carry the option's variance | none needed |
| `ParameterEstimate.score` | `influence.py:1065-1071` | diagnostic (mean of the curve) | none needed |
| `diagnostics.influence()` | `inference/sparse.py:219-246` | diagnostic: adds a `variance_source` column and the share of each source | 5.16 |
| cause totals | `estimator.py:2725-2745` | unreachable: survival is refused | 5.7 |
| g-formula Monte Carlo share | `estimator.py:8850-8868` | unreachable: `GComputation` takes no option | none needed |
| omitted-variable sensitivity | `sensitivity/omitted_variable.py:1244, 1281` | unreachable: it reads a `TMLEResult` (`:1285`), not a longitudinal result | none needed |

## 5. Tests

Exact-law witnesses and code paths (fast tier unless marked):

1. **Identity by quadrature.** On law B with the true `Q` (so `M ≡ 0` and the diagonal form is
   exact) and the exact ratio, the diagonal form of 3.2 evaluated by quadrature equals `Var D` from
   `law_b_moments` to 1e-8 relative. That is 3.1357 for `ey[p4]` and 2.8727 for `ate[p4]`, and the
   check also runs for `p1` to `p3`. It covers the lemma, the recursion and the two-branch
   push-forward.
2. **Nonzero witness for the shifted evaluation.** Evaluating each `S_t` at `A_t` instead of
   `A^d_t`, or dropping the `r(A^d)` factor, must move the quadrature value of `p4` by more than 50%.
   These are terms that vanish if the shift is lost.
3. **Residual at the observed dose** (the closed-form issue of sources.md §1). A mutation that
   computes `e_t` from `Q_{t+1}` at `A^d_{t+1}` in place of the stored `pseudo_outcome` must move
   `σ̂²_pw` on a fixed 5,000-row law B sample by more than 5 SE of its Monte Carlo spread.
4. **Fallback path (M4).** With the variance regression monkeypatched to return a negative
   constant, and separately NaN, every estimate's interval equals the default Wald interval exactly
   and reads `variance_source == "influence_curve"`. A contrast whose `λᵀ Σ̂_pw λ` is forced
   negative takes the IC value while its levels keep the max.
5. **Finite sample.** On one 200,000-row law B draw with `CorrectOutcome`, `σ̂²_pw` from the shipped
   code lies within 3 Monte Carlo SE of witness 1's value (`study_design` marker if over the fast
   budget).
6. **Equality with the probe.** On the 24 committed law-P draws of `b1_diag_learners.py`, the
   shipped code's `σ̂²_pw` under the probe's d5 hyperparameters reproduces the probe to 1e-10. This
   pins the implementation to the measured numbers.
7. **Refusals.** Each `CapabilityError` of 4.2 is raised before any learner fit.
8. **Kind.** `support_for` reads `wald_policy` for an option estimate, and the label is
   experimental on every row before the study registers.
9. **Rev 1 witnesses** for the tail-size machinery: quadrature convergence, the second `p4` branch
   (`mtp_boundaries_common.py:592-594`), the cumulative product, Monte Carlo against quadrature at
   `tau = 2`, the own curve against `cleverly` to 1e-8, the law-B `OracleRatio` against `node_ratio`
   to 1e-12 with its mutation control, and the guard that every gated twin size is the least
   multiple of 400 at or above `2 n_kappa`.
10. **Controls can fail.** The design test computes that each control of 6.3 shows its target
    failure with probability at least 0.95 under the pilot readings. That includes
    `__inflated_se_control` reading red-too-wide.
11. **Nesting (3.3).** On a fixed law P fit, for every level and reference contrast, the option's
    interval contains the default's, `variance == max(...)`, and `wald_test`, `ci` and `to_frame`
    read the stored variance.
12. **`contrast()` and `ratio()`** (4.9). The derived variance equals
    `max(λᵀ Σ̂_IC λ, λᵀ Σ̂_pw λ)` with `λ` from the analytic gradient, on the difference and on the log
    scale. A selection that mixes an option estimate with a default one is refused.
13. **`transform=`.** The derived estimate's variance is `slope²` times the input's, and its
    `variance_source` carries over.
14. **Repeats.** With `repeats=3`, the median rule's variance reads each draw's stored max.
15. **Refusals downstream.** `result.covariance()` and `simultaneous_bands()` over option estimates
    raise `CapabilityError` with the texts of 4.9.
16. **Diagnostics.** `diagnostics.influence()` reports `variance_source` and the share of each
    source. Under the option `SparseInfluenceWarning` still fires, with `_POLICY_IN_USE_NOTE`.

## 6. Studies

One new study, `mtp-policy-variance`: `gated`, Python only, no comparator. Fresh named seed streams
(`stream_seed(STUDY, ...)`). The paired cells read the committed source-study seeds only in the
diagnostic (4.7), never in the study.

### 6.0 Tail sizes and the twins they require (rev 4)

Every tail size below is read from the committed files of
`tests/diagnostics/fix5_heavy_ratios/` at cleverly-tmle `817d5d5`: `law_p_moments.csv` (law P,
`n_kappa` at the upper end of the 99% chunk-bootstrap band of 10^8 draws), `quadrature.csv` (the
law-B and law-B' efficient influence function, orders 40 and 80) and `law_b_own_moments.csv` (the
fits' own curves on law B and B'). A cell's `n_kappa` is the larger of its quantity's efficient
influence function, or for law P the property learners' `LTMLE` own curve that stands in for it,
and its fit's own curve. This is the rule `tests/unit/test_mtp_tail_size.py` applies. A twin's n
is the least multiple of 400 at or above `2 n_kappa` of each quantity it gates. A twin fit reads
two quantities, so its n is the larger of their two gated sizes, and check 2 (6.1) tests every
quantity against its own.

| cell (source study) | n | `n_kappa` per quantity (source row) | gated size per quantity | class at 817d5d5 | rev 4 decision |
| --- | ---: | --- | --- | --- | --- |
| `pricing_ltmle_tau5`, `price_down` truth rows (`mtp-pricing`, red) | 5,000 | ey 36,123, ate 36,307 (primary `ltmle`; property 34,737, 34,881) | 72,400, 72,800 | below | twin `pricing_ltmle_tau5_tail` at **72,800** |
| `pricing_sdr_tau5`, `price_down` (red) | 5,000 | ey 36,479, ate 36,629 (primary `sdr`) | 73,200, 73,600 | below | twin `pricing_sdr_tau5_tail` at **73,600** |
| `pricing_{ltmle,sdr}_tau5`, `price_up` truth rows (pass) | 5,000 | ey 1,928, ate 2,464 (property `ltmle`) | 4,000, 5,200 | gated: 5,000 ≥ 2 × 2,464 = 4,928 | **no twin**. The rev 3 conditional row is dropped. The margin is 72 rows, at the upper band of `n_kappa` |
| `pricing_ltmle_tau3`, `price_down` (pass: 0.936 to 0.947, SE ratio 0.954 to 0.982) | 5,000 | ey 2,641, ate 2,659 (primary `ltmle`) | 5,600, 5,600 | **below** (new) | twin `pricing_ltmle_tau3_tail` at **5,600**, now required |
| `pricing_sdr_tau3`, `price_down` (pass: 0.932 to 0.949) | 5,000 | ey 2,647, ate 2,662 (primary `sdr`) | 5,600, 5,600 | **below** (new) | twin `pricing_sdr_tau3_tail` at **5,600**, now required |
| `pricing_*_tau2`, every row | 5,000 | at most 689 | at most 1,600 | gated | none |
| `interval_calibration/up_oracle_tau5` (pass: 0.938, SE ratio 0.988) | 2,000 | 1,928 (property `ltmle`, `ey[price_up]`, exact ratio) | **4,000** | below | twin at **4,000** (rev 3: planner 5,600) |
| `interval_calibration/up_learned_classifier_tau5` (pass: 0.934, 0.965) | 2,000 | at least 1,928, a lower bound: the learned limit's own curve has no closed form | at least 4,000 | below on the lower bound | **reporting** twin at 4,000 (decision below) |
| `interval_calibration/up_learned_density_tau5` (red, conservative; owner `mtp-pricing-learned-density`) | 2,000 | at least 1,928 | at least 4,000 | below on the lower bound | none: a conservative red cell under its own owner, out of scope (section 1) |
| `boundaries_{ltmle,sdr}`, `p4` truth rows (pass) | 5,000 | ey 44,224, ate 52,158 (efficient influence function; primary own curves 40,678 to 48,328) | 88,800, 104,400 | below | coverage twins `p4_{ltmle,sdr}__primary` at **104,400** (unchanged) |
| `interval_calibration/p4`, `p4_sdr` | 4,000 | ate 52,158 | 104,400 | below | calibration twins at **104,400** (unchanged) |
| `atom_{ltmle,sdr}`, `ate_regimen[p5 vs natural]` (pass: 0.962, SE ratio 1.028) | 5,000 | 3,120 (efficient influence function; primary own 3,089 and 3,057) | **6,400** | **below** (new) | coverage twins `tail_coverage/atom_{ltmle,sdr}_tail` at **6,400**, new |
| `atom_{ltmle,sdr}`, `ey_regimen[p5]` | 5,000 | 2,357 | 4,800 | gated: 5,000 ≥ 4,714 | none. The atom twins read it and report it |
| `interval_calibration/p5` (pass: 0.937, SE ratio 0.975), `p5_sdr` (pass: 0.949, 0.988) | 2,000 | 3,120 | **6,400** | **below** (new) | calibration twins `interval_calibration/p5{,_sdr}__twin` at **6,400**, new |
| `interval_calibration/p1` to `p3` | 2,000 | at most 265 | at most 800 | gated | none |
| learned-ratio calibration cells at `tau2` and `tau3` (seven) | 2,000 | lower bounds 124 to 338 | | not computed | none: n is above twice the lower bound, and the rule cannot gate them (`TAIL_SIZE_NOT_COMPUTED`) |

**Decision on each newly below-rule cell.**

- **`tau3` `price_down` truth rows.** They are twinned at 5,600 with the Wald rows gated. These
  rows hold the `supported` label that the sequential-pricing tutorial prints from `G39.ltmle.tau3`,
  so they cannot keep a gated reading without an in-regime twin. The option rows of these fits are
  **reporting**: three-node law P is a held-out screen configuration (6.2), so it gates no option
  row. Section 7.4's tutorial branch now applies (7.3, 7.4).
- **`p5` contrast truth rows and the `p5`, `p5_sdr` calibration cells.** These are passing cells on
  `G10.continuous` (`atom_ltmle`, `p5`) and `G24.mtp.in_sample` (`atom_sdr`, `p5_sdr`). They are
  twinned at 6,400 on the committed route: the density route with the oracle hazard and
  `oracle_bins(6,400)`, through `canonical_mtp_boundaries.fit`. The law-B `OracleRatio` of 4.6
  does not serve law B', because the classifier route does not read the atom's mass ratio
  (`mtp_boundaries_common.py:744-761`). At 6,400 rows the density route costs 2.8 to 5.2 s a fit
  (6.5), so no new helper is needed. The coverage twins' option rows are reporting. No `p5` option
  row is gated anywhere in this study.
- **`up_oracle_tau5`.** It is twinned at 4,000, not 5,600. Rev 1's planner value came from a
  coarser Monte Carlo estimate of the tail size.
- **`up_learned_classifier_tau5`.** Its tail size is known only as a lower bound, so no twin size
  can be shown to be in regime. A twin at the bound's gated size would sit in
  `TAIL_SIZE_NOT_COMPUTED` under the test's own rule. It runs as a **reporting** twin at 4,000 with
  the oracle twin's R, which costs 0.5 CPU-hours. Its reading is published, and it gates nothing.
  The committed cell's `G39.ltmle.tau5` citation gains the note "below the tail-size rule on a lower
  bound of its tail size; the 4,000-row twin reads <reading> and is reporting".
- **`price_up` `tau5` truth rows.** They are gated at the committed n, so no twin is needed.

### 6.1 Cells

Every fit writes two rows per estimand: the default Wald (the **control** where marked) and the
option (the **positive**). Truths come from `mtp_pricing_common.TRUTHS`
(`mtp_pricing_common.py:340-363`) and the law-B and law-B' quadrature (`truth`, `contrast`).
"Gated option row" means bias, the coverage floor and the SE-ratio clause of 6.4. "Gated Wald twin"
means bias, the coverage floor and the SE screen (0.1 to 10) for a truth or coverage twin, and the
source study's calibration rule for a calibration twin. R values are rev 5 planning values; the
design test fixes each one from its pilot by the rules of 6.6.

| family / scenario | law, fit | n | R (planner) | role |
| --- | --- | ---: | ---: | --- |
| `policy_variance/pricing_{ltmle,sdr}_tau5` | law P, plans `natural_prices`, `price_down`, primary learners, `PRIMARY_ALPHA` for LTMLE, `OracleRatio` | 5,000 | 6,000 | option rows gated; Wald rows are the **below-tail control** (6.3) |
| `policy_variance/pricing_{ltmle,sdr}_tau2` | same, two nodes | 5,000 | 4,000 | option rows gated; Wald rows reported |
| `policy_variance/pricing_learned_{ltmle,sdr}_tau5` | law P, `QuadraticLogistic` on the classifier route (`SCREENED_CLASSIFIER`, `mtp_pricing_properties.py:206`), main-terms outcome learners | 5,000 | 1,000 | **reporting**: outside 3.3's condition (learned ratio, misspecified outcome model; M3) |
| `interval_calibration/p4_{ltmle,sdr}__policy_variance` with `__shrunken_se_control`, `__inflated_se_control`, `__noise_control` | law B `p4`, `CorrectOutcome`, oracle hazard, density route, SDR first node `UnitRangePseudo` (`mtp_boundaries_properties.py:285-298`) | 4,000 | 3,600 | gated calibration of the option on the keys `G10.continuous` and `G24.mtp.in_sample`; Wald SE ratio reported |
| `policy_variance/boundaries_{ltmle,sdr}_p4` | law B, plans `natural`, `p4`, primary learners, oracle hazard | 5,000 | 3,600 | option rows gated; Wald rows carry the declared M2 reading (6.4) |
| `sdr_default_pseudo/p4_sdr__superlearner` | law B `p4`, `SDR`, `CorrectOutcome`, oracle hazard, pseudo learner `SuperLearner(task="regression", clip=None)` as `estimator.py:7378-7392` builds it | 4,000 | 600 | **reporting** (rev 2, M5); both variances recorded; the Fix-9 trigger of 6.3 |
| `tail_coverage/pricing_ltmle_tau5_tail`, `pricing_sdr_tau5_tail` | law P, as the first row | 72,800 and 73,600 | 1,800 | gated Wald twins of the 8 red rows. The option is computed on the first 400 replicates and is **reporting** |
| `tail_coverage/pricing_{ltmle,sdr}_tau3_tail` | law P, three nodes, `price_down`, primary learners, `OracleRatio` | 5,600 | 1,800 | gated Wald twins (new); option rows reporting |
| `tail_coverage/atom_{ltmle,sdr}_tail` | law B', plans `natural`, `p5`, primary learners, density route, oracle hazard | 6,400 | 1,800 | gated Wald twins of `ate_regimen[p5 vs natural]` (new); `ey` rows and option rows reporting |
| `tail_coverage/p4_{ltmle,sdr}__primary` | law B, primary learners, law-B `OracleRatio` on the classifier route | 104,400 | 1,800 | gated Wald twins of the four `p4` rows, cited for `G39.*.tau2` only. The option is computed on the first 400 replicates and is **reporting** |
| `interval_calibration/p4_{ltmle,sdr}__twin` with `__shrunken_se_control`, `__noise_control` | law B, `CorrectOutcome`, law-B `OracleRatio`; SDR first node `UnitRangePseudo` | 104,400 | up to 8,000 (`p4`), 4,800 (`p4_sdr`) | gated Wald calibration twins of `p4` and `p4_sdr` |
| `interval_calibration/p5{,_sdr}__twin` with controls | law B', `CorrectOutcome`, density route, oracle hazard; SDR first node `UnitRangePseudo` | 6,400 | up to 8,000 | gated Wald calibration twins (new) |
| `interval_calibration/up_oracle_tau5__twin` with controls | law P `price_up`, property learners, exact ratio | 4,000 | 4,000 | gated Wald calibration twin |
| `interval_calibration/up_learned_classifier_tau5__twin` with controls | law P `price_up`, property learners, `SCREENED_CLASSIFIER[5]` | 4,000 | 4,000 | **reporting** (decision in 6.0) |

**Check 2** (new test in the study's design test, beside check 1 of
`tests/unit/test_mtp_tail_size.py`): every passing cell in a source study's `BELOW_TAIL_SIZE` with
an exact tail size has a gated twin here. Each quantity the twin gates sits at or above the least
multiple of 400 at or above twice that quantity's own `n_kappa`, read from the three CSVs. A
mutation control lowers one twin's n by 400 and expects check 2 to fail. The red `tau5`
`price_down` rows and the red `p4_sdr` cell are twinned too, although check 2 does not require it,
because their owners' readings depend on it. A cell with only a lower bound is listed with its
reporting twin and its reason.

### 6.2 The variance-learner screen (held-out configurations, declared before any run)

The screen runs on the `diagnostic` stream, on configurations where the study gates no option row
(review 2, M5). These are law P `price_down` at three nodes and `price_up` at five (n = 5,000,
exact ratio, primary learners), and law B `p2` and `p3` (n = 4,000, `CorrectOutcome`, oracle
hazard): 400 draws each, `LTMLE` and `SDR`, one fit per draw with each candidate. The gated laws
(law P `price_down` at two and five nodes, law B `p4`) are held out. The `tau3` twins at 5,600
gate only Wald rows, and their option rows report after the screen has chosen.

Candidates: d3 (depth 3, 60 iterations, leaves ≥ 50) and d5 (depth 5, 200 iterations, leaves ≥ 20),
both as in probe 5. The gap features are law P's own summaries and cannot be built for any law, so
they are not a candidate.

Declared rule, using 6.4's reading rules on the screen's draws under the max:

1. drop a candidate if any screen cell's SE-ratio point estimate is below 0.93 or above 1.25;
2. among the rest, choose the one with the smaller largest SE-ratio point estimate over the cells;
3. a tie within 0.01 goes to d3, which is cheaper.

If both are dropped, the option does not ship, and the docs carry the screen's numbers. The preview
(probe 6, 300 and 150 draws) gives a worst cell of 1.092 for d3 and 1.050 for d5, so d5 is
expected. The committed reproduction (`probe6.csv`) agrees. `policy_variance.VARIANCE_LEARNER`
already holds d5 at `817d5d5`. If the screen picks d3, the constant changes before any gated cell
runs, and witness 6 is re-pinned to the d3 probe.

### 6.3 Controls and their target failure

| control | target failure | rule and power |
| --- | --- | --- |
| Wald rows of `pricing_{ltmle,sdr}_tau5` (same fits as the option) | the below-tail-size shortfall the option exists for | the 99% Clopper-Pearson upper bound of coverage lies below 0.95. Averaged over a Jeffreys posterior from the 1,000 committed draws (coverage 0.916 to 0.923; the design test pools them with the pilot), the pass probability is 0.954 to 0.992 per row at R = 2,600 and 0.997 or more at rev 5's R = 6,000, which S1 sets for the option rows (`r4_power.py`, `r5_sizing.log`) |
| `__shrunken_se_control` (option SE × 0.70) | an SE too small | the SE-ratio interval lies wholly below 0.93, so it reads red under 6.4 |
| `__inflated_se_control` (option SE × 1.40); rides on the `p4` calibration cells and on `pricing_*_tau5`, sharing their fits | a clause that cannot see an interval too wide | the SE-ratio interval's lower end lies above 1.25, so it reads red under 6.4. At the probed 1.13 to 1.17 (law P, d5) and 1.04 to 1.105 (law B, committed reproduction), × 1.40 gives 1.46 to 1.64, whose lower end at a half-width of 0.05 is far above 1.25 |
| `__noise_control` | an estimate noisier than its SE | the SE-ratio interval wholly below 0.93; noise SD from 2.2 |
| the calibration twins' `__shrunken_se_control` and `__noise_control` | as above, at the twin size | as above |
| a coverage-floor control on each gated coverage row and each Wald truth or coverage twin | a coverage clause with no power | coverage's 99% upper bound below 0.90. The factor is declared per family by rev 4.1's rule (largest of 0.70 to 0.50 with power at least 0.95 on every row): **0.55** on the option rows (rev 4.1) and **0.65** on the Wald twins, where 0.70 gives 0.873 on `pricing_ltmle_tau5_tail` ate at R = 1,800 and 0.65 gives 0.989 (6.6, S4) |
| `sdr_default_pseudo` (reporting; Fix-9 trigger, rev 2 m8) | the unprojected default pseudo learner under heavy ratios | **Fix-9 is filed if either** the default Wald's coverage upper bound is below 0.95 (at most 554 of 600: probability 0.957 at probe 4's 0.904, 0.788 at 0.915) **or** its 99% SE-ratio interval lies wholly below 0.93 (half-width about 0.08 at R = 600, so a true ratio of 0.80 is detected with probability above 0.99). Declared before the run |

### 6.4 Replications, reading rules, pass probabilities

**SE-ratio clause (B2), on every gated option row**, from the 99% bootstrap interval `[lo, hi]` of
`mean(SE) / SD(estimate)` over replications:

| reading | condition | consequence |
| --- | --- | --- |
| red: too narrow | `lo < 0.93` | defect suspect; no license for the row |
| red: too wide | `lo > 1.25` | the option costs more than a 25% wider interval (about a third of the sample); no license |
| `conservative` | not red, `hi > 1.07`, coverage floor met | license with the stated limit "conservative: SE ratio <point> (<lo>, <hi>)" |
| calibrated | `0.93 ≤ lo` and `hi ≤ 1.07`, coverage floor met | license with no limit |

**Replications (rev 5).** Each gated row's R comes from rules S1 to S3 of 6.6 and each control's
from S4, computed by the design test from the committed pilot. Rev 4's planning table for the option
rows is superseded, because its ratios came from the probes. The reason R rises stays: the clause's
floor sits 0.07 below 1, so at R = 1,000 an option with a true SE ratio of 1.00 reads red-too-narrow
with probability 0.29 (`r4_power.py`). S1 sets the option rows at 3,600 (law B), 4,000 (two-node
law P) and 6,000 (five-node law P, whose pilot SE ratios are the noisiest: c = 1.35).

**Twin option rows are reporting (rev 4).** Gating the option at the twin sizes would need R of
about 2,800 at a true SE ratio of 1.00 (P(non-red) 0.996), and a fit with the option takes 15 to 17 s
at 73,600 rows against 2 to 3 s for Wald alone (6.5). The twins check the Wald interval in regime, which
check 2 needs. The option's validity at large n follows from nesting (3.3) and needs no twin. Its
license comes from the user-n cells. The option's twin readings are published on 400 replicates
(half-width of the SE-ratio interval about 0.09) as a large-n description, and they feed open
question 3.

**Wald twin clauses.**

- **Truth and coverage twins (R = 1,800).** Pass needs the 99% Clopper-Pearson lower bound of
  coverage at least 0.90, `|bias| / SD ≤ 0.25 - 2.576 / sqrt(R)` and the SE screen. S1 gives
  1,000, the guide's floor for primaries. S2 raises it to 1,800 for `pricing_ltmle_tau5_tail` ate,
  whose pilot coverage is 0.935, and the record holds one R for all primary rows (6.6).
- **Calibration twins (R = 4,000 to 8,000).** The source studies' rule needs the 99% bootstrap
  interval of the SE ratio inside [0.93, 1.07] and the 99% coverage interval inside [0.92, 0.98]. An
  upper excursion fails, unlike the option clause. S1 gives 4,000 at an SE ratio of 1. S2 raises
  `p4_sdr_twin` to 4,800 at its pilot 1.015. `p4_twin`, `p5_twin` and `p5_sdr_twin` (pilots 1.024
  to 1.034) are flagged by S3, their pilots go to 2,000 draws, and S2 then fixes R up to 8,000.
  `replicates_from_pilot` is not used for these twins (6.6, open question 7).
- **Family-wise.** The gate is the at-target product over the 33 gated positive rows: 0.976 at
  `R_target` and 0.984 at the planning counts (6.6). The plug-in product at the pilot points and the
  predictive product of rev 4 are published as descriptions. Each control's power is at least 0.95
  on its own (S4).
- **Bias.** `|bias| / SD ≤ 0.25 - 2.576 / sqrt(R)` on every gated option row and truth or coverage
  twin (the option's estimate is the default's). The calibration twins carry the source studies'
  rule, which has no bias clause.
- **Declared M2 reading (rev 2, m7).** On `boundaries_{ltmle,sdr}_p4` at R = 3,600, the default
  Wald's 99% RMS-ratio interval is read. If it contains 1, the committed 0.93 to 0.94 is recorded as
  chance. If it lies below 1, the shortfall is confirmed, and the `G10.continuous` and
  `G24.mtp.in_sample` Wald notes quote the reading.
- **Declared red-cell reading** (module docstring, before any run). A red option row at the user n
  is a defect suspect for the option. Diagnose it with paired arms on fresh seeds, and never rerun to
  change a verdict. That row's key gets no `wald_policy` license, and 4.4 lands only its BCa half.
  A red Wald twin is a red cell in regime, and so a defect suspect for the default interval. The
  cell it twins loses its gated reading (7.3), and its owner stays open. A Wald control that covers
  at nominal means the study's premise is wrong: diagnose before registering. The reporting cells'
  readings are stated before the run: `sdr_default_pseudo` Wald 0.90 to 0.95 (probe 4);
  `pricing_learned_*` option 0.99 or more with SE ratio near 1.4 (probe 6); the twin option rows
  `conservative` or calibrated, coverage at least the Wald rows'. Rev 5 adds the expected readings
  of the two rows its diagnosis read: `pricing_ltmle_tau2` option `calibrated` (`ey` possibly
  `conservative`), and the `pricing_ltmle_tau3_tail` Wald twin passing (6.6).

### 6.5 Budget and where it runs

**Per-fit seconds.** The implementer's notes record no per-fit times beyond one 1,000-row law-B fit
(0.7 s idle, `progress.md`). Their probe reproduction took about 6 to 7 CPU-hours (`run.py`
docstring). So rev 4 measured the shipped code at `817d5d5` on this planning VM: one core
(`OMP_NUM_THREADS=1`), 4 vCPUs otherwise idle, one to three fits each including the draw. The
script is `probes/r4_timing.py` and the output `probes/r4_timing.jsonl`; the script imports the
branch's study modules.

| fit | Wald only | with the option (d5) |
| --- | ---: | ---: |
| law P `tau5` at 5,000, LTMLE / SDR | 0.12 s / | 1.73 s / 2.07 s |
| law P `tau5` learned classifier at 5,000, LTMLE | | 2.11 s |
| law P `tau2` at 5,000, LTMLE / SDR | | 0.82 s / 0.60 s |
| law P `tau3` at 5,600, LTMLE / SDR | 0.07 s / 0.07 s | 1.30 s (LTMLE) |
| law P `tau5` at 73,600, LTMLE / SDR | 3.03 s / 2.01 s | 16.9 s / 14.8 s |
| `up_oracle_tau5` / `up_learned_classifier_tau5` calibration fit at 4,000 | 0.21 s / 0.47 s | |
| law B `p4` `CorrectOutcome` at 4,000, LTMLE / SDR | | 2.55 s / 2.02 s |
| law B `p4` primary at 5,000, LTMLE / SDR | | 2.81 s / 2.68 s |
| law B' atom primary at 6,400, LTMLE / SDR | 4.03 s (LTMLE) | 4.49 s / 5.19 s |
| law B' `p5` / `p5_sdr` calibration fit at 6,400 | 2.82 s / 3.79 s | |
| law B `p4` at 104,400, classifier route, primary, LTMLE / SDR | 0.87 s (LTMLE) | 6.53 s / 6.75 s |
| law B `p4` at 104,400, classifier route, `CorrectOutcome`, LTMLE / SDR | 1.77 s / 1.50 s | |
| `SDR` with the default `SuperLearner` pseudo learner at 4,000 | | 34.1 s |

**Rev 5 budget.** The table above is rev 4's idle timing. Rev 5 budgets from the per-fit seconds
in the committed pilot (`seconds` column, measured under contention, as the runner brief's table),
with idle times only for fits the pilot did not run. The screen and the round-1 pilots are spent
(stage 5, about 7 CPU-hours together).

| part | R | s per fit | CPU-hours |
| --- | ---: | ---: | ---: |
| round-2 pilots (6.6, S3): `p4_twin`, `p5_twin`, `p5_sdr_twin` and `pricing_ltmle_tau2` to 2,000 draws, `pricing_ltmle_tau3_tail` to 3,000 | | | 3.9 |
| `pricing_*_tau5` | 6,000 | 1.9 | 6.3 |
| `pricing_*_tau2` | 4,000 | 0.7 | 1.6 |
| `boundaries_*_p4` | 3,600 | 2.7 | 5.4 |
| `pricing_learned_*_tau5` (reporting; idle timing) | 1,000 | 2.1 | 1.2 |
| `p4_*` option calibration | 3,600 | 2.0 | 4.1 |
| `p4` calibration twins at 104,400 (`p4` at the cap, `p4_sdr`) | 8,000 and 4,800 | 1.6 | 5.8 |
| `p5` calibration twins at 6,400 (at the cap) | 8,000 each | 3.1 | 13.7 |
| `up_oracle_tau5` twin | 4,000 | 0.2 | 0.2 |
| reporting `up_learned_classifier_tau5` twin (idle timing) | 4,000 | 0.5 | 0.6 |
| `sdr_default_pseudo` (idle timing) | 600 | 34.1 | 5.7 |
| `tail_option`, large twins with the option on 400 (idle timing) | 400 | 6.5 to 16.9 | 5.0 |
| primary twins, `tau3` and atom with the option | 1,800 | 1.0 to 5.2 | 9.0 |
| measured total | | | 62 |
| margin for S2 after round 2, the smoke run and restarts (25%) | | | 16 |
| total | | | **about 78** |

The rise from rev 4's 59 (the implementer's 49 at the rev 4 counts) comes from three sources. The
first is the calibration twins at up to 8,000 (19.7 against 9.7). The second is the five-node option
rows at 6,000 (6.3 against 2.7). The third is `boundaries_*_p4` at 3,600 (5.4 against 1.5). Round 2
can lower the twins' R: each of the three flagged twins at 4,000 in place of 8,000 saves 1.8 to 3.4
CPU-hours.

**Where it runs.** The run goes on the **local 16-core machine through the local Study queue**:
about 4 hours wall for the measured 62 CPU-hours at 16 jobs, or 5 hours with the margin. A 4-core
cloud runner would need 16 to 20 hours, so the cloud is not faster. Round 2 runs first, on the
`diagnostic` stream, and its rows are committed before the declaration commit. The per-core speed
of the local machine against this VM is not measured, and the brief asks the runner to time the
smoke run and report it. Memory stays below 1 GB per worker at 104,400 rows. The brief is headed
"PRIORITY: fix study".

### 6.6 Sizing rule, pilot rounds and the two LTMLE readings (rev 5)

Rev 4 asked for a family-wise pass probability of 0.95 over every gated row, each row predictive
over its own 400-draw pilot. Stage 5 found that unreachable: 6e-5 at the planned counts and 0.03
at R = 40,000 everywhere (`progress.md`, 2026-11-13 later). The reason is structural, not a
shortage of R. At 400 draws a pilot SE ratio has an SD of about 0.037, half the width of the
[0.93, 1.07] band. A row predicted that way has a pass probability capped below 1 at any R once
its pilot sits within about two pilot SDs of a boundary. A product over 33 such rows then cannot
reach 0.95. That model measures the pilots' resolution, not the design's. Rev 5 replaces it with
the rule below, which the design test computes and the declaration commit fixes (`r5_sizing.py`).

**Rule S1: at-target size.** Each gated positive row has a target value. That is SE ratio 1 for a
Wald calibration twin and for an option row (a calibrated option is the least favourable value at
which the option is correct, so it must not read red). It is coverage 0.95 for every coverage
clause, including a calibration twin's coverage band, and bias 0 for every bias clause. `R_target`
is the least multiple of 400 at which the row passes with probability at least `0.95^(1/K)` at its
target value. Here K = 33 is the number of gated positive
rows, so the per-row level is 0.9985. Primaries also keep the guide's floor of 1,000. When every row
sits at its target, the study then reads a false red with probability at most 0.05. This is the
family-wise number the 0.95 target now means. It tightens the guide's per-cell rule, a pass
probability of at least 0.90 under perfect calibration (`guide/studies.md`, "Sizing"). The SD of the
SE-ratio estimate is `c ρ / sqrt(2R)`. Here `c` is the larger of `C_FIT` = 1.069
(`mtp_study_tools.py`) and the largest pilot value of `c` among the rows of the row's configuration
(both estimators and both quantities of one law and n). So the five-node law P rows carry
c = 1.35, read from `pricing_sdr_tau5` ey (pilot bootstrap SD 0.052 to 0.053), and the two-node
rows carry 1.084, read from `pricing_ltmle_tau2` ate. Every other configuration sits at `C_FIT`.

**Rule S2: plug-in raise.** Where a row's best pilot point lies inside its passing region with
margin, R rises to the least multiple of 400 at which the plug-in pass probability at that point is
at least 0.99, up to 8,000. "Inside with margin" means `|ρ̂ - 1| ≤ 0.05` and coverage in
[0.93, 0.97] for a band row, `0.95 ≤ ρ̂ ≤ 1.20` and coverage at least 0.93 for an option row, and
coverage at least 0.93 for a truth or coverage twin. The pilot point is the best estimate of where
the row sits. A truth inside the passing region deserves the precision to show it, and more R only
narrows the interval: no margin, law or cell moves. The rule never raises R for a row whose point
is outside its region, so it cannot help a failing row pass. It is applied once, from the pilot,
before the declaration commit, so it is sizing and not the buying of replications after a reading
that the red-cell rules forbid.

**Rule S3: pilot screen and round 2.** A gated row whose plug-in pass probability at `R_target` is
below 0.90 is flagged, and its pilot is extended on the `diagnostic` stream. A row read by the
SE-ratio rule goes to 2,000 draws (pilot SD 0.037 → 0.017). A row read by a coverage clause goes to
3,000 draws, the guide's count before an under-coverage reading is narrated. S2 then uses the
extended pilot. If the extended pilot still puts the row outside its passing region, the departure
is pilot-confirmed. It is diagnosed with paired arms before the declaration commit
(`guide/studies.md`, "Red cells"). If the diagnosis finds no defect, the module docstring declares
the expected reading and its route, and R stays at `R_target`. If it finds a defect, the defect is
fixed before the declaration commit.

**Rule S4: controls.** Each control must fail as required with probability at least 0.95,
predictive over its own pilot (Jeffreys on coverage, normal on the SE ratio). A control's job is to
fail on the actual rows, so its probability uses what the pilot shows about them. Where the declared
factor lacks power, the factor follows rev 4.1's rule: the largest of {0.70, 0.65, 0.60, 0.55, 0.50}
with power at least 0.95 on every row it controls. For the twins' coverage-floor control that gives
**0.65**. At 0.70, `pricing_ltmle_tau5_tail` ate has power 0.856 at R = 1,600, 0.873 at 1,800 and
0.934 at 3,200. At 0.65 its power is 0.989 at 1,800, and every other twin row is at least 0.999.
The option rows keep rev 4.1's 0.55, so the study declares two factors, one per family.

**What the design test publishes.** It publishes the at-target product, which is the gate: 0.976
at `R_target` and 0.984 at the planning counts below. It also publishes two descriptions that gate
nothing: the plug-in product at the pilot points (0.00 at round 1, set by the two LTMLE rows that
round 2 re-reads) and rev 4's predictive product (3e-4 at the planning counts).

**Why not the guide's arm-pooled rule.** The guide sizes calibration budgets across arms by the
arm-pooled predictive rule, `replicates_from_pilot` (`mtp_study_tools.py:152-177`). Applied to the
five Wald calibration twins, it returns no R up to 40,000: family-wise 0.35 at R = 40,000, and the
family is flagged as a defect suspect because its pooled mean 1.021 is more than 0.015 from 1. Even
with a perfect pooled mean of 1.00, it reaches only 0.45 at P = 400. At P = 3,000 it needs
R = 6,800 at 1.00 and 28,000 at 1.021. The rule was built for arms of one law that differ by
learner, with pilots of 2,000 to 3,000 draws per arm. These five twins sit on three laws and two
estimators. At P = 400 the pooled mean of five arms has an SD of 0.017, so the 0.015 flag fires for
a perfectly calibrated family about 38% of the time. Rev 5 therefore uses S1 to S3 for this family.
That departs from the guide, so it goes to Eric (open question 7).

**Band and clause, checked.** Rev 4 applies the source studies' calibration rule to the Wald
calibration twins: the 99% SE-ratio interval inside [0.93, 1.07] and the 99% coverage interval
inside [0.92, 0.98], with no bias clause. An upper excursion of a Wald twin fails. The option rows
use the clause of 6.4, where `hi > 1.07` reads `conservative` and only `lo > 1.25` is red. The
branch implements both as written (`pass_table`: `side="band"` for `interval_calibration`,
`side="clause"` for option rows). No change.

**The counts (planning values; S2 and S3 fix them after round 2).**

| fit set | rev 4 R | `R_target` (S1) | S2 at the round-1 pilot | rev 5 planning R | note |
| --- | ---: | ---: | --- | ---: | --- |
| `pricing_{ltmle,sdr}_tau5` | 2,600 | 6,000 (c = 1.35) | 6,000 | 6,000 | Wald control power 0.997 or more at 6,000 |
| `pricing_ltmle_tau2` | 4,400 | 4,000 (c = 1.084) | flagged by S3; 4,000 at the rev 5 diagnosis point | 4,000 | pilot extended to 2,000 draws; see the LTMLE readings below |
| `pricing_sdr_tau2` | 4,400 | 4,000 (c = 1.084) | 4,000 | 4,000 | |
| `boundaries_{ltmle,sdr}_p4` | 1,000 | 3,600 | 3,600 | 3,600 | `boundaries_sdr_p4` reads 1.017 to 1.033. The M2 RMS reading gains precision |
| `p4_{ltmle,sdr}` (option calibration) | 2,800 | 3,600 | 3,600 | 3,600 | |
| `p4_twin`, `p5_twin`, `p5_sdr_twin` | 3,600 | 4,000 | 7,200; above 8,000; 8,000 | up to 8,000 | flagged by S3: pilots extended to 2,000 draws |
| `p4_sdr_twin` | 3,600 | 4,000 | 4,800 | 4,800 | |
| `up_oracle_tau5_twin`, reporting `up_learned_classifier_tau5_twin` | 3,600 | 4,000 | 4,000 | 4,000 | |
| primary twins (one R for the record) | 1,600 | 1,000 | 1,800 (`pricing_ltmle_tau5_tail` ate, pilot coverage 0.935) | 1,800 | `pricing_ltmle_tau3_tail` flagged by S3, pilot extended to 3,000 draws; 1,000 at the rev 5 diagnosis point |

At these counts, with the round-2 twins at the 8,000 cap, the at-target product is 0.984.

**The two LTMLE readings, diagnosed (rev 5 probe).** `r5_diagnosis.py` fitted `LTMLE` and `SDR`
on the same fresh draws of the `diagnostic` stream (`stream_seed(STUDY, "diagnostic",
"r5_diagnosis", ...)`, disjoint from the pilot). It used 3,000 draws of law P `price_down` at two
nodes and n = 5,000 with both variances, and at three nodes and n = 5,600 with the Wald interval,
the `tau3` twin. The probe used 2 processes, 36 minutes of wall time and 1.2 CPU-hours of
fitting. The summary is in `r5_diagnosis_summary.txt`. The per-draw rows are in
`r5_diagnosis_rows.parquet`, which is gitignored and lives on the planning VM only.

| configuration, quantity, variance | round-1 pilot, `LTMLE` (400 draws) | `LTMLE` SE ratio (99% interval) | `SDR` SE ratio | `LTMLE` coverage (99% interval) | `SDR` coverage |
| --- | --- | --- | --- | --- | --- |
| two nodes, `ate`, option | 0.929, coverage 0.918 | 1.017 (0.986, 1.049) | 1.018 | 0.957 (0.947, 0.966) | 0.957 |
| two nodes, `ey`, option | 0.966, coverage 0.943 | 1.029 (0.998, 1.062) | 1.030 | 0.955 (0.944, 0.964) | 0.955 |
| two nodes, `ate`, Wald | 0.918 | 1.005 (0.976, 1.036) | 1.006 | 0.953 (0.943, 0.963) | 0.953 |
| two nodes, `ey`, Wald | 0.952 | 1.016 (0.984, 1.046) | 1.016 | 0.952 (0.941, 0.962) | 0.953 |
| three nodes (`tau3` twin), `ate`, Wald | 0.921, coverage 0.910 | 0.980 (0.950, 1.015) | 0.981 | 0.944 (0.933, 0.955) | 0.944 |
| three nodes (`tau3` twin), `ey`, Wald | 0.917, coverage 0.908 | 0.979 (0.948, 1.011) | 0.979 | 0.949 (0.938, 0.959) | 0.947 |

**Reading: no defect. Both pilot readings are draw noise.** On the same draws the two estimators
agree to 0.0010 in the estimate at two nodes and 0.0017 at three, with per-draw SE ratios
`LTMLE / SDR` from 0.98 to 1.006. The gap between the round-1 `LTMLE` and `SDR` pilots therefore
came from their draws: `pilot_seed` draws per label, so the two estimators never shared a draw. On
3,000 draws every 99% SE-ratio interval contains 1, every coverage interval contains 0.95, and the
standardized bias is at most 0.024 in size. Cut into 400-draw blocks, the `LTMLE` `ate` Wald ratio
ranges from 0.946 to 1.031 at two nodes and from 0.938 to 1.002 at three. The round-1 reading of
0.918 sits 2.3 pilot SDs below the 3,000-draw value, and 0.921 sits 1.6 SDs below. A reading 2.3
SDs out in either direction has probability about 0.02 per row, so about one is expected among the
33 gated pilot rows.

Consequences, declared before any run:

- The rows stay as declared, with no margin, law or cell change. S3 still flags them, because the
  rule reads the study's own pilot, not this probe. Round 2 extends `pricing_ltmle_tau2` to 2,000
  draws and `pricing_ltmle_tau3_tail` to 3,000 on the pilot stream, and the design test reads the
  extended pilot.
- Expected outcomes on this probe: `pricing_ltmle_tau2` at R = 4,000 (`R_target`; plug-in 1.000
  at 1.017 and 1.029). The expected reading is `calibrated`: the half-width at 4,000 is about
  0.03, so `hi` sits near 1.05 for `ate` and 1.06 for `ey`, and `ey` reads `conservative` with
  probability about 0.2. The `tau3` Wald twin passes the coverage
  floor at the primary R with probability 1.000 at coverage 0.944. The primary R stays at 1,800,
  set by `pricing_ltmle_tau5_tail` ate.
- If round 2 still puts either row outside its passing region, S3's route applies. The probe
  stands as the paired-arm diagnosis, and the row thread reads the two together before the
  declaration commit.
- The committed source-study Wald rows at two nodes read 0.968 to 0.978 at R = 1,000, which is
  consistent with the probe's 1.005 to 1.016 within that run's half-width of about 0.06.

## 7. Docs and labels

### 7.1 Roadmap (`docs/roadmap.md`)

- Line 50: the fix row's text names the option and the study.
- Lines 463-468, 533 and 535: the two owners' texts state the option's readings and the default
  Wald readings. They stay open until Eric decides on the criterion change of open question 6.
- Lines 480-485 and 517 (`X39-below-tail-size`): add the tail-size classification of 6.0, with
  the `tau3` `price_down` rows and the `p5` contrast rows and calibration cells newly below the
  rule, and the twins' readings as in-regime checks. No row moves there in this plan.

### 7.2 Technical reference and reader pages

- `docs/technical-reference/longitudinal-tmle.md:2210-2222`: keep the heading. Rewrite the body
  with: the change-of-measure representation (3.2); the max, its nesting guarantee, and the
  condition for a learned ratio (3.3); the option and the consumers that refuse it (4.9); the
  default Wald text of section 1; the option's readings with their gated reading (calibrated or
  conservative); the BCa refusal text; and the SDR caveat, qualified
  to unprojected pseudo learners, with probe 4's numbers and the `sdr_default_pseudo` reading.
  Add a row to "Choices that differ from LTMLE" (`:2226`) only if the reporting cell shows an SDR
  difference.
- New `docs/technical-reference/method-evidence/mtp-policy-variance.md` (statistician reader),
  with the generated sections; add it to the method-evidence index or toctree,
  `validation-grid.md` and `docs/technical-reference/index.md:30`.
- `docs/technical-reference/method-evidence/mtp-pricing.md:63-67` and the Limits row at `:301`: the
  four `tau5` `price_down` primary rows stay experimental under the default variance; name the
  option and link the new page.
- `docs/technical-reference/method-evidence/mtp-boundaries.md:218-221, 277-278`: the `p4` cells and
  rows, the `ate_regimen[p5 vs natural]` rows, and the `p5` and `p5_sdr` calibration cells are below
  the tail size (n_kappa 52,158 and 3,120, `quadrature.csv`). Each sentence names its twin (104,400 or
  6,400) and the twin's reading, and links the new page.
- `docs/technical-reference/method-evidence/mtp-pricing.md`: the `tau3` `price_down` rows are below
  the tail size (2 n_kappa up to 5,324, `law_p_moments.csv`); state the 5,600-row twins' readings. The
  `tau5` `price_up` rows are gated at 5,000 by a margin of 72 rows; say so. `up_oracle_tau5` names
  its 4,000-row twin, and `up_learned_classifier_tau5` names its reporting twin and why it cannot be
  gated (6.0).
- `docs/technical-reference/method-evidence/red-cells.md` (owner table, rows, and `:232-240`):
  regenerates from `red_cells.py`.
- `docs/user-guide/longitudinal.md:374-395` (data-scientist reader): the warning paragraph and
  option table gain `variance="policy_weighted"`, with what it does in plain words: "also works
  out the standard error from every row at the price the policy would set, and reports the larger
  of that and the usual one. The interval is never narrower than the default, and a few extreme
  rows no longer make it too narrow. It can be wider than it needs to be." The condition stays in
  plain words: the ratio is known exactly, or, when it is learned, the outcome model is right. Its
  label comes from the support rows, linked to the owning page, not copied. Run the
  reader review on the changed section.
- The `LTMLE` and `SDR` docstrings: the `variance` parameter. `Examples` are needed only if the
  classes are on `EXAMPLE_TARGETS` (`tests/unit/test_documentation_api.py`). If they are, a small
  fast example with explicit learners.

### 7.3 Labels, stated plainly

"Reads non-red" means the row's gated cells pass bias and the coverage floor and the SE-ratio
clause of 6.4 reads `calibrated` or `conservative`. The license text is taken from that reading,
never chosen after the run.

| row | kind | before | after (option cells read non-red) |
| --- | --- | --- | --- |
| `G39.ltmle.tau5`, `G39.sdr.tau5` | `wald` (default) | experimental (`SHORTFALLS`, `_support_rows.py:2408-2419`) | **experimental, unchanged** (rev 2, M3); the shortfall sentence gains the measured numbers and names the option |
| same | `wald_policy` | not a kind | supported from `pricing_{ltmle,sdr}_tau5`. A `conservative` reading adds the stated limit "conservative: SE ratio <point> (<lo>, <hi>)". Every license note states the condition of 3.3: "validated with an exact or known ratio; with a learned ratio the outcome model must be consistent". The key cannot tell `OracleRatio` from a learned classifier, so the note carries the condition (M3), and it quotes the `pricing_learned_*` reporting reading |
| `G39.{ltmle,sdr}.tau2` | `wald_policy` | | supported from `pricing_{ltmle,sdr}_tau2`, with the same condition note and the limit if conservative |
| `G39.{ltmle,sdr}.tau3` | `wald_policy` | | **experimental**: no gated option cell at three nodes, because that configuration is in the held-out screen (6.2). The note quotes the screen reading and says it is not a gate |
| `G10.continuous` (LTMLE, two-node density) | `wald_policy` | | supported from `p4_ltmle__policy_variance` and `boundaries_ltmle_p4`, with a note naming the learners (`CorrectOutcome` or primary; oracle hazard) and the limit if conservative |
| `G24.mtp.in_sample` (SDR, two-node density) | `wald` | supported, `NO_SHORTFALL` (`support_dispositions.py:1656-1660`) | a **measured note** only: `p4_sdr` at n = 4,000 reads 0.936 below the tail size, plus the declared M2 reading of 6.4; the classifier twin is not cited (rev 2, M4) |
| same | `wald_policy` | | supported from `p4_sdr__policy_variance` and `boundaries_sdr_p4`, the note naming `UnitRangePseudo` or `LinearRegression` first nodes and the limit if conservative. If `sdr_default_pseudo` triggers Fix-9, a `SHORTFALLS` entry for the unclipped `SuperLearner` pseudo learner is not possible on this key, which declares no learners (`_support.py:1108-1125`). That gap goes to Fix-9 |
| `bootstrap_bca` on any G39 or G24 row | | not licensed | not licensed |
| `G39.ltmle.tau3`, `G39.sdr.tau3` | `wald` (default) | supported | **supported while the `tau3_tail` twins pass** (rev 4). The `price_down` rows gain a first note naming the gated n, 5,600, as `_lh_note` does (`_support_rows.py:4613-4630`), and quoting the twin's reading. If a twin row is red, a `SHORTFALLS` entry names that quantity and the row's label for it is experimental |
| `G10.continuous`, `G24.mtp.in_sample` | `wald` (default) | supported | unchanged label. The `p5` contrast and the `p5` (`G10`) and `p5_sdr` (`G24`) calibration cells gain the note "below the tail-size rule at the committed n (n_kappa 3,120); the 6,400-row twin reads <reading>". A red twin adds a `SHORTFALLS` entry for `ate_regimen[p5 vs natural]` on the key it belongs to |
| `G39.ltmle.tau5` | `wald` (default), the `price_up` cells it cites | supported for `price_up` | the `up_oracle_tau5` citation names its 4,000-row twin. The `up_learned_classifier_tau5` citation gets the lower-bound note of 6.0 and quotes its reporting twin. A red `up_oracle_tau5` twin adds a `SHORTFALLS` entry for `ey_regimen[price_up]` |

A row whose option cell reads red gets no `wald_policy` license; its kind stays experimental with
a note quoting the red reading.

The option adds no support row, so the Fix-8 reservations (T52–T54, C12, G55–G57) are untouched.

**`X40-sdr-heavy-ratios`** retires only if (a) `p4_sdr__policy_variance` reads non-red, (b)
`sdr_default_pseudo` does not trigger Fix-9 or Fix-9 closes, and (c) Eric accepts. **Fix-9
trigger** (declared in 6.3): the default Wald's coverage upper bound below 0.95 **or** its 99%
SE-ratio interval wholly below 0.93. If it fires, file **Fix-9** "SDR default pseudo learner under
heavy ratios" in TRACKER at the rank of "interval below level on an output labelled supported",
above Fix-5's tier, quoting both readings. Its scope: the unclipped default and a projected default
with its own registered pair. Keep the caveat. **`mtp-pricing-calibration`** closes under Eric's decision of
2026-11-12 (appended below) once the gated five-node `price_down` option cells read non-red. If an option cell reads red, both owners stay as
they are, and the docs state the measured reading.

### 7.4 Procedure and the tutorial branch

`python -m tests.prose`, judge each finding, `python -m tests.prose --update`, record `accepted:
<reason>` in `tests/prose-report.md`; `nox -s docs` before hand-off. **Tutorial branch (m10):** the
sequential-pricing tutorial (`docs/examples/sequential-pricing.ipynb`, output at about line 628)
prints `supported` from `G39.ltmle.tau3` for `price_up` and `price_down`. **The branch applies
(rev 4):** the `tau3` `price_down` rows are below the rule at 5,000 (2 n_kappa 5,282 to 5,324,
`law_p_moments.csv`). `G39.ltmle.tau3` gains a `SHORTFALLS` entry for
`ate_regimen[price_down vs natural_prices]` only if its 5,600-row twin fails. The rule by itself
only adds a first note naming the gated n, as `_lh_note` does (`_support_rows.py:4613-4630`). The
label then stays supported, but the printed row changes, so the notebook is refit
(`pytest -q tests/unit/test_documentation_runtime.py -k sequential-pricing -m slow`) and the reader
review runs on any changed prose.

## 8. Order of work

1. `policy_variance.py` with witnesses 1 to 8, the API, the max and its fallback, the refusals and
   the kind (4.1 to 4.3); then the consumers of 4.9 with witnesses 11 to 16, and the warning texts
   of 4.4 behind the study's reading.
2. `mtp_tail_size_common.py` with the rev 1 witnesses; compute and pin every `n_kappa`.
3. Law-B `OracleRatio`; the guard constants in the source studies (check that
   `git status -s tests/canonical/` is empty).
4. `tests/diagnostics/fix5_heavy_ratios/` and its reading test.
5. The study: module, properties, design test with check 2 and its mutation control (6.1); the
   twin sizes of 6.0 derived in the design test from the three committed CSVs, never typed in; the
   held-out learner screen (6.2) and its choice recorded in the module docstring before any gated
   cell runs; 400-draw pilots on the `diagnostic` stream (no 50-draw route pilot, 4.6); the round-2 pilot
   extensions of the rows S3 flags, committed, and the paired-arm diagnosis of any departure they
   confirm (6.6); R fixed by the design test under S1 to S4, which gates the at-target product and
   prints the plug-in and predictive products as descriptions (6.6); the twins' coverage-floor
   factor 0.65 beside the option rows' 0.55 (6.3); declaration commit; design review
   (step-prompts section 7); smoke with two replicates per group, timed against 6.5's per-fit
   seconds; local-queue brief.
6. Run, read, register. Then, on the readings: the warning edit (4.4, either branch); support kind
   licenses and notes, with the text each row's gated reading names (7.3); `red_cells.py` text; docs; roadmap; the Fix-9 filing if the reporting cell
   calls for it. One PR, which merges once the gated cells read non-red.

Dependencies: none on other fix rows. Fix-8 part (e) (`ratio_trim=`) does not touch this design:
with `ratio_trim=` set, the option raises `CapabilityError` (4.2), because a trimmed ratio changes
the estimand the variance is read for.

## 9. Open questions

1. **The SDR default pseudo learner (M5).** *Recommendation:* run the reporting cell inside Fix-5,
   and file Fix-9 only if it confirms a shortfall, per the TRACKER rule (Eric, 2026-11-11). Do not
   write "not SDR-specific" anywhere.
2. **Study-wide twins for passing below-rule cells.** *Recommendation:* keep them, as rev 1 had and
   the review agreed. Rev 4 decides them cell by cell (6.0): the twins of passing below-rule cells
   (`tau3` `price_down`, `p5`, `p5_sdr`, `up_oracle_tau5`, the `p4` rows) cost about 18 of the 47
   measured CPU-hours at rev 4's counts, and about 26 of 62 at rev 5's. Dropping them would leave the X39 rule applied to these studies with no
   in-regime evidence for those quantities, and check 2 would fail.
3. **The option as the default later.** *Recommendation:* not in this row. The max makes the
   option valid wherever the default is, so the question is width, not validity. Its width still
   depends on the variance learner on heavy laws (SE ratio under the max 1.13 to 1.17 with d5 and
   1.24 to 1.27 with d3 on five-node law P, 1.36 to 1.42 on the learned ratio). Revisit once a
   second law with a different tail shape reads `calibrated`, and once a growing-capacity learner
   has a consistency result read first-hand.
4. **Classifier route for the law-B twins.** *Recommendation:* exact ratio on the classifier route,
   as rev 1, cited for `G39.*.tau2` only (M4).
5. **For Eric: a stated limit in place of experimental for the default Wald at `tau5`.** The facts:
   n / (2 n_kappa) is 0.04 to 0.11 at the sizes users run; measured coverage is 0.916 to 0.923; the
   in-sample kurtosis (median 451 to 479) is 3 to 8 times below the law's (1,362 to 3,682), so a
   user's own `n_kappa` estimate would be far too small; and `SparseInfluenceWarning` fires on 99.4%
   to 100% of these fits. Unlike the X4 precedent (`G23.in_sample` at 0.43 of the rule), a stated
   limit would sit on a fit whose interval does not change. *Recommendation:* keep experimental, and
   point users to the option.
6. **For Eric: a change of `mtp-pricing-calibration`'s criterion.** The owner's criterion today
   (`docs/roadmap.md:533`) reads: "The owner closes when a re-declared five-node `price_down` cell
   passes, with its size fixed before its run." Its 8 rows are the `ey` and `ate` `price_down`
   rows of `pricing_{ltmle,sdr}_tau5` for `cleverly` and for `lmtp`, all on the default Wald.
   Closing the owner through the option would replace that criterion with "a different, validated
   interval passes at the committed n". That is a change of criterion, so it is Eric's to decide,
   not a closure this row can claim. The facts:
   - The default Wald rows do not change: 0.916 to 0.923 coverage, and 0.70 in the lowest SE
     quartile, at `n / (2 n_kappa)` of 0.04 to 0.11 (2.1, 2.3).
   - The option's interval contains the default one in every sample (3.3). On the probe draws it
     covers 0.982 to 0.986 with SE ratio 1.13 to 1.17 under d5, so its expected reading is
     `conservative`, not calibrated (2.6, probe 6).
   - The option is not the default (section 1), so a user who does not choose it gets the red
     interval. The `G39` default kind stays experimental (7.3). The `lmtp` rows have no such
     option and stay as they read.
   - The criterion as written would be met by the `pricing_{ltmle,sdr}_tau5_tail` twins at
     `N_P` (6.1), if their Wald rows pass, for `cleverly` only. That reading arrives in this row
     either way.
   - The coverage claim needs an exact or known ratio, or a consistent outcome model (3.3).
   If the `tau5_tail` Wald rows pass, the `cleverly` rows meet the criterion as written, and the
   question narrows to the `lmtp` rows and to whether the option also counts at the committed n.
   *Recommendation:* on non-red option cells, accept the changed criterion, with owner text
   "closed by the option; the default Wald rows remain red standing records". Move the rows to
   `X39-below-tail-size` with the default kind still experimental. That move needs
   `support_dispositions.py` to keep these keys in `FLAGGED_EXPERIMENTAL` while the owner is a
   `LIMIT_OWNERS` member, so the implementer adds an explicit per-key override and a test for it.
   If Eric keeps the criterion, the owner stays open with the option's readings added to its text.
   `X40-sdr-heavy-ratios` retires only under 7.3's three conditions, and the `p4_sdr` cell stays
   published red either way.

7. **For Eric: sizing the Wald calibration twins without the arm-pooled rule (rev 5).**
   `guide/studies.md` ("Sizing") sizes calibration budgets across arms with the arm-pooled
   predictive rule (`replicates_from_pilot`, `mtp_study_tools.py:152-177`) at family-wise 0.95.
   Applied to this study's five Wald calibration twins at 400-draw pilots, it returns no R up to
   40,000 (family-wise 0.35 there) and flags the family as a defect suspect, because the pooled
   mean of 1.021 is more than 0.015 from 1. The rule was built for arms of one law that differ by
   learner, with pilots of 2,000 to 3,000 draws. These five twins sit on three laws and two
   estimators, and at P = 400 the 0.015 flag fires for a perfectly calibrated five-arm family about
   38% of the time. Rev 5 sizes them by S1 to S3 of 6.6 instead: at-target size at a per-row level
   of 0.9985, a plug-in raise to 0.99 where the pilot point sits inside the band with margin, and a
   2,000-draw round 2 for flagged rows. No margin changes, and the band's upper end still fails an
   over-wide Wald interval. *Recommendation:* accept the departure for this study, and add one line
   to the guide's "Sizing" section stating when the arm-pooled rule applies (arms of one law,
   pilots of 2,000 draws or more) and when the at-target rule does (gated rows on several laws).
   The guide edit is a plans change, which the coordinator makes if Eric agrees.

## Amendments from plan-review-3 (rev 3.1)

All four minors of `plan-review-3.md` are adopted; the implementer applies them as part of rev 3.

1. The 1.25 too-wide cap of the SE-ratio clause was set after probes 5 and 6 (d3 read 1.24 to 1.27,
   d5 1.13 to 1.17). The declaration and the study page say so.
2. The `G39.*.tau5` license note states that on the learned-classifier route the measured option SE
   ratio is about 1.4, above the 1.25 cap: coverage stays protected by the max, at a cost in width only,
   and those cells are reporting.
3. Section 4.9 gains two consumers: `LTMLE(msm=...)` under `variance="policy_weighted"` is refused at
   fit with a message naming the missing piece (the option's variance is defined for levels and their
   linear functionals, not for the MSM working-model coefficients); and `variance_source` plus the
   shared covariance that `contrast()` reads survive `result.save()`/`cleverly.load()` and
   `serialize.dumps()`/`loads()`, pinned by a round-trip witness that calls `contrast()` after a load.
4. Every doc page that quotes the option's coverage keeps the learned-ratio condition of section 3.3
   (an exact or known ratio, or a learned ratio with a consistent outcome model) next to the figure.

## Amendment: composition with Fix-3 PR 2 (rev 3.2, 2026-11-12)

Fix-3 PR 2 (`rows/Fix-3/plan.md` on its branch, Decision summary) changes the default unclustered
interval: a bounded mean or difference of means goes to the range-logit scale with the normal
reference, and a target marked `outcome_family == "gaussian"` takes a t reference at
`max(nu, 5)`, `nu` from the curve's Kish count. Both Fix-5 laws have bounded outcomes (law B binary,
law P on [0, 1] with a quasibinomial GLM), so their `ey` and `ate` rows move to range-logit; probe 1
already measured logit/atanh Wald at most 0.937 on the committed tau5 draws.

Rule under `variance="policy_weighted"`: the option keeps the scale and reference the default
picks, and its half-width on that scale is `max(default half-width, z * SE_pw on that scale)`. On a
range-logit or identity normal interval this equals the max variance of 3.3; on a gaussian t target
it is `max(t_nu * SE_IC, z * SE_pw)`, so the IC-based df never applies to the policy-weighted
variance, and the option's interval contains the default one in every sample (the coverage argument
of 3.3 is unchanged). The test is a statistic built the same way. Whichever of Fix-3 PR 2 and the
Fix-5 PR lands second implements the composition and adds a unit test of the composed half-width
on a bounded target and on a gaussian target. Study rows record both SEs, so bounded rows are
recomputable without a refit after either order.

## Decision (Eric, 2026-11-12 23:20Z)

Open question Q6 is settled: `mtp-pricing-calibration` closes by the `variance="policy_weighted"`
option once its gated five-node `price_down` cells read non-red under the SE-ratio clause; the default
Wald rows stay published red as standing records. The roadmap owner text is rewritten to that
criterion in the Fix-5 PR.

## Amendment: witness 3 (rev 3.3, 2026-11-13)

Implementation found that the mutation of witness 3 moves `σ̂²_pw` on one 5,000-row law B sample by
about one Monte Carlo SD (p1 1.5% against 1.5%, p4 2 to 8% against 7%), so "more than 5 SE of its
spread" cannot pass. The spread is the wrong yardstick: the mutation is a deterministic change of
the estimator, not a sampling effect. Witness 3 becomes two parts.

- **3a, exact law.** With the true `Q` and the exact ratio, the quadrature value of the mutated
  recursion (residual from `Q_{t+1}` at `A^d_{t+1}`) differs from `Var D` of `law_b_moments` by more
  than 1% for `p4` and for `p1` (the implementation measured 1.5% to 8%), while the shipped recursion
  meets it to 1e-8 (witness 1). The 1% floor sits far above the 1e-8 identity tolerance.
- **3b, paired sample.** On one fixed 5,000-row law B sample, the shipped and mutated `σ̂²_pw` differ
  by more than 0.5% relative, with the sign that 3a gives.

Rev 3.3a (2026-11-13): the exact-law move of `p1` under the mutation is +0.33% (the 1.5% quoted above
was one sample), so 3a asserts more than 1% for `p4` (measured +2.7%) and more than 0.1% for `p1`.
Both floors sit at least five orders above the 1e-8 identity tolerance of witness 1.

## Amendment: the coverage-floor control on option rows (rev 4.1, 2026-11-13)

Stage 5 found that the 6.3 control (option SE x 0.70, the 99% upper coverage bound must fall below
0.90) has power 0.035 to 0.062 on the `pricing_*_tau5` option rows and 0.41 to 0.88 on some law-B
rows, because the option errs conservative (SE ratio 1.04 to 1.17), so x 0.70 still covers about
0.91. The control exists to show that the coverage-floor clause can fail on the option's own rows,
so it stays on those rows (moving it to the Wald rows would test the machinery, not these rows). Its
factor becomes one declared constant `c`: the largest value in {0.70, 0.65, 0.60, 0.55, 0.50} whose
control-failure probability is at least 0.95 on every gated option row, computed in the design test
from the committed probe-5 draws (Jeffreys predictive at each row's declared R) and fixed before the
declaration commit. On the probe numbers `c = 0.55` is expected (effective SE ratio about 0.57 to
0.64, coverage about 0.74 to 0.80). If no value in the set reaches 0.95 on a row, stop and report.

## Decision (Eric, 2026-11-13 14:36Z)

Open question 7 is settled: the five Wald calibration twins are sized at target (6.6), and
`guide/studies.md` ("Calibration budgets across arms") gains the line on when the arm-pooled rule
applies.

## Decision (Eric, 2026-11-13 14:36Z)

Eric gave his typed OK for the `BUILTIN_ALLOWED` entry in `tests/unit/test_refusal_codes.py` for the policy-weighted cluster guard (cleverly-tmle ef85ea9).

## Decision (Eric, 2026-11-14 00:11Z)

On the decision card "Retire the SDR heavy-ratio red-cell owner (X40-sdr-heavy-ratios) now?",
Eric chose **Retire it**: condition (c) of 7.3 is met, and the owner retires in the Fix-5 PR. The
SDR caveat stays in the docs with the measured `sdr_default_pseudo` numbers.
