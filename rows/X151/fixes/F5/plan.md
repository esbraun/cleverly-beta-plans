# X151-F5 (with F4): fix plan, rev 1

Rev 1, 2026-12-09. Plan only: no code has changed. The plan builds on cleverly-tmle branch
`claude/project-thread-rnoq4v` at `3c99ab41`, which carries the F1 `lead` rule
(`fixes/F1/plan.md`, section 4a) on top of main. Every reading below was taken at that commit.

## 0. Sources and scope

Sources:

- `external-review/library-audit-2026-12-06/findings/X151-F5.md`. This is the release-0.2.11
  blocker: `supported` point intervals under-cover when an arm is row-sparse, clustered or not.
- `external-review/library-audit-2026-12-06/findings/X151-F4.md`. This is the major finding on the
  clustered ATT, which is labelled `experimental`.
- `fixes/F1/plan.md`, section 4a, with the D2 law and its readings (`fixes/F1/d2/`: `d2.py`,
  `cells.py`, `truths.json`).
- The probes in `probes/`, with their outputs in `probes/out/`. They used about 4.5 CPU-hours, with
  `OMP_NUM_THREADS=1` and the cleverly-tmle venv on Python 3.13.

The D2 mix law is 100 clusters of 20 rows, n = 2000, with S1 covariates and a binary outcome. The
propensity is 0.9 in `k` clusters and `lo` elsewhere: mix30 is k = 30 and mix6 is k = 6, both at
lo = 0.02. The outcome ignores the cluster, so the truths do not depend on `g`:

| truth | value |
| --- | --- |
| ATE = ATT | 0.144608 |
| EY1 | 0.561277 |
| EY0 | 0.416669 |

The probes used scikit-learn `LogisticRegression(C=1)` learners, the same ones D2 uses. The outcome
model adds `PolynomialFeatures`.

Scope:

- In scope: point TMLE arm means (binary and multi-valued treatment), the ATE and its contrasts
  (RR, OR), ATT and ATC, with or without `cluster=`, weighted or not.
- Out of scope:
  - longitudinal fits, which already raise `SparseInfluenceWarning` and are covered by X146;
  - dose-response, which has its own Kish floor (`dose_response.DEFAULT_SUPPORT_FLOOR = 50`);
  - the cluster-mass rule, which is F1;
  - F3 and F6.

One finding widens the scope. The **unclustered** mix6 ATT reads `supported` (row T02.binary,
`probes/out/lab.txt`) and covers 0.820, with an SE ratio of 0.735 (`probes/out/uncl_cov.txt`,
R = 1000, normal reference). That is a supported failure on the ATT's control arm. F5 as filed
names arm means and the ATE. Section 9 proposes a findings edit, to be made after D3 confirms the
reading on at least 3000 draws.

## 1. Root cause, with evidence

**Claim.** A first-order (influence-curve) interval is calibrated only when the arm that carries the
inverse-propensity weight has enough *effective rows*. In the mix laws, the treated arm's weight
`1/g` sits on about 28 treated rows in the 70 low clusters (1400 rows at g = 0.02). There, three
second-order effects that vanish asymptotically are each about 10-15% of the variance, and they
compound:

1. **The fitted propensity is shrunk toward the pooled rate in the sparse stratum.** So `1/g_n²`,
   which dominates the variance, is underestimated.
   - With `C=1`, the mean `g_n` on low rows is 0.0238 in-sample and 0.0243 out-of-fold, against an
     observed rate of 0.0196.
   - The ratio of `E[1/g_n²]` to the truth's is 0.77-0.88 at mix30 and 0.79-0.95 at mix6
     (`probes/out/g_probe.txt`).
   - In the decomposition (`f5_decomp.py`, `probes/out/decomp_mix30.txt`, R = 1000), the variant
     that knows `g` (`kg`) lifts the mix30 ATE SE ratio from 0.904 to 1.006, and EY1's from 0.898
     to 1.012.
   - The residual second moment on low treated rows is 0.883 of the truth with the library's fit
     and 1.09 with known `g`.
   - The effect depends on the learner. A correctly specified, parsimonious `g` (`gv`) reaches an
     SE ratio of 1.025, and an unpenalized `g` (`gu`) reaches 1.055 (`probes/out/cand.txt`).
