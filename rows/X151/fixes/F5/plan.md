# X151-F5 (with F4): fix plan, rev 5.2

Rev 5.5 addendum, 2026-12-10, from the Opus review of rev 5.4, written before any draw of the
`x151-f5-d7` stream:
- D7 selects monotonically, taking the smallest F at which that candidate and every larger one pass.
- The "F=20 must fail" gate is dropped. The raw fit is the negative control. The verdict is invalid
  if the raw control passes, if an in-sample flag fires, or if the error share exceeds 0.005. A
  missing interval counts as uncovered.
- The pooled reading tests against `POOL_NULL` = 0.945, a non-inferiority margin, pending Eric's
  answer on the E4 card.
- R is re-sized to `BASE_R` = 2400 (49,600 fits, 2.9 CPU-h), with budget moved to SATT0.02_4 and
  ATT15.
- The ATC is covered by symmetry (cleverly-tmle 9029c60e, an arm-flip unit test).
- The ATT15 residual of about 0.005 is filed with X151-F16.

`d7/declaration.md` gives the rules, the forecast and "After the run". `RUN` is unset.

Rev 5.4 addendum, 2026-12-10, after Eric chose "Fix ATT/ATC floor first", written before any draw
of the `x151-f5-d7` stream: D7 selects a cross-fitted ATT and ATC label floor F_att from
{20, 24, 28, 32, 40}, the smallest that passes E4 (0.935 per cell, 0.95 pooled), with the A2
clustered term and the pooled label count unchanged. The library carries `ATT_ARM_FLOOR` at a
provisional 2F = 40 (cleverly-tmle 17bbd63c2b), so labels move before the run and the registered
study must be re-pinned. D7's precheck forecasts no candidate meeting the family-pass target under
the declared pooled test (D5 coverage rises smoothly with the floor). `d7/declaration.md` gives the
design, the forecast and the questions for the design review. `RUN` is unset.

Rev 5.3 addendum, 2026-12-10, after D4 returned rule 6' (`d4/review-rule6.md`, action 3), written
before any draw of the `x151-f5-d5` stream: the ATT and ATC label count and df cap read the count
of the contrast column pooled over both arms ("The ATT and ATC label count" in 6b.3, and 6b.7
item 3). Routing (6b.5) reads the smaller of the first percentiles of the factor and label counts,
so the ATT readings whose label and df cap the pooled count moves are gated and read by rules 1'
and 2' (on the smoke stream, the ATT of S0.01_2, S0.02_2 and S0.02_3). The factor, every threshold,
the routing bar of 400 and the (b, F) grid are unchanged. `d5/declaration.md` gives the precheck.

Pre-launch amendments of rev 5.2, 2026-12-09, from `plan-review-1.md` "Design review of d4", made
before any draw of the fresh run's stream: rule 3' (a) reads the law average of the control share
(6b.5), and 6b.7 item 1's `interval_reference` must keep the shipped interval shapes under the df
cap, with MOVER reading each component's t reference. `d4/declaration.md`, "Pre-launch
amendments", gives the reasons and numbers.

