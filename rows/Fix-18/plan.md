# Fix-18 plan: scale-policy standard error on the classifier ratio route

Rev 3, 2026-11-26. Rev 2 answered the review in `plan-review.md` (verdict revise, 1 blocker,
4 major). Rev 3 answers its Rev 2 re-review (Stage 2 revise; readings 1 and 2 reworded). Owner: the cloud thread "Review over-time example notebooks". Code base:
cleverly-tmle main `e735eed9`.

## What the row said, and what changed since

Fix-18 was opened on 2026-11-18 from 400 pilot draws of Fix-9. On the longitudinal default route,
the `scale at 2` estimands read an SE ratio of about 0.91. The default route is `ratio=None`,
which resolves to the stacked classifier at both continuous nodes. The row's next step was a
paired 400-draw run, classifier against density.

Fix-9 then ran the declared `mtp-density-tails` study. Its longitudinal cells fit this exact
route at n = 2,000 with R = 3,200 per cell, on `longitudinal-mtp`'s continuous law (see
`tests/studies/mtp_density_tails_fits.py:fit_longitudinal`). The route uses a `QuasiBinomialGLM`
outcome, a `LinearRegression` pseudo-outcome, the default classifier stack and five folds. The
scale cells are reported, not gated. The values come from
`tests/canonical/mtp_density_tails/properties.csv`, with 99% intervals:

| cell | SE ratio (99% interval) | coverage (99% interval) | bias / SD |
| --- | --- | --- | --- |
| LTMLE ate scale at 2 vs natural | 0.972 (0.942, 1.005) | 0.942 (0.930, 0.952) | 0.098 |
| SDR ate scale at 2 vs natural | 0.955 (0.926, 0.987) | 0.934 (0.922, 0.945) | 0.115 |
| LTMLE ey scale at 2 | 1.002 (0.971, 1.034) | 0.950 | 0.072 |
| SDR ey scale at 2 | 0.972 (0.941, 1.003) | 0.948 | 0.103 |
| LTMLE / SDR ate up vs natural (gated) | 1.022 / 1.016 | 0.951 / 0.954 | -0.01 / -0.03 |

The pilot's 0.91 was mostly the draw set: the fresh 60-draw re-read gave 1.10. A small shortfall
remains on the scale contrast. SDR covers 0.934, and that interval excludes 0.95.

**What users see now.** Every estimate on this route reads `experimental`. `mtp-density-tails`
licenses no support row (`src/cleverly/_support_rows.py`, the `mtp-density-tails` entry). In the
fix order of `TRACKER.md`, this falls in the tier of "intervals already labelled experimental".
That tier sits below confirmed defects and below supported intervals that cover low, which is why
the row is low priority.

## Stage 0 and Stage 1a readings (done, no refit)

Three probes produced these readings. `evidence/stage0.py` reads the committed per-draw rows.
`evidence/stage1a/eif_draws.py` and `eif_classifier_route.py` rebuild each registered frame from
its seed and evaluate the exact efficient influence function (EIF), `continuous_eif`. The EIF of
the contrast is D0, and the decomposition is psi_hat - psi0 = P_n D0 + R_n.
`evidence/stage1a/decompose.py` writes `decompose.log`. All 3,200 draws per estimator are used,
plus the 2,000 draws of `longitudinal-mtp`'s `classifier_route` cell, which fits
`OracleLogOdds("up")`, the correctly specified classifier, with correct outcome regressions.

| case | Var(P_n D0)/V | Var(R_n)/V | 2Cov/V | mean R_n / SD | n V / SD0^2 | median n SE^2 / var(D0) | SE ratio | coverage |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| default LTMLE, scale at 2 | 1.174 | 0.130 | -0.304 | 0.115 | 0.832 | 0.790 | 0.972 | 0.942 |
| default SDR, scale at 2 | 1.178 | 0.129 | -0.307 | 0.102 | 0.864 | 0.792 | 0.955 | 0.933 |
| default LTMLE, up | 0.871 | 0.069 | 0.060 | -0.018 | 1.152 | 1.167 | 1.022 | 0.949 |
| default SDR, up | 0.873 | 0.069 | 0.058 | -0.021 | 1.167 | 1.168 | 1.016 | 0.953 |
| oracle classifier LTMLE, up | 0.998 | 0.007 | -0.005 | -0.001 | 1.065 | 0.997 | 0.968 | 0.938 |

