# DRTMLE: is the doubly robust interval claim valid?

Investigator report, 2026-10-08. Code read at `origin/main` = `572501b8` (temporary detached
worktree, removed afterwards). Follows up the collateral finding in section 6 of
`X21-validity-verification.md`.

## Verdict

**The doubly robust (DR) interval claim is not valid as stated.** Theorem 1 of Benkeser, Carone,
van der Laan & Gilbert (2017) is correct as a conditional statement. One of its conditions,
`R_{3,n} = o_P(n^-1/2)` (and its mirror `R̃_{5,n}`), is a term **linear** in the error of the
consistent nuisance. It is not a product, and the paper's "if, for example, ... `o_P(n^-1/4)`"
gloss does not make it negligible. In the one-wrong case it holds only under conditions a user
cannot check or arrange.

| case | what happens to the reported interval | evidence |
| --- | --- | --- |
| both nuisances consistent at product rates | valid (Theorem 1 holds: the factor `Q_0 − Q̄_n` also shrinks) | standard; registered both-correct cells pass |
| Q wrong, g **known** (`g_n = g_0`) | valid: `R_3 ≡ 0` | sim `qwrong_gknown`: SE ratio 0.98–1.05, coverage 0.93–0.96 |
| Q wrong, g a **correctly specified parametric** model (MLE, in-sample or cross-fitted) | **conservative**. The estimator is root-n and asymptotically linear, but its curve is the Theorem 1 curve minus its projection on the g-model score | sim `qwrong_gglm`: ATE SE ratio 1.14–1.15 (predicted 1.185), coverage 0.97–0.98; cross-fitted 1.23, coverage 0.988 |
| Q wrong, g **data-adaptive**, error breaks the level sets of `g_0` at rate `r_n ≫ n^-1/2` | **invalid**: first-order bias of order `√n r_n` SDs, coverage decays with n | sim `qwrong_gslow` (`r_n = n^-1/3`): bias/SD −0.66, −0.84, −1.22; coverage 0.928, 0.918, 0.867 at n = 1k, 4k, 16k; matches the predicted `R_3` |
| g wrong, Q a correctly specified parametric model | asymptotically linear with an extra term of no fixed sign (no projection argument, because the target depends on the Q parameters); calibrated on my law | sim `qglm_gwrong`: SE ratio 0.95–1.02, coverage 0.93–0.95 |
| g wrong, Q data-adaptive, error breaks the level sets of `Q_0` | **invalid** (mirror term `R̃_5`) | sim `qslow2_gwrong2`: bias/SD −0.88, −1.13, −1.34 (predicted 0.82, 1.04, 1.31 in magnitude); coverage 0.845, 0.752, 0.680 |
| Q wrong, g an off-the-shelf flexible learner (HistGradientBoosting, fixed tuning) | **invalid at these sizes**, but **not** through `R_3`: the in-sample `R_3` proxy is about 0. The stated `o_P(n^-1/4)` rate conditions fail at these n | sim `qwrong_ghgb(cf)`: bias 1.3–2.6 SD, coverage 0.36–0.77 |

**Registered evidence cannot see the defect.** Every DR-TMLE study law makes the term vanish by
construction: the paper's Section 5.1 law is symmetric, so both misspecified main-effects GLMs have
`W`-free limits (checked: fitted `W` coefficients ≤ 0.003 on 2e6 draws), and the missing-data
studies use oracle law-table nuisances. The paper's own Section 5 simulation uses the same law, so
its "approximately nominal coverage" cannot detect it either.

**Minimal honest fix.** No status change. Under both-consistent nuisances the interval is valid,
and a fit cannot tell which case it is in, so withholding it would drop a valid interval that plain
TMLE reports under the same conditions. Correct the contract and every DR claim. Record the
paper's gloss as a source defect. Add non-H1 witness cells. Details in section 5.

## 1. Sources

