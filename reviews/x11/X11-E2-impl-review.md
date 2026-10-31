# X11 PR E2 implementation review: the learned-rule value inside baseline strata (part (m))

Reviewed: `git -C /home/user/x11-pr-e2 show 9b95076` (code, tests and docs in one commit, on top
of E1 at `2e6a983`), against `X11-plan.md` sections 2.5, 3 and 5 (decision 6), `CLAUDE.md`, the
E1 review, and the implementer's notes `X11-E2-impl-notes.md`. Reviewer: Opus, 2026-10-31.

## Verdict

APPROVE WITH CHANGES. One major finding (a surface the docs admit for each stratum reads the
wrong null), no blocker.

The construction is E1's, unchanged, with the fold's one-hot rule density as the regime, and the
diff to the engine is small: `ey_learned_rule` joins `FOLD_EVALUATED_STRATA_TARGETS`, the record
reads the marginal name, and the repeated-band refusal skips a learned-rule fit. Because every
row is a validation row of exactly one fold, the per-row rule `d_{v(i)}(W_i)` is the fold-local
rule density, and the clever covariate, the fold plug-ins, the fold-local shares and the solving
weights of E1 then apply as written. The exact-law module checks exactly the right things at a
law where it matters: the folds learn different rules (fold 2 differs at `W = 1`, inside stratum
0, which holds two covariate values, so the plug-in term of the curve does not vanish), the
folds' stratum shares differ (0.78/0.83/0.79 and 0.22/0.17/0.21), the fold sizes differ, every
fluctuation block moves, and the covariate weight `1 + 0.6 W` varies inside stratum 0. The fold
average of the fold-rule plug-ins, the per-fold Gateaux curves (unweighted and weighted), the
solved reported scores with unsolved fold scores, and the marginal share mixture with its
delta-method curve all hold to 1e-10 or better.

Checks I ran:

- `test_learned_rule_strata.py` plus the four edited test modules: 216 passed. The prose,
  ledger, link and roadmap tests (`pytest tests/unit -k "prose or ledger or documentation_links
  or roadmap"`): 3,727 passed. I did not run `nox -s docs`.
- Two library mutations in a scratch copy, each caught by the new module: the simulated-confounding
  fix reverted (`test_simulated_confounding_runs_on_a_stratum` fails, so the fix has a witness), and
  the repeated-band refusal re-enabled for learned-rule fits (`test_the_band_of_the_mean_over_splits_is_built`
  fails). The implementer reports two more by hand (global-share curve, unstratified solving
  weights), each failing 3 to 4 tests.
- The global-share control's margin: curve means 7.7e-4 and 5.6e-3 against the floor 1e-4 (7x and
  56x), so it is not a near-tie. The marginal curve mean is -7e-17.
- `refute(..., tests=("placebo",))` on each stratum alias of the support-law fit (finding 1).

### Construction checks

| item | judgment |
| --- | --- |
| stratum estimate $V^{-1}\sum_v\psi^*_{s,v}$ at fold rules | **Correct.** Witnessed against an independent recomputation of each $d_v$ from the training cell means, and by the deliberate mutation that hands every fold the full-sample rule |
| fold curve $I(S=s)D_{s,v}/P_{n,v}(S=s)$ with $H = 1\{A=d_v\}/g$ | **Correct.** Complex-step Gateaux derivative of $\Psi_{s,d_v}$ at $T_v$, per support point, unweighted and under a weight that varies inside the stratum. Another fold's rule misses by more than 1e-2 |
| solving weights $w_i nP_n(S=s)/(VW_{v,s})$ | **Correct**, inherited from E1 (see the E1 review on the scale). Each reported score below 1e-9, each fold's own above 1e-3 |
| marginal and its unsolved score | **Correct and disclosed.** The table row "marginal estimate" in `point-treatment-tmle.md` says its own score is not solved, and the record row says its `fold_estimates` are mixtures. The marginal's target is not written down (finding 4) |
| mean over splits | **Correct.** $P_n(S=s)$, weighted or not, does not depend on the split, so $R^{-1}\sum_r\sum_s p_s\hat\psi_{s,r} = \sum_s p_s R^{-1}\sum_r\hat\psi_{s,r}$ exactly, and the same holds for the curve because the share term is linear in $\hat\psi_s$. The test checks point and curve bit for bit against single-split fits and the mixture identity to 1e-12 |
| band under `repeats > 1` | **Valid to the same order as PR B's variance.** The mean-over-splits estimator of each name is asymptotically linear with the mean of the split curves (PR B's argument, now per stratum), so the joint covariance of the mean curves is the covariance the multiplier band needs. The marginal is an exact linear combination of the strata, so the covariance is singular, which the multiplier draw handles. The band carries `experimental` (tested) and no study covers it, which the docs state |
| refusals before learners | `id=` (engine and `identify`) and fold targeting are tested with `NeverFit`; the empty stratum-fold `DataError` too. The bound refuses before any computation. Ordering is right: row 8 (strata with `id=`) precedes row 11 (`repeats` with `id=`) |

