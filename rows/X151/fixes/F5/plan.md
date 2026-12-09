# X151-F5 (with F4): fix plan, rev 2

Rev 2, 2026-12-09, remediates `plan-review-1.md` (R1-R9; the mapping is in that file's
"Remediation"). Rev 1 was written at cleverly-tmle `3c99ab41`. The rev 2 probes ran at `cd198b3d`
(branch `claude/project-thread-rnoq4v`, which carries the F1 `lead` rule, `fixes/F1/plan.md`
section 4a, on top of main; `3c99ab41` is its ancestor). Plan only: no library code has changed.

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
  scripts). All ran with `OMP_NUM_THREADS=1` on Python 3.13.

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
`cd198b3d` (`probes/uncl_att.py`, `probes/out/uncl_att.txt`; 8.2 CPU-minutes):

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
claim depends on something the library cannot check, and D3 calibrates it on both the `C=1` learner
and the default SuperLearner (section 6).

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
variance.

| family | cells | count read | count medians (fitted `g` for the ladder, true `g` otherwise) |
| --- | --- | --- | --- |
| k = 30 ladder, hi 0.9 | lo ∈ {0.01, 0.02, 0.03, 0.04, 0.05, 0.07} × {id, no id} | treated (ATE, EY1) | 39, 57, 84, 109, 135, about 185 |
| mix6 | k = 6, lo 0.02 × {id, no id} | treated; ATT control | 40; 33 (fitted), 22 (true) |
| ATT ladder, lo 0.02 | k = 30, hi ∈ {0.85, 0.8, 0.7} × {id, no id}; k = 15, hi 0.8, no id | ATT control | 100, 135, 204; 77 (`probes/out/att_counts.txt`) |
| smooth propensity (R5) | logit g = logit(g_min) + b · Φ(w0), no clusters: (g_min, b) ∈ {(0.01, 2), (0.01, 4), (0.02, 2), (0.02, 3), (0.02, 4), (0.03, 3)} | treated | 48, 85, 90, 122, 156, 179; bound share of treated rows 0.08, 0.01, 0, 0, 0, 0 (`probes/out/smooth_counts.txt`) |
| smooth, ATT | logit g = logit(1 − g_min) − b · Φ(w0) with (g_min, b) ∈ {(0.02, 3), (0.03, 3)} | ATT control | set by Monte Carlo before the run to span about 60-180 |
| weighted (R8.1) | k = 30, lo 0.03, no id, sampling weights w ∝ 1/g (correlated with `g`, normalized) | treated, on w/g | chosen so the weighted count is near 100 |
| 3-arm (R8.1) | multi-valued treatment with one arm at probability 0.02 in 70 of 100 clusters, no id | per arm | sparse arm near 60-100 |
| controls | iid_equal100, ct_equal100 | all | about 820 |

The smooth family keeps g ≥ g_min, so the true propensity stays at or above the truncation bound
except in the g_min = 0.01 cells, which are the smooth truncation cells. An unbounded logistic tail
(logit g = a + b·w0) was rejected as a family: it puts 20-80% of rows under the bound
(`att_counts.txt`), which tests truncation rather than sparse support.

That is 33 cells: about 66,000 fits at 0.57 s, **10.5 CPU-hours**.

**2. Default SuperLearner (R3).** One default `TMLE()` fit at n = 2000 takes about 150 s on one
core (`probes/out/timing.txt`: 143.7 s and 153.1 s), not the 6-8 s rev 1 assumed. So:

- cells: k = 30 lo 0.02, lo 0.04 and mix6, each no id;
- R = 300 a cell: 900 fits, **about 37.5 CPU-hours**;
- reading: coverage, SE ratio with its 99% bootstrap interval, and the count, per cell. This
  answers whether the failure exists under the defaults at all, and gives the SE-ratio trend by
  count. It cannot place a floor bin by bin. F_SL is the smallest of the three cells' median
  counts at and above which every SuperLearner cell reads an SE ratio whose 99% interval reaches
  0.96 and a point coverage of at least 0.935. If none does, F_SL is "above 109" and rule 6 applies.
- This budget is decision E2.

**3. Bootstrap pilot (R2).** `TMLE(n_bootstrap=200)`, in-sample (`cross_fit=False`) and
cross-fitted, D2 learners, R = 400, on mix30 lo 0.02 with `id`, mix6 with `id`, and mix6 without
`id`; read the ATE, EY1 and ATT, under the bootstrap SD with a normal reference and the percentile
interval. Measured per-replicate cost (`timing.txt`): about 0.027 s in-sample and 0.14 s
cross-fitted, so a cell costs 400 × (0.2 + 200 × 0.027) s ≈ 0.6 CPU-hours in-sample and
400 × (0.57 + 200 × 0.14) s ≈ 3.2 CPU-hours cross-fitted: **about 11.4 CPU-hours** for the pilot.
At R = 400 the 99% half-width is about ±0.03, so the pilot can show a bootstrap far from the bar or
near it; it cannot certify the bar. Outcome:

- a variant whose point coverage is at least 0.94 in every pilot cell, with an SE ratio whose 99%
  interval contains 1, goes into the registered study's bootstrap block (section 7), and the label's
  `alternative` names it once that block passes;
- otherwise `bootstrap_note` records the pilot's measured coverage and SE ratio, and
  `alternative=NO_ALTERNATIVE`.

**4. Offline readings (no fits).** From the stored replicates: the Kish-indexed inflation
var · (1 + c/count), with `c` fitted on half the cells and read on the other half (it becomes a
candidate only if it reaches the bar below the floor while every above-floor cell stays within an
SE ratio of 1.04); the variance-share count and the bound share against coverage (open question 4
and the statistic choice); and the mutation counts of section 7.

**D3 cost: about 22 CPU-hours without the SuperLearner block, about 60 with it.**

**5. Floor rule, written before the run (R1).** For each estimand e, its bounding count κ is the
treated count for EY1, the ATE, RR and OR (the minimum over arms, which is the treated arm in every
D3 cell), the control count 1/(1 − g) for EY0, the ATT control count g/(1 − g) for the ATT, and the
mirror for the ATC. For a candidate F, a replicate is *labelled supported* when κ ≥ F. Its readings
are taken per cell and per estimand, never pooled across cells or estimands, in the count bins
[F, 1.5F), [1.5F, 2.25F), [2.25F, 3.375F), up to the largest count seen.

- Rule 1 (the boundary bin). Every cell-estimand whose bin [F, 1.5F) holds at least 400 replicates
  reads a point coverage of at least 0.935 and an SE ratio whose 99% bootstrap interval reaches
  0.96. The same bins, pooled over cells within one estimand and one learner, must have a 99%
  Clopper-Pearson lower end of at least 0.92 and a point coverage of at least 0.94, which is the
  registered bar plus the margin the registered study needs (section 7).
- Rule 2 (above the boundary). Every higher bin with at least 400 replicates, in every cell, reads
  a point coverage of at least 0.935. Rule 2 stops cells far above F from averaging away a failure
  just above it, because it never mixes bins.
- Rule 3 (controls). iid_equal100 and ct_equal100 read κ ≥ F in at least 0.99 of replicates on
  every estimand.
- Selection. F_C1 is the smallest candidate in {60, 80, 100, 120, 150} that passes rules 1-3 on
  the `C=1` cells. The shipped floor is F = max(F_C1, F_SL).
- Rule 5 (ample support, routed out). A cell-estimand at counts at or above 3F in every
  replicate, which is ct_equal100 on every estimand and EY0 in the mix and smooth cells, does not
  enter the selection. Its coverage is reported. A shortfall there is F6 or F3 territory, not F5.
  If the unclustered mix30 EY0, or any other ample-support reading, fails the bar at R ≥ 2000 (99%
  lower end under 0.92), it is filed as a separate finding before registration. ct_equal100 (EY0
  0.941, ATT 0.937-0.938 at R = 4000 in D2) is in this branch, so it cannot block every floor as
  rev 1's pooled rule allowed.
- Rule 6 (no floor passes). If no candidate passes, the candidates extend to 200 and 300 and the
  rule is re-read on the same replicates. If none of those passes either, D3 stops and the plan
  returns to review: the label would withdraw `supported` from fits that pass, or a different
  statistic (the variance-share count) or a correction is needed. No floor is shipped in that case.

Probabilities (exact binomial, `probes/out/cp_fail.txt`): a bin of 400 replicates at true coverage
0.95 reads a point under 0.935 with probability about 0.09, and a bin of 1000 with probability about
0.014. A false fail raises F by one step; it costs `supported` coverage, not safety, and the per-bin
readings are reported so a reviewer can see it. The registered study runs R = 4000 on calibration
and boundary cells. There, a cell at true coverage 0.940 fails the 99% Clopper-Pearson lower end of
0.92 with probability 0.0085 (exact; the smallest passing point is 0.9310), a cell at 0.944 with
probability 0.0002, and a cell at 0.935 with probability 0.145. Rev 1's 0.0085 is the exact value;
the review's normal approximation of about 0.002 understates the lower end's width. At D3's
R = 2000 a cell at 0.940 fails that bar with probability 0.18, which is why D3 decides on the bin
rules above and not on the registered bar per cell.

