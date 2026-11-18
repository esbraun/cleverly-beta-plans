# Fix-17 plan review (Rev 1)

Reviewed 2026-11-18 against main's `src/cleverly/survival/cox.py`, `engine.py` (lines 760-805),
`tests/unit/test_continuous_survival.py` and `survival::coxph.fit` (`coxph.fit.R` 106-119).
Experiments: `/tmp/claude-0/review/exp1-6.py`, plus `plan_fit.py`, a transcription of the plan's
loop with a switch between the plan's stop rule and "halve and keep iterating".

**Verdict: REVISE.** Blockers 1 and 2. The bound, its arithmetic, the isfinite check and the coxph
test hold up. The stop rule in 3.3 is wrong on regular data.

## Findings

1. **blocker: the 3.3 stop rule stops regular fits at a non-maximum and flags them as separated.**
   3.3 rests on one premise: a concave likelihood with an interior maximum never sends a Newton
   step out of the range unless the data are separated. That premise is false. Newton's method
   on a concave function promises nothing about the size of its steps. The Cox log-likelihood is
   far from quadratic when one covariate is heavy-tailed, because one outlier dominates the risk
   weights. Test case: A ~ Bernoulli(.5), L ~ lognormal(0, sigma), hazard exp(0.5A + log L), fitted
   as `CoxHazard("main")`, linear in L, so the MLE exists. Over 60 fits (sigma in {2, 2.5, 3},
   n in {400, 2000}, 10 seeds), 22 had a trial with max|eta| > 283.9. Their final max|eta| was
   7-72. Under the plan's rule, every case I re-ran stopped at "boundary" with
   `monotone_likelihood_ = True`, a log-likelihood deficit of 10 to 65, and wrong coefficients.
   For example, sigma 2.5, n 400, seed 6 gives plan (0.019, 5.12) at ll -1214.8 against the
   maximum (0.044, 2.38) at ll -1175.9. A rule that halves the unresolved step and keeps iterating
   reached the score tolerance in every one of those cases with no flag.
   The cost argument for stopping early does not hold either. On the separated reproduction
   (n = 200 and 400), keeping iterating ends by itself: no halved step is accepted once the iterate
   is pinned at the bound. It takes 17 iterations and 36 likelihood evaluations, against 15-17 for
   the plan's rule. It ends at max|eta| = 283.9, the same point to two digits (L1 coefficient
   92.5 against 92.4).
   **Fix:** drop "take the halved step, then stop". Treat an unresolved trial like one that lowers
   the likelihood: halve it and continue, with the existing 100-iteration and 30-halving caps.
   Declare a boundary only if the fit ends in one of two ways. (a) The fit takes the no-accepted-
   step exit, its last full step was unresolved, and the iterate's max|eta| > `_ETA_MAX`/2.
   (b) The coxph test fires at a score or step-tolerance exit. Rewrite 3.3's argument and the
   statement "the stopping point maximizes the likelihood subject to the range".

2. **blocker: the diagnosis and the impact criterion are too narrow.** The `+inf` acceptance is
   not specific to separation. On the regular heavy-tailed data above, main itself accepts `+inf`
   trials. In 6 of the 60 fits, main returns `converged_ = False` with the L coefficient at 21-32
   (standardized) and max|eta| 800-1400. Two examples: sigma 2.5, n 2000, seed 3, and sigma 3,
   n 2000, seeds 1, 3, 4, 8, 9. The true maxima have max|eta| below 30. So section 1 should say
   the defect hits any fit whose Newton trial reaches a risk-set range of about 745, separated or
   not. Users' covariates (income, biomarkers) can do that.
   Under the rule in finding 1, the neutrality criterion for section 6 / `impact.md` is: no
   trial evaluated to `+inf`, and no trial above the bound was *accepted*. A trial above the bound
   that main rejected for a lower finite value takes the same halving path under the fix, so it
   is bitwise neutral. Under the plan's rule as written, any full step above the bound changes the
   result. That is what the impact count measures today, and it is the stricter criterion. Record
   both numbers: the largest |eta| of any trial and of any accepted trial, and the count of `+inf`
   trials.

3. **minor (confirmed sound): the bound's arithmetic.** 0.4 x 709.78 = 283.91. The smallest shifted
   risk is e^-567.8 = 1e-246.6, above the smallest normal double, 2.2e-308 = e^-708.4. So s0, s1
   and s2 are never subnormal, and `log s0`, `zbar` and `info` keep their relative precision. The
   unshifted risk in `fit` (line 231) is at most e^283.9 = 1.6e123. Each baseline jump d/s0 lies
   between d/(n e^283.9) and d e^283.9, all normal. A fitting row has
   Lambda <= e^283.9 x n e^283.9 = n x 4e246, which is finite. Centring makes the symmetric bound
   twice as strict as the shifted sums need, since they need only max - min <= ~700. The cost: a
   regular MLE with one extreme standardized outlier (z of order sqrt(n)) and max|eta| > 283.9
   would be treated as a boundary. This is rare. Either state it in the Notes, or bound the range
   (`max - min <= 2 x _ETA_MAX`) and `max eta <= _ETA_MAX` separately. Both keep every guarantee
   above.

