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
