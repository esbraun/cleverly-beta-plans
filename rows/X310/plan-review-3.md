Plan review 3 of rev 3 (plans commit 7f2e9e4e)

Narrow repeat review. Read: `plan-review-2.md` and its remediation table,
`git diff 626b1f6f 7f2e9e4e -- rows/X310/plan.md`, and the sections the fixes touched (1, 3, 4,
5, 9 Q1). Code claims checked against cleverly-tmle `fbfcb136`. Unchanged work is not
re-reviewed. As instructed, 5.2 is judged on whether its gates, outcome rule, controls and sizing
rule are well defined and sound, not on the R and CPU-hours that rev 4 will supply. 5.1 is judged
on whether it can be built and run now and yields what rev 4 needs.

Fixes that hold as written: M1 (arm renamed, CellMeans mechanisms kept and the degenerate-cell
and truncation shares declared part of the measured effect, reported per K), M5 (G2 reported
only), m1, m3, m4, m5, m7. M3 holds for pooling and the sizing point, but the blow-up clause it
introduced has its own problem (M2 below). M4 holds in intent, but the controls' r is ambiguous
(M1 below). M6 holds, but the outcome rule it extended is not a partition (M3 below). M2 of
review 2 holds in substance; residues are in m3. B1's fix moves IPSI to the right law, but the
ceiling it declares is exceeded on that law (M4 below).

Claims checked true:
- `option_covered` (`_support.py:1064-1122`) dispatches on the name alone, and `options_covered`
  (`:1126-1151`) needs the same names on fit and row. `RANGE_OPTIONS` (`:1045-1047`) already
  holds `REPEATS` with the at-least, odd reading (`:1108-1109`). So a new name
  `single_split_folds` with its own branch, plus the option on every row of the affected key
  families, can be built as rev 3 says.
- The sequential key's splitting is `("cross_fitted", "repeated")` / `("cross_fitted",)` /
  `("in_sample",)` (`_support.py:2681-2688`), so in-sample sequential rows and fits are separate
  by splitting. That makes "in-sample keys carry no fold option" consistent.
- T03.binary and T04 are `cv_evaluation=True` at `n_folds=2` (`tests/studies/support_cases.py:507-528`).
- Known mechanisms. `LongitudinalData.known_mechanisms` (`longitudinal/data.py:668`) is read by
  `_known_declarations` and `_known_factors` (`longitudinal/estimator.py:1991-2011`). IPSI drops
  the mechanism term at a known tilt node (`longitudinal/ipsi.py:36-41`, `:388`, `:417`).
  `TMLE.fit(treatment_probabilities=...)` reaches `data.with_known_mechanism`
  (`estimators/tmle.py:2451`, `:4066`).
- `make_nonlinear_bounded`'s outcome mean (`datasets/synthetic.py:726-740`) and
  `make_longitudinal`'s Gaussian `L2` (`datasets/longitudinal.py:143-170`, and
  `longitudinal_truth`'s own Gauss-Hermite rule) make the named exact conditionals computable.
- `guide/studies.md` "Design rules" (line 284) holds the booster rule as cited.

## Blockers

None.

## Majors

**M1. The constructed-noise controls set an absolute r, but G-r gates the difference
`r_2 - r_10`. The can-fail control can then sit inside the margin, and the blow-up can-pass
control is close to vacuous.**

Evidence.
- 5.2 controls: "k10 s0 fit plus constructed noise … five pseudo-splits a draw", "noise scaled to
  r = 0.02" (can pass) and "the same at r = 0.06" (can fail G-r).
- The pseudo-k2 arm's within-draw variance is the injected noise, so its `r_2` is 0.02 or 0.06.
  G-r subtracts the real `r_10` (k10 s0 against k10 s1, plan 5.1 item 2). The control's gated
  quantity is therefore `0.06 - r_10`.
- At n = 500, `r_10` is plausibly 0.01 to 0.03 (X165 put the two-fold r near 0.05 at this n).
  At `r_10 = 0.025` the "can fail" control's true difference is 0.035, below the 0.04 margin. It
  passes, so the power-0.90 requirement fails for a reason unrelated to G-r's sensitivity. The
  can-pass control is likewise tested at less than the sizing point of 0.02.