4. **minor (confirmed): bitwise identity.** The check `Zs @ trial` is pure and runs before the
   likelihood is evaluated. `np.isfinite` changes the outcome only for a `+inf` trial, and a
   `+inf` trial implies max|eta| > ~372, which the bound already catches. So a fit with no trial
   above the bound is bitwise identical. With finding 1's rule, so is a fit that main never let
   accept a trial above the bound. The text must not equate "never reaches the bound" with "not
   running to a boundary". Finding 1 shows regular fits whose trials reach it.

5. **major: the coxph test is transcribed correctly but needs three details.** The transcription
   matches R: `infs = |u %*% var|`, flagged when `!is.finite(u)`, or when `infs > eps` and
   `infs > toler.inf * |coef|`, with `toler.inf = sqrt(eps)` and `eps = 1e-9`.
   (a) R reads `var` with singular columns zeroed (`which.sing`). Here the `lstsq` fallback runs
   exactly when `info` is singular, for example a constant column, which is standardized to zero
   with a zero row in `info`. Specify `V = pinv(info)` or skip singular columns. `inv` raises in
   that case.
   (b) R applies the absolute `eps` on the original scale and the plan on the standardized scale.
   The relative criterion is scale-free; the absolute one is not. Say that this is deliberate.
   The standardized scale is the better choice.
   (c) On the no-event-arm data with `terms="interaction"`, the test also flags L and A x L
   (infs 1.7e-4 and 1.25e-4 at beta -0.08 and 0.59). They are coupled to the diverging direction
   through V, but they do not diverge. So "names the columns whose coefficients diverge" would
   name the wrong ones. Use R's wording ("coefficients ... may be infinite"), or name a column
   only if it is also flagged with a larger relative factor, or name the empty arm or cell.
   False positives: 800 fits with n in {30, 60, 400, 3000}, near-collinear columns
   (correlation 1 - 1e-6), a constant column, rare binaries, and all three term sets. No fit with
   n >= 400 fired on regular data. Every fire I inspected was a genuine monotone likelihood: an
   empty or single-unit (arm x binary) cell. The regular near-collinear main-terms fit gave
   infs ~4e-11. With `penalty = 1`, infs ~1e-15, so it never fires. The test is sound.

6. **major: the engine predicts at counterfactual rows, which the guarantee does not cover.**
   `engine.py:784-787` and `797-800` call `cumulative_hazard` on held-out rows with A set to
   0 and 1. Under `"main"` and `"interaction"` terms, those rows' eta are not in the fitting rows'
   range: with one coefficient pinned near the bound, the others can push them to about twice
   the bound. If Lambda overflows to `inf` at two grid times, `_jumps` (line 283) returns
   `inf - inf = nan`, which flows into `dlam`/`dgam`. 3.5 dismisses this with "no study law comes
   near it", but the fix is aimed at user data. **Fix:** in the separated-fit tests, assert
   `cumulative_hazard` is finite on both counterfactual designs (A := 0 and A := 1). Add one
   engine-level test on no-event-arm data, for the outcome and for the censoring model, that
   checks the estimate is finite. The `weight_floor` bounds pi x S_c. Then say in 3.5 that this
   path was checked.

7. **major: missing tests and mutation controls.**
   (a) A heavy-tailed regular witness. Reuse the lognormal setup with a small n that reproduces
   it, for example sigma 2.5, n 400, seed 6, or any case where `max trial |eta| > 283.9`. Assert:
   `converged_`, `monotone_likelihood_` false, score below tolerance, no warning. It fails on
   main for the +inf cases (finding 2) and fails under the 3.3 rule (finding 1), so it is the
   mutation control for the stop rule.
   (b) The perfect-ordering test should also assert the fit ended pinned (max|eta| > `_ETA_MAX`/2).
   It already catches a removed bound: without it the fit stalls at a coefficient of about 118
   with max|eta| above the bound.
   (c) Define in 3.2 whether a non-finite value counts as "unresolved". The nan-injection test
   (`test_a_newton_step_that_fails_every_halving_is_not_taken`) depends on it. Its fit ends with
   no accepted step at beta = 0, and the iterate is not pinned, so it should keep today's
   non-convergence warning and not the separation one.
   (d) Add an interaction-term no-event-arm case to the warning-naming test (finding 5c).

8. **minor: 3.4 says "`select_hazard` ... the bound keeps [the CV loss] finite".** It does not.
   `partial_log_likelihood` on all rows evaluates held-out eta, which nothing bounds. It can
   return `+inf`, and the loss becomes `-inf`. The existing `np.isfinite` ranking guard
   (cox.py:495) excludes that member, which is the right outcome. Fix the sentence. Do not add
   code.

9. **minor: the non-finite score exit (line 191) is labelled monotone.** Inside the range it can
   happen only with non-finite input (nan in X), not separation. Either check the engine
   validates X before `fit`, and cite where, or keep that exit's warning generic.

10. **minor: docs.** Add a Notes paragraph covering the bound, the attribute, and that a separated
    fit reports the limit along the Newton path, not an MLE. Document `monotone_likelihood_` and
    `converged_` together. Check whether `docs/technical-reference/` mentions `CoxHazard`
    convergence before adding the sentence: the grep found no page naming it. Run the prose
    ledger if a doc changes. The coordination items (X106 K8 one-line conflict, X6) are fine.