Rev 5.2, 2026-12-09, remediates C1 and C2 of `plan-review-1.md` "Confirmation of rev 5.1" (the
mapping is in that file's "Review of rev 5.1 confirmation remediation").

- **C1.** The clustered stratum with vs_cl under F is short because it sits just above the
  row-count floor, where the unclustered twins are just as short. Matched on law, estimand and fine
  row-count bin, it covers like its twins (6b.3, `probes/r52_c1.py`).
  - These fits get no clustered label and no larger factor.
  - Instead, rules 1', 2' and 4' gain two bands: a near-floor band for every gated cell and a
    vs_cl < F band for clustered cells. Rule 4' files every band clearly under 0.92.
  - A pre-declared twin test labels clustered fits on vs_cl, where the treatment varies within
    clusters, if the stratum is short beyond its row count (6b.5).
- **C2.** The operating characteristics now select without the in-sample cells
  (`probes/r52_oc.py`; C2 alone in `probes/r52_oc_xf.py`).

The review's scratch readings are promoted as `r52_*` probes. Card E3 gains one clause in
option 1, and card E4 is updated. The fresh run stores one more flag and adds no fit.

Rev 5.1, 2026-12-09, remediates `plan-review-1.md` "Review of rev 5" (findings 1-13 and the four
E4 conditions; the mapping is in that file's "Review of rev 5 remediation"). The clustered half is
redesigned on the cluster count vs_cl, reproduced offline on the true `g` (6b.3,
`probes/r51_cl.py`). The factor reads vs_cl, while the t allowance and the label stay on the row
count. The routed set is re-derived on the declared count (L-id EY0 is now gated). The operating
characteristics are recomputed on the declared counts (`probes/r51_oc.py`). The in-sample
fallback is count-bounded, and two in-sample cells resolve its top rung. The E4 conditions are
written into rules 2', 4' and 5. The regeneration cost is measured from the committed run logs
(about 2,400 core-hours; `probes/r51_regen.py`). Cards E3 and E4 are rewritten.
The confirmation of rev 5.1 (`plan-review-1.md`, "Confirmation of rev 5.1") fixed three minors
in place (the ct ATT width over b = 0-3, the E4 option 1 detection clause, and mutations (2) and
(6) recast as sensitivity readings) and asks for rev 5.2 on its findings C1 (the clustered stratum
with vs_cl under F) and C2 (the operating characteristics without the in-sample cells).

Rev 5, 2026-12-09, returns from D3 under rule 6 (section 6b): no label-only floor can be
calibrated on D3, so rev 5 proposes a derived leverage correction of the influence-function
variance, × (1 + (2 + b)/vs) with a t(vs − 1) reference, plus a low label floor, a fresh selection
run on seed stream `x151-f5-d4`, and goal-change card E3 with card E4 (rule 1' null 0.935). The
readings on D3 are exploratory (`probes/r5_*.py`).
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

**Rev 5.** This section is the rev 4.1 theory of a label-only fix. D3 refuted its premise that the
shipped interval is calibrated above a count floor (6b.1). Under E3 option 1, "The fix withdraws a
claim; it does not change a number" is superseded by the correction of 6b.2, and the count becomes
the variance-share count vs, whose reciprocal is the fluctuation's summed squared leverage. The
text stays as the record.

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

**Rev 5.** Four rows below are superseded by 6b.2. The HC3 row used a different leverage (each
row's share of the arm's 1/g mass, not of its squared mass) with a normal reference, on clustered
mix30 fits (`f5_cand.py`); the fluctuation-leverage HC3 with a t(vs − 1) reference is the rev 5
candidate. The Kish-indexed inflation row is answered on vs: an empirical c/vs scale fits
c = 5.0-5.4 and matches hc3t at 0.95, but it is tuned at that one level. The t df row is
superseded: t(vs − 1) at vs 15-30 is a real term, not under 0.005. The bootstrap pilot was read
(6b.2: it recovers part of the gap and is not the fix).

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

**Rev 5.** Under E3 option 1, 6b.7 amends this section: the count is vs (or vs_cl), the correction
is applied in `make_estimate` after the variance is formed, the floor drops to the selected F, and
the A/B replay is no longer bit-identical. Under option 2 this section stands with vs in place of
Kish.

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

**Rev 5.** Under E3 option 1, 6b.8 amends this list: tests 1, 4 and 5 read vs, tests 3 and 11
assert changed numbers under the correction instead of identical ones, and the mutation controls of
6b.8 are added.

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

**Rev 5.** D3 phase A ran and selected no floor; rule 6 returned the plan to review. The result is
in `d3/result/`, and section 6b is the rev 5 design that follows from it. This section stays as
the record of the declared run.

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

## 6b. Return from D3 (rule 6): rev 5 design

D3 phase A ran at cleverly-tmle `a8e33bfe` (43 cells, R = 2000) and selected no floor
(`d3/result/result.md`): at F = 100 Holm rejected six smooth-family bins (S0.01_4, S0.02_4,
S0.04_4); at F = 120 and 150 rule 3 failed on the ct_equal100 ATT; at 200 rule 3 read 0.962; at 300
the ATT group was unresolved. Rule 6 sent the plan back to review. **Every number in this section
that is computed on D3 phase A or phase A-SL is exploratory**, because those replicates have been
viewed. The fresh run in 6b.5 is what selects and validates. The readings use the variance-share
count vs = (Σh²)²/Σh⁴ of the bounding arm (EY1: treated, h = w/g; EY0: controls, w/(1 − g); ATT:
controls, w·g/(1 − g); ATE and contrasts: the minimum over the arms), on the fitted bounded `g_n`.
The probes are `probes/r5_*.py`, outputs in `probes/out/`. Rev 5.1 adds the cluster count vs_cl,
reproduced on the true `g` by regenerating D3's clustered units from their seeds
(`probes/r51_cl.py`), and reads the operating characteristics on the declared counts
(`probes/r51_oc.py`). Where a reading below uses the row count for a clustered fit, it says so.

**This changes the goal.** Rev 4.1 and Eric's E1 chose a label only, with `psi`, `se` and `ci`
unchanged. Rev 5 recommends a different fix: a derived small-sample correction that widens every
inverse-propensity interval by a factor that tends to 1 as support grows, plus a low label floor
(`sparse_arm_plugin` below about 15 effective rows). It changes shipped numbers, so the A/B replay
is no longer bit-identical and the committed point-treatment studies are regenerated. That needs
Eric's decision E3 (Decisions for Eric) before any code; until he decides, E1 stands and this
section is a proposal. Rule 1' also lowers a per-cell null from 0.95 to 0.935, which needs the plan
review and decision E4.

### 6b.1 Why a label alone cannot be calibrated on D3

1. **The shortfall is a smooth function of support, not a threshold.** The shipped interval's
   coverage, pooled over every C=1 cell and estimand, rises steadily with vs: 0.810 (vs < 15),
   0.899 (15-20), 0.923 (20-30), 0.939 (30-50), 0.943 (50-100), 0.947 (100-200), 0.950 (≥ 200)
   (`out/r5_correct_shippedci.txt`). The 95% constant c95 that would restore a bin's coverage under
   var · (1 + c/vs) stays at about 5-6 from vs 30 up to vs 1000 (`out/r5_decomp.txt`, z·se
   intervals: 6.2, 5.5, 6.0, 5.6, 5.4). A floor removes the fits below it and leaves the bins just
   above it at their coverage, so for every floor under about 200 the first bin above it is below 0.95.
   The pooled "about 0.94 baseline" above any floor is the same 1/vs curve, not a separate defect.
2. **The controls share the same count range.** The ct_equal100 ATT covers 0.937-0.938 (D2) and is
   not a failure, yet its vs falls below 30 in 4.2% of fits and below 80 in 23.1%. Label-only on
   vs (no correction; `out/r5_correct_shippedci.txt`, last table):

   | F | cell-estimands left | worst | under 0.935 | control minimum share (ATT) | share withdrawn from passing cells |
   | --- | --- | --- | --- | --- | --- |
   | 15 | 157 | 0.844 | 43 | 0.993 | 0.009 |
   | 20 | 153 | 0.901 | 40 | 0.986 | 0.021 |
   | 30 | 131 | 0.909 | 14 | 0.958 | 0.083 |
   | 40 | 118 | 0.916 | 7 | 0.927 | 0.161 |
   | 60 | 82 | 0.927 | 6 | 0.853 | 0.279 |
   | 80 | 77 | 0.930 | 4 | 0.769 | 0.374 |

   Where the controls keep `supported` (F ≤ 15), cells at 0.84-0.90 stay `supported`. Where the
   cells clear 0.93 (F ≥ 60), the controls lose `supported` on 15-23% of ATT fits and passing
   cells lose it on 28-37% of their fits. On the Kish count D3 itself showed the same at
   F = 60-300.
3. **The count indexes the defect but does not decide it.** At a fixed vs, c95 differs by cell:
   over the cell-estimands with vs in [15, 120) its mean is 6.83, sd 4.32, range 0-15.6
   (`out/r5_decomp.txt`). Within a cell, the replicates that miss are the ones whose `se` came out
   small (the correlation of `se` with |error| is negative in nearly every sparse cell, down to
   −0.33), which is
   mechanism 3: the variance estimate is noisy in proportion to 1/vs, and no per-fit label can
   pick out the replicates whose noise went the wrong way.

**Honest statement.** On D3, no label-only rule on Kish or on vs meets the rev 4.1 claim (rule 1's
per-bin tests against 0.95 together with rule 3's controls at 0.99). A label-only floor can ship
only with a weaker stated claim (for example "coverage at least 0.92-0.93 above the floor"), and even
then it costs the controls at F ≥ 30. A correction of order 1/vs is needed, because the defect is
of order 1/vs.

### 6b.2 The variance correction, from theory

**Setting.** For an arm mean the TMLE fluctuation is a one-parameter logistic regression of Y on the
clever covariate H = h, offset logit Q̄. Linearized, it is a weighted least-squares fit of the
residual on h with weights σᵢ² = Q̄ᵢ(1 − Q̄ᵢ). The self-leverage of row i in that one-parameter fit
is ℓᵢ = hᵢ²σᵢ² / Σⱼ hⱼ²σⱼ². With σ² roughly constant over the arm, ℓᵢ ≈ hᵢ²/Σh², and

  Σᵢ ℓᵢ² = Σh⁴ / (Σh²)² = 1/vs.

So vs is not an ad hoc count. It is the reciprocal of the fluctuation's summed squared leverage,
the quantity small-sample corrections of a sandwich variance are written in.

**Bias of the plug-in IF variance (HC0).** The shipped unclustered variance is
`np.var(ic, ddof=1)/n` (`cluster.influence_variance`, `src/cleverly/inference/cluster.py`
lines 196-256), with ic's arm term hᵢ(Yᵢ − Q̄*ᵢ). The targeted residual is shrunk by the fit:
E[êᵢ²] ≈ σᵢ²(1 − ℓᵢ). So E[V̂] ≈ V − Σ hᵢ²σᵢ²ℓᵢ, a relative bias of −Σℓᵢ² = −1/vs.

- HC2 divides each squared residual by (1 − ℓᵢ): factor 1 + 1/vs to first order. It removes the
  bias of the variance only.
- HC3 divides by (1 − ℓᵢ)²: factor 1 + 2/vs to first order. It is also, to first order, the
  delete-one jackknife variance of the fluctuation, which is the standard choice when a few rows
  carry high leverage (MacKinnon and White 1985; Long and Ervin 2000). The extra 1/vs
  compensates the second-order terms HC2 leaves: the negative correlation of V̂ with |error|
  that D3 shows.
- Reference distribution. Under a Gaussian residual, V̂ = Σhᵢ²êᵢ² has Satterthwaite degrees of
  freedom 2(E V̂)²/var V̂ = (Σh²)²/Σh⁴ = vs. A Bernoulli residual changes this by its kurtosis
  (2vs/(κ − 1); larger for balanced outcomes, smaller for rare ones). One degree of freedom is
  spent on ε, which gives t(vs − 1) as the derived reference.

**What is derived and what is selected (rev 5.1).** Three qualifications bound the derivation.

- The exact count is σ²-weighted: (Σh²σ²)²/Σh⁴σ⁴. vs on h alone is the constant-σ special case.
  The fresh run stores the σ-weighted count beside vs (6b.5).
- The order 1/vs is derived. The constant 2 is the HC3 convention, not a derived quantity, so the
  size 2 + b is selected. On D3 the held-out b ranged from −0.44 to 1.23 (table below), and the
  plug-in selection lands on b = 1-2 (6b.5).
- t(vs − 1) is the Satterthwaite df only for Gaussian residuals. For a Bernoulli outcome the df is
  2vs/(κ − 1), with κ − 1 = (1 − 4σ²)/σ²: zero at p = 0.5, 0.76 at p = 0.3, 2.25 at p = 0.2. D3's
  outcome means are 0.42-0.56, so the derived df is several times vs. The t(vs − 1) reference is
  therefore an allowance, not a derived quantity.

**The candidate, "hc3t":** variance × (1 + (2 + b)/vs), reference t(vs − 1). b = 0 is the HC3
form. b > 0 is an empirical allowance for what the derivation leaves out: learner shrinkage of
`g_n` in the sparse stratum (mechanism 1, learner-dependent) and the degrees of freedom the outcome
fit spends. b is selected on fresh data (6b.5), not set here. For a clustered fit the factor reads
the cluster count vs_cl (6b.3).

**It reduces to the shipped variance as support grows.** The half-width multiplier is
√(1 + (2 + b)/vs) · t₀.₉₇₅(vs − 1)/z₀.₉₇₅ ≈ 1 + (1 + b/2 + (z² + 1)/4)/vs = 1 + (2.21 + b/2)/vs.
At b = 0 it is 1.011 at vs = 200, 1.046 at 50 and 1.094 at 25; at b = 2, 1.016, 1.066 and 1.134;
at b = 4, 1.021, 1.085 and 1.173 (`probes/r5_width.py`, `out/r5_width.txt`). Over the grid b = 0-4
the width at vs 25 is therefore 9-17%. On the row count over the control fits (iid_equal100, ct_equal100)
the median multiplier is 1.008 at b = 0 and 1.012 at b = 2 (p90 1.029 and 1.042). On the declared
rev 5.1 counts the unclustered control (iid_equal100 read on its row count, the stand-in for
iid_equal100_noid) reads 1.009 and 1.013 (p90 1.028 and 1.040), and the clustered control is wider, because its factor reads vs_cl (6b.3). As vs → ∞ the multiplier tends
to 1 and the reference to normal, so the shipped interval is the limit.

**One family, three parametrizations (exploratory check).** The first-order expansion predicts what
the other families must fit. t(a·vs) alone needs 1.21/a = 2.21 + b/2, so a = 0.52 at b = 0.2;
fitted on all cells, a = 0.51-0.53. var · (1 + c/vs) with a normal reference needs c ≈ 4.4 + b;
fitted, c = 5.0-5.4 (the normal form lacks the t's higher-order term). The fitted b on all cells is
0.20 (F_LOW 20) to 0.52 (F_LOW 15) (`out/r5_correct_shippedci.txt`). The derived b = 0 lies inside
the range of the held-out fits below.

**Cross-validated, on viewed data.** The probe fits each candidate's constant to pooled 0.95
coverage on one half of the cells (alternate cells by name) and reads it on the other half, on the
shipped interval with both half-widths scaled by multiplier/z (`probes/r5_correct.py`,
`R5_SHIPPED_CI=1`, `out/r5_correct_shippedci.txt`). The shipped interval and z·se agree on 99.5% of
replicates (0.934 against 0.930).

| candidate | F_LOW | constant (fit on A / B) | held-out 0.95 | held-out 0.90 / 0.99 | cells under 0.935 |
| --- | --- | --- | --- | --- | --- |
| hc3t, (2 + b)/vs, t(vs − 1) | 20 | b = −0.44 / 0.65 | 0.947 / 0.953 | 0.897-0.904 / 0.989-0.990 | 7 / 2 |
| hc3t | 15 | b = −0.19 / 1.23 | 0.946 / 0.954 | 0.896-0.905 / 0.988-0.991 | 9 / 2 |
| hc2t, 1/vs, t(vs) (nothing fitted) | 20 | none | 0.946 / 0.948 | 0.895-0.898 / 0.988-0.989 | 8 / 8 |
| scale, c/vs, normal | 20 | c = 4.36 / 5.57 | 0.947 / 0.953 | 0.900-0.906 / 0.987-0.989 | 7 / 1 |
| t(a·vs) only | 20 | a = 0.61 / 0.49 | 0.947 / 0.953 | 0.896-0.902 / 0.990-0.992 | 7 / 2 |

The three fitted forms are the same 1/vs family and are equivalent at 0.95 at first order: only
the 1/vs family passes the held-out halves, and it is the order that is derived, not the size.
hc3t is preferred because its order and its leverage form come from the fluctuation, so one
constant b is selected rather than a free scale, and because it holds at 0.90 and 0.99 as well
(a pure scale fit is tuned at one level). hc2t is short. The pooled bins under hc3t at b = 0.2 read
0.935 (15-20), 0.946, 0.953, 0.951, 0.951, 0.951 above 20, against the shipped 0.899-0.950.

**Under the default SuperLearner** (phase A-SL, mix6 no id, R = 300; `probes/r5_sl.py`,
`out/r5_sl.txt`), shipped / b = 0 / b = 3: ATE 0.940 / 0.953 / 0.957 (vs 34, SE ratio 1.01), EY1
0.943 / 0.960 / 0.973, EY0 0.947 / 0.947 / 0.950, ATT 0.923 / 0.957 / 0.983 (vs 10). The derived
form is about right where the learner does not shrink `g`; a large b over-covers there. That is why
b is selected as the smallest value that passes, and why the SuperLearner block (6b.6) also reports
over-coverage.

**`cross_fit=False` is a different regime.** On D3's bootstrap-pilot rows (`probes/r5_boot.py`,
`out/r5_boot.txt`, R = 600, z·se), cross-fitted fits read IC / bootstrap / hc3t b = 0: L0.02 no id
EY1 0.898 / 0.915 / 0.913, ATE 0.910 / 0.927 / 0.940; mix6 no id ATT 0.818 / 0.903 / 0.917. In-sample
fits (ATE and EY1) have IC SE ratios of 0.70-0.78 and read 0.83-0.86 / 0.91-0.94 / 0.86-0.89: the in-sample
nuisance fits overfit the sparse arm, which the fluctuation's leverage does not capture, and the
correction recovers only a third of the gap. The weighted cell W and the 3-arm cell A3 are fitted in
sample (section 6, item 1), so the W residual below is confounded with this. In-sample fits
therefore form their own group in the fresh run (6b.5) and get their own floor or an explicit
refusal.

### 6b.3 Composition with F1 (V3) and the cluster-level count

Rev 5.1 rewrites this section. Rev 5 put the factor, the df and the label all on vs_cl, but it
designed the clustered cells, the routed set and the operating characteristics on the row count
(review finding 1).

**Two counts.** Each estimand carries two counts:

- the label count c_lab, the row count vs of the bounding arm;
- the factor count c_fac, which is vs for an unclustered fit and the cluster count vs_cl for a
  clustered fit.

For the ATE and the contrasts, both counts are the minimum over the arms involved (6b.7, item 3).

- **Unclustered.** variance_final = `np.var(ic, ddof=1)/n` × (1 + (2 + b)/vs). The reference is
  t(vs − 1), composed with the existing reference as below.
- **Clustered (F1 plan, section 4a, the `lead` rule).**
  - F1's V3 is a CV3-type jackknife over clusters. Its leverage is the cluster's centring mass
    s_g. That leverage belongs to the centring (the mean of the cluster sums), not to the
    fluctuation on h, so nothing is counted twice; the cross term is O(1/(K·vs)).
  - variance_final = V3 × (1 + (2 + b)/vs_cl). The cluster-level count is
    vs_cl = 1/Σ_g ℓ_g², with ℓ_g = Σ_{i∈g} ℓᵢ, that is, (Σh²)² / Σ_g (Σ_{i∈g} hᵢ²)². This is the
    CR3 analogue. The leverage bias of the cluster-summed variance is −Σ_g ℓ_g² = −1/vs_cl, so
    the factor's count is vs_cl.
  - vs_cl ≤ vs always. The two are equal when no cluster holds two rows of the arm with nonzero h.
- **Reference df = min(F1 reference df, vs − 1).** F1's df is max(K_df − 2, 1) under `lead`. The
  t allowance stays on the row count: the t(K_df − 2) of F1 already carries the cluster df in the
  shipped interval, and t(vs − 1) is an allowance, not a derived df (6b.2).
- **Label on the row count.** `sparse_arm_plugin` is stamped where c_lab is under F. A clustered
  fit is therefore corrected more than an unclustered one at the same rows, but it is not labelled
  more often, unless the rev 5.2 twin test triggers (below and 6b.5).
- **Refit routes.** A refit jackknife or refit replicate route re-estimates ε in each replicate.
  Its variance already carries the fluctuation leverage, so it is not corrected again, but its df
  is still capped at vs − 1. The linearized replicate route is corrected. This is checked at code
  time against the `make_estimate` branches (`influence.py` around lines 3340-3420).

**vs_cl reproduced offline.** D3 stored row counts only. `probes/r51_cl.py` regenerates D3's
clustered units from their seeds and computes both counts on the true bounded `g`. The regenerated
row counts match the stored ones exactly (`out/r51_cl.txt`). Medians, row vs → vs_cl:

| cell | arm | row vs | vs_cl (median) | vs_cl (p10) |
| --- | --- | --- | --- | --- |
| L-laws, id | controls (EY0) | 92-96 | 32-33 | 29-30 |
| L-laws, id | ATT weight | 60 | 21 | 19 |
| L0.02_id / L0.05_id | treated (EY1) | 28.5 / 73.3 | 21.0 / 38.1 | 16.4 / 33.4 |
| ATT30 hi 0.7 / 0.8 / 0.85, id | ATT weight | 180 / 120 / 90 | 27.0 / 25.2 / 23.6 | 26.0 / 23.7 / 21.7 |
| iid_equal100 | arms / ATT | 350 / 121 | 81 / 57 | 75 / 46 |
| ct_equal100 | arms / ATT | 525 / 243 | 26 / 12 | 15 / 5.8 |

These numbers agree with the review's own simulation. The fresh run stores vs_cl per arm. The
operating characteristics (6b.5) approximate each D3 replicate's vs_cl as the fitted row vs
times the true-`g` ratio vs_cl/vs of the same seed (`out/r51_cl_ratio.csv.gz`).

**Why the df and the label stay on the row count.** ct_equal100 decides this. It is the
cluster-level-treatment control: its treatment is constant within each cluster, so vs_cl is about
1/20 of vs.

- ct_equal100 is not short. Its shipped interval covers 0.942-0.947. Its shipped `se` is
  conservative: sd(error)/rms(se) is 0.955-0.969. Where vs_cl < 15 it still covers 0.939-0.948.
- Three alternatives were read on D3's ct and iid fits (`probes/r51_alt.py`, `out/r51_alt.txt`):

| rule | ct ATE | ct ATT | ct p90 multiplier | iid, with id |
| --- | --- | --- | --- | --- |
| factor and df on vs_cl, b = 0 | 0.978 | 0.986 | 1.5-3.3 (3.9 at b = 2) | 0.950-0.963, but 1.3-4.6% of fits under vs_cl 15 |
| factor on row vs, df on vs_cl, b = 0 | 0.972 | 0.977 | 1.9-2.6 | reported |
| factor on vs_cl / s (arm share s of the IC variance) | no rescue: s is 0.87 for the ct arm means and about 1 for the ATE | | | |
| **declared: factor on vs_cl, df and label on row vs**, b = 0 / 2 | 0.966 / 0.974 | 0.967 / 0.980 | 1.34 / 1.60 (ATT) | 0.946-0.959 / 0.950-0.963 |

- t(vs_cl − 1) puts a t with 5-25 df on a control that is not short, so ct over-covers at 0.97-0.99.
- A label floor on vs_cl would withdraw `supported` from 35-78% of ct fits (the ATE, ATT and arm
  means read vs_cl < 15 in 35-78% of fits) and from 1.3-4.6% of iid fits with id. Rule 3' (a) then
  fails at every F in the grid. Nothing in the coverage justifies that.
- The declared rule still over-covers ct, at 0.959-0.967 (b = 0) and 0.967-0.980 (b = 2). The
  median width is +5-11% at b = 0 and +10-21% at b = 2. This is the cost of reading the
  factor on vs_cl. It is reported, not gated (rule 3' (c), 6b.5). The cost is accepted because the
  fits that need the cluster count are short on the row count: ATT30_*_id EY1 reads 0.929-0.935
  at b = 0 on the row count and 0.933-0.936 on the declared count; L0.1_id EY0 reads 0.934 and
  0.940 (supported fits, `out/r51_oc.txt`; over all fits `out/r51_alt.txt` reads 0.929-0.934 and
  0.934-0.936 for ATT30_*_id EY1).

**Consequence for the review's finding 1.** Clustered fits are corrected on vs_cl, but they are not
labelled on it. The review expected clustered fits to be "labelled more often under vs_cl". That
expectation follows from rev 5's design. Rev 5.1 declines it on the ct evidence above, and E3 says
so.

**The stratum vs_cl < F (rev 5.2; confirmation C1).** The confirmation found a gap: no declared
rule reads the supported clustered fits whose vs_cl is under 15, and they are short. The fits are
those of the sparse cells (L-id, ATT30-id and mix6_id; the ct and iid controls excluded).
`probes/r52_sup_cl.py` (`out/r52_sup_cl.txt`) reproduces the review's reading (i), at b = 0 / 2:

- vs_cl < 15: 0.928 / 0.939 (n 3,893);
- vs_cl ≥ 15: 0.953-0.956 / 0.961;
- within c_lab [15, 30): 0.925 / 0.937 (n 3,663) against 0.944 / 0.954 (n 13,797).

Before deciding what these fits get, rev 5.2 asks what the shortfall is (`probes/r52_c1.py`,
`out/r52_c1.txt`).

- **It is the row count, read at a finer grain.** The stratum sits at the bottom of [15, 30). Of
  its 3,663 fits there, 2,062 have c_lab under 20, where every fit is short, clustered or not.
  Coverage by fine c_lab bin at b = 0 (the unclustered twins are the same laws fitted without
  `id`):

  | c_lab | clustered, c_fac < 15 | clustered, c_fac ≥ 15 | unclustered twins |
  | --- | --- | --- | --- |
  | [15, 17.5) | 0.900 (n 1,031) | 0.937 (n 317) | 0.894 (n 1,439) |
  | [17.5, 20) | 0.930 (n 1,031) | 0.957 (n 984) | 0.931 (n 2,115) |
  | [20, 25) | 0.938 (n 1,394) | 0.940 (n 6,150) | 0.939 (n 7,705) |
  | [25, 30) | 0.937 (n 207) | 0.945 (n 6,346) | 0.945 (n 7,725) |

  At b = 2 the first row reads 0.916 / 0.940 / 0.905. In every bin the c_fac < 15 fits cover like
  the twins. The coarse band compared fits at different row counts. The 317 fits in the first bin
  at c_fac ≥ 15 come from the same laws (L0.01_id 192, L0.02_id 44, ATT30-id 80, mix6_id 1):
  within a law and bin, vs_cl does split the clustered fits, but the c_fac ≥ 15 side sits above
  the twins (+0.0057, SE 0.0012; next item), not the stratum below them. The matched comparison holds the law
  fixed and reads the stratum against unclustered fits at the same row count.
- **Matched twins.** 3,876 of the 3,893 fits match a twin on law, estimand and fine c_lab bin.

  | b | stratum | matched twins | difference (SE) |
  | --- | --- | --- | --- |
  | 0 | 0.927 | 0.923 | +0.0045 (0.0052) |
  | 2 | 0.939 | 0.933 | +0.0057 (0.0048) |

  The clustered fits at c_fac ≥ 15 read +0.0057 (SE 0.0012) above their twins. So the vs_cl factor
  brings the clustered sparse fits to the unclustered level at the same row count. What remains
  is the shortfall near the floor, which unclustered fits share: over the supported fits, L0.01
  reads 0.893 on EY1 without `id`, against 0.913 with it. One law goes the other way: ATT30_0.8
  EY1 reads 0.933 with `id` against 0.949 without (0.942 against 0.954 at b = 2). It is pooled in
  the comparison above.
- **ct still rules out vs_cl as the discriminator.** At c_fac < 15, ct_equal100 covers
  0.968-0.979 at b = 0 (bands of 699-1,566 fits).
- **Decision.**
  - (a) No clustered label and no larger factor. The full form (df on vs_cl) lifts the stratum
    only to 0.936 / 0.947 and takes ct to 0.97-0.99. A vs_cl label would strip fits that cover
    like unclustered fits at the same row count, which stay `supported`. ct and iid are
    unchanged.
  - (b) The stratum becomes visible, and for every gated cell, because the shortfall sits near
    the floor and is not limited to clustered fits. Rule 1' gains two bands: a near-floor band
    [F, 4F/3) on c_lab, and a c_fac < F band for each clustered cell-estimand. Rule 2' gains a
    pooled near-floor band, and rule 4' files every band clearly under 0.92 (6b.5).
  - (c) A declared twin test reads whether the clustered stratum is short beyond its row count.
    It pre-declares the response: `sparse_arm_plugin` on c_fac < F for clustered fits whose
    treatment varies within clusters (6b.5, twin test).
    - On D3 it does not trigger: the upper bound is +0.0165 at b = 0.
    - It triggers in 0.011 of calibrated runs, and in 0.91-0.94 of runs when the clustered
      stratum sits 0.02 below its twins.

The review's statement that the split is "not the row count again" rested on the band [15, 30),
which holds different row counts on each side.

**The ATT and ATC label count (rev 5.3, d5).** The library fits the ATT with one ε on one contrast
column H: 1/p on the treated rows and −g/((1 − g)p) on the control rows, times w. The fluctuation's
leverage (6b.2) is therefore spread over both arms, and its count is that of H pooled over them.
With h = w on the treated rows and h = w·g/(1 − g) on the control rows,

vs_attpool = (Σ_t w² + S_c)² / (Σ_t w⁴ + Q_c), with S_c = Σ_c h², Q_c = Σ_c h⁴,

which is (n_t + S_c)²/(n_t + Q_c) unweighted. The ATC is the mirror: the flat w on the control rows
plus the treated block at w·(1 − g)/g. Rev 5.2 read the control block alone, vs_att = S_c²/Q_c, for
both the label and the factor. That count ignores the treated rows' share of the leverage, and D4's
rule 3' (a) failed on it at F = 20 for the ATT only (`d4/review-rule6.md`, Q1).

- **Label and df cap** read vs_attpool. It is not a free pass: it tends to vs_att when one control
  row dominates S_c and Q_c relative to n_t, so a degenerate ATT is still labelled. Unweighted, it
  is at least vs_att exactly when n_t + 2 S_c ≥ vs_att. That is not guaranteed, so the review's "it
  is ≥ the control-block count" holds in practice, not always. On the d5 precheck stream no fit
  falls below it; on the d5 smoke stream 14 of 228 ATT fits do, in the rare-treatment cells
  S0.01_2, S0.02_2 and S0.02_3, where the pooled count falls toward n_t.
- **Factor** stays on vs_att (vs_cl of the control block when clustered), the count on which D4's
  rules 1' and 2' passed. Moving it to the pooled count shortens intervals and is a separate study.
- **Clustered.** The label and df cap read the row pooled count, as every label does under the
  `lead` rule above; the cluster-sum pooled count vscl_attpool is stored and report-only. The
  cluster leverage bias −1/vs_cl belongs to the factor, which keeps vs_cl of the control block.

### 6b.4 What stays short after the correction, and where it belongs

At b = 0, F = 20, eight gated cell-estimands read under 0.935 (`probes/r5_theory.py`,
`out/r5_theory.txt`); at b = 3, two. They fall in four families. Rev 5.1 rereads the clustered rows
on the declared counts (6b.3; `out/r51_oc.txt`, F = 15, all bands pooled, b = 0 → 2) and adds the
lowest clustered ladder cell. Under rev 5.1 every reading in this table is gated, except as
noted. No family is exempt from rule 1': the table names a mechanism, it does not excuse a
reading. Rules 4' and 5 (6b.5) file every gated cell-estimand whose 99% lower end is under 0.92,
and from rev 5.2 rule 4' also files every band clearly under 0.92.

| family | readings (b = 0 / b = 3) | diagnosis | treatment |
| --- | --- | --- | --- |
| weighted in-sample W (ATE, EY1, and EY0, which rev 5 routed and rev 5.1 gates in the in-sample group) | ATE 0.923 / ≥ 0.935, EY1 0.920 / 0.933; EY0 0.934 at vs 70 (b = 0.2; shipped 0.923) | short at every count, including vs 70, where the pooled shipped bin at vs 50-100 reads 0.943; confounded with in-sample fitting (6b.2) | fresh-run twins separate the weights from in-sample fitting; whichever it is, filed as a separate finding (rule 5) if it persists at R = 2000 |
| steep tail with truncation (S0.01_4 ATE, EY1; SATT0.01_3 ATT) | S0.01_4 0.922-0.928 / ≥ 0.935; SATT0.01_3 0.923 / 0.930 | steep `g` tail where the bound binds; C=1 misfit there; the bound share does not separate (S0.01_2 has a bound share of 0.085 and covers 0.949; SATT0.01_3 has 0.064 and fails) | documented limit; open question 4 reads the share of h² mass the bound removes, stored in the fresh run; the SuperLearner residual cell (6b.6) tests whether it is learner-made |
| clustered sparse arm (ATT30_*_id EY1) | row count: 0.929-0.935 / above 0.935; declared count (rev 5.1): 0.933-0.936 at b = 0, 0.942-0.948 at b = 2 | the arm sits in few clusters (vs_cl 21 against row vs 29); row vs overstates support | corrected on vs_cl (6b.3); gated |
| clustered control arm (L-id EY0; rev 5 called it "routed cluster mass") | L0.1_id EY0: shipped 0.928; row count 0.934; declared count 0.940 at b = 0, 0.950 at b = 2 (vs 86, vs_cl 30) | rev 5's diagnosis "the arm is not sparse; F1 and F6" was wrong on rev 5's own count: vs_cl is about 32 in every L-id cell, so the arm is in the correction's regime, and without id the same arm reads 0.942-0.953 | gated (it was routed in rev 5); corrected on vs_cl; F1 and F6 keep only what remains after the correction |
| lowest clustered ladder cell (L0.01_id ATE, EY1; new in rev 5.1) | declared count: 0.919 / 0.913 at b = 0, 0.933 / 0.928 at b = 2 (supported replicates) | treated row vs median 14.3, so most fits are labelled; the supported replicates sit just above F, with vs_cl p10 8.3 | gated; filed under rules 4' and 5 if the 99% lower end is under 0.92 at the selected point |
| near-floor stratum, clustered or not (new in rev 5.2) | b = 0 / 2, c_lab [15, 20): L0.01_noid EY1 0.891 / 0.904 (n 649), L0.01_id EY1 0.914 / 0.929, S0.01_4 0.921-0.925 / 0.931-0.935 (n 825); clustered with c_fac < 15: L0.01_id ATE 0.903 / 0.923, L0.02_id EY1 0.909 / 0.931, ATT30_0.7-0.8_id 0.920-0.934 / 0.927-0.938 (`out/r52_c1.txt`) | the 1/vs term near the floor, which the correction does not fully lift there; clustered fits at c_fac < 15 cover like their unclustered twins at the same row count (6b.3) | rule 1' sub-bands, the rule 2' near-floor band, rule 4' per-band filing; the twin test for a shortfall specific to clustered fits (6b.5) |

**The about 0.94 baseline.** It belongs to F5. It is the same 1/vs term, and the correction lifts
the pooled bins above vs 30 from 0.939-0.947 to 0.951-0.953. Two rules handle it:

- rule 1' tests each cell against 0.935, the point the registered bar tolerates (6b.5);
- rule 2' tests the pooled bands against 0.95, and the corrected bands meet that.

Rev 5.1 no longer relies on `d3/routed.json`. Its Kish rule routed every L-id EY0 and both
controls. The routed set is re-derived on the declared factor count (6b.5), and it now holds only
readings whose count is at least 400 in 99% of fits. Both clustered controls are gated. What the
correction does not lift is filed under rules 4' and 5. It is not used to raise b.

### 6b.5 Fresh selection and validation run, declared before it runs

Rev 5.1 rewrites this section on the declared counts (6b.3). The changes are the grid's count, the
cells, the routing, rules 1'-6' and the operating characteristics.

**Seed stream** `x151-f5-d4`, unit seeds derived as in D3 with this prefix. No D3 replicate is
reused.

**What runs first.** The library change (6b.7) lands first on the F1 implementation branch, with b
and F as module constants. Each replicate is fitted once. The runner stores the estimate record and
evaluates each candidate b through the library's own interval rule
(`interval_reference(estimate, std_error=se_b)`, with `se_b` the corrected standard error and the
estimate's capped `reference_df`). The selection therefore reads the shipped interval shapes, not
the probe's half-width scaling. (Pre-launch amendment: the change has not landed at the run's
library commit, and `interval_reference` as it stands replaces a range-logit or MOVER interval with
an identity t once `reference_df` is set. The fresh run forms the corrected interval in the study
(`d4.emulate`, `d4/declaration.md` reading R1) with the shipped shapes kept, and 6b.7 item 1 must
reproduce it.) Per replicate and estimand it stores:

- psi, se, the shipped lo and hi, and the reference df;
- c_lab and c_fac, and vs and vs_cl per arm;
- the σ-weighted count (Σh²σ²)²/Σh⁴σ⁴, the share-weighted ATE count and the pooled-H ATE count
  (6b.7, item 3);
- for weighted fits, the derived weighted count (6b.7, item 3);
- the Kish count, the bound share and the share of unbounded h² mass removed by the bound;
- the labels;
- (rev 5.2) whether the treatment is constant within every cluster of two or more rows, which is
  the twin test's discriminator.

**Candidate grid, declared now:** b ∈ {0, 1, 2, 3, 4} × F ∈ {10, 15, 20, 25}, with F on the label
count c_lab (the row count, for clustered fits too). **The grid is a check of F = 15, not a
search** (review finding 11):

- F = 10 fails under the plug-in in every simulated run.
- F = 20 and 25 fail rule 3' (a) on the controls' ATT share, which is 0.993 at 15, 0.986 at 20
  and 0.974 at 25 on D3, iid_equal100 and ct_equal100 pooled per estimand (`probes/r52_oc.py`;
  iid_equal100 alone reads 0.9865, 0.971 and 0.960, ct_equal100 alone 1.000, 1.000 and 0.9885).
  Rule 3' (a), so pooled, alone fails in about 4% of simulated runs at F = 15.
- 20 and 25 are kept only as margin for a fresh draw.

A selection at the top of the b grid (b = 4) returns the plan to review; the grid is not extended
(finding 13).

**Cells, `LogisticRegression(C=1)`, n = 2000, R = 2000 each.**

- **The D3 laws.** All 43 D3 phase A laws again, with the D3 fit settings (cross-fitted except W,
  W0.16, A3 and A3_0.12): 86,000 fits, 5.6 CPU-hours at the measured 0.24 s cross-fitted and
  0.16 s in sample.
- **Weighted and in-sample** (to separate the W residual), eight cells:
  - the W law cross-fitted (report-only: no grid row reads it `supported`);
  - the W law in sample with w = 1;
  - W in sample at lo 0.02, 0.03, 0.08 and 0.10 (lo set by the pre-run Monte Carlo so that the vs
    medians span the ladder's);
  - in-sample twins of L0.02 and L0.05 no id.
- **In-sample top rung (new in rev 5.1)**, two cells, so that the in-sample group resolves
  [16F, ∞) (240 at F = 15) (finding 2):
  - S0.03_3 in sample. Its D3 cross-fitted counts are EY0 1463 (p10 1283), ATT 134 and EY1 35.
  - iid_equal100 without id, in sample. Its D3 counts are EY0 and EY1 about 330 and ATE 269.
  - The pre-run Monte Carlo confirms the in-sample counts before the run.
- **ATT controls**, six cells: k = 30, hi 0.9, lo 0.02, no id (control count about 65); k = 6 no
  id (about 22-33); k = 15 at hi 0.7 and 0.85, no id; and the smooth ATT mirrors (0.015, 3) and
  (0.02, 4).
- **Unclustered control (new in rev 5.1).** iid_equal100_noid, the iid_equal100 law fitted without
  `id`, cross-fitted. It is the subject of rule 3' (b), since under rev 5.1 iid_equal100 with id
  and ct_equal100 read their factor on vs_cl.
- **Totals.** 17 new cells, 34,000 fits, about 2.3 CPU-hours. **The C=1 total is about
  7.9 CPU-hours**, 8 with margin. There is no bootstrap block: the pilot is read (6b.2), and the
  bootstrap is not the fix.

**Routing (rev 5.1; replaces `d3/routed.json`).** A cross-fitted reading is routed when the first
percentile of its declared factor count on the true bounded `g` is at least 400. That count is
computed by the pre-run Monte Carlo on the `x151-f5-d4` seeds, before any fit. At 400 the
multiplier is at most 1.011 at b = 4, so a routed reading barely tests the correction. Routed
readings are reported and fall under rule 5. Every other reading is gated, both clustered
controls included. The in-sample group reads every in-sample reading as gated, with no routing,
because in-sample overfitting is not a count effect (6b.2).

On D3 the rule gates 135 of 158 cell-estimands, and all 42 clustered cell-estimands are among the
gated ones (`out/r51_oc.txt`). The 23 routed readings are:

- the six A3 and A3_0.12 readings, which are gated in the in-sample group;
- ATT30_0.6 and 0.7 no id EY0;
- the EY0 of S0.01_2, S0.01_4, S0.02_2, S0.02_3, S0.02_4, S0.03_3 and S0.04_4;
- the ATT of S0.01_2, S0.02_2, S0.02_3 and S0.03_3;
- the EY1 of SATT0.01_3, SATT0.02_2, SATT0.02_3 and SATT0.03_3.

Every L-id EY0 is now gated. Rev 5's Kish rule routed it (review finding 1 (a)).

Rev 5.3: the factor and label counts now differ on the ATT and the ATC, so a reading is routed only
when the first percentile of each is at least 400 (min(p1 t_c_fac, p1 t_c_lab) ≥ 400; the bar is
unchanged). On the d5 smoke stream's routing draws this gates the ATT of S0.01_2, S0.02_2 and
S0.02_3 (p1 of the pooled count 50, 120 and 278), whose df cap the pooled count lowers; the ATT of
S0.03_3 stays routed (p1 474 and 450). The run stream's `routing.json`, under `d5/result/units/`, is the routed
set.

**Groups for rule 2':** cross-fitted contrasts, cross-fitted arm means and cross-fitted ATT, with
the clustered fits pooled into their group on c_lab bands; plus one in-sample group (every
in-sample reading).

**Rules** (rev 4.1 structure; rev 5.1 changes marked):

- **Rule 1' (failure tests; null changed).** Each gated cell-estimand is read in the c_lab bands
  [F, 2F), [2F, 4F) and [4F, ∞) and, from rev 5.2 (C1), in two sub-bands:
  - the near-floor band [F, 4F/3) on c_lab;
  - for a clustered cell-estimand, its supported fits with c_fac < F.

  Each band with at least 200 replicates gives two one-sided p-values (on D3 at F = 15, 241 bands,
  of which 45 are sub-bands, so m = 482):
  - coverage of the corrected interval, P(X ≤ x) under Binomial(n, 0.935);
  - the effective SE ratio, Φ((r̂ − 0.94)/ŝ), with ŝ the bootstrap sd of r̂ (2000 resamples,
    seeded per band).

  Holm at family-wise level 0.01 over all of them.
  - **SE ratio, defined (finding 12):** r̂ = mean over replicates of the corrected half-width
    divided by t₀.₉₇₅(df), all over sd(psi). Here df is the reference df the interval actually
    used: the estimate's capped `reference_df`, or infinity, which gives z. For an asymmetric
    interval the half-width is the mean of the two half-widths.
  - **Change:** rev 4.1 tested coverage against 0.95 and the SE ratio against 0.96. Rev 5 moves
    both nulls, to 0.935 and 0.94. 0.94 is the SE ratio that gives coverage of about 0.9345 under
    normality. The SE-ratio move is a separate change, and the E4 card discloses it (E4
    condition 3).
  - Why 0.935: it is the point the registered bar (99% Clopper-Pearson lower end at least 0.92)
    passes with probability 0.855 at R = 4000. Keeping 0.95 per cell makes the selection fit b to
    the residual families (6b.4), so the pooled 0.95 moves to rule 2'.
  - The cost is detection. Under Holm over 300-600 tests, τ = 0.935 flags only bands below about
    0.912 (n = 2000), 0.89 (n = 500) or 0.876 (n = 300), against about 0.930, 0.910 and 0.898 at
    τ = 0.95. Rules 2', 4' and 5 carry the conditions that make this cost visible.
- **Rule 2' (pooled claim; E4 condition 1).** For each group, the gated readings are pooled in the
  same c_lab bands. A band under 400 replicates merges into the band below; a group with no band of
  400 is unresolved. Two tests apply:
  - Holm at family-wise level 0.01 over the bands' one-sided Binomial tests of H0: coverage at
    least 0.95;
  - every band's 99% Clopper-Pearson lower end at least 0.92;
  - (rev 5.2; C1) the group's near-floor band [F, 4F/3), pooled over its gated readings: its 99%
    Clopper-Pearson lower end at least 0.92.
    - The band is tested only when it holds at least 2000 replicates. It is not merged, and it is
      not in the 0.95 Holm family. A smaller band is reported.
    - The threshold follows from the bar's false failure: a calibrated band fails it in 0.62 of runs
      at 400 replicates and in 0.002 at 2000 (`out/r52_c1.txt`, section 5).
    - On D3 at F = 15, the arm-mean and contrast bands hold 6,380 and 6,387 replicates and cover
      0.932 and 0.936 at b = 0, and 0.942 and 0.944 at b = 2. The ATT band holds 578 (0.984), so
      it is reported only.

  The Clopper-Pearson bar replaces rev 5's "point coverage at least 0.94" clause. That clause
  false-failed a calibrated world in 11.6% of runs at F = 10, through small bands (finding 11).
- **Rule 3' (controls; rev 5.1 splits it in three).**
  - (a) Label share (pre-launch amendment). Per estimand, the law average of the share of
    unerrored fits with c_lab ≥ F is at least 0.99: the iid_equal100 law's share over
    iid_equal100 and iid_equal100_noid pooled (4000 fits), and ct_equal100's (2000 fits), averaged
    with equal weight. As first written, each control cell-estimand was read on its own 2000 fits;
    that is not the reading the operating characteristics simulated (pooled per estimand), and at
    D3's iid_equal100 ATT share (0.9865 at F = 15) it sends the run to rule 6' in 0.98 of
    simulated runs under the plug-in. The per-cell shares are reported.
  - (b) Unclustered inertness, on iid_equal100_noid. The corrected half-width multiplier over all
    its fits has median at most 1.02 and p90 at most 1.06. D3 stand-in, iid_equal100 on its row
    count (median / p90):

    | b | 0 | 1 | 2 | 3 | 4 | 6 | 8 |
    | --- | --- | --- | --- | --- | --- | --- | --- |
    | multiplier | 1.009 / 1.028 | 1.011 / 1.034 | 1.013 / 1.040 | 1.015 / 1.047 | 1.017 / 1.053 | 1.021 / 1.065 | 1.024 / 1.077 |

    So b ≤ 4 passes and b = 6 and 8 fail.
  - (c) Clustered controls' width: reported, not gated. ct_equal100 ATT, median / p90 on the
    declared counts (`out/r51_oc.txt`):

    | b | 0 | 1 | 2 | 3 | 4 |
    | --- | --- | --- | --- | --- | --- |
    | multiplier | 1.114 / 1.344 | 1.163 / 1.479 | 1.211 / 1.602 | 1.257 / 1.717 | 1.301 / 1.824 |

    This widening is the declared cost of reading the factor on vs_cl (6b.3). A cap of 1.25 / 1.75
    was considered and is not adopted: it would cut b ≥ 3 and send the D3 − 0.005 scenario to
    review with probability 0.78, to protect a control whose shipped interval already
    over-covers. The docs state the width.
- **Rule 4' (every short cell and band filed; E4 condition 2; per band from rev 5.2).** At the
  selected (b, F), the following are filed as findings at blocker severity, while the cell stays
  `supported` and whatever family 6b.4 gives it:
  - every gated cell-estimand whose 99% Clopper-Pearson lower end of corrected coverage, over its
    supported replicates, is under 0.92;
  - (rev 5.2; C1) every rule 1' band, whether a c_lab band or a sub-band, whose point coverage is
    under 0.92 and which Holm rejects for H0: coverage ≥ 0.95. The Holm step runs at family-wise
    level 0.05 over all rule 1' bands, with one-sided Binomial tests.

  Both bars are needed for the per-band reading:
  - the literal per-band CP bar would file a calibrated band of 200 in 0.88 of runs;
  - the point bar alone files at least one of the 241 calibrated D3 bands in 0.725 of runs;
  - together they file in 0.017 of calibrated runs (`out/r52_c1.txt`, section 5; bands drawn
    independently, while the nested near-floor and [F, 2F) bands are positively dependent; Holm
    bounds the false filing at 0.05 under any dependence).

  A lone band is filed at point coverage of at most 0.885 (n 200), 0.905 (n 400), 0.915 (n 600) or
  0.919 (n ≥ 800). At a true coverage of 0.90 it is filed with probability 0.27, 0.66, 0.90 and at
  least 0.97 respectively.

  On D3 at F = 15 the bar files 9 bands at b = 0, 5 at b = 1 and 4 at b = 2:
  - the L0.01 no-id ATE and EY1 bands at every b;
  - at b = 0, L0.01_id's two c_fac < F bands and its EY1 near-floor and [F, 2F) bands (its ATE
    near-floor band, 0.919 at n 617, is not filed);
  - S0.01_4 ATE in [2F, 4F) at b ≤ 1 (0.890, n 236).

  Under the plug-in the expected number filed is 11.0, 7.2 and 5.4. The selection does not read
  the list, and registration waits until every entry is filed.
- **Rule 5 (routed readings and residual families; E4 condition 4).** Before registration, file
  as a separate finding:
  - a routed reading whose 99% lower end is under 0.92 at R = 2000;
  - a residual family of 6b.4 that persists.

  A residual family moves to "reported, not gated" in the registered study only when it has a
  filed blocker-severity finding or a label on the affected cells.
- **Selection.** On the three cross-fitted groups: the smallest b, then the smallest F, that pass
  rules 1', 2' and 3' (a) and (b). If the selected b is 4, the top of the grid, rule 6' applies.
- **In-sample floor F_is (count-bounded; finding 2).** With the selected b, F_is is the smallest
  rung r of {F, 2F, 4F, 8F, 16F} at which the in-sample group, restricted to fits with c_lab ≥ r,
  passes rules 1' and 2'. In-sample fits with an inverse-propensity arm and c_lab < F_is take
  `sparse_arm_plugin` with the reason that the correction is not calibrated there for in-sample
  nuisance fits. Fits at or above F_is stay `supported`. If no rung passes:
  - if the top band [16F, ∞) is resolved (at least 400 pooled replicates) and fails, every
    in-sample IPW point fit is labelled, at every count, on evidence at the top rung;
  - if the top band is unresolved, rule 6' applies.
- **Twin test (rev 5.2; C1).** At the selected (b, F), on the cross-fitted D3-law cells:
  - **Stratum.** The supported fits (c_lab ≥ F) with c_fac < F of the clustered cells other than
    ct_equal100 and iid_equal100: the 12 `_id` laws (L-id, ATT30-id and mix6_id).
  - **Match.** Each fit is matched to the unclustered twin of its law (the same law without `id`)
    on estimand and fine c_lab bin. The bin edges are F + {0, 1, 2, 3, 4, 5, 7, 9, 11, 13, 15, 20,
    25, 35, 45}, and then ∞.
  - **Statistic.** The stratum's coverage minus its twins' coverage, with the twins weighted to the
    stratum's key counts. The standard error uses the pooled rate per key. The test triggers when
    the one-sided 99% upper bound is under 0. A stratum key with no twin fit is dropped, and the
    matched count is reported (3,876 of 3,893 on D3).
  - **Witness.** Test 17 (6b.8) runs the study's twin-test function on fixed counts before the
    fresh run is read.
  - **Response if it triggers.**
    - `sparse_arm_plugin` is stamped where c_fac < F on a clustered fit whose treatment varies
      within clusters: the treatment is not constant within every cluster of two or more rows.
      This excludes ct_equal100 exactly (6b.7, item 7).
    - b and F stand. Rules 1' and 2' are re-read with the labelled fits removed, rule 4' is
      re-filed, and a failure goes to rule 6'.
    - Rule 3' (a) still reads c_lab. iid_equal100's loss of supported fits is reported: 0.014 on
      D3, and 0.033 on the ATT.
  - **D3 reading (F = 15).** No trigger at b = 0-2. At b = 0 the difference is +0.0045 (SE 0.0052),
    with an upper bound of +0.0165.
  - **Trigger probability on D3's key sizes:**
    - 0.011 calibrated;
    - 0.010-0.012 with both sides at the twins' rates;
    - under 0.001 under the plug-in;
    - 0.91-0.94 when the clustered stratum is 0.02 below its twins.
  - **Cost of the label on D3**, as the share of supported fits lost:
    - L0.01_id 0.29, with coverage after the label of 0.955 / 0.960 at b = 0 / 2;
    - L0.02_id 0.15;
    - ATT30_0.7-0.85_id 0.09-0.11;
    - mix6_id 0.035;
    - L0.03_id 0.021;
    - ct none.
  - **Fresh-run cost.** None in fits: the twins are D3 laws the fresh run already fits. The run
    stores the constancy flag.
- **Rule 6' (review).** The plan returns to review, and nothing ships, if:
  - no (b, F) passes on the cross-fitted groups;
  - the selected (b, F) has an unresolved group;
  - the selection is at the top of the b grid;
  - the in-sample top band is unresolved with no rung passing;
  - (rev 5.2) the twin test triggers, and the re-read rule 1' or 2' fails.

**Operating characteristics on the declared counts** (rev 5.2: `probes/r52_oc.py`,
`out/r52_oc.txt`; rev 5.1's `r51_oc.py` stays as the record). The simulation:

- runs 2000 simulated runs per scenario, seed `default_rng(20261212)`;
- takes its plug-in rates from D3's coverage per gated cell-estimand and band, under the rev 5.1
  multiplier, with vs_cl from `out/r51_cl_ratio.csv.gz`, routing by the factor-count rule, and
  bands and labels on c_lab;
- (rev 5.2; C2) selects on the three cross-fitted groups only, as declared, so it drops the
  in-sample cells W, W0.16, A3 and A3_0.12 (rev 5.1 pooled them into the cross-fitted groups);
- (rev 5.2; C1) simulates the near-floor and c_fac < F bands of rules 1' and 2' from disjoint
  atoms, so a replicate counts once in each band that holds it;
- counts the SE-ratio tests in m but does not simulate them;
- reads rule 3' (b) and (c) deterministically;
- does not simulate the in-sample floor F_is.

D3's own in-sample cells resolve the top rung in place of a simulation (C6; `probes/r52_insample.py`,
`out/r52_insample.txt`):

- at c_lab ≥ 240, the corrected interval covers 0.950-0.951 pooled at b = 1-3, with the worst
  cell-estimand A3 EY0 at 0.945;
- the lowest in-sample reading is W EY1 at rung 15, at 0.923-0.932.

| scenario | a selection (not review) | most likely selections | review |
| --- | --- | --- | --- |
| plug-in (D3's rates) | 0.983 | b = 1, F = 15: 0.492; b = 2, F = 15: 0.311; b = 3, F = 15: 0.096; b = 0-1, F = 20: 0.077 | 0.017 (0.014 top of grid) |
| calibrated (every band 0.95, shares 1) | 1.000 | b = 0, F = 10: 0.956; b = 0, F = 15: 0.043 | 0 |
| D3 − 0.005 everywhere | 0.829 | b = 3, F = 15: 0.467; b = 2, F = 15: 0.280; b = 1-2, F = 20: 0.073 | 0.171 (0.135 top of grid) |

With rule 3' (a) as amended (the law average; the same simulation with the iid law's share drawn
on 4000 fits and ct_equal100's on 2000, in the d4 design review's scratch), review has probability
0.012 under the plug-in (0.011 top of grid), 0 calibrated and 0.168 under D3 − 0.005 (0.148 top of
grid); the plug-in selections are b = 1, 2, 3 at F = 15 with 0.531, 0.354 and 0.102.

- Under the plug-in, the pass probabilities at F = 15 are 0.515, 0.723, 0.856 and 0.907 for
  b = 1-4. b = 0 never passes at F = 15: rule 1' fails in 0.73 of runs, and the near-floor CP bar
  fails in 0.19.
- In a calibrated world, rule 1' and the near-floor CP bar never fail at F = 15 for any b (0 in 2000
  runs), and the plan never returns to review. The per-band filing of rule 4' false-files in 0.017
  of calibrated runs, and the twin test false-triggers in 0.011.
- C2 alone (`probes/r52_oc_xf.py`, the review's reading (ii), reproduced exactly):
  - plug-in: b = 1 at 0.542, b = 2 at 0.299, b = 3 at 0.080, and review 0.010;
  - calibrated: b = 0, F = 10 at 0.953;
  - D3 − 0.005: review 0.165 (0.139 top of grid).

  The rev 5.2 bands move the plug-in selection slightly up in b and add 0.006-0.007 to review.
- Against rev 5.1's table: under the plug-in, b = 1 moves from 0.441 to 0.492 and b = 2 from 0.382
  to 0.311. Under D3 − 0.005, review moves from 0.209 to 0.171.
- The selection picks the HC3 form (b = 0) when the world is calibrated, and an allowance of 1-2
  under D3's rates.
- Under D3 − 0.005 the plan returns to review with probability 0.17. This is rule 6' working
  (finding 13), not a defect. Under that scenario the near-floor CP bar fails in 0.80 of runs at
  b = 0 and in 0.12 at b = 1.

**Against keeping rule 1' at 0.95 (E4 option 2;** `R5_TAU=0.95`, `out/r52_oc_tau95.txt`, b grid
extended to 8). Under the plug-in, b = 6 and 8 pass rules 1' and 2' at F = 15 in 0.702 and 0.898 of
runs. Rule 3' (b) cuts them: their unclustered p90 multipliers are 1.065 and 1.077, over 1.06.

| D3 scenario | with rule 3' (b) | without rule 3' (b) |
| --- | --- | --- |
| plug-in | review 0.590; b = 4, F = 15: 0.200; b = 3, F = 15: 0.084 | b = 6, F = 15: 0.412; b = 4: 0.200; review 0.169 |
| D3 − 0.005 | review 0.875 | review 0.469; b = 6: 0.389 |

So option 2's failure depends on rule 3' (b), the width cap that rev 5 introduced.

- With the cap, the plan returns to review with probability 0.59, not "near 1" as rev 5 said. With
  C2 alone it is 0.56 (`out/r52_oc_xf_tau95.txt`), and in rev 5.1's table it was 0.62.
- Without the cap, option 2 ships at b = 6. That widens every interval by 2.6% at vs = 200 and by
  21% at vs = 25 (`out/r5_width.txt`), to cover residual families that have their own mechanisms.
- Under the SuperLearner, b = 3 already over-covers (6b.2).

### 6b.6 The SuperLearner detector, re-aimed (E2)

The detector no longer places a floor. It checks the selected allowance on the default learner.

- **Calibration cell.** The k = 30, no-id cell whose SuperLearner-fitted vs median is nearest
  1.5 × F_sel, chosen from the D3 SL pre-pilot (vs medians 39-93 at lo 0.03-0.07,
  `out/r5_sl.txt`; if 1.5 × F_sel is under 39 the pre-pilot is extended with 10 fits at each of lo
  0.015 and 0.02, about 0.8 CPU-hours). R = 600, about 25
  CPU-hours. It reads the ATE and EY1 on the corrected interval at the selected b. Raise b one step
  (and re-read the C=1 rules at the new b) if a 99% Clopper-Pearson upper end is under 0.95 or the
  effective SE ratio's 99% upper end is under 0.94. Report, without action, a 99% lower end above
  0.95: over-coverage under the default learner is a width cost the docs state.
- **Residual cell.** S0.01_4 under the default SuperLearner, R = 600, about 25 CPU-hours,
  report-only: is the steep-tail shortfall made by the C=1 learner?
- D3 phase A-SL (mix6 no id, R = 300) is reused as an exploratory reading, not as evidence.
- **About 51 CPU-hours.** With the registered SuperLearner row (section 7, 83 CPU-hours) E2's total
  is about 134.

**Fresh-run cost: about 8 CPU-hours (C=1) plus about 51 (SuperLearner), about 59 in all.**

### 6b.7 Code changes (rev 5.1; amends section 4)

Section 4 stands for the label (items 2, 3, 5, 6 and 7) with `ARM_SUPPORT_FLOOR` set to the
selected F and the count changed from Kish to vs. Its closing statement ("Every change is a label
change") no longer holds. The names are proposals; read the exact sites at code time.

1. `src/cleverly/inference/influence.py`:
   - `arm_variance_share(h, cluster=None) -> float`: (Σh²)²/Σh⁴ over the arm's rows, or, with
     `cluster`, (Σh²)²/Σ_g(Σ_{i∈g}hᵢ²)². `inf` for an empty arm. It replaces section 4's
     `arm_weight_kish`; doctest it beside `kish_count`.
   - `LeverageCorrection(factor_count: float, label_count: float, allowance: float)`, a frozen
     record. Its `multiplier` is `1 + (2 + allowance)/factor_count` and its `df` is
     `label_count - 1`. For an unclustered fit the two counts are equal. For a clustered fit
     `factor_count` is vs_cl and `label_count` is the row vs (6b.3).
   - `make_estimate(..., leverage: LeverageCorrection | None = None)` (around line 3126): after the
     variance is formed by the `centered` rule (line 3371), the F1 V3 path or the linearized
     replicate route, multiply it by `leverage.multiplier`, and set
     `reference_df = min(reference_df, leverage.df)` (a missing reference_df counts as infinite).
     The refit jackknife and refit replicate routes take the df cap only (6b.3). The record is
     stored on the estimate so the summary, `interval_reference` and the assessment can read it.
     `interval_reference` (line 2912) needs a change (pre-launch amendment; the claim that it needs
     none was false). `_range_scale`, `_mover_arms` and `_skew_reference` return nothing when
     `reference_df` is set, so a capped unclustered estimate falls to an identity-scale t, and
     `_mover_interval` forms its component limits on the normal whatever their reference. The
     change keeps the range-logit, MOVER and skew-widened shapes under the cap, reads the cap as a
     t on that scale, and has MOVER combine each component's t-referenced limits. It must
     reproduce `d4.emulate` (`d4/declaration.md`, reading R1) on the fresh run's stored fits.
2. `src/cleverly/_inference_status.py`: `ARM_SUPPORT_FLOOR` (selected F) and
   `ARM_LEVERAGE_ALLOWANCE` (selected b), both `Final[float]` and both pinned to the registered
   declaration, together with `ARM_SUPPORT_FLOOR_IN_SAMPLE` (F_is, or `inf` when the in-sample
   group selected none on a resolved top band). `sparse_arm_plugin` is stamped where the label
   count is under `ARM_SUPPORT_FLOOR`, or, for an in-sample fit, under F_is. Precedence is as in
   section 4, item 3.
3. `src/cleverly/estimators/tmle.py` (around lines 1085-1145): build h per arm from the fitted,
   bounded `g_n` and the weights (w/g; w/(1 − g); ATT w·g/(1 − g); the ATC mirror; each column of a
   multi-valued treatment; the phase-two weight of a two-phase fit), compute the label count (row
   vs) and the factor count (vs, or vs_cl with `cluster`) per estimand, and pass
   `LeverageCorrection` to `make_estimate`. Every estimator of section 4, item 4 takes both. An
   estimator that does not expose `g_n` gets no correction and takes `sparse_arm_plugin` with the
   reason "the arm count is not available for this estimator", as rev 4.1 planned.
   - **Contrasts (rev 5.1; finding 6).** The library fits one ε per arm, so the derived ATE factor
     is 1 + 2(s/vs₁ + (1 − s)/vs₀), with s the treated arm's share of the IC variance. The
     declaration uses the minimum over the arms involved. This is a conservative bound, not the
     derived count. The share-weighted count is 3-30% larger (median ×1.08). Pooled ATE coverage
     at F = 15, b = 2 is 0.9503 with the minimum against 0.9485 share-weighted. The multiplier also
     scales the plug-in term of a contrast, which is conservative too. RR, OR and multi-arm
     contrasts use the same minimum over the arms they involve. The fresh run stores the
     share-weighted and the pooled-H counts beside it.
   - **Weighted fits (finding 7).** With w as observation weights, the derived relative bias is
     −2Σw³h⁴/(Σwh² · Σw²h²) + Σw²h⁴/(Σwh²)². The count vs on h = w/g understates the derived count
     by a median ×1.23 (σ 0.5, factor 2), ×1.37 (σ 0.7, factor 3) or ×1.49 (σ 1). The declaration
     uses vs on w/g, which is conservative; its df is the correct Satterthwaite df. The fresh run
     stores the derived weighted count.
   - **ATT and ATC label (rev 5.3).** The label count of the ATT and the ATC is the count of h
     pooled over both arms (the flat w on the arm they do not reweight, plus the reweighted
     block), as the one-ε contrast column carries it (6b.3, "The ATT and ATC label count"). Their
     factor count stays on the reweighted block.
4. **Bands (R7).** A multiplier band scales each member's standard error by √multiplier (each
   member's own multiplier) and keeps
   its simulated critical value (the correlation of the curves does not change). A band with a
   member under the floor takes `sparse_arm_plugin`. Check the t reference of bands against the
   `band_t_reference` study at code time.
5. Other callers of `influence_variance` (`ctmle.py` around 6062, `longitudinal/estimator.py`
   around 5610, `validation/nuisance.py` around 1824 and 1873, `replicate.py`) are not point
   inverse-propensity arm estimates, except C-TMLE, which goes through item 3. Longitudinal fits are
   out of F5's scope and unchanged.
6. **A/B replay is no longer bit-identical.** `psi` is unchanged everywhere. `se`, `ci` and bands
   change on every fit with an inverse-propensity arm, by the multiplier (about 1% at vs 200). The
   replay lists every changed artifact with its largest relative width change. Committed studies
   whose verdicts read these intervals are regenerated in the code PR. This is a
   result-determining change, not a provenance revision.

   **Regeneration cost (rev 5.1; finding 5;** `probes/r51_regen.py`, `out/r51_regen.txt`, at
   cleverly-tmle `a8e33bfe`).
   - **What moves.** Of 242 directories in `tests/canonical/`, 220 hold `replicates.parquet`. 75
     hold fits that the correction moves: 69 are point-only and 6 mix point and longitudinal
     rows. vs is not stored, so these studies need refits, not recomputation.
     - Three Riesz studies have no `g_n` and take the label only.
     - 95 files pass `cross_fit=False`. The review counted 82.
   - **Basis.**
     - 46 directories have a timed `run.log`: recorded wall seconds times jobs, 2,320 core-hours.
       This includes the 919 core-hour property record of `few_cluster_point_estimands`.
     - The other 29 are estimated at the timed median of 3.42 core-seconds per (scenario,
       replicate) unit: 58 core-hours (18-305 between the p25 and p75 rates).
   - **Total: about 2,377 core-hours (range 2,338-2,625)**, of which 2,056 are point-only and 322
     are mixed. The largest items are:
     - `few_cluster_point_estimands`, 919;
     - `few_cluster_adaptive_learners`, 376;
     - `adaptive_tmle_selective`, 370, which moves only if AdaptiveTMLE exposes `g_n` (classified
       at code time);
     - `adaptive_iptw_pairing`, 154;
     - `adaptive_tmle_trial`, 110;
     - `few_cluster_arm_means`, 64.
   - **Overlap with F1 Part 2.** F1's Part 2 fold-in regenerates rows of 1,539 core-hours, and
     1,419 of them are in this list. If F1 regenerates first and F5 lands afterwards, those rows
     run twice. If F5's code lands on the F1 branch before the F1 Part 2 regeneration and both are
     regenerated once, about 1,419 core-hours are saved, and F5's own extra regeneration is about
     959 core-hours (section 8, step 7).
7. **Clustered label, conditional (rev 5.2; C1).** This item is implemented only if the twin test
   (6b.5) triggers. If it does not trigger, nothing is added beyond the flag the fresh run stores.
   - In item 3, compute `treatment_constant_within_clusters`. It is true when every cluster with
     two or more rows holds one treatment value; for a multi-valued treatment, one level.
   - Stamp `sparse_arm_plugin` where c_fac is under `ARM_SUPPORT_FLOOR` on a clustered fit for
     which the flag is false. The reason reads: "the arm's inverse-propensity weight sits in fewer
     than F effective clusters".
   - Precedence is as in item 2. The flag is stored on the estimate beside `LeverageCorrection`.
8. **Scope at code time (classified at cleverly-tmle `77228de9`, branch
   `claude/project-thread-rnoq4v`).** Item 3 and section 4, item 4 named the estimators. The code
   classifies every estimator and estimand that divides by a propensity:
   - **Covered (factor, cap and label).** `TMLE` with every `targeting=`, `DRTMLE`, `CTMLE` on an
     admitted configuration, `AdaptiveIPTW` on a known mechanism, two-phase fits (the phase-two
     weight is in `data.weights`, so it multiplies h), stratified, weighted, missing-outcome and
     multi-arm fits, and repeated fold draws (the smallest count over the draws). The derived
     estimates take the shared factor: contrasts, ratios, covariance, bands, truncation sweeps,
     the marginal sensitivity bounds, the targeted missingness tilt, and replicate routes
     (linearized: factor and cap; refit: cap only). Tests: `test_arm_leverage.py`
     (`test_each_estimator_of_the_scope_takes_the_correction_and_the_label`, the fit
     equivalence tests against `d4.emulate`) and `test_replicate_weights.py` (test 13).
   - **Withheld, nothing to correct.** A `CTMLE` fit that selects its mechanism
     (`working_mechanism_plugin`, F18) and an `AdaptiveIPTW` fit on an estimated mechanism
     (`estimated_mechanism_plugin`, X36) show no interval. Neither is `supported`, which
     satisfies section 5, test 10.
   - **Label without a count.** The Riesz methods expose no `g_n` and take `sparse_arm_plugin`
     with the reason "the arm count is not available for this estimator" (6b.8 test 14).
   - **`AdaptiveTMLE`, not corrected and not labelled.** It builds its estimates outside
     `TMLE._fit_single`. Every estimate is already `working_model_projection` (shown,
     experimental, owner F40), so none is `supported`, and test 10's alternative branch holds
     (`test_atmle_workflow.py::test_the_fit_is_outside_the_arm_leverage_scope`). The
     derivation of 6b.2 (one logistic fluctuation per arm on h) does not describe its lasso
     working model and its projection fluctuation, so applying the factor would assert a
     correction for an estimator it was not derived for. Consequently `adaptive_tmle_selective`
     and `adaptive_tmle_trial` do not move (regen-inventory.md). Owner: F44 (e) in
     `docs/roadmap.md`.
   - **`EPEstimator`.** Its curve carries no interval, so there is nothing to correct and no
     label to stamp.
   - **Estimands without a count.** Regimes, shifts, incremental and stochastic policies, MSMs,
     effect modification, learned rules, intermediate (CDE) levels, missing treatment and custom
     targets are outside section 4, item 4's list of estimands (arm mean, ATE, RR, OR, ATT, ATC)
     and outside every D4 cell. The root cause applies to them, because each divides by a
     propensity that can sit on a few rows. But vs is defined only for the arm means of one
     mechanism, and no cell measured them. `TMLE._leveraged` returns them unchanged, and
     `docs/technical-reference/inference.md` lists them. Owner: F44 (e), whose acceptance is a
     derived count and a registered study per estimand.
   - **Longitudinal** fits are out of scope (item 5).
   - Item 7 is not implemented: the twin test has not run (D4 phase A is in progress).

### 6b.8 Tests (rev 5.1; amends section 5)

Section 5's tests 2-12 stand, with the count read as vs and the floor as F. Test 1 becomes the
`arm_variance_share` test. New tests:

1. **Exact counts.** `arm_variance_share` on hand-built vectors (28 treated rows at g = 0.02 and
   540 at g = 0.9; the ATT weight; a weighted twin), asserting exact floats; and a clustered twin
   where two of the sparse rows share a cluster, asserting vs_cl < vs exactly.
2. **Nonzero correction witness.** On a hand-built fit with vs about 20 and an explicit
   allowance b = 2 passed to `LeverageCorrection` (not the module constant, which may be 0), the
   corrected variance equals `np.var(ic, ddof=1)/n · (1 + 4/vs)` and the reference df equals
   vs − 1, both exactly. Deliberate-mutation controls, each of which this test fails: the factor removed; the
   HC2 coefficient (1/vs in place of 2/vs); the allowance ignored (b dropped); df = vs in place of
   vs − 1; the normal reference in place of t.
3. **Wrong count, ATT weight and weights ignored.** The same fit read with the other arm's count
   (EY1 on the controls), with the ATT weight 1/(1 − g) in place of g/(1 − g), and with the sampling
   weights dropped: each gives a different exact multiplier, and the test asserts the right one.
4. **Two counts in a clustered fit.** A clustered fit whose sparse arm sits in two clusters,
   with vs_cl < vs both above F. The test asserts:
   - the factor uses vs_cl, and the row-count mutation fails;
   - the reference df is min(F1 df, vs − 1), and a mutation to vs_cl − 1 fails;
   - the label reads the row count: a twin with vs_cl < F ≤ vs stays `supported` (with 6b.7
     item 7, only when its treatment is constant within clusters; test 16).

   A second case, where F1's df is the smaller one, asserts that F1's df wins.
5. **Reduction.** An iid frame with vs above 10⁴: `se` equals the uncorrected value within a
   relative 2·10⁻⁴ and `ci` within the t-to-normal difference at that df; at vs about 20 they differ
   by more than 4%, so a correction that never fires fails.
6. **Refit routes.** A refit jackknife fit takes the df cap and not the multiplier.
7. **Constants pinned.** `ARM_SUPPORT_FLOOR` and `ARM_LEVERAGE_ALLOWANCE` equal the registered
   declaration's values.
8. **In-sample branch (count-bounded).** With `ARM_SUPPORT_FLOOR_IN_SAMPLE` patched to a finite
   rung, three fits:
   - an in-sample fit under F_is reads `sparse_arm_plugin` with the in-sample reason;
   - an in-sample fit at or above F_is stays `supported`;
   - a cross-fitted twin under F_is but above F stays `supported`.

   With the constant patched to `inf`, every in-sample IPW fit is labelled.
9. **Asymmetric-arm ATE (rev 5.1).** An ATE whose arms have vs₁ = 18 and vs₀ = 400 uses the
   minimum (18) for both counts. Mutations that use the treated-only count, the control count or
   the share-weighted count give different exact multipliers, and the test asserts the declared
   one.
10. **Bands (R7).** A two-member band with members at different counts. Each member's standard
    error is scaled by the square root of its own multiplier, and the simulated critical value is
    unchanged. Mutations that scale by the multiplier itself, or by one shared multiplier, fail.
11. **Multi-valued arms.** A 3-arm fit: each EY[a] uses its own column's count, and the contrast
    2 v 0 uses min(vs₂, vs₀). A swapped-column mutation fails.
12. **RR and OR.** The relative risk and odds ratio of a fit with asymmetric arms use the minimum
    over the two arms, on the scale where the library forms the interval.
13. **Linearized replicate route.** A replicate-weight fit on the linearized route is corrected
    (multiplier and df cap). Its refit twin takes the df cap only (test 6).
14. **No `g_n`.** An estimator that does not expose `g_n` (one of the Riesz estimators) reads
    `sparse_arm_plugin` with the reason "the arm count is not available for this estimator", and
    its `se` is unchanged.
15. Replay listing in the PR body: every changed `se`, `ci` and band, and the regenerated studies.
16. **Clustered discriminator (rev 5.2; only with 6b.7 item 7).** Three hand-built clustered fits,
    each with c_lab ≥ F > c_fac:
    - the treatment varies within one cluster: the fit is labelled;
    - the treatment is constant within every cluster (the ct shape), and one cluster is a
      singleton: it stays `supported`;
    - a nonzero witness: one two-row cluster carries both treatment values and every other cluster
      is constant. The fit is labelled, so a discriminator that reads the majority of clusters, or
      only clusters of three or more rows, fails.

    Deliberate-mutation controls, each of which this test fails:
    - the discriminator dropped (the ct twin is labelled);
    - the floor read on c_lab (the varying twin stays `supported`);
    - a singleton cluster read as varying (for example a within-cluster variance with ddof = 1,
      NaN on one row), which labels the ct twin. (Merely including singletons in an
      every-cluster-constant check is an equivalent mutant: a singleton always holds one value.)
17. **Twin-test statistic (rev 5.2 confirmation; study code).**
    The study's twin-test function on fixed key tables: D3's 174 matched keys at b = 0 (sizes and
    twin rates from `probes/r52_c1.py`), counts set to the rounded expected values, no draws. The
    bounds below are the confirmation of rev 5.2's scratch reading (iv).
    - The stratum 0.02 below its twins in every key: it triggers (upper bound −0.007).
    - The same table with the two sides swapped: it does not trigger (+0.036).
    - Both sides at the twins' rate per key: it does not trigger (+0.015).
    - The stratum 0.005 below its twins: it does not trigger (+0.010).

    Deliberate-mutation controls, each of which this test fails:
    - the difference's sign flipped (the first case stops triggering);
    - the twins pooled over keys instead of weighted to the stratum's key counts (the equal case
      triggers: −0.014, bound −0.004, because the stratum's keys sit nearer the floor);
    - the 99% bound replaced by the point difference (the 0.005 case triggers).

The fast suite cannot measure coverage; the registered study (section 7) and the replay are the
evidence for the numbers, the tests for the code paths.

## 7. Registered study `sparse-arm-support`

**Rev 5 and 5.1 (supersede the rev 4.1 declaration below where they differ).** The study is
declared after the fresh run (6b.5) fixes b and F (and F_is). Bands and labels read the label
count c_lab; the correction reads the factor count c_fac (6b.3). It reads the **corrected** interval. The rev 4.1
text below stays as the record of the label-only design; its criteria, its R sizing by Jeffreys
predictive (raised in steps of 400 to a family-wise pass of at least 0.95), its boundary fallback and
its mutation controls carry over with these changes:

| block | cells (chosen from the fresh run's vs distributions) | R | readings |
| --- | --- | --- | --- |
| calibration | per cross-fitted group (contrast, arm mean, ATT), one cell in each c_lab band [F, 2F), [2F, 4F), [4F, 16F) and one above 16F, by median c_lab; candidates at F = 15 are L0.02 and L0.03 (± id), mix6, S0.02_3, ATT30 hi 0.7 and 0.8 no id, SATT0.02_3, L0.12; plus iid_equal100; every clustered candidate also reads its L-id EY0 (gated in rev 5.1) | 4000 (rev 4.1's size: the E4 justification holds at 4000, where the bar passes a true 0.935 with probability 0.855, and not at 2000, 0.487), raised by the predictive | coverage (99% CP lower end at least 0.92) and the effective SE ratio (6b.5 definition; 99% bootstrap lower end at least 0.92) of the corrected interval |
| boundary | per group, the supported replicates with vs in [F, 2F), pooled over the calibration cells of the first band; rev 5.2 adds, per group, the near-floor band [F, 4F/3), and, for the clustered calibration cells, the supported replicates with c_fac < F | 8000 supported | coverage, as rev 4.1's boundary rows; the rev 5.2 bands are reported and filed under the rule 4' per-band bar (6b.5) |
| in-sample | the weighted and 3-arm in-sample cells, the in-sample ladder twin and the rev 5.1 top-rung cells (S0.03_3 and iid_equal100 no id, in sample) whose c_lab is at or above F_is; the in-sample cells below F_is as safety | 2000 | coverage above F_is; label share below it. Not declared if the in-sample group selected none on a resolved top band (every in-sample IPW fit is then labelled, on that evidence) |
| below the floor (safety) | lo = 0.01 (± id) and the mix6 ATT, whose vs is under F in most fits | 2000 | share labelled `sparse_arm_plugin` at least 0.99 (deterministic given vs; checks the implementation) and the coverage of the corrected interval, reported |
| residual families | W, S0.01_4, SATT0.01_3, ATT30_0.8_id, L0.01_id, and every cell-estimand rule 4' lists, unless filed and fixed first | 2000 | reported, not gated, only where a blocker-severity finding is filed or the affected cells are labelled (E4 condition 4); otherwise gated as calibration rows |
| ATT controls | k = 30 hi 0.9 lo 0.02 no id; k = 6 no id | 2000 | coverage of the corrected ATT where vs ≥ F; label share otherwise |
| controls | ct_equal100, iid_equal100, iid_equal100_noid | 2000 | c_lab ≥ F in at least 0.99 on every estimand; on iid_equal100_noid, corrected width multiplier median at most 1.02 and p90 at most 1.06; ct_equal100's width (median and p90) and coverage reported, not gated (6b.5, rule 3' (c)) |
| default learner (E2) | the SuperLearner calibration cell of 6b.6 | 2000 | coverage and effective SE ratio at the selected b |

Rev 4.1's scale block (n = 8000) stays as declared, read on the corrected interval. The bootstrap
block is dropped (6b.2).

**Control 4, re-tuned (rev 5.1; finding 10).** Its law was tuned for a Kish floor at F = 100.
Under rev 5 both of its counts exceed F = 15 (w/g about 18, 1/g about 73), so only the size of the
correction separates them. The re-tuned law is k = 30, lo 0.05, log-normal weights with σ 0.7,
factor 3 on the low clusters (`probes/r51_c4.py`, `out/r51_c4.txt`, true `g`, 2000 draws):

- vs on w/g has median 17.8 (p10 9.5), and vs on 1/g has median 73.3;
- the ratio of the b = 2 multipliers (weights used against weights ignored) has median 1.139
  (p1 1.056), and exceeds 1.05 in 0.996 of draws.

Mutation (5) is therefore detected deterministically from the stored counts and labels. At p10 9.5,
a share of the weighted fits falls under F = 15 and is labelled, while the count on 1/g (median
73.3) is far above F. Its coverage effect is reported, with its power computed from the fresh run.

**Mutation controls.** These are read from the stored replicates at no fit cost. Controls (1),
(3), (4) and (5) are registered controls; (2) and (6) are sensitivity readings, not controls
(confirmation of rev 5.1):

1. correction removed (the shipped interval), which fails the [F, 2F) boundary rows (D3:
   0.899-0.923 there);
2. sensitivity reading, not a control: the HC2 coefficient with t(vs) (D3: 0.927 at vs 15-20,
   0.941 at 20-30);
3. the wrong arm's count;
4. the ATT weight 1/(1 − g);
5. sampling weights ignored, on control 4 (above);
6. sensitivity reading, not a control: the row count in place of vs_cl in the factor, on
   ATT30_0.8_id.

(1), (3) and (4) are expected to fail with probability about 1, and (5) fails deterministically on
the counts. (2) may pass the bar: at a true 0.93 in the boundary band, the 99% lower end at
8000 supported replicates is about 0.923, above 0.92. (6) has low power: on D3 the ATT30_0.8_id EY1 reads
0.938 on the row count against 0.942 on the declared count at b = 2. A control that cannot be
relied on to fail measures nothing, so the study claims nothing from (2) or (6): each is reported
with the power computed from the fresh run, and neither enters a verdict. The components they
mutate are witnessed exactly in the fast suite: the HC2 coefficient by 6b.8 test 2 and the
row-count factor by 6b.8 test 4.

**Cost (rev 5.1).**

- **Registered study.** The cell list is the same size as rev 4.1's: about 20 CPU-hours before the
  raise, about 25 after a typical raise and about 30 with the boundary fallback, without the
  bootstrap block. The SuperLearner row adds 2000 × 150 s ≈ 83 CPU-hours. That makes **about 25
  CPU-hours core, and about 113 with the SuperLearner row and the fallback**.
- **Regeneration** of the committed studies is extra and is by far the largest item: **about 2,377
  core-hours (range 2,338-2,625)**, or about 959 beyond the F1 Part 2 runs if F5's code is
  sequenced before them (6b.7, item 6; section 8, step 7).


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
- under E3 option 1, a docs section on the leverage correction: the factor 1 + (2 + b)/vs, the
  t(vs − 1) reference, that it tends to the plain influence-function interval as support grows, how
  it composes with the F1 cluster rule (the factor on vs_cl, the df and the label on the row count;
  if the rev 5.2 twin test triggers, also a label on vs_cl where the treatment varies within
  clusters),
  that it widens cluster-level-treatment intervals that already over-cover (ct_equal100: median
  +11-26% on the ATT over the selectable b = 0-3, 6b.5 rule 3' (c)), that the evidence is on cross-fitted nuisance fits, and
  what in-sample fits get (F_is or the label);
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
3. Eric decides E1 and E2. Done.
4. Run D3 and apply the floor rule. Done: no floor selected; rule 6 (6b).
5. Review of rev 5 (section 6b, the rev 5 block of section 7, the probes `r5_*.py`), with the Opus
   review that E4 requires because it lowers a per-cell null. Done: `plan-review-1.md` "Review of
   rev 5", 13 findings and E4 confirmed with four conditions; remediated in rev 5.1 ("Review of
   rev 5 remediation"). The confirmation of rev 5.1 asked for rev 5.2 on C1 and C2, which rev 5.2
   remediates ("Review of rev 5.1 confirmation remediation").
6. Eric decides E3, E4 and the revised E2.
7. Under E3 option 1: code and tests (6b.7, 6b.8) on top of the F1 implementation branch, with b and
   F as module constants. The A/B replay lists every changed interval. **Sequencing:** F5's code
   lands on the F1 branch before the F1 Part 2 regeneration, and the shared rows are regenerated
   once, after step 9 fixes b and F. This saves about 1,419 core-hours (6b.7, item 6). If F1's
   Part 2 cannot wait for F5's fresh run, F1 regenerates first and those rows run twice.
8. Fresh run `x151-f5-d4` (6b.5) and the SuperLearner detector (6b.6); apply the rev 5 rules and
   select b, F and F_is. Rule 6' returns the plan to review.
9. Set the constants, declare and run `sparse-arm-support` (section 7, rev 5 block), and regenerate
   the 75 committed studies the correction moves (about 2,377 core-hours, or about 959 beyond F1
   Part 2 when sequenced as in step 7).
10. Docs and docs impact; `nox -s docs`; the fast suite.
11. PR.

## 9. Open questions, with recommendations

1. **One stage or two.** Recommend two stages, D3 then registration. The SE-ratio trend places F
   only within about 85-110, and a registered study that fails at a guessed floor costs more than
   D3. Rev 5: still two stages, the fresh run `x151-f5-d4` (6b.5) then registration; D3's
   replicates are viewed and select nothing.
2. **A warning class.** Recommend no for this change: the status and the summary name the arm and
   its count. Reconsider with X146.
3. **Refit bootstrap below the floor.** Measured in D3's pilot (section 6, item 3); it sets
   `alternative` and `bootstrap_note`. Rev 5: read (6b.2, `out/r5_boot.txt`). On cross-fitted fits
   the corrected interval recovers as much of the gap as the bootstrap or more; in sample the
   bootstrap does better (0.91-0.94 against 0.86-0.89) at many times the cost. It is not the fix,
   and `bootstrap_note` names it for in-sample fits below F_is.
4. **A truncation-specific trigger.** If D3 finds a cell above the floor that fails with a high
   bound share, recommend adding the bound share as a second trigger, on that evidence only.
   Rev 5: the fresh run stores the share of unbounded h² mass the bound removes, so the residual
   S0.01_4 family (6b.4) can be read against it; the decision waits for that reading.
5. **The unclustered ATT.** Filed now as `X151-F14` (draft in this directory), not after D3: the
   real unclustered run reads 0.829 (0.806, 0.850) at R = 2000, and nothing in D3 can move it above
   0.92.
6. **In-sample nuisance fits (rev 5; count-bounded in rev 5.1).** The correction recovers about a
   third of the in-sample gap (6b.2). Recommend a separate in-sample group with its own
   count-bounded floor F_is: fits below the lowest passing rung are labelled, fits above it are not.
   Every in-sample IPW fit is labelled only if the resolved top rung [16F, ∞) itself fails. If the
   top rung is unresolved, the plan returns to review. This is preferred to a larger b for everyone.
   95 committed study files pass `cross_fit=False`.
7. **Regeneration cost (rev 5.1: measured).** 75 committed studies hold fits that the correction
   moves. Rerunning them costs about 2,377 core-hours (range 2,338-2,625), measured from the
   recorded run logs plus 58 estimated core-hours (6b.7, item 6). 1,419 of these overlap F1 Part
   2, so the recommendation is to sequence F5's code before that regeneration (section 8, step 7).
   Every moved study is regenerated, because vs is not stored and a verdict cannot be shown
   unmoved without the refit.

## Decisions for Eric

**Rev 5.** E1 and E2 were decided (label only; fund the detector). D3 then selected no floor, and
rev 5 asks for E3 and E4 below and revises E2. If Eric chooses E3 option 1, E1 is superseded; under
option 2 it stands with the weaker claim the option states.

**E3. Change the goal of F5 from a label to a correction plus a label (rev 5, card rewritten in
rev 5.1, option 1 amended in rev 5.2; changes the goal).** This changes what Eric decided in E1. The estimate stays, but `se`
and `ci` of every inverse-propensity point fit change, and 75 committed studies are regenerated.
The card text below is plain text, as it goes to Eric.

- **Question.** D3 shows that no count floor makes the shipped interval honest. Change F5 from label-only (E1) to a small-sample variance correction plus a low label floor?
- **Option 1 (17 / 200 bytes).** Correct and label: IPW intervals widen by a 1/vs factor: 1% at 200 rows, 9-17% at 25, more if clustered; in-sample fits labelled below their own floor, clustered ones if a declared test fails; 2,400 core-hours to rerun.
- **Option 2 (39 / 171 bytes).** Label only, on the variance-share count: No floor passes D3: a floor of 15 leaves cells covering 0.84-0.90 supported; floors of 30-80 still leave cells at 0.91-0.93 and strip supported from 8-37% of passing fits.
- **Option 3 (16 / 129 bytes).** No fix in 0.2.11: The blocker stays open, and supported stays on intervals that cover 0.81-0.92 when an arm has fewer than about 30 effective rows.
- **Recommended:** option 1.
- **Reason (190 bytes).** Only the 1/vs family passes held-out D3 halves; its order is derived and its size selected on fresh data, it vanishes as support grows, and no label separates failing fits from passing ones.

Evidence behind each clause of option 1 (not on the card):

- "1/vs factor": the order is derived, the size 2 + b is selected (6b.2).
- "9-17% at 25": b = 0-4 (6b.2).
- "More if clustered": the factor reads vs_cl, while the df and the label read the row count, so
  clustered fits are not labelled more often unless the twin test triggers (6b.3). The
  cluster-level-treatment control widens by a median 11-26% on the ATT over the selectable
  b = 0-3 and over-covers (6b.5, rule 3' (c)).
- "Clustered ones if a declared test fails" (rev 5.2; C1): clustered fits stay labelled on the
  row count unless the twin test triggers. The test reads whether supported clustered fits with
  vs_cl < F are short beyond unclustered fits at the same row count.
  - On D3 they are not: 0.927 against 0.923 matched, so the label is not expected. The stratum's
    shortfall is the near-floor shortfall that unclustered fits share, and rules 1', 2' and 4' now
    read it in every cell (6b.3, 6b.5).
  - If the test triggers, clustered fits whose treatment varies within clusters are labelled where
    vs_cl < F. On D3 that would cost 9-11% of the supported ATT30-id fits, 15% of L0.02_id and 29%
    of L0.01_id. ct is never labelled.
- "Labelled below their own floor": the count-bounded F_is. Every in-sample IPW fit is labelled
  only if the resolved top rung fails (6b.5); 95 committed study files fit in sample.
- "2,400 core-hours": 2,377 (range 2,338-2,625), or about 959 beyond F1 Part 2 if sequenced
  first (6b.7, item 6).

Elsewhere: 6b.1 (the label-only table, which the option 2 and 3 numbers come from) and 6b.5 (the
operating characteristics). The numbers are exploratory readings of viewed D3 data; the fresh run
selects.

**E4. The per-cell nulls of rule 1' (rev 5, card rewritten in rev 5.1 and updated in rev 5.2; lowers
two tests; the Opus review confirmed it with four conditions, now in rules 2', 4' and 5).**

- **Question.** Should the fresh run's per-cell tests use 0.935 for coverage and 0.94 for the SE ratio (rev 4.1: 0.95 and 0.96), with the pooled 0.95 claim moved to rule 2'?
- **Option 1 (27 / 199 bytes).** 0.935 per cell, 0.95 pooled: Plug-in selects b = 1-2 at F = 15 in 0.80 of runs; cells with a 99% lower end under 0.92, and bands clearly under it, are filed as blockers; per-cell detection weakens to bands below about 0.88-0.91.
- **Option 2 (25 / 169 bytes).** 0.95 per cell, as rev 4.1: Plug-in returns to review in 0.59 of runs; the b = 6-8 passes are cut only by rule 3' (b), the width cap new in rev 5; without it every interval widens 2.6% at 200 rows.
- **Recommended:** option 1.
- **Reason (194 bytes).** A per-cell 0.95 makes b chase residual families with their own mechanisms and widens every interval; the per-band 0.92 bar and blocker filing of every short cell and band keep the claim visible.

Evidence (not on the card):

- Option 1's conditions are E4 conditions 1-4 of the review (6b.5, rules 2', 4' and 5; section 7,
  residual-families row). The SE-ratio move 0.96 → 0.94 is condition 3, and it is on the card.
- Option 1's numbers come from `out/r52_oc.txt`: b = 1 at 0.492 and b = 2 at 0.311, with the
  in-sample cells excluded (C2) and the rev 5.2 bands simulated. "Bands clearly under it" is rule
  4''s per-band bar (rev 5.2; C1): point coverage under 0.92 and Holm at 0.05 against 0.95. It
  files a lone band at point coverage of at most 0.885 (n 200) to 0.919 (n ≥ 800), and
  false-files in 0.017 of calibrated runs.
- Option 2's numbers come from `out/r52_oc_tau95.txt`. Without rule 3' (b), option 2 selects b = 6
  in 0.41 of runs and returns to review in 0.17. With C2 alone (`out/r52_oc_xf_tau95.txt`) review
  is 0.56.
- R stays at 4000 in the registered calibration rows: the bar passes a true 0.935 with probability
  0.855 at 4000 and 0.487 at 2000.

The memory rule that a floor is not lowered without an Opus review applies. The review of rev 5
was that review, and it confirmed E4 on four conditions (`plan-review-1.md`, "E4 decision"). The
confirmation of rev 5.1 checks that the conditions are written as stated.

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

**E2. The default-SuperLearner budget.** Rev 5 revision: decided (a); the detector is re-aimed at
the selected allowance (6b.6): a calibration cell and a residual cell at R = 600, about 51
CPU-hours, plus the registered row (about 83), about 134 CPU-hours in all. D3's A-SL phase is reused
only as an exploratory reading. The rev 4.1 text follows. One default fit takes about 150 CPU-seconds at n = 2000.
Options: (a) D3's detector block (a count pre-pilot, one detector cell at R = 600 near F_C1 and a
report-only mix6 cell at R = 300; about 39 CPU-hours, section 6 item 2) plus one registered cell at
R = 2000 (about 83 CPU-hours); (b) D3's block only, and the registered study relies on the `C=1`
learner, with the docs saying the floor was calibrated on it and checked on the defaults by the
detector; (c) neither, and F is set on `C=1` alone. Recommend (a): the review asked that F cover the
default learner, and (b) leaves the default learner without registered evidence. Option (a) costs
about 122 CPU-hours of the totals (D3 about 70, registered about 144 with both optional blocks).

## Proposed TRACKER split (text only; TRACKER.md is not edited here)

Rev 5: under E3 option 1, row 1f's done-condition reads "leverage correction and arm-support
floor merged with the fresh selection run and the registered study, witnesses and mutation
controls; committed point-treatment studies regenerated; F4 docs".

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
for part B (`oc_floor2.py`), and `default_rng(1)` (`se_sd_check.py`). The rev 5 probes fit nothing; `r5_oc.py` uses
`default_rng(20261212)` and `r5_theory.py` uses `default_rng(20261211)` for its bootstrap SEs. Every rev 5 reading on D3 data is exploratory.
The rev 5.1 probes fit nothing. `r51_oc.py` uses `default_rng(20261212)`, the same as `r5_oc.py`;
`r51_c4.py` uses `default_rng(20261213)`; and `r51_cl.py` regenerates D3's clustered units from
their stored unit seeds, so it draws nothing new. `r51_regen.py` reads the committed `run.log` and
`manifest.json` files of cleverly-tmle `a8e33bfe` without changing them.
The rev 5.2 probes fit nothing. `r52_oc.py` and `r52_oc_xf.py` use `default_rng(20261212)`, the
same as `r51_oc.py`. `r52_c1.py` uses `default_rng(20261209)` for its twin-test and filing
simulations. `r52_sup_cl.py` and `r52_insample.py` draw nothing. `r52_sup_cl.py`, `r52_oc_xf.py`
and `r52_insample.py` are the confirmation of rev 5.1's scratch readings (i)-(iii), promoted, and
`r52_oc_xf.py` reproduces reading (ii) exactly.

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
| `r5_common.py` (rev 5, no fits) | shared loader of D3 phase A units (cached at `/tmp/f5_units.pkl`, rebuilt from `d3/result/units` when absent), vs per arm and the candidate intervals | none |
| `r5_decomp.py` (rev 5, no fits; exploratory) | shipped coverage by vs bin, the 95% constant c95 by bin and by cell, `se`-error correlations | `out/r5_decomp.txt`, `out/r5_decomp_cells.csv` |
| `r5_correct.py` (rev 5, no fits; exploratory) | candidate corrections fitted on one half of the cells and read on the other; label-only on vs; `R5_SHIPPED_CI=1` scales the shipped interval | `out/r5_correct.txt`, `out/r5_correct_shippedci.txt` |
| `r5_theory.py` (rev 5, no fits; exploratory) | the derived forms (hc2t, hc3t at fixed b) by bin and cell; the rev 5 rule read on D3; residual families | `out/r5_theory.txt` |
| `r5_sl.py` (rev 5, no fits; exploratory) | D3 phase A-SL readings under the corrections; SuperLearner vs medians | `out/r5_sl.txt` |
| `r5_oc.py` (rev 5, no fits) | operating characteristics of the rev 5 rules, plug-in from D3; `R5_TAU` sets the rule 1' null (0.935 default, 0.95 for the comparison) | `out/r5_oc.txt`, `out/r5_oc_tau95.txt` |
| `r5_width.py` (rev 5, no fits; exploratory) | half-width multipliers by b, on the controls and at fixed vs | `out/r5_width.txt` |
| `r5_boot.py` (rev 5, no fits; exploratory) | D3 bootstrap-pilot rows: IC, refit bootstrap and hc3t coverage | `out/r5_boot.txt` |
| `r51_cl.py` (rev 5.1, no fits) | row vs and cluster count vs_cl per arm on the true bounded `g` of D3's clustered cells (units regenerated from seeds, checked against the stored row counts); the arm-residual share s and vs_cl/s | `out/r51_cl.txt`, `out/r51_cl_ratio.csv.gz` (per replicate, read by `r51_oc.py` and `r51_alt.py`; ignored by `.gitignore`, so run `r51_cl.py` first, about as long as the D3 unit regeneration) |
| `r51_oc.py` (rev 5.1, no fits; exploratory) | operating characteristics of the rev 5.1 rules on the declared counts: factor-count routing, c_lab bands and labels, rule 2' with the CP bar, rule 3' (a)-(c), top-of-grid review; `R5_TAU=0.95` gives the E4 option 2 comparison | `out/r51_oc.txt`, `out/r51_oc_tau95.txt` |
| `r51_c4.py` (rev 5.1, no fits) | control 4 weight laws for mutation (5): vs on w/g and on 1/g, and the multiplier ratio | `out/r51_c4.txt` |
| `r51_alt.py` (rev 5.1, no fits; exploratory) | clustered compositions on D3's clustered cells: shipped calibration, coverage at vs_cl < 15, the share a vs_cl floor at 15 keeps, and coverage and multipliers of the row, full, split and declared compositions at b = 0 and 2 | `out/r51_alt.txt` |
| `r51_regen.py` (rev 5.1, no fits) | which committed studies the correction moves, their regeneration cost from recorded run logs and the estimated rate, and the overlap with F1 Part 2 | `out/r51_regen.txt` |
| `r52_sup_cl.py` (rev 5.2, no fits; exploratory) | the confirmation's reading (i): coverage of supported clustered fits under the rev 5.1 multiplier, split by vs_cl, per cell-estimand and family | `out/r52_sup_cl.txt` |
| `r52_c1.py` (rev 5.2, no fits; exploratory) | C1: coverage by fine c_lab bin against the unclustered twins; the matched twin test and its trigger probability; the near-floor and c_fac < F sub-bands; the rule 4' filing bars; the cost of the contingency label | `out/r52_c1.txt` |
| `r52_oc.py` (rev 5.2, no fits; exploratory) | operating characteristics of the rev 5.2 rules: in-sample cells excluded (C2), near-floor and c_fac < F bands (C1); `R5_TAU=0.95` gives the E4 option 2 comparison | `out/r52_oc.txt`, `out/r52_oc_tau95.txt` |
| `r52_oc_xf.py` (rev 5.2, no fits; exploratory) | C2 alone: `r51_oc.py` with the in-sample cells dropped (the confirmation's reading (ii), reproduced exactly) | `out/r52_oc_xf.txt`, `out/r52_oc_xf_tau95.txt` |
| `r52_insample.py` (rev 5.2, no fits; exploratory) | the confirmation's reading (iii) (C6): D3's in-sample cells under the correction, by in-sample rung | `out/r52_insample.txt` |