## Findings

1. **MAJOR. The placebo refutation of a stratum alias reads against the marginal outcome mean.**
   `src/cleverly/validation/refute.py:1582` returns `_learned_rule_reference(result.data)`, the
   weighted mean of all outcomes, for every learned-rule alias. Under the placebo law the value of
   any rule inside stratum $s$ is $E[Y\mid S=s]$, not $E[Y]$. On the support-law fit,
   `refute(result, estimand="ey_learned_rule[learned rule][S=0]", tests=("placebo",), n_replicates=30)`
   reports "arithmetic mean placebo estimate +0.32046 against the exact null 0.535; the t
   statistic of the 30 draws is -19.94", while the stratum's outcome mean is 0.333; `S=2` gives
   t = +15.7. `point-treatment-tmle.md:1488` admits "the `refute` tests that hold the rules ... for
   the marginal and for each stratum", and the only stratum refute test
   (`tests/unit/test_learned_rule_strata.py:675`) runs `random_common_cause`, which reads against
   the original estimate. Fix: make the reference stratum-aware (resolve the alias's
   `ParameterKey`; when `key.stratum` is set, return
   `np.average(y[obs & (strata == code)], weights=w[...])`), and add a witness on the support law
   whose strata have different outcome means (they do: 0.53, 0.33, 0.68): the placebo statistic of
   each stratum is small against its stratum mean, and a control that the marginal mean as
   reference gives |t| large. Alternatively refuse `placebo` on a stratum alias before any refit,
   and narrow the docs row. Also check `_refuse_no_effect_null` and any other learned-rule
   reference in `refute.py` for the same marginal assumption.