V is the empirical variance of the estimates. SD0 is the efficiency bound
(`continuous_contrast_sd`).

The readings:

1. **The shortfall is a second-order remainder of the default fit.** On `scale at 2` the remainder carries 13% of the variance and anticorrelates with the
   first-order term (2Cov = -0.30). It also carries the positive bias (+0.10 to +0.12 SD). The
   estimator therefore spreads below the efficiency bound (0.83 to 0.86 of SD0²). Its fitted curve
   sits lower still, at 0.79 of the exact EIF's row variance, because the curve is built from the
   same shrunk ratio. The two factors nearly cancel (0.79 / 0.83 to 0.86), which leaves the SE
   ratio at 0.955 to 0.972. On `up` the remainder is smaller and positive, and the curve is
   inflated (1.17), so the interval errs wide. The registered outcome learners are misspecified
   (`QuasiBinomialGLM` on main terms, while the law's final regression has an `A2^2` term,
   `longitudinal_mtp_common.py:76-85`; node 1 is a `LinearRegression`), so the remainder can be
   linear in the ratio error rather than a product of two small errors. Which nuisance carries it
   is what Stages 1b and 2 separate.
2. **The curve machinery is right when both nuisances are right.** With `OracleLogOdds("up")` the
   remainder vanishes (0.007), and the fitted curve matches the EIF (0.997). The SE ratio of 0.968
   there comes from a draw set whose first-order term spreads 6% above SD0² (about 2 SE at
   R = 2,000), not from the curve (expected SE ratio 1/√1.065 = 0.969). That cell also fits correct outcome
   regressions, so it does not show that a correct classifier alone removes the remainder.
3. **LTMLE and SDR agree** to the third decimal on every share. The SDR-only shortfall in the
   table above is the two estimators' empirical spreads under a common SE, as the
   `mtp-density-tails` page already says.
4. **Stage 0's tail readings stand.** Excess kurtosis is 0.01, and the SE ratio against MAD or IQR
   is 0.96 to 0.99. Rev 1's "contrast effect" reading was partly wrong (review finding 6), so it is
   dropped. For SDR the scale arm's own variance carries most of it, which is what reading 1
   explains.

What Stage 1a cannot show: (a) whether the remainder is specific to the classifier and not to a
scale-policy term of the curve, because no registered cell fits the correct classifier on `scale
at 2`; (b) whether the remainder falls with n.

## Stage 1b: correct classifier on `scale at 2` (cloud runner, re-timed before the brief)

On fresh draws, fit `OracleLogOdds("scale at 2")` on the plan pair `{natural, scale at 2}` with
the registered outcome and pseudo-outcome learners. Only the classifier changes. Record the
estimate, the SE, `result.influence_curves["ate_regimen[scale at 2 vs natural]"]`, and the exact
EIF on the same frame.

- Before the run, check on one draw: the ratio route resolves to `classifier`
  (`result.config.ratio_route.route`); the natural plan's ratio is exactly 1; and SE² equals the
  curve's variance over n. Compare curve variances, not levels, because `continuous_eif` is
  centred at psi0.
- n = 2,000. R = 400, seeded by `SeedSequence([2026112618, arm, replicate])` (`stage12/run.py`),
  disjoint by construction from the registered studies' integer seeds and `stream_seed` hashes. LTMLE only, because
  reading 3 shows SDR tracks it. At R = 400 the standard error of Var(R_n)/V is about 0.01 when R_n
  is as small as in the oracle `up` cell. That separates 0.007 from the default's 0.13 with a wide
  margin. Coverage is not read.
- Timed 2026-11-26 (`run.py check`): 0.4 CPU-s per Stage 1b fit and 41 CPU-s per Stage 2 fit, so
  about 4.6 CPU-h for both arms. The check also confirmed the classifier route and SE² = curve
  variance / n on both arms. Brief: `runner-brief-stage1b-2.md`.

Stage 1b also records the median curve-to-EIF variance ratio (expected 0.95 to 1.05 if the curve
is right). Its declared readings are in the joint table under Stage 2.

## Stage 2: default classifier with correct outcome regressions (cloud runner, with Stage 1b)