- Blow-up can-pass. The pseudo s0 is k10 s0 plus noise of SD about 0.14 SE, and it is paired
  against k10 s0 itself. A blow-up (|error| > 5 SE) in one is almost always a blow-up in the
  other, so the paired difference is about 0 with almost no discordant pairs. Real k2 s0 and
  k10 s0 come from independent partitions, and their discordance is what the clause's sizing
  must survive. This is review 2's A/A objection again, now for the blow-up clause.

Fix.
- State the controls as differences. Inject noise with per-draw variance
  `(r_10_hat + 0.02) SE^2` and `(r_10_hat + 0.06) SE^2`, where `r_10_hat` is the pilot's
  estimate. Better, inject `(r_10 + delta)` where `r_10` is the control draw's own k10 split
  variance. Then the gated difference is 0.02 or 0.06 by construction.
- For the blow-up can-pass control, use a pair with realistic discordance and a true difference
  of 0: k10 s1 as the pseudo "k2 s0" against k10 s0. That is the same K on independent
  partitions.

**M2. The blow-up clause names no interval method, and at its 0.002 margin it is likely to set R
for the whole study.**

Evidence.
- 5.2: "the 99% upper bound of the difference in blow-up rates is at most 0.002". Each draw's
  paired difference is in {-1, 0, 1} and is mostly 0.
- With no discordant pairs, a Wald bound is 0, so the clause passes by having no information.
- An exact bound needs R of at least about 4.6 / 0.002 = 2,300 to pass even with zero events.
- With a baseline k10 blow-up rate p and independent partitions, about 2pR pairs are
  discordant. The Wald upper bound at a true difference of 0 is then about `2.33 sqrt(2p/R)`.
  At p = 0.001 and R = 2,400 that is 0.0021: the clause fails about half the time with no
  defect. At p = 0.005 it needs R of about 27,000.
- Heavy tails at n = 500 are expected on the adaptive arms and in truncated longitudinal cells.
  The pilot's 300 pairs (5.1 item 4) cannot estimate a rate near 0.001, so rev 4 cannot size
  this clause from the pilot.
- The 0.002 margin is also tighter than G-r's own coverage budget (0.005), and r already
  includes the blow-ups that the robust twin removes.

Fix.
- Name the method: an exact conditional test on the discordant pairs (k2-only among
  discordant, binomial at 1/2), or a Newcombe paired interval.
- Set the margin to 0.005, so it shares G-r's coverage budget. Or bound the ratio of blow-up
  rates when the k10 rate is non-negligible.
- State in the sizing rule the R this clause needs at the pilot's upper confidence limit of p,
  not at its point estimate.
- If that R is beyond budget, make the clause a reported reading backed by the robust twin,
  the same treatment G2 received for the same reason (review 2 M5).

**M3. The outcome rule is not a partition: section 1 and 5.2 disagree, one clause is undefined,
and some arm states have no branch.**

Evidence.
- Section 1 "No defect" is "G0, G-r, G-shift and G1 pass on both arms", and the blow-up clause
  is not among them. 5.2 lists the blow-up clause as its own bullet and makes its failure a
  "K defect". An estimator that fails only the blow-up clause is "no defect" by section 1 and
  "K defect" by 5.2. The same holds for "the robust twin": 5.2 names it separately in the
  outcome bullet, while section 1 leaves it implicit in G-r.
- "G1-relative" (the n-defect branch: "G1 on k2 is read relative to k10") is named in 5.2's
  K-defect trigger but never defined: no statistic, interval or margin.
- An adaptive arm that misses the rate rule "does not decide an outcome" (5, "Rate reading").
  The IPSI correct arm over its ceiling "does not gate" (5 table). Yet every outcome requires
  "both arms". With one arm non-deciding, no branch applies. With M4 below, that is IPSI's
  expected case.

Fix.
- Write one outcome table in section 1, referenced from 5.2. List the gates explicitly (G0,
  G-r, robust twin, blow-up clause or its reported replacement, G-shift, G1) and assign every
  combination.
- Define G1-relative. For example: the 99% bootstrap interval of the paired SE-ratio difference,
  k2 minus k10, lies inside [-0.03, 0.03], with coverage read the same way. Or drop it: with
  G-r and G-shift passing, G1 on k2 adds nothing to the K question in that branch.
- Add the rule for a non-deciding arm. For example, the outcome is decided on the arms that
  decide; the limits name the arm that did not; and an estimator with no deciding arm gets no
  extension and keeps its current rows.

**M4. The IPSI correct arm on the finite-support law exceeds its own 1% empty-cell ceiling. As
declared, IPSI would have no gating correct arm.**