2. **A second-order remainder carries about 15% of `var(psi)`, and no influence-curve variance
   contains it.** At mix30, `sd(L)/sd(psi)` is about 0.92 and `sd(rem)/sd(psi)` about 0.39, where L
   is the oracle linear term (`decomp_mix30.txt`).
3. **The variance estimate is itself noisy.**
   - Even at an SE ratio of 1, mix30 EY1 with known `g` covers 0.932 (R = 1000).
   - With the oracle SE, mix30 covers 0.947-0.952, and `psi` is normal (skew within ±0.1). With the
     Platt-calibrated SE, the ratio is about 0.98 but coverage stays at 0.930-0.933, because
     CV(var) is 0.27-0.30 (`probes/out/iso_gap.txt`).
   - The implied df is 22-27, and a t at that df does not close the gap (0.933-0.937).

All three shrink as the arm's effective row count grows. The arm Kish count, (Σh)²/Σh² over the
arm's inverse-propensity weights h, tracks coverage. The lo ladder at k = 30 (`f5_kish.py`,
`probes/out/kish.txt`, R = 300 a cell, ATE and EY1) reads:

| lo | arm Kish median (p10) | coverage | SE ratio |
| --- | --- | --- | --- |
| 0.01 | 38.6 (35.7) | 0.74-0.77 | 0.59-0.62 |
| 0.02 | 57.4 (47.5) | 0.927 | 0.92 |
| 0.03 | 83.6 (68.6) | 0.933-0.950 | 0.93 |
| 0.04 | 109.2 (92.4) | 0.953 | 1.00 |
| 0.05 | 134.7 (115.4) | 0.940-0.947 | 0.99 |

Two other readings on the same scale:

- mix6 ATE and EY1: arm Kish 40.
- The good controls (iid_equal100, ct_equal100, iid_giant0.3): arm Kish about 820.

At lo = 0.01 the default ATE truncation bound, 5/(√n log n) = 0.0147, sits above the true 0.01.
Every variant then reads an SE ratio of about 0.60 and coverage of about 0.77 (`cand.txt`), and no
variance fix helps. The same Kish count catches this regime: 38.6 is the lowest rung.

**F4 is the same mechanism, on the ATT's control weights `g/(1−g)`.**

- At mix6, about 12 control rows in the 6 high clusters carry the control-arm weight. The control
  Kish is 33 (`kish.txt`).
- The learner shrinks the high-cluster `g`. The residual moment on high-cluster controls is 0.589
  of the truth with the library's fit and 1.146 with known `g`. The ATT SE ratio is 0.736 with the
  library's fit and 1.015 with known `g` (`decomp_mix6.txt`).
- Known `g` still covers only 0.896, because of mechanism 3.
- Under the lead, the clustered ATT on the ct cells is fine (0.937-0.972, F1 D2). The clustered
  `attc` is cluster mass, and the lead already withholds it (F1).
- The clustered ATT is labelled `experimental` today on every estimand. So F4's harm is the
  unclustered twin above, which is `supported`.

**What the evidence rules out.**

- Truncation is not the main cause at mix30. Removing it (`gb`) leaves mix30 essentially
  unchanged. At mix6 it raises the ATE SE ratio from 0.899 to 0.946, so truncation contributes
  there.
- Cluster correlation is not the cause. Unclustered fits fail the same way: mix6 ATE 0.905, mix30
  EY1 0.904 (`uncl_cov.txt`).