Stage 1b changes only the classifier. Stage 2 changes only the outcome regressions: the default
classifier stack (`ratio=None`, `treatment_learner=None`, as registered) with
`CorrectOutcome()` and `RichPseudo()` from `longitudinal_mtp_common`, the learners of
`longitudinal-mtp`'s `both_correct` configuration. With Stage 1a's default cell and the oracle
cell, this gives the two-by-two of classifier (default, correct) by outcome (registered, correct).
Same n, R, estimator and checks as Stage 1b, on its own arm code in the same seed root.

The `mtp-density-tails` page already says that with a learned ratio and a wrong outcome regression
the route claims consistency, not calibrated intervals, because the remainder is then linear in
the ratio error. Stage 2 tests whether that is what happens here.

**Declared readings (fixed before the run), read together with Stage 1b:**

| Stage 2 (correct outcome, default classifier) | Stage 1b (registered outcome, correct classifier) | reading | next |
| --- | --- | --- | --- |
| Var(R_n)/V ≤ 0.03 and abs(mean R_n)/SD ≤ 0.05 | Var(R_n)/V ≤ 0.03 and abs(mean R_n)/SD ≤ 0.05 | the remainder is the product of the wrong outcome regression and the stack's ratio error: the documented non-claim | docs, close the row |
| Var(R_n)/V ≥ 0.06 or abs(mean R_n)/SD ≥ 0.08 | Var(R_n)/V ≤ 0.03 and abs(mean R_n)/SD ≤ 0.05 | the default stack's ratio leaves a remainder even with correct outcome regressions | Stage 3 |
| Var(R_n)/V ≥ 0.06 or abs(mean R_n)/SD ≥ 0.08 | Var(R_n)/V ≥ 0.06 or abs(mean R_n)/SD ≥ 0.08 | a term remains whichever nuisance is right | Stage 2b |
| Var(R_n)/V ≤ 0.03 and abs(mean R_n)/SD ≤ 0.05 | Var(R_n)/V ≥ 0.06 or abs(mean R_n)/SD ≥ 0.08 | with a correct ratio the fit still leaves a remainder: a scale-specific term of the curve | Stage 2b |
| anything between | | write it up and size a second 400-draw batch on the same stream before deciding | none |

## Stage 3 (only if the default stack leaves a remainder with correct outcomes): the rate

On the Stage 2 configuration (correct outcomes, default classifier) at n = 8,000, R = 400, arm
code 3 of `stage12/run.py`'s seed root. Timed at 146 CPU-s per fit (about 22 CPU-h with Stage 2's
runner overhead), so it runs on a cloud runner, fix studies taking compute first
(`runner-brief-stage3.md`), rather than waiting for the busy local queue.
With correct outcome regressions the remainder is a product of the two nuisance errors. If the
stack's ratio error is o(n^-1/4), then √n R_n → 0 and Var(R_n)/V falls with n. If it is only
O(n^-1/4) or slower, the share stays flat or grows.

| outcome | reading | deliverable |
| --- | --- | --- |
| Var(R_n)/V and abs(2Cov)/V each at most half their Stage 2 values, and abs(mean R_n)/SD no larger than at n = 2,000 plus 0.10 (2 SE at R = 400) | a finite-sample remainder of the default stack | docs with both sizes, close the row |
| any of the three fails | the default stack is too slow on this ratio | a remedy study (below) and Eric's call |

## Stage 2b (only if the correct classifier leaves a term)

Read the classifier-route curve against the exact EIF at n = 20,000 on 20 draws with the correct
classifier. A missing term shows as a gap that does not fall with n (the Fix-9 `ic_gap` design).
Locate the term in `cleverly.longitudinal`, add a unit witness that fails without it (the
CLAUDE.md nonzero-witness rule), fix it, and regenerate the longitudinal cells of
`mtp-density-tails` and the affected `longitudinal-mtp` and `mtp-boundaries` cells.

## Stage 4: the remedy study (Stage 3 took the remedy branch)

Rev 2, 2026-11-28, answering the design review in `stage4-design-review.md` (revise: 1 blocker,
6 major), and its re-review (revise: 2 major, 3 minor, answered in place). Script: `stage4/run4.py`; reading: `stage4/summarize4.py`.

Stage 3 (reading under "Readings so far") located the defect in the ratio: the default stack's
node-2 ratio is shrunk in the band A2 in [3.5, 4.4) where a scale policy's ratio rises steeply.
That error leaves the influence curve about 19% below the EIF's variance at n = 2,000 and 8,000
and leaves a remainder that does not vanish.