Evidence.
- I computed the share of the node-2 outcome predictions that IPSI reads (each held-out row
  that reaches node 2, predicted at both `A2` arms) that fall in a `[W, A1, L2, A2]` cell empty
  in the training fold. The law is `tests/discrete_law_longitudinal.py`, and the training cells
  are rows with `C2 = 1`.
  - Closed form: 1.82% at 250 training rows and 0.40% at 450.
  - Simulation, 3,000 draws (`.venv`, seed 1): mean 1.79% at 250 rows, with median 1.37%, 90th
    percentile 4.8% and 99th percentile 8.7%. At 450 rows the mean is 0.46%.
- The declared ceiling (at most 1% at 250 rows, "else the arm is reported as not correctly
  specified and does not gate") is therefore exceeded in expectation. The B1 fix fails its own
  test, and IPSI goes to M3's no-branch case.
- The share also differs about fourfold between k2 and k10, the same K-dependent learner effect
  that review 1 B1 and review 2 B1 objected to.

Fix. Pick one and state the computed share in the plan.
- Treat the arm as LTMLE/SDR are treated under review 2 M1: correctly specified (saturated),
  with the fallback declared part of the fewer-training-rows effect and reported per K beside
  r, and no ceiling switch. This is consistent, since LTMLE and SDR use the same law and the
  same `CellMeans`.
- Or keep a ceiling, but on a law whose smallest node-2 training cell is large enough. A
  variant of the same support with `C2` and `G2` tables at 0.5 to 0.75 at most `A2` cells
  would do, with the share recomputed in the plan.
- Either way, define the share exactly: which regressions, which arms, mean over draws or a
  per-draw quantile.

## Minors

**m1. IPSI truth source.** `law.tilt` (`tests/discrete_law_longitudinal.py:529`) is the
observation-weighted law `w dP / E[w]`, not an odds tilt, and `functional` handles regimen
estimands only (`:381-450`). An independent IPSI oracle on this law already exists:
`tests/discrete_law_longitudinal_ipsi.py`, `functional_binary` and `TRUTH`, whose `PLANS` hold
`"double"` (tilt 2.0 at both nodes) and `"natural"` (`:77-88`, `:252-255`). Cite and reuse it.
The proposed sanity check "the natural course δ = 1 reproducing the observed mean" is wrong under
censoring: the natural course intervenes on dropout (`C_t = 1`, module docstring line 20), so it
equals the uncensored g-formula under the observed treatment law, not the observed mean of `Y`.

**m2. Rate rule.**
- The product threshold `n^-1/2 = 0.045` is where the Cauchy-Schwarz remainder bound reaches
  about one SE (`sqrt(500) x 0.045 ≈ 1` with an influence-function SD near 1). It shows
  convergence, not a negligible remainder. Either call the rule what it is, or tighten it to a
  fraction of the SE (for example `product <= 0.2 sigma_hat / sqrt(n)`).
- "The product of the g and Q RMSEs" is ambiguous for the sequential estimators. Declare the sum
  over nodes of the cumulative mechanism error times that node's Q error, and say which
  censoring factor enters.
- The IPSI adaptive arm's exact node-1 conditional under the tilt is not named. Review 2 M2
  asked for "a tilted recursion". It is a Gauss-Hermite integral over `L2` of
  `sum_a2 q(a2 | H2) Q2(a2, H2)`; say so.
- If rev 4 swaps in a stronger library for an off-rate arm, the pilot's dispersion no longer
  describes that arm. Re-pilot the swapped arm, or size it with a stated inflation.

**m3. Key-axis details.**
- The point repeated key is `(scheme, "repeated")` (`_support.py:2196-2198`), not
  `("cross_fitted", "repeated")`. Rev 3 cites `:2683-2686` for "point and sequential". Also, a
  point repeated fit combines by the mean (`estimators/tmle.py:1338`), so the odd clause of
  `REPEATS` (`_support.py:1108-1109`), which exists for the median's central split, has no basis
  there. A point fit with `repeats=4` would read no row. Give point repeated keys an at-least
  reading without the parity clause, or state the parity rule as deliberate.
- The point scheme `fold_targeted` (`targeting_scheme="fold"` with `cv_evaluation=False`,
  `_support.py:2108-2110`) falls under none of rev 3's scope bullets. Say where it goes.
  `evaluation_folds` exact is the conservative choice.
- `evaluation_folds` exact narrows the `cv_evaluation=True` rows measured at 10 folds
  (`support_cases.py:491`, `:602`) to 10-fold fits. That is right, but the enumeration in rev 4
  should list it as a narrowing.

**m4. Robust companion under heterogeneity across draws.** rr_K takes the median over draws of a
per-draw statistic whose distribution depends on m (χ²₁-like for m = 2, concentrated for m = 5).
`c_m` is calibrated with a constant split variance. When that variance differs across draws, as
it does, `c_2` and `c_5` correct differently, so `rr_2 - rr_10` is biased at equal r. Calibrate
`c_m` under the pilot's empirical spread of per-draw variance. Or take the median within a draw
and a trimmed mean across draws, which is linear across draws, and check in the design test that
`rr_2 - rr_10` is about 0 when the arms share a variance distribution.

**m5. Sizing rule edges.**
- "At the pilot's estimate if larger but below 0.04": the R this needs grows without bound as
  the estimate approaches 0.04. Cap the sizing point (for example at 0.03) and report the pass
  probability above it.
- Declare the SE ratio assumed for G0 and G1 in the family product. Use 1, or the pilot's k10
  value if that is the n-defect case.
- Note that the bootstrap bound of a maximum over estimands is biased upward when estimands
  share r. The design test's simulation must include it, not a per-estimand normal formula.

**m6. Fold ordering check.** Its level and test are not declared ("a significant violation"),
and it names only `r_5 > r_2 + 0.02`. The training-size argument is also contradicted by
`r_10 > r_5` or `r_10 > r_2`. Declare a one-sided test per adjacent pair at a stated level, and
the power for each.

**m7. Can-pass control and G-shift.** The can-pass control must pass "G-r, the robust twin and
the blow-up clause". Add G-shift (true shift 0), so that each gate in the family has a declared
pass control.

**m8. Citation path.** The plan writes `tmle.py`. The file is
`src/cleverly/estimators/tmle.py`. `:1225` is the class docstring. The `fit` parameter is at
`:2451`.

## 5.1 buildability

The pilot can be built and run now. The laws, learners (`SplineTransformer`/GLM/booster
pipelines as in `study_super_learner`, `blip_projection.py:527-545`), exact conditionals,
known-mechanism routes and the IPSI oracle (m1) exist at `fbfcb136`. Items 1 to 7 cover what
rev 4 needs for G-r, rr, G-shift, G1 and the controls, with two exceptions:
- the blow-up baseline at the precision M2 needs;
- the IPSI empty-cell share, which this review computes (M4).

Add to item 5 the per-draw IPSI fallback share, as M4 defines it.

## Verdict

revise

## Remediation (plan rev 4)

| finding | adopted | section changed | note |
| --- | --- | --- | --- |
| M1 | yes | 5.2 controls | noise at r_10_hat + delta; blow-up pass control is the A/A pair k10 s1 against k10 s0 |
| M2 | yes | 5.1 item 4, 5.2 blow-up clause | exact conditional test on discordant pairs, margin 0.005; sized at the pilot's 95% upper baseline rate |
| M3 | yes | 1 outcome partition, 5.2 G1-relative | deciding arms defined; partition undetermined / K defect / n defect / no defect; K gates listed; G1-relative defined |
| M4 | yes | 5 table (IPSI) | ceiling dropped; fallback share declared part of the measured effect and reported per K and per draw |
| m1 | yes | 5 table (IPSI) | reuse `tests/discrete_law_longitudinal_ipsi.py`; wrong natural-course check removed |
| m2 | yes | 5 rate reading, IPSI adaptive | B <= 0.2 sigma/sqrt(n); sequential B defined; tilted node-1 conditional named; swapped arms re-piloted |
| m3 | yes | 1 scope bullets | point repeated keys `(scheme, "repeated")` take `mean_repeats` at-least without parity; fold-targeted scheme takes `evaluation_folds` exact; 10-fold `cv_evaluation=True` narrowing listed |
| m4 | yes | 5.1 rr_K | within-draw median, trimmed mean across draws, design-test check |
| m5 | yes | 5.2 sizing | cap 0.03; SE ratio assumed; whole-family simulation incl. bootstrap of the max |
| m6 | yes | 5.2 fold ordering | one-sided test per adjacent pair at 0.01 with stated power |
| m7 | yes | 5.2 controls | G-shift in the can-pass control |
| m8 | yes | 3 | citation path and line |
