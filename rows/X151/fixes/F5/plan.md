# X151-F5 (with F4): fix plan, rev 4.1

Rev 4.1, 2026-12-09, fixes the five minors of `plan-review-1.md` "Confirmation 2" (m1-m5, in
sections 6 and 7) and records what the D3 smoke measured (`fixes/F5/d3/`, at cleverly-tmle
`a8e33bfe`): the D3 costs, the truths by quadrature, and a correction to the rule 3 statement.
Rev 4, 2026-12-09, remediates the confirmation in `plan-review-1.md` (items 1-6; the mapping is in
that file's "Confirmation remediation"). Rev 3 remediated the re-review (items 1-11, "Re-review
remediation"). Rev 2 remediated R1-R9 ("Remediation"). Rev 1 was written at
cleverly-tmle `3c99ab41`. The rev 2 probes ran at `cd198b3d` (branch `claude/project-thread-rnoq4v`,
which carries the F1 `lead` rule, `fixes/F1/plan.md` section 4a, on top of main; `3c99ab41` is its
ancestor). The rev 3 label probe `lab_w3.py` ran at `f0ae0abd` on the same branch; `oc_floor.py`
fits nothing, and neither do the rev 4 probes `oc_floor2.py` and `se_sd_check.py`. Plan only: no
library code has changed.

## 0. Sources and scope

Sources:

- `external-review/library-audit-2026-12-06/findings/X151-F5.md`. This is the release-0.2.11
  blocker: `supported` point intervals under-cover when an arm is row-sparse, clustered or not.
- `external-review/library-audit-2026-12-06/findings/X151-F4.md`. This is the major finding on the
  clustered ATT, which is labelled `experimental`.
- `X151-F14-draft.md` (this directory, new in rev 2): the unclustered ATT, which reads `supported`
  and covers 0.829 (section 1, "The unclustered ATT").
- `fixes/F1/plan.md`, section 4a, with the D2 law and its readings (`fixes/F1/d2/`: `d2.py`,
  `cells.py`, `truths.json`, `result/d2_select-output.txt`).
- The probes in `probes/`, with their outputs in `probes/out/`. Rev 1's used about 4.5 CPU-hours;
  rev 2 added about 0.3 CPU-hours (`uncl_att.py`, `lab01.py`, `timing.py`, and three no-fit
  scripts); rev 3 added `lab_w3.py` (7 CPU-seconds) and `oc_floor.py` (no fits; about 5 minutes
  of simulation at 1000 simulated D3 runs per scenario); rev 4 added `oc_floor2.py` (no fits; about
  4 minutes at 1000 simulated D3 runs per scenario) and `se_sd_check.py` (no fits; it reads the
  per-replicate CSV that `uncl_att.py` writes), and `b2_holm.py` (exact, under a second). All ran with `OMP_NUM_THREADS=1` on
  Python 3.13.

The D2 mix law is 100 clusters of 20 rows, n = 2000, with S1 covariates and a binary outcome. The
propensity is `hi` = 0.9 in `k` clusters and `lo` elsewhere: mix30 is k = 30 and mix6 is k = 6,
both at lo = 0.02. The outcome ignores the cluster, so the arm-mean truths do not depend on `g`:

| truth | value |
| --- | --- |
| ATE = ATT | 0.144608 |
| EY1 | 0.561277 |
| EY0 | 0.416669 |

(The ATT equals the ATE here only because the effect does not vary with the cluster indicator; the
smooth-propensity cells of section 6 need their own ATT truth, computed by Monte Carlo before the
run.)

The probes used scikit-learn `LogisticRegression(C=1)` learners, the same ones D2 uses. The outcome
model adds `PolynomialFeatures`.

Scope:

- In scope: point TMLE arm means (binary and multi-valued treatment), the ATE and its contrasts
  (RR, OR), ATT and ATC, with or without `cluster=`, weighted or not; simultaneous bands that
  contain one of these estimates (R7).
- Out of scope:
  - longitudinal fits, which already raise `SparseInfluenceWarning` and are covered by X146;
  - dose-response, which has its own Kish floor (`dose_response.DEFAULT_SUPPORT_FLOOR = 50`);
  - the cluster-mass rule, which is F1;
  - F3 and F6, including any coverage gap at ample arm support (section 6, rule 5).

## 1. Root cause, with evidence

**Claim.** A first-order (influence-curve) interval is calibrated only when the arm that carries the
inverse-propensity weight has enough *effective rows*. In the mix laws, the treated arm's weight
`1/g` sits on about 28 treated rows in the 70 low clusters (1400 rows at g = 0.02). Three effects
that vanish asymptotically are visible there. The evidence attributes the shortfall to them
jointly; it does not size each one separately.

1. **With the D2 learner, the fitted propensity is shrunk toward the pooled rate in the sparse
   stratum, so `1/g_n²`, which dominates the variance, is underestimated.** This is a property of
   the learner, not of TMLE.
   - With `C=1`, the mean `g_n` on low rows is 0.0238 in-sample and 0.0243 out-of-fold, against an
     observed rate of 0.0196.
   - The ratio of `E[1/g_n²]` to the truth's is 0.77-0.88 at mix30 and 0.79-0.95 at mix6
     (`probes/out/g_probe.txt`).
   - In the decomposition (`f5_decomp.py`, `probes/out/decomp_mix30.txt`, R = 1000), the variant
     that knows `g` (`kg`) lifts the mix30 ATE SE ratio from 0.904 to 1.006, and EY1's from 0.898
     to 1.012.
   - A parsimonious, correctly specified `g` (`gv`) or an unpenalized one (`gu`) removes most of
     the shortfall at a treated count of about 52-55 (`probes/out/cand.txt`, R = 1000): `gv` covers
     0.955 (mix30 ATE) and 0.975 (mix6 ATE), `gu` 0.962 and 0.978, with SE ratios 1.02-1.08. Only
     the mix6 ATT stays short under both (0.934).
2. **A second-order remainder is of comparable size, but it is not separately identified.** At
   mix30, `sd(L)/sd(psi)` is about 0.92 and `sd(rem)/sd(psi)` about 0.39, where L is the oracle
   linear term (`decomp_mix30.txt`). But with known `g` the SE ratio is 1.006 although
   `sd(rem)/sd(psi)` is 0.33: the influence-curve variance overstates `var(L)` by about 8%
   (`sd(L)/√E[varL]` = 0.964), and that offsets the remainder. The probes therefore show that
   mechanisms 1 and 2 together produce the short SE, and that fixing `g` removes it in these laws;
   they do not show that the remainder alone would leave a gap.
3. **The variance estimate is itself noisy.**
   - With the oracle SE, mix30 covers 0.947-0.952, and `psi` is normal (skew within ±0.1). With the
     Platt-calibrated SE, the ratio is about 0.98 but coverage stays at 0.930-0.933, because
     CV(var) is 0.27-0.30 (`probes/out/iso_gap.txt`).
   - Mix30 EY1 with known `g` covers 0.932 at an SE ratio of 1.012 (R = 1000; the 99% half-width at
     R = 1000 is about ±0.02, so this reading alone does not resolve a gap from 0.95).
   - The implied df is 22-27, and a t at that df does not close the gap (0.933-0.937).

**The count tracks the SE ratio.** The arm Kish count, (Σh)²/Σh² over the arm's inverse-propensity
weights h on the fitted, bounded `g_n`, rises with lo, and the SE ratio rises with it. The lo ladder
at k = 30 (`f5_kish.py`, `probes/out/kish.txt`, R = 300 a cell, ATE and EY1):

| lo | arm Kish median (p10) | SE ratio | coverage (99% half-width about ±0.035) |
| --- | --- | --- | --- |
| 0.01 | 38.6 (35.7) | 0.59-0.62 | 0.74-0.77 (truncation regime, below) |
| 0.02 | 57.4 (47.5) | 0.92 | 0.927 |
| 0.03 | 83.6 (68.6) | 0.93 | 0.933-0.950 |
| 0.04 | 109.2 (92.4) | 1.00 | 0.953 |
| 0.05 | 134.7 (115.4) | 0.99 | 0.940-0.947 |

At R = 300 the coverage column does not resolve 0.927 from 0.953; the evidence is the SE-ratio trend
(0.92 → 0.93 → 1.00 → 0.99), which with mechanism 3 implies coverage near 0.93 below a count of
about 85 and near nominal above about 110. The lo = 0.01 rung has a different mechanism: the
default ATE truncation bound, 5/(√n log n) = 0.0147, sits above the true 0.01, and the bound-free
variant `gb` shows the truncation bias. It is evidence for the truncation regime (section 2), not
for the count tracking calibration. Two other readings on the same scale:

- mix6 ATE and EY1: arm Kish 40.
- The good controls (iid_equal100, ct_equal100, iid_giant0.3): arm Kish about 820.

**F4 is the same mechanism, on the ATT's control weights `g/(1−g)`.**

- At mix6, about 12 control rows in the 6 high clusters carry the control-arm weight. The control
  count is 33 on the fitted, bounded `g_n` (`kish.txt`) and 21.7 on the true `g`
  (`probes/out/uncl_att.txt`); the learner shrinks the high-cluster `g`, which evens the weights.
- The residual moment on high-cluster controls is 0.589 of the truth with the library's fit and
  1.146 with known `g`. The ATT SE ratio is 0.736 with the library's fit and 1.015 with known `g`
  (`decomp_mix6.txt`). Known `g` still covers only 0.896.
- Under the lead, the clustered ATT on the ct cells is fine (0.937-0.972, F1 D2). The clustered
  `attc` is cluster mass, and the lead already withholds it (F1).
- The clustered ATT is labelled `experimental` today on every estimand (F4).

**The unclustered ATT (new finding, `X151-F14-draft.md`).** One real unclustered fit per replicate
(no `id`), D2's mix6 law and learners, the library's shown interval, R = 2000, cleverly-tmle
`cd198b3d` (`probes/uncl_att.py`, `probes/out/uncl_att.txt`; about 8 CPU-minutes, timed by the
session, not printed by the script):

| estimand | coverage (99% CP) | SE ratio (99% bootstrap) | label |
| --- | --- | --- | --- |
| ATT | 0.829 (0.806, 0.850) | 0.752 (0.724, 0.785) | `supported` (T02.binary) in 2000 of 2000 |
| ATE | 0.930 (0.915, 0.944) | 0.912 (0.876, 0.953) | `supported` in 2000 of 2000 |
| EY1 | 0.930 (0.914, 0.944) | 0.914 (0.876, 0.953) | `supported` in 2000 of 2000 |
| EY0 | 0.939 (0.924, 0.952) | 0.958 (0.921, 0.998) | `supported` in 2000 of 2000 |

The ATT fails the bar by a wide margin on the `supported` label, which is a blocker by the audit
scale. The unclustered ATE and EY1 also fail it (lower ends 0.915 and 0.914), which confirms F5's
unclustered claim on real unclustered fits. Rev 1's "unclustered" figures (`uncl_cov.py`) were the
clustered fits of `f5_decomp.py` read with a row-level variance; they agree with this run within
Monte Carlo error (ATT 0.820, ATE 0.905, EY0 0.926 at R = 1000), but only this run is an
unclustered fit.

**What the evidence rules out.**

- Truncation is not the main cause at mix30. Removing it (`gb`) leaves mix30 essentially
  unchanged. At mix6 it raises the ATE SE ratio from 0.899 to 0.946, so truncation contributes
  there.
- Cluster correlation is not the cause: the real unclustered mix6 fits above fail as the clustered
  ones do (D2 today's rule, R = 4000: ATE 0.911, EY1 0.912, ATT 0.742).
- The curve's own Kish count does not separate bad cells from good, so it cannot serve as the
  trigger:
  - on cluster sums, ct_equal100 reads 14-20 and is fine, and mix30 lo = 0.05 EY0 reads 15 and is
    fine;
  - on rows, it is noisier and also responds to the outcome residuals (`kish.txt`).

**EY0 at ample support.** D2 at R = 4000 reads mix30 EY0 0.950 (0.940, 0.958) under the lead and
0.940 (0.930, 0.949) under today's rule; its control count is about 535. Rev 1 quoted 0.918 at
R = 300, which D2 supersedes. The remaining risk is the unclustered mix30 EY0 (0.929 at R = 1000 by
the row-variance proxy); the real unclustered mix6 EY0 reads 0.939 (0.924, 0.952) and passes. D3
reads the unclustered mix30 EY0 (section 6, rule 5).

## 2. Theory of the fix

**What is exact, and what is convention.**

- Exact: the influence-curve variance is first-order. The remainder and the error in the variance
  estimate are O(1/n_eff) relative to it, where n_eff is the arm's effective row count. So
  calibration needs n_eff large, and the arm Kish count is the standard plug-in for n_eff under
  inverse-probability weights. This is the same quantity `dose_response` floors at 50 for kernel
  weights.
- Convention: no theorem gives the numeric floor. It is calibrated against measured coverage. The
  SE-ratio trend places it between about 85 and 110 for the D2 laws, the `C=1` learner and the
  default bar. The floor is a provisional 100, set by D3's pre-declared rule (section 6).

**Why a floor although a better learner fixes these laws.** A parsimonious or unpenalized `g`
restores coverage at a count of about 55 here (section 1, mechanism 1). But the library cannot tell
from a fit whether the user's propensity learner is shrunk in the sparse stratum: the shrinkage is
visible only against the truth. The count is computable per fit, and below it the interval's
calibration depends on the learner. The floor therefore withdraws the `supported` claim where that
claim depends on something the library cannot check. D3 calibrates it on the `C=1` learner and
checks it at the selected floor on the default SuperLearner, which can raise it (section 6).

**The fix withdraws a claim; it does not change a number.** Below the floor, an estimate carries a
new shown-interval status, `sparse_arm_plugin` (experimental), on the model of
`low_dose_support_plugin`. `psi`, `se` and `ci` are unchanged. Reasons:

- No correction we measured restores supported-grade coverage below the floor for an unknown
  learner (section 3). Mechanism 3 leaves about 0.93 even at an SE ratio near 1. The shipped
  bootstrap and a Kish-indexed inflation are measured in D3 (section 6) and become the label's
  `alternative` if they reach the bar.
- Above the floor the shipped interval already reads an SE ratio near 1, so a correction would
  only add noise or width there.
- CLAUDE.md asks that an unsupported but well-posed composition be refused explicitly rather than
  answered with a convenient approximation. The label is that refusal at the claim level, with the
  interval still shown, as precedent does.

**The count.**

- An arm mean `E[Y(a)]` reads h = w_i / g_n(a | W_i) over the rows with A = a. Here w is the
  sampling weight (1 if the fit is unweighted), and g_n is the fitted propensity after the bounds
  the fluctuation used.
- The ATE and its RR and OR contrasts read the minimum over the two arms. A multi-valued contrast
  reads the minimum over the arms it involves.
- The ATT reads h = w · g_n/(1 − g_n) over controls, at the ATT bounds. The ATC mirrors it: (1 − g_n)/g_n
  over treated rows.
- The count is row-level and is applied the same way with or without `cluster=`.
- It is deterministic given the fit, so it needs no new randomness and no refit.
- Kish is the provisional statistic. D3 also records the variance-share count (Σh²)²/Σh⁴ and the
  share of bound-binding rows per arm (section 6), and the choice between them is read from data.
  On the smooth family the two disagree in ranking (`probes/out/smooth_counts.txt`: as the spread
  `b` grows, Kish rises from 90 to 187 while the variance-share count falls from 46 to 27), so the
  choice matters and is not assumed.

**The truncation regime.** When truncation binds on a large share of an arm, the true propensity
lies below the bound. The count is then computed on bounded weights and overstates support. lo =
0.01 still reads 38.6, well under the floor, so the floor catches it in the measured laws, and no
fit-level condition demotes it today (`probes/out/lab01.txt`: 20 of 20 fits `supported` with and
without `id`). The smooth family includes cells where the bound binds on 1-8% of treated rows. If
D3 shows a truncation cell above the floor that fails, open question 4 applies.

## 3. Alternatives considered

| alternative | measured | verdict |
| --- | --- | --- |
| Learner choice (parsimonious or unpenalized `g`) | `gv` 0.955 / 0.975, `gu` 0.962 / 0.978 (mix30 / mix6 ATE, count about 52-55, `cand.txt`, R = 1000); the mix6 ATT stays at 0.934 | restores coverage in these laws. Not the fix, because the user's learner is unknown and its shrinkage is not visible per fit; kept as a docs hint |
| Variance-only calibration of `g_n`, in-sample (isotonic, Platt) | mix30 ATE: lib 0.859 / 0.897, iso 0.932 / 0.918, Platt 0.982 / 0.933 (SE ratio / coverage, `iso.txt`, R = 600) | rejected: coverage stays near 0.93 (mechanism 3); Platt inflates SEs 4-12% where nothing is wrong (lo = 0.05: EY0 1.119, ATT 1.129); in-sample calibration overfits cluster-level treatment and **harms** ct cells (ct_equal100 1.03 → 0.93, ct_fewlarge 1.12 → 0.79-0.86) |
| Out-of-fold, cluster-grouped calibration | **not measured** | the ct harm came from in-sample calibration, so this variant may avoid it. Not run, because even a calibration that reaches an SE ratio near 1 leaves mechanism 3 (Platt at 0.98 covers 0.93); listed in the roadmap item |
| Calibrated targeting (refit `g` through Platt, isotonic) | plattT 0.983 / 0.935, `sd(psi)` unchanged; isoT worse | rejected: changes `psi`, gains nothing over variance-only |
| HC3-style leverage inflation | 0.913 at mix30 (`cand.txt`) | rejected: too small, wrong shape |
| Kish-indexed variance inflation, var · (1 + c/count) | **not yet measured**; measured offline in D3 from the stored replicates at no extra fit cost (section 6, item 4) | expected dominated: to reach 0.95 under mechanism 3 it needs SE ratios of about 1.05-1.08 below the floor, and a `c` large enough there inflates above-floor cells too. If D3 shows otherwise it becomes the label's `alternative` in a follow-up |
| Kish or Satterthwaite t df | t at df 22-31 adds under 0.005 (`iso_gap.txt`) | rejected |
| Trigger on the curve's Kish count | ct_equal100 reads 14-20 and is fine (`kish.txt`) | rejected: does not separate |
| Shipped full-refit bootstrap, `TMLE(n_bootstrap=…)` (`estimators/tmle.py:1436`) | **pilot in D3** (section 6, item 3). Today its summary reads `experimental`, and the cross-fitted variant is `CROSS_FITTED_BOOTSTRAP_REASON` (SE ratio 1.17-1.33 on longitudinal fits). On one mix6 draw its ATT sd is 0.11 against an IC SE of 0.077-0.089 (`probes/out/timing.txt`) | it targets `var(psi)` directly, so it can capture mechanisms 1 and 2. The pilot sets the label's `alternative` and `bootstrap_note` (section 4, item 2) |
| Docs only | none | rejected: leaves `supported` on failing intervals, which is the blocker |

## 4. Code changes (cleverly-tmle, on top of the F1 implementation)

The names below are proposals. Read the exact sites at code time. `_support.py` and
`_inference_status.py` change often.

1. `src/cleverly/inference/influence.py`: add `arm_weight_kish(weights, mask) -> float`, the Kish
   count (Σh)²/Σh² over `weights[mask]`. It returns `inf` when the mask is empty and the arm is not
   read. Doctest it next to `kish_count`. If D3 selects the variance-share count, the function
   computes that instead, under a matching name.
2. `src/cleverly/_inference_status.py`:
   - add `ARM_SUPPORT_FLOOR: Final[float]`, provisionally `100.0` and set by D3;
   - add `"sparse_arm_plugin"` to the status literal and to `STATUS_RECORDS`, with a
     `StatusRecord` modelled on `low_dose_support_plugin` (around line 1477): `plain_reason`,
     `reason`, `assessment_note`, `diagnostic_noun`, `reopened_by` set to the new roadmap item,
     `interval="shown"`, and `shown_reason`;
   - `alternative` and `bootstrap_note` come from the D3 bootstrap pilot (section 6, item 3):
     - if a bootstrap variant reaches the bar below the floor in the pilot **and** a registered row
       covers it (the registered study's bootstrap block, section 7), `alternative` names that
       call (for example `TMLE(cross_fit=False, n_bootstrap=…)`) and `bootstrap_note` states its
       measured coverage;
     - otherwise `alternative=NO_ALTERNATIVE`, and `bootstrap_note` states the measured reason
       (its coverage and SE ratio in the pilot cells);
   - the reason names the arm and its count, for example "the treated arm's inverse-propensity
     weight sits on about 41 effective rows (floor 100)".
3. The per-estimate stamp path in `_support.py` (near `support_for`, around line 3080) and the
   per-estimate floors in `_inference_status.py` (around lines 737-830). Precedence, one test per
   pair (section 5, test 9):

   | the estimate also has | result | why |
   | --- | --- | --- |
   | `withheld` (F1 lead: arm cluster count under the withheld floor; boundary; refusal) | `withheld` | no interval is shown, so no shown status applies |
   | a fit-level `experimental` condition (truncation, score condition, nuisance floor) | that condition | it is the existing, broader demotion; the summary also names the arm count |
   | `few_cluster_plugin` (F1 cluster floors) | `few_cluster_plugin` | both are shown-experimental; the cluster status is stamped first, and the summary names the arm count as a second reason |
   | grid `experimental` (no registered row, for example the clustered ATT, F4) | grid `experimental` | the label is already withdrawn; no count is needed for the claim |
   | `supported` | `sparse_arm_plugin` | the new rule |

4. `src/cleverly/estimators/tmle.py`, around lines 1085-1145, where `with_score_condition` and
   `stamp_inference` run: compute the arm counts from the fitted `g_n` after the bounds, and from
   the weights. Pass them to the stamp.
   - The ATE path and the ATT path use their own bounds.
   - Multi-valued treatment reads each arm's column.
   - Estimators (decision, replacing rev 1's "check at code time"): every estimator whose point
     arm mean, ATE, RR, OR, ATT or ATC curve carries an inverse-propensity weight takes the label,
     because the label only withdraws a claim. That is `TMLE` with every `method=` (including the
     one-step and AIPW paths and C-TMLE), `DRTMLE` and `AdaptiveIPTW` (both subclass `TMLE` and
     stamp through `stamp_inference`), and two-phase fits (the phase-two weight multiplies h). An
     estimator whose estimate reads `supported` on such a curve but does not expose `g_n` to the
     stamp is not left `supported`: it takes `sparse_arm_plugin` with the reason "the arm count is
     not available for this estimator", which is an explicit refusal of the claim. `AdaptiveTMLE`
     and `EPEstimator` are classified at code time into one of those two branches, and each
     estimator gets a test (section 5, test 10).
5. **Simultaneous bands (R7).** A band (`simultaneous=None` builds one wherever it is defined)
   that contains an estimate under the floor takes `sparse_arm_plugin` too, because the multiplier
   band reads the same influence curves. The band's numbers do not change.
6. Assessment and summary: `assessment.py` lists below-floor estimates the way it lists
   `low_dose_support_plugin` pairs (around line 5271). The summary names the arm and its count.
7. Do not add a new warning class (open question 2).

Every change is a label change. A/B replay (`tests.canonical.replay_committed`) must show `psi`,
`se`, `ci` and every band bit-identical on every committed artifact and list the status changes,
bands included, which is the review evidence.

## 5. Tests

Fast suite:

1. `arm_weight_kish` exact values on hand-built vectors. 28 treated rows at g = 0.02 and 540 at
   g = 0.9 give a treated count well under 100. The controls give a count over 100. Assert the exact
   floats, and the empty mask.
2. **Nonzero witness: ATT weight mutation.** On a hand-built vector the ATT control count under
   g/(1−g) differs from the count under 1/(1−g). The test asserts the g/(1−g) value, so a code path
   that reads the wrong weight fails.
3. **Integration witness.** A fit with known `treatment_probabilities` on a small mix-like frame:
   - EY1 and the ATE read `sparse_arm_plugin`, and EY0 stays `supported`;
   - with the floor patched to 0, every status reverts and `psi`/`se`/`ci` are identical;
   - the wrong-arm mutation (reading the controls for EY1) is caught because EY1 must be the one
     labelled.
4. A weighted twin: with w = 1/g on the sparse arm, the count reads the product w/g, asserted on
   exact values. A second witness asserts the count changes when the weights are dropped
   (the ignore-weights mutation).
5. **Bounded-`g` witness.** A frame whose fitted `g_n` binds the bound on the sparse arm: the count
   asserted equals the count on the bounded values, and differs from the count on the unbounded
   values (the unbounded-`g` mutation).
6. Clustered and unclustered twins give the same label for the same weights (row-level count).
7. `ARM_SUPPORT_FLOOR` is pinned to the registered declaration's floor, as X95 pins the dose floor.
8. The `STATUS_RECORDS` registry tests, the plain-reason text test, and the docs-reference tests
   pick up the new status, with its `alternative` and `bootstrap_note`.
9. Precedence: one test per row of the table in section 4, item 3.
10. One test per estimator class in section 4, item 4: a below-floor fit reads `sparse_arm_plugin`
    (or, for a class whose estimate is already not `supported`, asserts it is not `supported`).
11. **Band witness.** A fit with `simultaneous=None` and a below-floor ATE: the band reads
    `sparse_arm_plugin`; with the floor patched to 0 it reverts and the band's numbers are
    identical.
12. A/B replay listing the label changes, bands included, in the PR body.

## 6. Development study D3 (selects the floor)

D3 is unregistered, like D2. It is a reading run whose rule is written before it runs. It stores,
per replicate and estimand: `psi`, `se`, `ci`, label, and, per arm, the Kish count, the
variance-share count and the share of rows at the bound, each on the fitted bounded `g_n`, plus the
true-`g` counts. That makes the mutation readings and the Kish-indexed inflation computable
offline.

**1. Cells, `LogisticRegression(C=1)` learners, n = 2000, the library's default bounds, R = 2000
a cell.** "No id" cells are real unclustered fits (no `id=`), not clustered fits read with a row
variance. The weighted and 3-arm cells are fitted with `cross_fit=False`, the configuration T06 and
T08 register; with the default cross-fitted `TMLE()` every estimand of both reads `experimental`
with no grid row, so their label checks would have nothing to measure (`probes/lab_w3.py`,
`probes/out/lab_w3.txt`, 10 seeds a cell at `f0ae0abd`: in-sample, the weighted cell reads
`supported` T06 on ate, ey0, ey1, rr and or, and the 3-arm cell reads `supported` T08 on every
arm mean and contrast). Every other cell uses the default cross-fitted fit, as D2 does.

| family | cells | estimands read | count medians (fitted `g` for the ladder, true `g` otherwise; `probes/out/oc_floor.txt` part A) |
| --- | --- | --- | --- |
| k = 30 ladder, hi 0.9 | lo ∈ {0.01, 0.02, 0.03, 0.04, 0.05, 0.07, 0.10, 0.12} × {id, no id} | ATE, EY1, EY0; ATT no id only | treated 39, 57, 84, 109, 135, about 187, about 263, about 313 (p10 of the last two 251 and 299, rescaled from the true-`g` counts by the lo = 0.05 fitted ratio; `oc_floor2.txt` part A); ATT control 65-103 |
| mix6 | k = 6, lo 0.02 × {id, no id} | with id the ATE only (under the F1 lead its EY1 and EY0 are `withheld`, and the clustered ATT is F4); no id: ATE, EY1, EY0, ATT | treated 42; ATT control 22 (true), 33 (fitted) |
| ATT ladder, lo 0.02 | k = 30, hi ∈ {0.85, 0.8, 0.7} × {id, no id}; k = 30, hi 0.6, no id; k = 15, hi 0.8, no id | ATE, EY1, EY0; ATT no id only | ATT control 100, 134, 205; 278 (p10 262); 78 |
| smooth propensity (R5) | logit g = logit(g_min) + b · Φ(w0), no clusters: (g_min, b) ∈ {(0.01, 2), (0.01, 4), (0.02, 2), (0.02, 3), (0.02, 4), (0.03, 3), (0.04, 4)} | ATE, EY1, EY0, ATT | treated 48, 86, 90, 122, 155, 179, 291 (p10 of the last 271); bound share of treated rows 0.08, 0.01, 0, 0, 0, 0 (`probes/out/smooth_counts.txt`) |
| smooth, ATT mirror | logit g = logit(1 − g_min) − b · Φ(w0) with (g_min, b) ∈ {(0.01, 3), (0.02, 2), (0.02, 3), (0.03, 3)} | ATE, EY1, EY0, ATT | ATT control 63, 87, 110, 154; the control arm also bounds the ATE and EY0 here (67, 90, 122, 179) |
| weighted (R8.1) | mix30 law at lo 0.05, no id; sampling weight w = exp(0.5 z) × (1.5 in the 70 low clusters, 1 in the 30 high ones), z ~ N(0, 1) iid, normalized to mean 1; `cross_fit=False`; estimands ey0, ey1, ate (no ATT, which T06 does not cover) | ATE, EY1, EY0 | treated count on w/g 90.5 (p10 79.7, p90 100.8); on 1/g alone 139.4 (131.0, 148.9) |
| weighted, high (confirmation item 2) | the same law and weights at lo 0.16; `cross_fit=False` | ATE, EY1, EY0 | treated count on w/g 280.5 (p10 261.9) |
| 3-arm (R8.1) | arm 2 at probability 0.03 in the 70 low clusters and 0.2 in the 30 high ones, arms 0 and 1 split the rest equally; Y ~ Bernoulli(expit(q(min(A, 1), W) + 0.3 · [A = 2])) with D2's q; no id; `cross_fit=False` | every arm mean and contrast against arm 0 | arm 2: 80.4 (72.0, 89.6); arms 0 and 1 about 911 |
| 3-arm, high (confirmation item 2) | the same law with arm 2 at 0.12 in the low clusters; `cross_fit=False` | every arm mean and contrast against arm 0 | arm 2: 272.6 (p10 253.5); arms 0 and 1 about 854 |
| controls | iid_equal100, ct_equal100 | all | about 820 for iid_equal100; for ct_equal100 (fitted without `id`) ATE 714, ATT 534, EY0 and EY1 808, with ATT p1 169 (`d3/smoke.md`, 500 replicates) |

The smooth family keeps g ≥ g_min, so the true propensity stays at or above the truncation bound
except in the g_min = 0.01 cells, which are the smooth truncation cells. An unbounded logistic tail
(logit g = a + b·w0) was rejected as a family: it puts 20-80% of rows under the bound
(`att_counts.txt`), which tests truncation rather than sparse support. If the ATT truth of a
smooth or mirror cell is not available in closed form, it is computed before the run. D3 computes
every truth by Gauss-Hermite quadrature (`d3/d3laws.py`), which agrees with D2's Monte Carlo truths
to 3e-5.

The higher rungs (lo 0.10 and 0.12, hi 0.6, smooth (0.04, 4), the high weighted and 3-arm cells) are
there so that the registered calibration selection, κ p10 ≥ 1.5F, has a D3 reading in every family
at every regular candidate (confirmation item 2). `oc_floor2.txt` part A2 lists the cells that
meet it: at F = 150 these are k = 30 lo 0.10 and 0.12 (ATE, EY1), smooth (0.04, 4), ATT ladder
hi 0.6 (ATT), the high weighted cell and the high 3-arm cell. No D3 cell meets it at F = 200 or 300
(rule 6).

That is 43 cells: about 86,000 fits at 0.57 s, **about 13.6 CPU-hours** (11.1 for the rev 3 cells
and 2.5 for the eight new ones; the in-sample weighted and 3-arm fits cost less). Measured in the D3
smoke at `a8e33bfe`: 0.24 s a cross-fitted fit and 0.16 s in-sample, so **5.6 CPU-hours**
(`d3/smoke.md`).

**2. Default SuperLearner (R3): a failure detector at the selected floor.** One default `TMLE()`
fit at n = 2000 takes about 150 s on one core (`probes/out/timing.txt`: 143.7 s and 153.1 s). The
block runs after F_C1 is known (item 5) and cannot place a floor by itself; it can only raise it.
The count read is the SuperLearner-fitted, bounded `g_n` throughout.

- **Count pre-pilot.** 10 SuperLearner fits on each of k = 30, lo ∈ {0.03, 0.04, 0.05, 0.07}, no
  id (40 fits, about 1.7 CPU-hours), read only for the SuperLearner-fitted treated count, whose
  medians differ from the `C=1` ones.
- **Detector cell.** The k = 30, no-id cell whose SuperLearner-fitted median count is nearest
  1.1 × F_C1 (within about 1.0-1.2 × F_C1; lo is interpolated between rungs if no rung falls in
  that range), at R = 600: 600 fits, **about 25 CPU-hours**. The detector reads only the
  replicates the shipped rule would label `supported`, those whose SuperLearner-fitted count is
  at least F_C1, because that is the claim it checks. At a median of 1.1F that is 83-94% of the
  600 for a log-count sd of 0.10-0.06 (the `C=1` ladder's is about 0.05), so n is about 500-570.
  Raise F one candidate step if the ATE's or EY1's 99% Clopper-Pearson upper end is below 0.95,
  or its SE ratio's 99% upper end (the bootstrap SE with a normal reference, as rule 1) is below
  0.96. Power at n = 510, the low end (`oc_floor2.txt` part C3): a true coverage of 0.95 is
  flagged with probability 0.004, 0.94 with 0.053, 0.93 with 0.25, 0.92 with 0.58, and 0.90 with
  0.96; the SE-ratio test flags a true ratio of 1.0 with probability 0.0001, 0.92 with 0.085, 0.90
  with 0.22 and 0.88 with 0.43 (at n = 580: 0.0046, 0.068, 0.31, 0.67, 0.98 and 0.0001, 0.098,
  0.26, 0.50). The family false-flag rate over its four tests (ATE and EY1, coverage and SE ratio)
  at a true 0.95 and 1.00 is 0.007-0.009 by the union bound, and lower under the positive
  dependence between the ATE and EY1; the bootstrap-SE SE-ratio test keeps its false flag at or
  below 0.0003 with t(5) estimates. It detects a clear failure at the floor; it does not certify a
  shortfall of 0.01-0.02 absent, and the registered SuperLearner row (section 7) is the claim.
- **mix6, no id, R = 300, report-only** (**about 12.5 CPU-hours**): does the failure exist under
  the defaults at all? Coverage, SE ratio and the SuperLearner-fitted counts are reported; no
  rule reads them.
- The block costs **about 39 CPU-hours**. This budget is decision E2.

**3. Bootstrap pilot (R2).** `TMLE(n_bootstrap=200)`, in-sample (`cross_fit=False`) and
cross-fitted, D2 learners, R = 600 a cell, on k = 30 lo 0.02 with `id`, k = 30 lo 0.02 without
`id`, and mix6 without `id` (mix6 with `id` is dropped: its EY1 and ATT are `withheld` under the
lead and its ATT is F4). Read the ATE and EY1 on all three cells (1800 replicates pooled) and the
ATT on the two no-id cells (1200), under the bootstrap SD with a normal reference and the
percentile interval. Measured per-replicate cost (`timing.txt`): about 0.027 s a bootstrap refit
in-sample and 0.14 s cross-fitted, so a cell costs 600 × (0.2 + 200 × 0.027) s ≈ 0.93 CPU-hours
in-sample and 600 × (0.57 + 200 × 0.14) s ≈ 4.8 CPU-hours cross-fitted: **about 17 CPU-hours** for
the pilot (2.8 in-sample, 14.3 cross-fitted). Outcome, per variant (one SE construction and one
interval):

- the variant qualifies if, for each of the ATE, EY1 and ATT, the readings pooled over the cells
  have a 99% Clopper-Pearson lower end of at least 0.92 and a point coverage of at least 0.935,
  and no SE ratio's 99% bootstrap upper end is below 0.96. The SE-ratio check is a one-sided
  failure test, so a conservative variant (the cross-fitted bootstrap reads 1.17-1.33 elsewhere)
  is accepted, and its mean interval width relative to the shipped interval is reported with it;
- pass probability (`oc_floor.py` part C, exact binomial): a variant at a true 0.95 passes the
  coverage gate with probability 0.995 on 1800 replicates and 0.948 on 1200, and all three
  estimands together with probability 0.94 (at R = 400 a cell it would be 0.69); at a true 0.945
  the 1800-replicate gate passes with 0.943. The SE-ratio test flags a true ratio of 1.0 with
  probability under 0.0001 and a true 0.95 with 0.017-0.022. (The re-review's "lower end
  ≥ 0.96" would pass a true ratio of 1.0 with probability only 0.23 at 1200 and 0.38 at 1800,
  so rev 3 uses the failure test.);
- a qualifying variant goes into the registered study's bootstrap block (section 7), and the
  label's `alternative` names it once that block passes;
- otherwise `bootstrap_note` records the pilot's measured coverage and SE ratio, and
  `alternative=NO_ALTERNATIVE`.

**4. Offline readings (no fits).** From the stored replicates: the Kish-indexed inflation
var · (1 + c/count), with `c` fitted on half the cells and read on the other half (it becomes a
candidate only if it reaches the bar below the floor while every above-floor cell stays within an
SE ratio of 1.04); the variance-share count and the bound share against coverage (open question 4
and the statistic choice); and the mutation counts of section 7.

**D3 cost: about 31 CPU-hours without the SuperLearner block (13.6 + 17), about 70 with it.** These
were upper bounds. Measured (`d3/smoke.md`): **22.4 CPU-hours** for phase A (5.6 `C=1` + 16.9
bootstrap), 14.6 for the SuperLearner pre-pilot and mix6, and 25.8 for the detector: **62.8 with the
block**. The declaration, code and runner brief are in `d3/` (`d3/declaration.md`).

**5. Floor rule, written before the run (R1).** For each estimand e, its bounding count κ is the
treated count for EY1, the control count 1/(1 − g) for EY0, the ATT control count g/(1 − g) for
the ATT, the mirror for the ATC, and, for the ATE, RR and OR (and each multi-valued contrast), the
minimum over the arms involved: the treated arm in the ladder, mix, ATT-ladder, smooth and
weighted cells, the control arm in the smooth ATT mirrors, and arm 2 for the 3-arm contrast 2 v 0.
For a candidate F, a replicate is *labelled supported* when κ ≥ F. Estimands fall in three groups
for the pooled bar: contrasts (ATE and the 3-arm contrasts), arm means (EY1, EY0, EY[a]) and the
ATT.

- **Routed set, fixed now (rule 5, R1).** A cell-estimand is routed out of the selection when the
  first percentile of its κ, by the pre-run Monte Carlo of `oc_floor.py` part A, is at least 450
  (3 × 150, the largest regular candidate). The set does not depend on F, so the rule 6 extensions
  read the same gated set. On one basis (rev 4.1, confirmation 2 m3): the 43 cells have 158
  cell-estimands; 59 are routed, 51 by this rule and the 8 of the two controls; 99 are gated
  (`d3/routed.json`). The 51 (`oc_floor2.txt` part A, which leaves out the controls and so counts
  150 cell-estimands over 41 cells) are: every EY0
  except in the smooth ATT mirrors; EY1 of the mirrors; the ATT of the seven smooth (non-mirror)
  cells; the EY0 of both weighted cells; and the EY[0], EY[1] and contrast 1 v 0 of both 3-arm
  cells. The controls iid_equal100 and
  ct_equal100 are routed on every estimand. Their coverage is reported. A shortfall there is F6 or
  F3 territory, not F5. If the unclustered mix30 EY0, or any other routed reading, fails the bar at
  R ≥ 2000 (99% lower end under 0.92), it is filed as a separate finding before registration.
  ct_equal100 (EY0 0.941, ATT 0.937-0.938 at R = 4000 in D2) cannot block any floor.
- **Bins.** Each gated cell-estimand is read, never pooled across cells for the failure tests, in
  the count bins [F, 1.5F), [1.5F, 2.25F), and so on up to the largest count seen.
- **Rule 1 (failure tests, R1, re-review item 1).** Every bin with at least 200 replicates, in
  every gated cell-estimand, gives two one-sided p-values against calibration: coverage,
  P(X ≤ x) under Binomial(n, 0.95); and the SE ratio r̂ = mean(se)/sd(psi), Φ((r̂ − 0.96) / ŝ),
  where ŝ is the bootstrap sd of r̂ over the bin's replicates (2000 resamples, seeded per bin)
  (confirmation item 4). The bootstrap SE takes the place of rev 3's fixed sd of 0.75/√n, so the
  test does not depend on the tails of `psi` or the spread of `se` in a sparse bin. A percentile
  bootstrap p-value is not used, because the Holm thresholds reach 0.01/238 = 4 × 10⁻⁵, which
  2000 resamples cannot resolve. Holm's procedure at family-wise level 0.01 runs over every
  p-value of the candidate (m = 238 tests at F = 60, 106 at F = 100, 54 at F = 150 under the
  pre-run count spreads, `oc_floor2.txt` part B). The candidate fails if Holm rejects any test, that is,
  if the smallest p-value is below 0.01/m. A failure is therefore evidence that some bin above F
  is below 0.95, not a noisy point under a margin.
- **Rule 2 (the positive claim at the boundary).** For each group, the boundary bins [F, 1.5F) are
  pooled over the gated cell-estimands of that group. A group with at least 400 pooled replicates
  must read a 99% Clopper-Pearson lower end of at least 0.92 and a point coverage of at least
  0.935. A group with fewer than 400, or with none, is unresolved at that candidate; if the
  selected candidate has an unresolved group, the plan returns to review. With the rev 4 rungs
  every group pools at least 3256 replicates at every candidate up to F = 200. At F = 300 the ATT
  group pools about 80 (only the upper tail of the hi 0.6 cell), so F = 300 measures nothing for
  the ATT and is unresolved with certainty (`oc_floor2.txt` part B: unresolved 0.95-0.999). The
  rev 3 simulation counted F = 300 as a pass because it did not implement this branch; that
  figure is withdrawn.
- **Rule 3 (controls).** iid_equal100 and ct_equal100 read κ ≥ F in at least 0.99 of replicates on
  every estimand. (Rev 4 said their counts are about 820, so this holds for every candidate. That
  holds for iid_equal100 only. ct_equal100 is fitted without `id`, so its cluster-level treatment
  becomes a spread in the fitted g. In the D3 smoke, 500 replicates, its ATT share with κ ≥ F is
  1.000, 1.000, 0.998, 0.996, 0.992, 0.972 and 0.902 at F = 60, 80, 100, 120, 150, 200 and 300, and
  its ATE share 0.990 at 200 and 0.970 at 300 (`d3/smoke.md`). Rule 3 therefore holds with margin
  at F ≤ 120, sits near its bar at 150, and is expected to fail at 200 and 300. The rule is
  unchanged. A failure at 150 is a real reading.)
- **Selection.** F_C1 is the smallest candidate in {60, 80, 100, 120, 150} that passes rules 1-3
  on the `C=1` cells. The shipped floor is F_C1, raised one step for each SuperLearner detector
  flag (item 2; the detector is re-run at the raised floor only if decision E2 funds it).
- **Rule 6 (no floor passes).** If no candidate passes, the candidates extend to 200 and 300 and the
  rule is re-read on the same replicates with the same routed set. If none of those passes either,
  or the passing one has an unresolved group, D3 stops and the plan returns to review: the label
  would withdraw `supported` from fits that pass, or a different statistic (the variance-share
  count) or a correction is needed. No floor is shipped in that case. **In practice rule 6 is a
  return to review with new cells (confirmation item 5).** F = 300 is always unresolved (rule 2).
  F = 200 can pass in D3, but no D3 cell has κ p10 ≥ 300 (`oc_floor2.txt` part A2), so the
  registered study has no calibration cell at F = 200; the plan returns to review to add rungs
  before it declares the study.

**Operating characteristics (`probes/oc_floor2.py`, `probes/out/oc_floor2.txt` part B, 1000
simulated D3 runs per scenario on the pre-run count spreads, rev 4 rule with the bootstrap SE and
the unresolved branch; coverage indicators independent given κ, which understates the dependence
between a cell's ATE and EY1 and so gives a lower bound on the pass probability). These replace
rev 3's `oc_floor.txt` figures.**

| scenario (every gated bin) | pass probability of each candidate F |
| --- | --- |
| coverage 0.95, SE ratio 1.00 | 0.996, 0.999, 0.997, 0.998, 0.995 at F = 60, 80, 100, 120, 150; 0.996 at 200; F = 300 unresolved with 0.999 |
| coverage 0.945, SE ratio 0.98 | 0.89, 0.90, 0.87, 0.91, 0.86 at F = 60-150; 0.92 at 200; F = 300 unresolved with 0.95 |

The re-review asked for at least 0.9 at a true 0.95; the rule gives at least 0.995 for every regular
candidate and for 200, and about 0.86-0.91 at 0.945. Selection under a ramp (coverage 0.93 and SE
ratio 0.92 below a count c0, rising linearly to calibration at c1):

| ramp | selected F_C1 |
| --- | --- |
| 0.93 below 85, 0.95 at 110 | 100 with probability 0.938, 80 with 0.059, 120 with 0.003 |
| 0.93 below 120, 0.95 at 150 | 120 with 0.637, 150 with 0.362 |
| 0.93 below 85, 0.945 and SE ratio 0.98 at 110 | 100 with 0.855, 120 with 0.071, 80 with 0.026, 200 with 0.017, 150 with 0.012; review (rule 6 at 300) 0.012, none 0.007 |
| 0.93 below 150, 0.95 at 200 | 150 with 0.553, 200 with 0.444; review or none 0.003 |

**False fail at a calibrated floor (confirmation item 4, part B3).** Every bin at 0.95 and SE
ratio 1.00; the whole rule (rules 1 and 2) under three laws for `psi`:

| `psi` law | rev 3 fixed-spread test, F = 60-150 | rev 4 bootstrap-SE test, F = 60-150 |
| --- | --- | --- |
| normal | 0.005-0.007 | 0.005-0.007 |
| t(7.5) (sd of r̂ about 1.3 × the normal one) | 0.006-0.022 | 0.004-0.007 |
| t(5) | 0.088-0.320 | 0.003-0.011 |

The fixed-spread test of rev 3 false-fails a calibrated floor with probability up to 0.32 when
`psi` has t(5) tails; the bootstrap-SE test stays at its nominal level. The probe uses the
influence-function SE of r̂ in place of 2000 resamples per bin; part C4 checks it against a real
bootstrap (B = 2000): the ratio is 0.984-1.000 on average (0.94-1.05 per bin) at n = 200 and 1000.
On the real unclustered mix6 replicates (`probes/se_sd_check.py`, R = 2000) the bootstrap sd of r̂
times √n is 0.679 for the ATE (r̂ 0.906), 0.564 for the ATT (0.739), 0.679 for EY0 (0.957) and
0.679 for EY1 (0.908), with excess kurtosis near 0, so rev 3's constant was about right there; the
bootstrap SE protects the cells where it is not.

Detection of a single failing bin under Holm (`probes/b2_holm.py`, exact binomial): with m = 106
tests (F = 100), a bin of 400 at a true 0.92 is detected with probability 0.117 and at 0.90 with
0.591; a bin of 1000 at 0.92 with 0.563 and at 0.90 with 0.990; a bin of 2000 at 0.92 with 0.964
(at m = 238: 0.087, 0.524, 0.517, 0.987, 0.948). A small bin far above F can therefore miss a 0.92
by itself; the pooled boundary bar of rule 2 and the registered calibration rows at R = 4000
(section 7) are what certify the region above F. A false fail costs `supported` coverage, not
safety, and the per-bin readings are reported so a reviewer can see it.

**6. Confirmations.** D3 re-reads the unclustered mix6 ATT (`probes/out/uncl_att.txt`, 0.829 at
R = 2000) and the unclustered mix30 EY0. The ATT finding does not wait for D3 (section 9, open
question 5).

## 7. Registered study `sparse-arm-support`

Declared after D3 fixes the floor F. Safety and boundary cells are chosen from D3's count
distributions, not from lo. Every coverage row runs at R ≥ 2000, because the registered bar (99%
Clopper-Pearson lower end at least 0.92) passes a true 0.95 with probability 0.889 at R = 1000 and
0.998 at R = 2000 (`oc_floor.txt` part C). Boundary rows are sized in supported replicates, not in R
(confirmation item 1). Estimands per cell are listed only where their κ p10 in
D3 is at least 1.5F (calibration) or matches the block's selection rule; the weighted and 3-arm
cells use `cross_fit=False` (section 6, item 1).

| block | cells | R | readings |
| --- | --- | --- | --- |
| calibration, above the floor | k = 30 at the two lo with the smallest D3 treated-count p10 of at least 1.5F (lo 0.07 and 0.10 at F = 100; 0.10 and 0.12 at F = 120 and 150), × {id, no id}, reading the ATE and EY1, and the ATT of the no-id cell where its control p10 is at least 1.5F (lo 0.12 at F = 60 only); the smooth cell with the smallest treated p10 of at least 1.5F (S(0.03, 3) at F = 100, S(0.04, 4) at 120 and 150; ATE, EY1); the ATT-ladder cell with the smallest control p10 of at least 1.5F, no id (hi 0.7 at F = 100 and 120, hi 0.6 at 150; ATT); the high weighted cell W(0.16) (ATE, EY1; `cross_fit=False`) and the high 3-arm cell A3(0.12) (EY[2] and contrast 2 v 0; `cross_fit=False`); iid_equal100 (all). `oc_floor2.txt` part A2 lists the qualifying cells at each candidate; every group (contrast, arm mean, ATT) and the weighted and 3-arm families have one at every regular candidate, and none has one at F = 200 or 300 (rule 6) | 4000 | coverage and SE ratio. EY0 is gated only in the cells where D3 reads it passing (99% lower end at least 0.92 on its routed reading); elsewhere it is report-only, with the F6/F3 pointer |
| boundary | per family, the smallest-median cell whose D3 supported share (κ ≥ F) is at least 0.5: the k = 30 ladder × {id, no id}, the smooth family, and the ATT ladder or mirror; four rows. At F = 100: L(0.04) (share 0.95), S(0.02, 3) (0.99) and ATT30 hi 0.85 (0.54) (`oc_floor2.txt` part A3) | 8000 / share, in steps of 400 (8800, 8800, 8400, 15,200 at F = 100) | coverage over the supported replicates, about 8000 a row |
| below the floor (safety) | cells where D3's 99% Clopper-Pearson lower end of the share with κ < F is at least 0.993 (at least 1996 of 2000 replicates); the candidates are lo = 0.01 (truncation), mix6, the smooth g_min 0.01 cells, the mirror (0.01, 3), and lo = 0.02, each × {id, no id} where clustered; with id, mix6 reads only the ATE | 2000 | share not `supported` (`sparse_arm_plugin` or any status of higher precedence, section 4 item 3) at least 0.99; the split by status is reported |
| ATT controls | k = 6 no id (control count about 22-33); k = 30, hi 0.9, lo 0.02, no id (about 65) | 2000 | the ATT's share not `supported`, gated as the safety block where D3's selection rule admits the cell, else reported; coverage over supported replicates only if their share is at least 0.5 |
| weighted and 3-arm | D3's lo 0.05 weighted and 3-arm cells (`cross_fit=False`; no ATT on the weighted cell) | 2000 | declared only at a floor where a selection rule admits them: share not `supported` where D3 selects them as safety, coverage where their κ p10 is at least 1.5F (the high cells are in the calibration block). At F ≤ 100 they meet neither rule and are not declared (about 0.6 CPU-hours saved; confirmation 2 m4) |
| control 4 | the mix30 lo 0.05 weighted cell under the control 4 weight law (σ 0.7, low-cluster factor 3.0, below), `cross_fit=False`, no ATT | 2000 | control 4 only |
| scale | n = 8000: 400 clusters of 20, hi 0.9 in 120 of them. One lo whose median treated count is near 2F, × {id, no id} (calibration readings); and lo = 0.0065 (median count about 74), no id, as a safety cell if it meets the safety selection at F (it does for F ≥ 100 if its spread scales as at n = 2000). lo stays above the bound 5/(√n log n) = 0.0062; a count of 100 needs lo ≈ 0.0088, and the exact lo is set by Monte Carlo before the run | 2000 | as calibration and safety |
| bootstrap (only if the D3 pilot qualifies a variant) | the pilot variant on k = 30 lo 0.02 and mix6, both no id | 2000 | coverage and SE ratio under the variant |
| default learner | SuperLearner on one calibration cell, no id (decision E2) | 2000 | coverage and SE ratio |
| controls | ct_equal100 | 2000 | supported share at least 0.99, coverage |

**Criteria and pass probabilities (`oc_floor.txt` part C, exact binomial unless stated).**

- Coverage bar, every coverage row: 99% Clopper-Pearson lower end at least 0.92. Pass probability
  at R = 2000: 0.998 at a true 0.95, 0.970 at 0.945, 0.815 at 0.94. At R = 4000: 1.000, 0.9999,
  0.992, and 0.855 at 0.935.
- SE-ratio criterion, calibration rows: the 99% bootstrap lower end of mean(se)/sd(psi) is at
  least 0.92. It is one-sided, because a conservative cell is not a failure (D2's ct_equal100
  reads 1.036-1.054); the interval's width is reported. At R = 4000 (normal model, sd 0.75/√R) it
  passes a true ratio of 1.0 with probability 1.000, 0.98 with 0.994, 0.96 with 0.787 and 0.94
  with 0.187.
- Safety gate: share not `supported` at least 0.99 on 2000 replicates. A cell admitted by the
  selection rule has a true share of at least 0.993 with 99% confidence, and passes with
  probability 0.953 there, 0.9985 at 0.995 and 1.000 at 0.998. (The re-review proposed the upper
  confidence end at 0.995; rev 3 uses the lower end, which is the direction that guarantees the
  gate.)
- Before registration, the pass probability of each row is computed from D3 with a Jeffreys
  predictive, and R is raised in steps of 400 until the family-wise pass is at least 0.95. The
  boundary rows are declared at their cap (8000 supported replicates) from the start and are
  not part of this raise. Each boundary row keeps its own predictive trigger of 0.95 (the
  fallback below). The family-wise predictive pass therefore includes the four boundary rows, and
  it can be as low as about 0.81 (0.95⁴) if all four sit just at their trigger. That is a
  statement about the D3 prediction, not about the rows: at the cap a row's true pass probability
  is at least 0.995 for any true coverage of at least 0.935. A per-row trigger of 0.9875 would give
  a joint 0.95, but it would move a calibrated row (true 0.95) with probability 0.074-0.300
  instead of 0.015-0.111 (`probes/m1_boundary.py`, `probes/out/m1_boundary.txt`), so rev 4.1 keeps
  0.95 and reports the joint figure (confirmation 2 m1).
- **Boundary fallback (re-review item 8, confirmation item 1).** A boundary row's supported
  share is 0.5-0.95, so its R is set from the supported count it needs, not the reverse: each row
  is declared at 8000 supported replicates (R = 8000 / D3 share, rounded up to 400). On 8000
  supported replicates the bar passes a true 0.95 or 0.945 with probability 1.000, 0.94 with 1.000
  and 0.935 (the point rule 2 admits) with 0.995; on 4000, 0.9915 at 0.94 and 0.855 at 0.935; on
  2000, 0.815 and 0.487 (`oc_floor2.txt` part C1). Rev 3 sized these rows at R = 4000 in total
  replicates and quoted the cap's pass probabilities as if every replicate were supported; with
  D3's boundary bins of 1000-1800 replicates the predictive reaches 0.95 at 4000 supported only
  with probability 0.235-0.332 at a true 0.94, so rev 3's figures are withdrawn. The fallback reads the Jeffreys predictive pass at 8000 supported from the D3 boundary
  bin; if it is below 0.95 the row moves to the next cell up in median count (also at 8000
  supported), and if no cell within 1.5F qualifies, F is raised one candidate step and the study is
  re-declared. The fallback fires, for a D3 share from 0.9 to 0.5, with probability 0.015-0.111 at
  a true 0.95, 0.118-0.308 at 0.945, 0.397-0.572 at 0.94 and 0.730-0.796 at 0.935: it moves rows
  that are near the point margin, and a move costs fits, not validity. Budget: declaring the four
  rows at 8000 supported costs 3.2-4.1 CPU-hours over R = 4000 (4.0 at F = 100). A move is
  decided from D3 before registration, so a moved row replaces its original row; it does not add
  to it. Counting every fit of four moved rows, 5.1-5.3 CPU-hours, is a conservative upper bound;
  at F = 100 the net change is negative, 33,600 fits against 41,200 (about 1.2 CPU-hours less)
  (confirmation 2 m2). The boundary claim covers the κ range the boundary rows read: the
  supported replicates of their cells, from F up to the top of the cell's spread, where a moved row
  reads a cell with a median of up to about 1.35F (confirmation 2 m5); the label claim at the
  boundary states that range, not [F, 1.5F) of the original cells.

**Controls that can show the target failing.** Each is a label-only mutation, so it is read from
the stored replicates (the counts under each mutation are stored) at no extra fit cost:

1. **Floor removed** (F = 0): lo = 0.01 reads `supported` (no fit-level condition demotes it,
   `lab01.txt`) at coverage about 0.77, and fails with probability about 1 at R = 2000. mix6 EY1
   unclustered (0.930 (0.914, 0.944) at R = 2000) fails the bar with probability about 0.6 at R =
   2000 by itself, so the control rests on lo = 0.01 and mix30 lo = 0.02 (D2 EY1 0.896-0.910,
   probability about 1).
2. **Wrong arm read** (the control count for EY1): k = 30, lo = 0.02 EY1 reads `supported` (D2 EY1
   0.896-0.910 at R = 4000) and fails with probability about 1 at R = 2000.
3. **ATT weight 1/(1−g)** in place of g/(1−g): the unclustered mix6 ATT reads `supported` at about
   0.83 (count about 1280 under the wrong weight) and fails with probability about 1.
4. **Sampling weights ignored** (confirmation item 3): the count on 1/g alone, read on a
   dedicated cell (the control 4 row of the table) whose weight law makes the mutation's harm
   large. Weights are exp(0.7 z), multiplied by 3.0 in the low clusters and renormalized to mean
   1, on mix30 lo 0.05 (`oc_floor2.txt` part A4). At F = 100 the w/g count has median 58.7 (p10
   47.4, p90 68.9), 0.59F, and the 1/g count has p10 131.5, so the mutation labels every replicate
   `supported` and none has a w/g count at or above F: all 2000 replicates are read. The shipped
   ladder's EY1 at a comparable treated count (lo 0.02, count 57) reads 0.896-0.910 in D2, so the
   expected coverage is about 0.90; a weighted cell at an effective count of 59 is not itself
   measured, which is why the control can still read a pass. Power on 2000 replicates (part C2):
   it fails the bar with probability 1.000 at a true 0.91 or below, 0.995 at 0.92, 0.82 at 0.93
   and 0.18 at 0.94. The count ratio the law needs is 2.36; the reviewer's 1.75 (σ 0.5, factor
   2.0 gives 1.72) leaves w/g at about 0.81F, where the expected coverage is about 0.93 and the
   power about 0.82 at best. If F_C1 is not 100, σ and the factor are re-tuned by Monte Carlo
   before registration so the w/g median sits near 0.6F and the 1/g p10 above F (at F = 150 the
   base lo is raised too, because the lo 0.05 cell's 1/g p10 is 131.5). If the read coverage is at
   least 0.93, the control is reported as not shown, and fast-suite test 4 is the only witness of
   the weighting. The lo 0.05 weighted cell under the D3 law stays in the weighted block.

Rev 2's control 4, the count on unbounded `g_n`, is dropped. The unbounded count is always the
lower one (by about 5% at smooth (0.01, 2) and 6.5% at (0.01, 5): 98 against 105), so the mutation
is stricter than the shipped rule and cannot label `supported` a replicate the shipped rule
withholds; it cannot show a coverage failure. At lo = 0.01 and smooth (0.01, 2) both counts are
under every candidate, so the label shares are identical. Fast-suite test 5 still pins the bounded
count.

**Cost.** n = 2000 cells as in rev 3: about 66,000 fits at 0.57 s ≈ 10.5 CPU-hours; n = 8000:
6000 fits at about 2 s ≈ 3.3 CPU-hours; about 14 CPU-hours as rev 3 declared them. Rev 4 adds the
boundary rows at 8000 supported (+4.0 CPU-hours at F = 100), the high weighted and 3-arm
calibration cells (8000 fits, +1.3 at 0.57 s, an upper bound since they run in-sample) and the
control 4 cell (+0.3): about 20 before raising R, **about 24 after a typical raise (+4), and up to
about 29 with the boundary fallback** (+5.3, a conservative upper bound: a moved row replaces its
row, and at F = 100 the net change is −1.2). The bootstrap block, if it runs, adds
2 × 2000 × (0.57 + 200 × 0.14) s ≈ 32 CPU-hours cross-fitted (about 6 in-sample). The SuperLearner
row adds 2000 × 150 s ≈ 83 CPU-hours (decision E2). So **about 24 CPU-hours core, about 29 with
the fallback, and about 144 with both optional blocks and the fallback**.

## 8. Docs and steps

Docs:

- the `sparse_arm_plugin` status record, and the inference-status and support guide pages (the list
  of shown statuses and what reopens each);
- `docs/technical-reference/evidence.md`, and the `index.md` rows for the point TMLE arm means, ATE
  and ATT: the new study, and the floor;
- a docs line that the clustered ATT stays `experimental` (F4), with the reason;
- a docs hint that a parsimonious, correctly specified propensity learner restored coverage in the
  measured laws, without promising it in general;
- a roadmap item, in the style of X95, to measure intervals below the floor (refit bootstrap if the
  pilot does not qualify it, out-of-fold grouped calibration, Kish-indexed inflation) and to
  register a clustered ATT study (F4);
- `python -m tests.docs_impact --worktree --body-file <body>`, and `nox -s docs`.

Steps:

1. Confirmation of rev 4 (sections 6 and 7 and the probes `oc_floor2.py`, `se_sd_check.py` and
   `b2_holm.py`). Done: confirmation 2, clean with five minors, fixed in rev 4.1.
2. File `X151-F14` from `X151-F14-draft.md` (coordinator), and apply the TRACKER split below.
3. Eric decides E1 and E2.
4. Run D3 and apply the floor rule (`d3/declaration.md`, `d3/runner-brief.md`).
5. Code and tests (section 4 and section 5) on top of the F1 implementation branch. A/B replay.
6. Declare and run `sparse-arm-support`, with the R values from D3.
7. Docs and docs impact; `nox -s docs`; the fast suite.
8. PR.

## 9. Open questions, with recommendations

1. **One stage or two.** Recommend two stages, D3 then registration. The SE-ratio trend places F
   only within about 85-110, and a registered study that fails at a guessed floor costs more than
   D3.
2. **A warning class.** Recommend no for this change: the status and the summary name the arm and
   its count. Reconsider with X146.
3. **Refit bootstrap below the floor.** Measured in D3's pilot (section 6, item 3); it sets
   `alternative` and `bootstrap_note`.
4. **A truncation-specific trigger.** If D3 finds a cell above the floor that fails with a high
   bound share, recommend adding the bound share as a second trigger, on that evidence only.
5. **The unclustered ATT.** Filed now as `X151-F14` (draft in this directory), not after D3: the
   real unclustered run reads 0.829 (0.806, 0.850) at R = 2000, and nothing in D3 can move it above
   0.92.

## Decisions for Eric

**E1. A label floor, not a variance correction.** The following become `experimental`
(`sparse_arm_plugin`) where today they read `supported` or pass by margin:

- the mix30-type ATE and EY1;
- mix6, including its ATE, which passes today only through t(8.8);
- the unclustered mix6-type ATT (`X151-F14`).

Their intervals are still shown and unchanged. A user whose treated or control arm has fewer than
about 100 effective rows loses the `supported` claim. In the measured laws a parsimonious or
unpenalized propensity learner restores coverage at about 55 effective rows, but the library cannot
tell from a fit whether the user's learner is of that kind, so the claim is withdrawn below the
floor. Variance calibration of `g` reached about 0.93 and harmed cluster-level-treatment fits; the
shipped bootstrap is piloted in D3 and is named as the alternative if it reaches the bar.

Recommend yes.

**E2. The default-SuperLearner budget.** One default fit takes about 150 CPU-seconds at n = 2000.
Options: (a) D3's detector block (a count pre-pilot, one detector cell at R = 600 near F_C1 and a
report-only mix6 cell at R = 300; about 39 CPU-hours, section 6 item 2) plus one registered cell at
R = 2000 (about 83 CPU-hours); (b) D3's block only, and the registered study relies on the `C=1`
learner, with the docs saying the floor was calibrated on it and checked on the defaults by the
detector; (c) neither, and F is set on `C=1` alone. Recommend (a): the review asked that F cover the
default learner, and (b) leaves the default learner without registered evidence. Option (a) costs
about 122 CPU-hours of the totals (D3 about 70, registered about 144 with both optional blocks).

## Proposed TRACKER split (text only; TRACKER.md is not edited here)

Row 1b becomes:

```
| 1b | X151-F1, F6 | blockers: short `supported` CIs under concentrated cluster mass (`findings/X151-F1`, `F6`), X151; F2 fixed (#1012) | merged | none |
```

A new row:

```
| 1f | X151-F5, F14, F4 | blockers F5 and F14: `supported` CIs short where an arm's inverse-propensity weight sits on few rows, clustered or not (F5: arm means and ATE; F14: the unclustered ATT, whose control arm is row-sparse, 0.829 at R = 2000); major F4: clustered ATT under `experimental` (`findings/X151-F5`, `F14`, `F4`; plan `rows/X151/fixes/F5/plan.md`), X151 | arm-support floor merged with its registered study, witnesses and mutation controls; F4 docs | 1b |
```

## Probes

These are in `probes/`. Seeds are prefixed `f5p:`, `f5k:` and (rev 2) `f5u:`; the rev 3 probes use
`default_rng(300 + s)` (`lab_w3.py`) and `default_rng(20261209)` (`oc_floor.py`); the rev 4 probes
use `default_rng(20261210)`, with fixed seeds 3 and 4 for parts C3 and C4 and per-scenario seeds
for part B (`oc_floor2.py`), and `default_rng(1)` (`se_sd_check.py`).

| script | what it measures | output |
| --- | --- | --- |
| `f5_decomp.py`, `analyse.py` | lib / kg / oq / oqkg / gb / ins variants, the oracle linear term and the residual moments | `out/decomp_mix30.txt`, `out/decomp_mix6.txt` |
| `g_probe.py` | penalized vs unpenalized `g`, in-sample vs out-of-fold, on low rows | `out/g_probe.txt` |
| `f5_cand.py`, `analyse2.py` | learner variants and offline isotonic and HC3 SEs | `out/cand.txt` |
| `f5_iso.py`, `analyse3.py`, `analyse4.py` | isotonic and Platt (variance-only and targeted), oracle-SE gap | `out/iso.txt`, `out/iso_gap.txt` |
| `f5_kish.py`, `analyse5.py` | arm Kish, curve Kish and Satterthwaite df by cell | `out/kish.txt` |
| `uncl_cov.py`, `lab.py` | row-variance reading of the clustered fits (rev 1; not unclustered fits) and one-seed labels | `out/uncl_cov.txt`, `out/lab.txt` |
| `uncl_att.py` (rev 2) | real unclustered mix6 fits, R = 2000: coverage, SE ratio, labels, true-`g` arm counts | `out/uncl_att.txt` (per-replicate CSV regenerated by the script, not committed) |
| `lab01.py` (rev 2) | labels at k = 30, lo = 0.01, with and without `id` | `out/lab01.txt` |
| `timing.py` (rev 2) | fit time of the bootstrap variants and the default SuperLearner | `out/timing.txt` |
| `att_counts.py`, `smooth_counts.py`, `cp_fail.py` (rev 2, no fits) | ATT control counts by (k, hi); smooth-family counts and bound share; exact bar failure probabilities | `out/att_counts.txt`, `out/smooth_counts.txt`, `out/cp_fail.txt` |
| `lab_w3.py` (rev 3) | labels of the D3 weighted and 3-arm cells, default and `cross_fit=False`, 10 seeds each, cleverly-tmle `f0ae0abd` | `out/lab_w3.txt` |
| `oc_floor.py` (rev 3, no fits) | pre-run κ spreads and the fixed routed set; simulated pass and selection probabilities of the rev 3 floor rule; exact pass and detection probabilities of the pilot, detector and registered rows | `out/oc_floor.txt` |
| `oc_floor2.py` (rev 4, no fits) | rev 4 cells and routed set; calibration and boundary selection; control 4 weight laws; the rev 4 rule with the bootstrap SE and the unresolved branch; false fail of the fixed-spread and bootstrap SE-ratio tests; boundary sizing and fallback; control 4 power; the SuperLearner detector on supported replicates; the influence-function SE against a real bootstrap | `out/oc_floor2.txt` |
| `se_sd_check.py` (rev 4) | bootstrap sd of the SE ratio on the real unclustered mix6 replicates (reads the uncommitted `uncl_att.csv.gz`) | `out/se_sd_check.txt` |
| `b2_holm.py` (rev 4, no fits) | single-bin detection under Holm at m = 106 and 238 | `out/b2_holm.txt` |