- The curve's own Kish count does not separate bad cells from good, so it cannot serve as the
  trigger:
  - on cluster sums, ct_equal100 reads 14-20 and is fine, and mix30 lo = 0.05 EY0 reads 15 and is
    fine;
  - on rows, it is noisier and also responds to the outcome residuals (`kish.txt`).

## 2. Theory of the fix

**What is exact, and what is convention.**

- Exact: the influence-curve variance is first-order. The remainder and the error in the variance
  estimate are O(1/n_eff) relative to it, where n_eff is the arm's effective row count. So
  calibration needs n_eff large, and the arm Kish count is the standard plug-in for n_eff under
  inverse-probability weights. This is the same quantity `dose_response` floors at 50 for kernel
  weights, and the same one `SparseInfluenceWarning` reads on the curve.
- Convention: no theorem gives the numeric floor. It is calibrated against measured coverage. On
  the evidence it lies between 84 and 109 for the D2 laws and the default bar. The floor is a
  provisional 100, set finally by D3's pre-declared rule (section 7).

**The fix withdraws a claim; it does not change a number.** Below the floor, an estimate carries a
new shown-interval status, `sparse_arm_plugin` (experimental), on the model of
`low_dose_support_plugin`. `psi`, `se` and `ci` are unchanged. This is the best fix on statistical
merit for three reasons:

- No variance correction we measured restores supported-grade coverage below the floor (section 3).
  Mechanism 3 leaves about 0.93 even at an SE ratio of 1, which is under the bar's working margin.
- Above the floor the shipped interval already passes, so any correction would only add noise or
  width there.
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

**The truncation regime.** When truncation binds on a large share of an arm, the true propensity
lies below the bound. The count is then computed on bounded weights and overstates support. lo =
0.01 still reads 38.6, well under the floor, so the floor catches it in the measured laws. The study
holds one cell for it (section 7). If D3 shows a truncation cell above the floor that fails, the
open question in section 9 applies.

## 3. Alternatives considered

| alternative | measured | verdict |
| --- | --- | --- |
| Variance-only calibration of `g_n` (isotonic, Platt) | mix30 ATE: lib 0.859 / 0.897, iso 0.932 / 0.918, Platt 0.982 / 0.933 (`iso.txt`, R = 600) | rejected: coverage stays near 0.93 (mechanism 3); Platt inflates SEs 4-12% where nothing is wrong (lo = 0.05: EY0 1.119, ATT 1.129); in-sample calibration overfits cluster-level treatment and **harms** ct cells (ct_equal100 1.03 → 0.93, ct_fewlarge 1.12 → 0.79-0.86) |
| Calibrated targeting (refit `g` through Platt, isotonic) | plattT 0.983 / 0.935, `sd(psi)` unchanged; isoT worse | rejected: changes `psi`, gains nothing over variance-only |
| HC3-style leverage inflation | 0.913 at mix30 (`cand.txt`) | rejected: too small, wrong shape |
| Kish or Satterthwaite t df | t at df 22-31 adds under 0.005 (`iso_gap.txt`) | rejected |
| Trigger on the curve's Kish count | ct_equal100 reads 14-20 and is fine (`kish.txt`) | rejected: does not separate |
| Learner advice (parsimonious `g`) | `gv` fixes mix30 (1.025 / 0.955) | rejected as the fix: the user's learner is unknown; kept as a docs hint |
| Refit (nonparametric) bootstrap | not measured | open question 3: it may capture mechanisms 1 and 2, but its cost and its guarantee at n_eff about 30 are unknown |
| Docs only | none | rejected: leaves `supported` on failing intervals, which is the blocker |

## 4. Code changes (cleverly-tmle, on top of `3c99ab41`)

The names below are proposals. Read the exact sites at code time. `_support.py` and
`_inference_status.py` change often.

1. `src/cleverly/inference/influence.py`: add `arm_weight_kish(weights, mask) -> float`, the Kish
   count (Σh)²/Σh² over `weights[mask]`. It returns `inf` when the mask is empty and the arm is not
   read. Doctest it next to `kish_count`.