**Screen, 2026-11-28** (`evidence/stage3/remedy_probe.py`, Stage 3 draws 0 and 16, whose default
curve-to-EIF ratios are 0.947 and 0.813):

| candidate | curve / var(D0), draw 0 | draw 16 | CPU-s per fit at 8,000 | kept |
| --- | --- | --- | --- | --- |
| default stack (Stage 3) | 0.947 | 0.813 | 146 | baseline |
| default stack + full `PolynomialFeatures(2)` logistic | 1.109 | 1.036 | 147 | replaced by the targeted basis (review 6) |
| that logistic alone | 1.131 | 1.147 | 0.7 | replaced by the targeted basis alone |
| oracle classifier (positive control, `run4.py check 4e`) | 1.222 | | 0.2 | arm 4e |
| `variance="policy_weighted"` | refused | | | no: refused under cross-fitting |
| `ratio="density"` | did not finish | | > 2,400 | no: one fit ran past 40 CPU-min |

The per-draw curve-to-EIF ratio is noisy (the oracle reads 1.22 on draw 0), so every gate below
is read against the oracle arm on the same draws, not against 1.

**The candidates.**

- *Targeted second-order logistic* (`TargetedSecondOrder` in `run4.py`): a logistic regression on
  {a, a², h, a·h, a²·h} of the stacked design [a, step columns, H], standardized, ridge `C = 100`.
  For a dose whose conditional law is a location-scale family, the stacked classification's log
  odds under an affine policy are of this form (linear in the dose for a shift, quadratic for a
  scale), at linear cost in the history's width. It enters the default stack as one more
  candidate, weighted by cross-validated log loss.
- *Fine histogram boosting* (generic, law-agnostic): the default stack plus
  `HistGradientBoostingClassifier(max_iter=400, max_leaf_nodes=31, min_samples_leaf=5)`, to see
  whether a flexible learner with less smoothing reaches the band.
- Each stack is the default's own settings (`learner_folds` inner folds, clip (0, 1), `n_jobs=1`,
  no explicit seed, so the estimator seeds it as it seeds the default) plus the one candidate
  (review 8).

**Not candidates, and why.** The bootstrap and other variance-only fixes would leave the ratio
error in place, and with it a remainder of order n^-1/2 whose influence function is not D0; they
cost B × 146 CPU-s per fit, and bootstrap validity for a cross-fitted Super Learner TMLE is not
established here. Fixing the ratio is the better target. Riesz-loss direct ratio estimation
(loss E[r²] - 2 E_d[r], which targets the L2(P) error of r that the curve weights) is the next
candidate on theoretical grounds if both arms below fail.

**Arms** (LTMLE, the registered folds, bounds and walk):

| arm | outcome learners | classifier | n | seeds (paired with) | role |
| --- | --- | --- | --- | --- | --- |
| 4a | correct | stack + targeted | 8,000 | Stage 3 | the test |
| 4b | correct | stack + targeted | 2,000 | Stage 2 | the test, rate |
| 4c | registered (`QuasiBinomialGLM`, `LinearRegression`) | stack + targeted | 2,000 | Stage 1b | user-facing configuration; adds `up` |
| 4d | correct | targeted alone | 8,000 | Stage 3 | separates the candidate from the stack |
| 4e | correct | `OracleLogOdds("scale at 2")` | 8,000 | Stage 3 | positive control |
| 4f | correct | stack + fine boosting | 8,000 | Stage 3 | the generic candidate |
| 4g | correct | `OracleLogOdds("scale at 2")` | 2,000 | Stage 2 | positive control at 2,000 |