2. **MINOR. Docs still say every fold-evaluated stratified estimate under `repeats > 1` is a
   median, and that the point-treatment band refuses under repeats.** `cv-tmle.md:123` ("each
   estimate, marginal and stratum, is the median over draws"), `cv-tmle.md:215` (table row
   "simultaneous band | refused"), and `roadmap.md:1003` (X28: "With `repeats > 1` it is the
   median of the draws' mixtures") now sit beside a construction list that includes the learned
   rule. `point-treatment-tmle.md` and `inference.md` state the exception; these three places do
   not. Fix: add "except the learned-rule value, which takes the mean over draws, so its marginal
   is the mixture of the stratum means and its band reads the mean curves" at each.

3. **MINOR. The registered cell for E2 has no acceptance item.** Plan section 3 requires a study
   for E2 ("learned rule with 3 strata"). The diff removes part (m) from X11's parts table and
   from the X11 summary row's readiness list (`roadmap.md` line 130), and X28's pending list
   (`roadmap.md:1024`) names "arm targets with 3 strata" only. The docs say the fit "reads
   experimental until a registered study covers them", but no roadmap item holds that study.
   Fix: add the learned-rule cell (with its controls, the `drop_w1_learner()` targeting control
   and the unnormalised-curve invalid-inference control) to X28's acceptance list, or keep (m) in
   X11 as "implemented with exact tests; the registered cell is pending". Also update the X28
   summary row (`roadmap.md:138`, "implemented for the arm and regime means") to name the
   learned-rule value. Nothing in the diff claims a registered study, which is right.

4. **MINOR. The marginal's target is not stated.** `point-treatment-tmle.md:1444` onward defines
   the stratum target $\tilde\psi_{s,0n}$ but not the marginal. The interval of the marginal
   targets $\sum_sP_0(S=s)\tilde\psi_{s,0n} = V^{-1}\sum_v\Psi_{d_{nv}}(P_0)$ (the share term in
   the curve accounts for using $P_n(S=s)$), which is the same data-adaptive target as the
   unstratified fit at the same fold rules. A statistician reading the page needs that sentence,
   and it is also the argument for finding Q1 below. Fix: one sentence after the display.

5. **MINOR. `cv-tmle.md` names only E1's exact test for the learned rule.** The paragraph at
   `cv-tmle.md:126` lists `ey_learned_rule` in the construction and then says
   "`tests/unit/test_fold_evaluated_strata_exact.py` checks it on an exact discrete law", which
   does not cover the learned rule. Fix: add `tests/unit/test_learned_rule_strata.py` for the
   learned-rule value.

6. **NIT. The weighted exact-law fit does not witness that the rule reads the weights.**
   `COVARIATE_WEIGHT` (`tests/unit/test_learned_rule_strata.py:93`) is constant inside each `W`
   cell, so the weighted cell means, and hence the weighted fold rules, equal the unweighted ones.
   The weighted curves and scores are witnessed (the weight varies inside stratum 0); the weighted
   rule is PR A's witness, not this PR's. Either note that in the docstring or use a weight that
   also depends on `Y` or `A` inside a cell and assert that some fold rule changes.

7. **NIT. The simulated-confounding stratum test checks only that it runs.**
   `test_simulated_confounding_runs_on_a_stratum` (line 681) fails on the old code, so the fix has
   its witness. It would also pin the composition if it asserted that the zero-strength cell
   reproduces the stratum estimate (the frozen replay is bit-equal, so this should hold exactly),
   and that a marginal request still passes the tightened alias check (the marginal alias is now
   composed from `rule.name`, not compared with itself).

8. **NIT. "Four controls fail it" overstates what two of them are.** In `evidence.md` and the
   module docstring, the global-share and no-share "controls" rescale the reported curve after
   the fit; they show that the Gateaux and mean-zero checks have power, while the mutation the
   implementer ran by hand on the library is what shows the fit uses the fold share. Say "two
   reference perturbations and two fit mutations", or commit the library mutation as a
   monkeypatch control as was done for the full-sample rule.

## The four flagged questions

1. **Refusing the bound outright.** Agree for this PR. The stratum bound needs a new restriction
   of the combined representer and a witness, so it must refuse. The marginal bound is well
   posed and very likely equal in form to the unstratified one, because the marginal target is
   $V^{-1}\sum_v\Psi_{d_{nv}}(P_0)$ (finding 4), whose representer is $\bar g^\star/g$; the bias
   of omitted confounding is a property of the target, not of the fold-local estimator. But the
   bound also reads the fit's $\nu^2$ and $\sigma^2$ estimates, and no stratified witness exists,
   so refusing with the remedy "fit without `strata=`" (which bounds the same target) is the
   conservative and correct choice. Record the marginal case as the easy follow-up in (n2), as
   the docs already do.

2. **Lifting the band refusal for learned-rule repeats with no study.** Agree. The refusal was
   written for the median, whose central-draw curve is not the estimator's; the mean's curve is
   the estimator's, as PR B already uses for the variance and `inference.md` for `contrast()`
   and `covariance()`. The band carries `experimental` (tested), and the docs say no study
   covers it. Refusing before any learner would be a refusal of a well-posed, derived
   composition, which `CLAUDE.md` does not ask for. Fix the docs that still say it refuses
   (finding 2). Note the guard only matters with strata, since an unstratified learned-rule fit
   has one estimate.

3. **Stratum display order by first appearance.** Leave it. It is E1's behaviour for every
   stratified fit, names carry the labels, and changing it is a cross-cutting change to
   `CausalData` encoding that does not belong in E2. If wanted, open it separately for all
   stratified fits.

4. **`describe()` and `treated_shares` marginal only.** Acceptable, and the docs record row says
   the record describes the marginal value. Per-stratum treated shares would be a cheap
   descriptive addition (the per-row rule and the strata are both stored), useful for reading a
   boundary stratum; a follow-up, not a change request.

## Study design inputs

The implementer's proposed cell is sound. Two points for the design review: the truth harness
must refit each fold's rule with the declared learner on a design that includes `S` (the notes
say so), and the targeting control with `drop_w1_learner()` changes the rule as well as the
regression, so its truth must be refit with that learner, which makes it a repair-of-a-stratum-blind-fit
control rather than a pure targeting control; say so in the claims.