2. `src/cleverly/_inference_status.py`:
   - add `ARM_SUPPORT_FLOOR: Final[float]`, provisionally `100.0` and set by D3;
   - add `"sparse_arm_plugin"` to the status literal and to `STATUS_RECORDS`, with a
     `StatusRecord` modelled on `low_dose_support_plugin` (around line 1477): `plain_reason`,
     `reason`, `assessment_note`, `bootstrap_note`, `diagnostic_noun`, `reopened_by` set to the
     new roadmap item, `alternative=NO_ALTERNATIVE`, `interval="shown"`, and `shown_reason`;
   - the reason names the arm and its count, for example "the treated arm's inverse-propensity
     weight sits on about 41 effective rows (floor 100)".
3. The per-estimate stamp path in `_support.py` (near `support_for`, around line 3080) and the
   per-estimate floors in `_inference_status.py` (around lines 737-830):
   - after the fit-level conditions (truncation, score, nuisance floor) and the cluster floors, an
     estimate whose arm count is under the floor takes `sparse_arm_plugin` unless it is already
     withheld or more severe;
   - the order of precedence follows the existing rule that the most severe status wins, and
     `withheld` beats shown.
4. `src/cleverly/estimators/tmle.py`, around lines 1085-1145, where `with_score_condition` and
   `stamp_inference` run: compute the arm counts from the fitted `g_n` after the bounds, and from
   the weights. Pass them to the stamp.
   - The ATE path and the ATT path use their own bounds.
   - Multi-valued treatment reads each arm's column.
   - Estimators that share this curve (C-TMLE and the AIPW/one-step paths, if they stamp through the
     same function) take it too, because the label only withdraws a claim. Check each at code time.
5. Assessment and summary: `assessment.py` lists below-floor estimates the way it lists
   `low_dose_support_plugin` pairs (around line 5271).
6. Do not add a new warning class (open question 2).

Every change is a label change. A/B replay (`tests.canonical.replay_committed`) must show `psi`,
`se` and `ci` bit-identical on every committed artifact and list the status changes, which is the
review evidence.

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
   exact values.
5. Clustered and unclustered twins give the same label for the same weights (row-level count).
6. `ARM_SUPPORT_FLOOR` is pinned to the registered declaration's floor, as X95 pins the dose floor.
7. The `STATUS_RECORDS` registry tests, the plain-reason text test, and the docs-reference tests
   pick up the new status.
8. A/B replay listing the label changes, in the PR body.

## 6. Development study D3 (selects the floor)

D3 is unregistered, like D2. It is a reading run whose rule is written before it runs.