R = 400 per arm. Each draw records, per contrast, the estimate, SE, curve variance, P_n D0 and
var(D0); and for `scale at 2` the node-2 fitted and true ratio in five dose bands, the largest
fitted ratio and how many rows sit at it (a `G_BOUNDS` clip check), and the ratio's mean squared
error. CPU per fit from `run4.py check` on 2026-11-28: 4a 148 s, 4b about 41 s (Stage 2's), 4c 67 s,
4f 161 s, 4d, 4e and 4g under 2 s. About 47 CPU-h in all: runner 1 (4a, 4b, 4d, 4e, 4g) about
21 CPU-h, runner 2 (4c, 4f) about 25 CPU-h, each 6 to 7 hours on 4 cores.

**Declared readings (fixed before the run).** Check 0 comes first: each oracle arm (4e, 4g) must
read Var(R_n)/V ≤ 0.03, abs(mean R_n)/SD ≤ 0.05 and an SE ratio whose 99% bootstrap interval
holds 1, or `summarize4.py` stops and nothing is read (re-review finding 1). For a candidate arm X (4a, 4b, 4f; 4d read the
same way but not eligible for a default) and its oracle arm O at the same n (4e or 4g), on the
paired draws:

1. *Remainder:* Var(R_n)/V ≤ O's + 0.02, and abs(mean R_n)/SD ≤ 0.10.
2. *Band ratio:* the median over draws of (mean fitted / mean true) in A2 in [3.5, 4.4) lies
   within 0.05 of O's median, and in A2 in [4.4, 5.5), where the r² weight is heaviest, within
   0.10 of O's (re-review finding 2).
3. *Curve:* the median of curve / var(D0) lies within 0.05 of O's median.
4. *Interval:* the SE ratio's 99% bootstrap interval holds 1. The paired difference from O's SE
   ratio is reported beside it, because O itself read 1.049 at n = 2,000.
5. Coverage is reported with its 99% binomial interval, not gated.
6. 4c, paired by draw with Stage 1b (the oracle classifier under the registered outcomes, same
   seeds): on `scale at 2`, Var(R_n)/V ≤ Stage 1b's + 0.02 (0.020) and the median paired
   difference of curve / var(D0) within 0.05 of zero; on `up`, the SE ratio is at least 0.93.

Precision (Stage 3, R = 400): Var(R_n)/V about 0.006, the curve median 0.004 to 0.009 (paired
differences smaller), the SE ratio 0.03. Under a remedy that works, checks 1 to 3 each pass with
probability above 0.99, check 4 with 0.99 at a true ratio of 1.00 and about 0.97 at 0.985 or
1.015, and check 6's `up` part with 0.99 at 1.02; the joint pass probability is about 0.95 to
0.97, counting the 4a, 4b and 4c checks together (the reviewer's estimate is about 0.95).
Mutation control: `summarize4.py` run on Stage 3's committed rows as the candidate (with
4e as O) must fail checks 1, 3 and 4 (it has no band record, so check 2 is not read); the summary prints that control first.

| branch | condition | conclusion | next |
| --- | --- | --- | --- |
| A | checks 1 to 4 pass at both n for X, and check 6 passes (for the targeted candidate) | X removes the shortfall on this law | Eric's call on the default change; the default-change PR and its registered study below |
| B | curve or the lower band above O's by more than 0.05, or the upper band by more than 0.10 | X inflates the curve by over-dispersing the ratio | write it up; next candidate (Riesz loss) after an Opus review |
| C | Var(R_n)/V moves at least halfway from Stage 3's toward O's (Stage 3 has no band record, so C reads the remainder only), but A fails | X helps and does not close the gap | the same |
| D | neither moves halfway | X fails on this law | the same |
| E | check 2 passes and the curve stays more than 0.05 below O's | the ratio is fixed and the curve is not | Stage 2b's curve read at n = 20,000 with X |

`summarize4.py` prints one final line that requires 4a, 4b and check 6 together for branch A
of the targeted candidate (re-review finding 4). If both 4a/4b and 4f reach branch A, the default-change study below carries both, and the
second law decides.

**The default change, if branch A.** `ratio=None` today resolves through `resolve_learner` to the
same ensemble every binary propensity uses, so there is no classifier-route library to change
yet. The code PR adds a route-specific default where the continuous-node classifier ratios are
resolved (the `classifier_ratio` callers in `cleverly/longitudinal/sequential.py`) and decides,
with Eric, whether the point-treatment classifier route (`cleverly/interventions/policy.py`) takes
it too; if it does, the gated point-treatment classifier cells and `mtp-boundaries` regenerate as
well. Its registered study regenerates the `mtp-density-tails` longitudinal cells and the
`longitudinal-mtp` default-route cells, and adds a gated cell, with `up` as well as a scale policy, on a second law that the
location-scale argument does not match (a skewed or mixture dose with a nonlinear,
heteroscedastic mean and a wider history), so the evidence is not law-matched (review 6). Unit witness: on a scale policy
the route's curve variance differs with and without the candidate; on `up` it stays within a
declared tolerance.

**Rules.** No registered study, margin or default changes in Stage 4. Two Sonnet-medium cloud
runners run the arms from `runner-brief-stage4-r1.md` and `-r2.md` (runner 1: 4a, 4b, 4d, 4e, 4g; runner 2: 4c,
4f) after the Opus re-review, with per-draw JSONL checkpoints and foreground polling. The docs PR
(deliverable 1) goes now with the Stage 3 reading and does not wait for Stage 4.

## Deliverables

- **On every branch (PR 1, docs only, now):** correct the `mtp-density-tails` method-evidence page.
  Its "none is a coverage failure" sentence sits over an SDR coverage of 0.934 whose 99% interval
  excludes 0.95. The page should state the scale-contrast shortfall on both estimators, with the
  Stage 1a decomposition (remainder share, bias, the efficiency-bound reading) and the label
  (`experimental`). Add one sentence to the longitudinal page's continuous-dose material, next to
  "The `SDR` interval", saying that on this law the default classifier stack's intervals for a
  scale policy run about 3 to 5% narrow at n = 2,000. This changes no number, cell or label. The
  probes and their CSVs are committed under `rows/Fix-18/evidence/` on this repo. If a test pins
  the page, the PR updates that test.
- **Documented non-claim branch (Stage 2 clean):** the page sentence says the scale shortfall is
  the wrong-outcome remainder the route does not claim to calibrate, with Stage 2's clean reading as
  evidence; close the row.
- **Finite-sample branch (Stage 3 clean):** add the n = 8,000 reading to the same two places, then
  close the row.
- **Remedy branch:** candidate remedies read on Stage 3's draws: the classifier route's step
  columns, the stack's library, or `variance="policy_weighted"`, which must be read here before it
  is quoted, because the 0.971 figure comes from `mtp-boundaries` p4. A remedy that changes a
  default needs its own registered study and Eric's decision.

## Rules this plan keeps

- No margin, law, budget or cell of a registered study changes, and no reported cell becomes
  gated. The readings above are fixed before each run.
- Every file a run writes is committed (`rows/Fix-18/stage1b/`, `stage2/`, `stage3/`), with the
  code commit and library versions in the log.
- Runners are Sonnet-medium run-only threads with one brief
  `runner-brief-stage1b-2.md` for Stages 1b and 2, and `runner-brief-stage3.md` if needed, using `nproc --all`, `OMP_NUM_THREADS=1` and per-draw JSONL
  checkpoints. Stage 3 goes on the local queue behind the work already there.

## Not in scope

- The point-treatment classifier route, whose gated cells pass.
- The `SDR` pseudo-outcome projection shortfall of `mtp-boundaries` p4. Reading 3 shows SDR adds
  nothing here beyond LTMLE.

## Readings so far

- **Stages 1b and 2, read 2026-11-26** (plans #867, `stage12/summary.log`, 400 draws each,
  cleverly-tmle `7c2f231a`). Stage 1b (correct classifier, registered outcome learners):
  Var(R_n)/V 0.020, 2Cov/V 0.005, mean R_n/SD 0.003, curve-to-EIF ratio 1.027, SE ratio 1.049.
  Clean. Stage 2 (default classifier, correct outcome regressions): Var(R_n)/V 0.115, 2Cov/V
  -0.190, mean R_n/SD -0.036, curve-to-EIF ratio 0.795, SE ratio 0.960. Flagged on the variance
  share. Joint table row 2: the default stack's ratio leaves a remainder even with correct outcome
  regressions, and the curve is right when the ratio is right. Next: Stage 3. Stage 3 compares
  against Stage 2's values (0.115 and 0.190) and its bias (-0.036).
- **Stage 3, read 2026-11-28** (plans #870, `stage12/summary.log`, 400 draws at n = 8,000,
  cleverly-tmle `71bad5e5`). Var(R_n)/V 0.073 (Stage 2: 0.115, ratio 0.64), 2Cov/V -0.095
  (ratio 0.50), mean R_n/SD -0.003, curve-to-EIF ratio 0.814, SE ratio 0.894, coverage 0.928.
  The variance share fails its halving test, so the declared outcome is the remedy branch: the
  default stack is too slow on this ratio.
  - **What moved and what did not.** Scaled by the per-draw EIF variance var(D0) (precision by a
    500-draw bootstrap of the replicates): n·V/var(D0) went from 0.86 (0.07) to 1.01 (0.07), so
    the estimator itself now spreads at the efficiency bound and is unbiased (bias/SD 0.00).
    n·SE²/var(D0) went from 0.80 (0.009) to 0.81 (0.004): the fitted curve stays about 19% below
    the EIF's variance at both sizes. The interval built from the exact EIF on the same draws
    covers 0.950 and 0.960. The SE ratio fell from 0.960 to 0.894 because at n = 2,000 the
    anticorrelated remainder shrank the estimator's spread to match the low curve. At n = 8,000
    the remainder is smaller but has not gone (Var(R_n)/V 0.073, 2Cov/V -0.095): with correct
    parametric outcome regressions and a ratio error that persists in the band, √n R_n stays of
    order one, so the estimator's influence function is not D0 and its spread near the bound is
    a cancellation (review finding 4). Coverage 0.928 is what
    an SE 10% low gives (2Φ(1.96 × 0.894) - 1 = 0.920).
  - **The ratio's error in one dose band drives both the low curve and a remainder that does not
    vanish.** The point estimate is consistent and unbiased once the outcome regressions are
    right, and its spread is compatible with the bound (1.01, bootstrap SE 0.07). The
    influence-curve variance is a plug-in of the fitted ratio, so it is consistent only if the
    ratio is, and on this ratio it does not move between n = 2,000 and 8,000. A ratio probe on two draws at each
    size (`evidence/stage3/ratio_probe.py`) shows where: the fitted node-2 ratio tracks the truth
    over most doses (correlation 0.95 to 0.97) but is shrunk in the band A2 in [3.5, 4.4), just
    below the point where `scale` stops moving the dose (1.16 to 1.37 against a true mean of 1.40
    to 1.43). That is where the true ratio rises fastest: for a normal dose, the log ratio of a
    scale policy is quadratic in the dose, so the ratio grows exponentially into that band before
    it jumps at the cap. The stacked classifier's trees and its main-terms lasso round that rise
    off, and the curve's variance, which weights rows by the squared ratio, loses most where the
    ratio is largest. On `up` the log ratio is linear in the dose, which the main-terms lasso can
    represent, and the curve reads 1.17 (too wide), not low.
- **Stage 4, read 2026-11-28** (plans #914 and #925, `stage4/summary.log`, 400 draws per arm,
  cleverly-tmle `1b3fc2f`). Check 0 passed on both oracle arms (4e: Var(R_n)/V 0.005, curve
  1.008, SE ratio 0.984; 4g: 0.021, 1.035, 1.044), and the mutation control failed Stage 3's
  rows on checks 1, 3 and 4, as declared.
  - *Targeted second-order candidate: not branch A.* At n = 8,000 (4a) every check passes:
    Var(R_n)/V 0.024, band 0.983 and upper band 1.018 (oracle 1.000, 1.001), curve 1.013 (oracle
    1.008), SE ratio 0.987, coverage 0.958. The candidate alone (4d) also passes. At n = 2,000 (4b)
    checks 2 to 4 pass (band 0.966, curve 1.016 against 1.035, SE ratio 1.043, coverage 0.940),
    but check 1 fails: Var(R_n)/V 0.091 against the oracle's 0.021 + 0.02. It also misses the
    halfway mark (0.068) of branch C, so the declared branch at 2,000 is D. Check 6 (4c,
    registered outcome learners) fails the same way: Var(R_n)/V 0.073 against Stage 1b's 0.020,
    with the curve paired within 0.014 of Stage 1b's, SE ratio 1.023, coverage 0.953, and `up`
    SE ratio 1.045 (curve 1.20, wide as before). So the interval is calibrated at both sizes and
    in the user-facing configuration, but at 2,000 the remainder stays near Stage 2's (0.115 to
    0.091). The ratio's median squared error is 0.047 at 2,000 and 0.016 at 8,000 (oracle 0.004
    and 0.001): the ratio converges, though slowly at 2,000 outside the band, where the check
    can see it.
  - *Fine boosting candidate (4f): branch D.* Every figure matches Stage 3 to the third decimal
    (curve 0.815, SE ratio 0.894, band 0.884); per draw the estimates differ from Stage 3's by at
    most 0.0002 (0.04 SD) and the SEs by a median 0.002%, so the Super Learner gave the candidate
    almost no weight. The run was a second pass: runner 2's merge script deleted the first pass's
    lane files before they were merged, and 4f was rerun from scratch with the same script, code
    and seeds (`stage4/run.log`); no first-pass result was read.
  - Next by the declared table: the next candidate (Riesz-loss direct ratio estimation) after an
    Opus review, and Eric's call on the direction.