**6. Confirmations.** D3 re-reads the unclustered mix6 ATT (`probes/out/uncl_att.txt`, 0.829 at
R = 2000) and the unclustered mix30 EY0. The ATT finding does not wait for D3 (section 9, open
question 5).

## 7. Registered study `sparse-arm-support`

Declared after D3 fixes the floor F. Safety and boundary cells are chosen from D3's count
distributions, not from lo.

| block | cells | R | readings |
| --- | --- | --- | --- |
| calibration, above the floor | k = 30 at the two lo whose D3 p10 count is at least 1.5F, × {id, no id}; one smooth cell with p10 at least 1.5F; the ATT ladder cell with p10 control count at least 1.5F, no id; iid_equal100 | 4000 | coverage and SE ratio of ATE, EY1, EY0, ATT |
| boundary | k = 30 at the lo whose median count is nearest F, × {id, no id}; the smooth cell nearest F; the ATT ladder cell nearest F | 4000 | coverage over supported replicates (where their share is 0.5-0.95, as F1 does) |
| below the floor (safety) | cells whose D3 p90 count is under F: lo = 0.01 (truncation), mix6, the smooth g_min 0.01 cell, and lo = 0.02 if its p90 is under F; each × {id, no id} where clustered | 2000 | share labelled `sparse_arm_plugin` at least 0.99 |
| ATT controls | k = 6 unclustered (count about 22-33), k = 30 hi 0.9 | 2000 | ATT label share; coverage over supported replicates |
| weighted and 3-arm | D3's weighted cell and 3-arm cell | 2000 | label share where below F; coverage where above |
| scale | n = 8000 cells, with lo chosen so the counts match the ladder (lo kept above the bound) | 2000 | as calibration and safety |
| bootstrap (only if the D3 pilot qualifies a variant) | the pilot variant on mix30 lo 0.02 and mix6 unclustered | 1000 | coverage and SE ratio under the variant |
| default learner | SuperLearner on one calibration cell (decision E2) | 1000 | coverage and SE ratio |
| controls | ct_equal100 | 2000 | supported share at least 0.99, coverage |

**Pass probabilities.**

- A calibration cell at true coverage 0.95 passes the coverage bar at R = 4000 with probability
  above 0.9999. At 0.945 it passes with probability 0.9999.
- The SE-ratio interval needs a true ratio within about [0.96, 1.04] at R = 4000. That is why the
  calibration cells sit at 1.5F or more, where D3 must read 0.97-1.03.
- Safety cells are chosen with p90 under F, so their label share is at least 0.99 with probability
  about 1.
- Before registration, the pass probability of each row is computed from D3 with a Jeffreys
  predictive, and R is raised in steps of 400 until the family-wise pass is at least 0.95.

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
4. **Count on unbounded `g_n`**: on the smooth g_min 0.01 cell and lo = 0.01, the unbounded count
   is lower than the bounded one; the control shows whether the bound matters to the label share
   (it is a direction check: its failure is a label share that differs from the shipped rule's).
5. **Sampling weights ignored**: on the weighted cell, the unweighted count labels replicates
   `supported` that the weighted count labels below the floor, and their coverage over those
   replicates is reported against the bar.

**Cost.** n = 2000 cells: about 66,000 fits at 0.57 s ≈ 10.5 CPU-hours; n = 8000: 4000 fits at
about 2 s ≈ 2.2 CPU-hours; about 13 CPU-hours before raising R, and about 17 after a typical
raise. The bootstrap block, if it runs, adds about 2 × 1000 × (0.57 + 200 × 0.14) s ≈ 16
CPU-hours cross-fitted (about 3 in-sample). The SuperLearner block adds 1000 × 150 s ≈ 42
CPU-hours (decision E2). So **about 17 CPU-hours core, up to about 75 with both optional
blocks**.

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

1. Re-review sections 6 and 7 (the review asked for it).
2. File `X151-F14` from `X151-F14-draft.md` (coordinator), and apply the TRACKER split below.
3. Eric decides E1 and E2.
4. Run D3 and apply the floor rule.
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
Options: (a) D3 at R = 300 on three cells (about 37.5 CPU-hours) plus one registered cell at
R = 1000 (about 42 CPU-hours); (b) D3 only, and the registered study relies on the `C=1` learner,
with the docs saying the floor was calibrated on it and checked on the defaults at R = 300; (c)
neither, and F is set on `C=1` alone. Recommend (a): the review asked that F cover the default
learner, and (b) leaves the default learner without registered evidence.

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

These are in `probes/`. Seeds are prefixed `f5p:`, `f5k:` and (rev 2) `f5u:`.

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