| source | access | used for |
| --- | --- | --- |
| Benkeser et al. (2017), *Biometrika* 104:863–880, PMC5793673, full text and supplement | open (Europe PMC copy in `_x21_verify_src/`) | Theorem 1; Appendix A (A2) and Appendix B. I viewed the formula images M404–M407 and M424–M428 myself. They are `_x21_verify_src/bk_eq/` |
| Benkeser et al. (2016), UC Berkeley WP 356 | **not read**: bepress served a Cloudflare challenge to an anonymous fetch | — |
| Benkeser, Cai & van der Laan, arXiv:1901.05056v1, Appendix F, condition (v) | open (`_x21_verify_src/`) | the same group states the missing step as an explicit smoothness assumption for the mirror-image term (the X21 verifier's reading, which I did not re-read in full) |
| archived DR-TMLE programme, tag `drtmle-validation-archive-2026-08`, `docs/drtmle/coverage-study.md` | repo | its `g-drift` design (section 3.3) |

I did not see images M386, M388–M391 (A1 branch) or M408–M410 (the rate list for `R_{Q,n}`).
For those I rely on the repo's transcription in `docs/technical-reference/dr-tmle/theorem.md`
lines 340–381, which the RM19 review made from the same PMC images.

## 2. Theory

Notation for arm 1 (arm 0 is symmetric): `Q̄` the limit of the misspecified `Q̄_n`, `Q_0` the
truth, `Qr_0 = E[Q_0 − Q̄ | g_0(W)]`.

**Step 1 (the identity).** `(g_0 − g_n)/g_0` is a function of `(g_n(W), g_0(W))`. Conditioning on
that pair is exactly what `Q̄_{0n,r} = E_0{Y − Q̄_n | g_n, g_0}` does. So, with no approximation:

```text
R_{3,n} = P_0[ (Q̄_{0n,r} − Q̄_{0,r})/g_0 · (g_0 − g_n) ] = P_0[ (Q_0 − Q̄_n − Q̄_{0,r})/g_0 · (g_0 − g_n) ].
```

The first factor does not shrink when Q is wrong. It is the part of `Q_0 − Q̄` that is not a
function of `g_0`. The term is therefore **linear** in `g_n − g_0`. The paper's sufficient
condition puts `o_P(n^-1/4)` on `‖Q̄_{0n,r} − Q̄_{n,r}‖`. For an error that breaks the level sets of
`g_0`, `Q̄_{0n,r} → E[Q_0 − Q̄ | g_0, h]` (h the error direction) while `Q̄_{n,r} → Qr_0`. The norm
therefore stays O(1). The gloss is not vacuous: it holds under H1 or H2 below. It is unsatisfiable
in the generic Q-wrong case with an estimated g.

**Step 2 (mirror).** M424 shows the same exact step in Appendix B:
`P_0{(Q̄_n − Q̄_0)(g − g_0)/g} = −P_0{g_{2,0n,r}(Q̄_n − Q̄_0)}`, with `g_{2,0n,r}` conditioning on
`(Q̄_n, Q̄_0)` (M426). After the D_Y correction the residual is
`R̃_5 ≈ P_0[(Q̄_0 − Q̄_n)·h]`, with `h = r − π_0 E[r | Q̄_0]/E[π_0 | Q̄_0]` and `r = (π_0 − π̄)/π̄`.
`E[h | Q̄_0] = 0`, and the term is linear in `Q̄_n − Q̄_0`.

**When the term is `o_P(n^-1/2)`.**

| condition | meaning | checkable? |
| --- | --- | --- |
| both nuisances consistent | the first factor also tends to 0; the product rate applies | no (this is the ordinary TMLE condition) |
| H2 | the consistent nuisance is known exactly, or `g_n` is a function of `g_0` | yes when the mechanism is known by design |
| H1 | `Q_0 − Q̄` is a function of `g_0` (mirror: `r` is a function of `Q_0`) | no |
| orthogonality | the error direction happens to be orthogonal to the first factor | no |

**Step 3 (parametric g, Q wrong: conservative).** For a logistic MLE with design X,
`g_n − g_0 ≈ g_0(1 − g_0) X'(β_n − β_0)`. The term contributes `−c' I^-1 P_n S` to the curve, with
`S = X(A − g_0)` and `c = E[(Q_0 − Q̄ − Qr_0)(1 − g_0) X]`. A direct computation gives
`Cov(D^{*,#}, S) = c`. The estimator's curve is therefore the residual of the Theorem 1 curve after
its L2 projection on the score space, and `Var` falls by `c' I^-1 c`. This is the standard
projection theorem for an estimating function that is unbiased over the parametric model. It holds
here because `D* − D_A` has mean zero at every law with mechanism g in the model, and the target
does not depend on the g parameters. The g fluctuation of eq. (9) moves g along `Qr_n/g_n`, a
function of `g_n`, so it adds only second-order terms.

**Step 4 (parametric Q, g wrong: no sign).** The analogous extra term is `−d' I_Q^-1 S_Q`, plus a
contribution from the eq. (8) fluctuation of Q along `1/ḡ`. The target depends on the Q
parameters, so the projection argument does not apply, and the variance change has no fixed sign.
On my law it was negligible (`qglm_gwrong` calibrated). I make no general claim.

**Step 5 (the paper law is H1 in both branches).** The law is `W1 ~ U(−2, 2)`, `W2 ~ Bern(0.5)`,
`L = −W1 + 2 W1 W2`, `g_0 = expit(L)`, `Q_0 = expit(0.2A + L)`. It is invariant under
`(W1, W2) → (−W1, 1 − W2)`, so the main-effects GLM MLE limits have zero `W1` and `W2`
coefficients. Fitted on 2e6 draws: Q GLM `(−0.484, 1.131, −0.0008, −0.0017)`, g GLM
`(−0.0018, 0.0005, 0.003)` (`_drdr_predict.log`). So `Q_0 − Q̄` is a function of L, hence of `g_0`
(H1). Also `ḡ` is constant, so `r` is a function of L, hence of `Q_0(a, ·)` (mirror H1).

## 3. Existing evidence (task 2)

| study (`tests/canonical/...`) | one-wrong cells | nuisances | is the term nonzero? | can it detect the defect? |
| --- | --- | --- | --- | --- |
| `drtmle` (canonical, Benkeser 5.1 law) | `double_robustness/treatment_correct` at n = 1,500; `double_robust_contraction/treatment_correct_n1500/3000/6000`; outcome_correct mirror | GLMs, 10-fold cross-fit | **no**: H1 by symmetry (step 5) | no, at any n. Measured treatment_correct SE ratios 0.96–0.99 and coverage 0.915–0.943 are what H1 predicts. The coverage rule is a one-sided floor (0.90) and the SE screen is 0.8–1.2, so a conservative cell would pass too |
| `drtmle_stratified` | `*__treatment_correct`, n = 2,000 | GLMs; the misspecified outcome drops `W1 W2` and keeps `(A, V, A V)` | **no** within strata: the same symmetry per stratum, and the reductions are fitted per stratum | no |
| `multi_arm_drtmle` | `treatment_correct` n = 2k/4k/8k, `double_robustness/treatment_correct` | multinomial GLM (correct g); outcome GLM drops W1 | **yes**: the outcome loads on W3, which g does not | only the conservative direction. Measured SE ratio 1.00, 1.04, 1.03 and coverage 0.948–0.955, consistent with a small projection gain. No data-adaptive g |
| `drtmle_mar`, `drtmle_mar_multi_arm`, `drtmle_composite` | `outcome_drift` / `observation_drift` / `mechanism_drift` | oracle law tables (`OracleOutcome`, `LawTreatment`, ...) and known treatment probabilities; drift = a fixed wrong table | **no**: the consistent nuisance is exact (H2), so both terms are identically 0 | no |
| archived drift-law programme (tag `drtmle-validation-archive-2026-08`) | `q-drift`, `g-drift`, Tier 2 fitted | `g-drift`: `g_0 + n^-α λ d g_0(1 − g_0)` with Q off by d | **yes**: an error aligned with d gives `R_3 ∝ n^-α E[Var(d | g_0)…] > 0` if d is not `g_0`-measurable | it did see it: coverage ≤ 0.880 everywhere, `√n R_rem` "flat / not falling". It was read as a second-order remainder "at these sizes". With `α = 1/4` this term is first order and grows as `n^(1/4)`. I did not re-derive that design's d, so treat this attribution as probable |

**Would such a cell detect the problem?** Only on a non-H1 law, and then only in one direction
per learner type:

- **Parametric g.** Conservative. The shipped calibration rule needs the 99% bootstrap interval of
  the SE ratio inside [0.93, 1.07]. It flags an SE ratio of 1.15 at R ≥ about 1,000. The coverage
  floor never flags over-coverage. The size is law-dependent (`c' I^-1 c`) and zero on H1 laws.
- **Slow learner.** Bias/SD grows as `√n r_n`, which is `n^(1/6)` for `r_n = n^-1/3`. A single-n
  cell at n ≤ 6,000 sees bias/SD of about 0.6 to 1.0 on my law. The 0.25-SD equivalence margin flags
  that, but the 0.90 coverage floor does not (0.92 to 0.93 at n ≤ 4,000). A contraction-slope cell
  sees a slope near −1/3 rather than −1, but three rungs cannot separate −1/3 from −1/2. Choose the
  law by computing the predicted `R_3` first, as `_drdr_predict.py` does.

## 4. Simulation (task 3)

**Code.** `_drdr_sim.py` (own code), `_drdr_predict.py`, `_drdr_predict_mirror.py`,
`_drdr_mirror_design.py`, `_drdr_analyze.py`. Logs: `_drdr_summary.log` (all cells),
`_drdr_predict.log`, `_drdr_predict_mirror.log`, `_drdr_mirror_design.log`,
`_drdr_runs/run_all.log`, `_drdr_runs/run_round2.log`. Raw rows: `_drdr_runs/*.csv`. It calls
`cleverly.estimators.DRTMLE` at `origin/main` 572501b8 (`cleverly.__file__` asserted under the
temporary worktree). It uses 4 processes, under 1 GB in total, and about 40 minutes of wall time.

**Fit.** `DRTMLE(guard=("Q","g"), reduction="univariate", g_bounds=(0.01, 0.99))`, in-sample
(`cross_fit=False`) unless the setting ends in `cf` (shipped default, 10 folds). The reduced
regressions are cubic polynomials in the raw scalar design: least squares for Qr and gr2, logistic
for gr1. **A first draft used B-splines in logit with linear extrapolation. Qr/g then exploded at
small g: 185 of 1,000 fits had SE > 3x typical, and 39% were not converged. I abandoned that draft
and archived it in `_drdr_runs/spline_draft/`.** The cubic polynomials converge on more than 95% of
fits.

**Law L.** `W1, W2 ~ N(0, 1)`; `g_0 = expit(0.6 W1 + 0.3 W2)`;
`Q_0(a, W) = expit(−0.2 + 0.5a − W1 + 2 W2)`. Wrong Q: GLM on `(A, W1)`. `L2(Q_0 − Q̄ − Qr_0)` =
0.266 at arm 1, so the law is not H1.

**Predictions (`_drdr_predict.log`).** Parametric g, Q wrong: ATE SE ratio 1.185, arm SE ratios
1.074. Slow g (`logit g_0 + n^-1/3 W2`): ATE bias/SD −0.84, −1.07, −1.35 at n = 1k, 4k, 16k.

**Results** (ATE; arms in `_drdr_summary.log`; MC SE of coverage about 0.007 at R = 1,000 and
0.011 at R = 400; `R3/SD` is the in-sample `R_3` proxy built from the true law):

| setting | n | R | bias/SD | `R3/SD` | SE ratio | projected SE ratio | coverage |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Q wrong, g GLM | 1,000 | 1,000 | −0.03 | −0.02 | 1.136 | 0.977 | 0.972 |
| | 4,000 | 1,000 | −0.02 | −0.02 | 1.148 | 0.983 | 0.969 |
| | 16,000 | 1,000 | −0.04 | −0.01 | 1.149 | 0.983 | 0.984 |
| same, cross-fitted | 4,000 | 400 | −0.04 | −0.01 | 1.231 | 1.047 | 0.988 |
| Q wrong, g slow (`n^-1/3`) | 1,000 | 600 | −0.66 | −0.81 | 1.114 | 0.984 | 0.928 |
| | 4,000 | 600 | −0.84 | −1.06 | 1.127 | 0.985 | 0.918 |
| | 16,000 | 600 | −1.22 | −1.37 | 1.159 | 1.007 | 0.867 |
| Q wrong, g known | 1,000 | 400 | −0.01 | 0 | 0.979 | — | 0.930 |
| | 4,000 | 1,000 | +0.03 | 0 | 1.045 | — | 0.959 |
| | 16,000 | 400 | −0.01 | 0 | 1.023 | — | 0.945 |
| Q wrong, g HGB in-sample | 1k / 4k / 16k | 400 / 400 / 200 | −1.31 / −2.28 / −2.62 | ≈ 0 | 0.89 / 1.08 / 1.14 | — | 0.667 / 0.400 / 0.355 |
| Q wrong, g HGB cross-fitted | 1k / 4k / 16k | 400 / 400 / 200 | +1.51 / +2.09 / +1.40 | ≈ 0 | 1.18 / 1.23 / 1.14 | — | 0.720 / 0.610 / 0.765 |
| Q GLM, g wrong (W1 only) | 1k / 4k / 16k | 1,000 / 1,000 / 400 | −0.06 / +0.03 / +0.06 | — | 1.000 / 0.979 / 0.980 | — | 0.953 / 0.946 / 0.945 |
| Q slow along W1, g wrong (W1) | 1k / 4k / 16k | 400 / 400 / 200 | −0.07 / −0.14 / −0.07 | — | 0.99 / 0.95 / 1.03 | — | 0.943 / 0.930 / 0.965 |
| Q slow ⟂ `Q_0` index (κ = 3), g wrong (W2) | 1k / 4k / 16k | 400 / 400 / 300 | −0.88 / −1.13 / −1.34 | pred. 0.82 / 1.04 / 1.31 | 1.31 / 0.94 / 0.94 | — | 0.845 / 0.752 / 0.680 |

How to read the rows:

- **Parametric g.** The SE excess matches the projection: the projected SE ratio is 0.95 to 1.05.
  Cross-fitting does not remove it.
- **Slow g.** The bias follows the predicted `R_3` and grows with n.
- **Weak mirror witness.** The "Q slow along W1" row is a weak witness by design. Its predicted
  term is about 0.1 SD (`_drdr_predict_mirror.log`), so no bias is the expected result. The strong
  witness below it confirms the mirror term.
- **HGB.** The `R_3` proxy is near 0, so these rows do not test `R_3`. They show that an
  off-the-shelf flexible learner breaks the stated rate conditions in the Q-wrong branch at these n.
- **Non-convergence.** The strong mirror cell reports 47 / 46 / 17 non-converged fits (stall or
  cap). The bias matches its prediction, so non-convergence does not drive it.

## 5. Recommendation (task 4)

**What the policy requires.** Intervals ship only where the cited theory holds. The cited theory
holds under both-consistent nuisances, and there the DR-TMLE interval is valid. The fit cannot
detect the one-wrong case. So **the status stays `influence_curve`**, and no new
`_inference_status.py` entry is needed. A status that withheld every guarded fit's interval would
also withhold the valid case. The defect is in the *claim*, so the fix is to the contract, the
claims and the evidence.

| item | change |
| --- | --- |
| `docs/technical-reference/dr-tmle/theorem.md` 340–381 | Add the exact identities for `R_{3,n}` and `R̃_{5,n}` (section 2, steps 1–2). State that the "if, for example" rates do not make either term negligible in the one-wrong case. Then give the case table of section 2 (both consistent; H2; H1; parametric-g conservative by projection; data-adaptive not covered) |
| `docs/references.md` 1904–1940 (Benkeser 2017 entry) | Record the Appendix A and B sufficient-condition gloss as a source defect, beside the §3.1 sign defect and the equation (2) slips. Note that the paper's §5.1 law is symmetric and hides the term, so its simulation is no evidence on this point |
| `dr-tmle/index.md` 25–31, 66–77; `nuisance-conditions.md`; `src/cleverly/estimators/drtmle.py` module docstring (title line 1, item 2 lines 24–41, lines 95–104) and class docstring 286–290; `reduced.py` 1–8 | Replace "an interval that stays valid when only one of the two nuisances is consistent" and "entitled to be believed under weaker conditions". New claim: the interval is valid under the ordinary TMLE conditions. In the one-wrong case it is valid when the consistent mechanism is known, conservative when it is a correctly specified fixed-dimension parametric model of g, and not established, with demonstrated failure, for data-adaptive learners |
| `dr-tmle/validation-programme.md` 37–45 and `drtmle.py` item 2 | Withdraw "a second-order remainder that ... does not vanish at these sizes" for the archived `g-drift` cell. A drift aligned with the outcome error is the first-order `R_3` term, which never vanishes. Re-read `q-drift` against `R̃_5` before re-attributing it |
| `method-evidence/canonical-dr-tmle.md`, `stratified-dr-tmle.md` | State that the law is H1 in both branches by symmetry (section 2, step 5), so the one-correct cells measure second-order terms only. Their red-cell readings and contraction slopes (near −1) stay as they are: they are consistent with this |
| `method-evidence/randomized-missing-outcome-dr-tmle.md`, `randomized-multi-arm-missing-outcome-dr-tmle.md`, `observational-missing-data-dr-tmle.md` | State that the drift cells hand the exact law table for the consistent nuisance, so the conditioning terms are identically zero. The cells measure the targeting and not DR inference with estimated nuisances |
| `method-evidence/multi-arm-dr-tmle.md` | State that the law is not H1 and the consistent nuisance is a correct GLM. The theory predicts a conservative interval there. Measured SE ratios of 1.00 to 1.04 agree |
| new witness cells (nonzero-witness rule in CLAUDE.md) | Use a non-H1 law (law L or similar), predicted terms in the design test, R sized for the calibration rule (brief, 2026-10-07). Cells: (a) Q wrong + correct GLM g, declared reading `conservative` (predicted ATE SE ratio 1.185); (b) Q wrong + level-set-breaking slow g, a control that must fail, with a coverage ladder; (c) the mirror control. Use the `reporting` policy. These add rows; no existing study moves, so nothing is regenerated |
| `docs/roadmap.md` X15 (known treatment mechanism) | Note that complete-data `DRTMLE` with a declared known g is the H2 case where the DR interval is established (sim `qwrong_gknown`). It is then also the only DR-specific valid case for a randomized trial |
| optional follow-up row | A projected (stacked-sandwich) variance for a declared fixed-design parametric g would turn the conservative case into a calibrated one. That is a standard step (projection theorem), but it is not needed for honesty |

**Rejected.**

| option | reason for rejection |
| --- | --- |
| A non-inferential status for every guarded DR-TMLE fit | It withholds the valid both-consistent interval |
| A status keyed on learner type | No source gives a learner-level criterion, and a correctly specified GLM is not checkable either |
| A new estimator that removes `R_3` | That needs `Q_0` beyond `Qr_0` (for example undersmoothed HAL score-solving). This is a new limit theorem and outside the generous-extension policy |

**Does a registered study or published claim need correcting?** No registered **result** moves:
the code is unchanged and every cell measured what it measured. The **readings and claims** need
correcting:

- the release claim in `dr-tmle/index.md`, `nuisance-conditions.md`, the `drtmle.py` and
  `reduced.py` docstrings, and the method-evidence pages listed above;
- `validation-programme.md`'s attribution of the archived shortfall;
- the references entry, which should record the Benkeser et al. gloss as a defect.

The `README.md` line 118 and `technical-reference/index.md` line 34 rows make no DR-inference claim
and can stay.

## 6. Notes and caveats

- **Denied command.** The safety check denied one command, an `rm` of my own junk downloads inside
  `cleverly-beta-plans/_drdr/eq/`. I did not retry it. Leftover junk for the user to delete:
  `_drdr/wp356.html`, `_drdr/wp356.pdf` (an HTML challenge page) and `_drdr/eq/` (empty or HTML).
- **HGB attribution.** I did not attribute the HGB bias. The `R_3` proxy is near 0. The plausible
  source is the quadratic terms (`‖g_n − g_0‖²` times a non-vanishing Q error), which need the
  stated `o(n^-1/4)` rate.
- **Spline-reduction instability.** User-supplied reduced learners that extrapolate (linear tails in
  logit g) can make `D_A = Qr/g (A − g)` explode and stall the alternation. This was seen in the
  spline draft. It is outside this question but worth a diagnostic note.
- **Published version of WP 356.** I could not read WP 356, because bepress blocked the anonymous
  fetch. The PMC published version is the one the repo treats as authoritative.