- Laws (n = 2000, `LogisticRegression(C=1)` learners, the library's default bounds):
  - the k = 30 ladder with lo ∈ {0.01, 0.02, 0.03, 0.04, 0.05, 0.07}, each with and without `id`;
  - mix6;
  - ATT cells with k = 30 at hi 0.8, and with k = 6;
  - the controls iid_equal100 and ct_equal100.
- R = 2000 a cell. Record per replicate the arm counts, the labels and the coverage of every
  estimand.
- Cost: about 8 CPU-hours (0.55 s a fit, about 16 cells × 2000 × 2 designs ≈ 64k fits ≈ 10 h on
  one core, 8 h with partial overlap).
- Floor rule, written before the run:
  - for each candidate floor F in {60, 80, 100, 120, 150}, pool the readings over replicates whose
    arm count is at least F, by estimand;
  - choose the smallest F at which every pooled reading has coverage ≥ 0.944 and SE ratio ≥ 0.96;
  - the controls must stay supported in at least 0.99 of replicates.
  - The 0.944 margin comes from the bar. At R = 4000, the chance that a cell with true coverage
    0.944 fails the 99% Clopper-Pearson lower end of 0.92 is under 0.01 (computed: 0.0085 at
    0.940, 0.0001 at 0.945). At 0.935 it is 0.145.
- Confirm the unclustered mix6 ATT reading (0.820) and the mix30 EY0 risk reading (below) on R ≥
  3000 before any findings edit or narration.

## 7. Registered study `sparse-arm-support`

Declared after D3 fixes the floor F. About 20 cells:

| block | cells | R | readings |
| --- | --- | --- | --- |
| calibration, above the floor | k = 30 at the two lo whose median count is at least 1.5F, × {id, no id}; iid_equal100 | 4000 | coverage and SE ratio of ATE, EY1, EY0, ATT |
| boundary | k = 30 at the lo whose median count is nearest F, × {id, no id} | 4000 | coverage over supported replicates (where their share is 0.5-0.95, as F1 does) |
| below the floor (safety) | lo = 0.01, lo = 0.02, mix6, × {id, no id} | 2000 | share labelled `sparse_arm_plugin` at least 0.99 |
| ATT controls | k = 6 unclustered, k = 30 at hi 0.8 | 2000 | ATT label share; coverage over supported replicates |
| scale | n = 8000 cells, with lo chosen so the counts match the ladder (lo kept above the bound) | 2000 | as calibration and safety |
| default learner | SuperLearner on one calibration, one boundary and one safety cell | 2000 | as above |
| controls | ct_equal100 | 2000 | supported share at least 0.99, coverage |

**Pass probabilities.**

- A calibration cell at true coverage 0.95 passes the coverage bar at R = 4000 with probability
  above 0.9999. At 0.945 it passes with probability 0.9999.
- The SE-ratio interval needs a true ratio within about [0.96, 1.04] at R = 4000. That is why the
  calibration cells sit at 1.5F or more, where D3 must read 0.97-1.03.
- Safety cells pass when the label share is at least 0.99. At lo = 0.01 and mix6 the count's p10 is
  well under any candidate F, so they pass with probability about 1. lo = 0.02 depends on F.
- Before registration, the pass probability of each row is computed from D3 with a Jeffreys
  predictive, and R is raised in steps of 400 until the family-wise pass is at least 0.95.

**Controls that can show the target failing** (deliberate mutations, run in the study):

1. **Floor removed** (F = 0): lo = 0.01 at R = 2000 reads `supported` at coverage about 0.77 and
   fails with probability about 1. mix6 EY1 unclustered (about 0.905) fails with probability about 1
   at R = 2000.
2. **Wrong arm read** (the control count for EY1): the k = 30, lo = 0.02 EY1 reads supported and
   fails.
3. **ATT weight 1/(1−g)** in place of g/(1−g): the unclustered mix6 ATT reads supported at about
   0.82 and fails.

Cost: about 35 CPU-hours. Fits take about 0.55 s at n = 2000 and about 2 s at n = 8000.
SuperLearner is untimed; assume 6-8 s a fit.

**Risk.** mix30 lo = 0.05 EY0 read 0.918 / 0.923 at R = 300, and mix30 EY0 read 0.929-0.951 across
runs, all with a count of about 535, so the floor does not touch it. If D3 confirms coverage under
0.944 there, the floor rule cannot fix it, because the treated arm is not the cause. It is then a
separate reading for F6 or F3 territory, and the plan returns to review before registration.

## 8. Docs and steps

Docs:

- the `sparse_arm_plugin` status record, and the inference-status and support guide pages (the list
  of shown statuses and what reopens each);
- `docs/technical-reference/evidence.md`, and the `index.md` rows for the point TMLE arm means, ATE
  and ATT: the new study, and the floor;
- a docs line that the clustered ATT stays `experimental` (F4), with the reason;
- a docs hint that a parsimonious, correctly specified propensity learner narrows the gap, without
  promising coverage;
- a roadmap item, in the style of X95, to measure intervals below the floor (refit bootstrap, open
  question 3) and to register a clustered ATT study (F4);
- `python -m tests.docs_impact --worktree --body-file <body>`, and `nox -s docs`.

Steps:

1. Review this plan.
2. Eric decides E1.
3. Run D3 and apply the floor rule.
4. Code and tests (section 4 and section 5) on top of the F1 implementation branch. A/B replay.
5. Declare and run `sparse-arm-support`, with the R values from D3.
6. Docs and docs impact; `nox -s docs`; the fast suite.
7. PR. Make the findings edit (unclustered ATT) once the study confirms it.

## 9. Open questions, with recommendations

1. **One stage or two.** Either run D3 and then the registered study, or register one study at a
   declared floor of 100. Recommend two stages. Coverage near the floor is too flat for the R = 300
   ladder to place F within ±25, and a registered study that fails at a guessed floor costs more
   than D3.
2. **A warning class.** Should a below-floor fit also raise a warning, for example by extending
   `SparseInfluenceWarning` to point fits? Recommend no for this change: the status and the summary
   already say it. Reconsider with X146.
3. **Refit bootstrap below the floor.** Recommend leaving it to the roadmap item. It is unmeasured.
4. **A truncation-specific trigger.** If D3 finds a truncation cell above the floor that fails,
   should a high share of bound-binding rows in an arm also trigger the label? Recommend adding it
   only on that evidence.
5. **An extended scope.** The findings edit adds the unclustered ATT to F5. Recommend making it
   after D3 confirms the reading (R ≥ 3000), not before.

## Decisions for Eric

**E1. A label floor, not a variance correction.** The following become `experimental`
(`sparse_arm_plugin`) where today they read `supported` or pass by margin:

- the mix30-type ATE and EY1;
- mix6, including its ATE, which passes today only through t(8.8);
- the unclustered mix6-type ATT.

Their intervals are still shown and unchanged. A user whose treated or control arm has fewer than
about 100 effective rows loses the `supported` claim. No measured correction restores calibrated
coverage there: Platt reaches about 0.93 and harms cluster-level-treatment fits.

Recommend yes.

## Proposed TRACKER split (text only; TRACKER.md is not edited here)

Row 1b becomes:

```
| 1b | X151-F1, F6 | blockers: short `supported` CIs under concentrated cluster mass (`findings/X151-F1`, `F6`), X151; F2 fixed (#1012) | merged | none |
```

A new row:

```
| 1f | X151-F5, F4 | blocker F5: `supported` CIs short where an arm's inverse-propensity weight sits on few rows, clustered or not, ATT controls included; major F4: clustered ATT under `experimental` (`findings/X151-F5`, `F4`; plan `rows/X151/fixes/F5/plan.md`), X151 | arm-support floor merged with its registered study, witnesses and mutation controls; F4 docs | 1b |
```

## Probes

These are in `probes/`. Seeds are prefixed `f5p:` and `f5k:`.

| script | what it measures | output |
| --- | --- | --- |
| `f5_decomp.py`, `analyse.py` | lib / kg / oq / oqkg / gb / ins variants, the oracle linear term and the residual moments | `out/decomp_mix30.txt`, `out/decomp_mix6.txt` |
| `g_probe.py` | penalized vs unpenalized `g`, in-sample vs out-of-fold, on low rows | `out/g_probe.txt` |
| `f5_cand.py`, `analyse2.py` | learner variants and offline isotonic and HC3 SEs | `out/cand.txt` |
| `f5_iso.py`, `analyse3.py`, `analyse4.py` | isotonic and Platt (variance-only and targeted), oracle-SE gap | `out/iso.txt`, `out/iso_gap.txt` |
| `f5_kish.py`, `analyse5.py` | arm Kish, curve Kish and Satterthwaite df by cell | `out/kish.txt` |
| `uncl_cov.py`, `lab.py` | unclustered coverage and labels | `out/uncl_cov.txt`, `out/lab.txt` |
