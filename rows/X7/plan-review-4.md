# X7 plan review 4 (rev 5)

Counts: **0 blockers, 2 majors, 4 minors, 2 nits.**

**Verdict: amend then implement.**

I read the plan at plans commit 96c3380d (`rows/X7/plan.md` rev 5, branch
`claude/project-thread-w0dhq8`). The diff I read was `git diff dbc01375 96c3380d --
rows/X7/plan.md`, checked against the "Remediation (plan rev 5)" table of
`rows/X7/plan-review-3.md`. I read the code at cleverly-tmle 305c37c. This review is narrow. It
checks each review-3 fix and the text each fix touched, and it reopens no accepted design choice.

The scratch script is `/tmp/claude-0/x7review4/centre.py`. Run it as
`/home/user/cleverly-tmle/.venv/bin/python -I centre.py K`, where `K` is the number of curves, on
a 300-case, 900-control sample. It builds the rev 5 design I curves and then compares the
library's `influence_variance` and `influence_covariance` with Section 2.2's $\hat V$ and with
$\hat V + \sigma^2 a_0 a_0^\top$. It does this for the rev 5 projected draw $u$ and for the
alternative in minor 1.

## Review-3 findings

| finding | status | note |
| --- | --- | --- |
| M1 densities bypass the restriction | resolved, one gap | `fit_conditional_density` (`learners/density.py:2004`) and `fit_mixed_density` (`_nuisance.py:2279`) both take `fit_mask`. The classifier ratio route that review 3 named is missing (minor 2) |
| M2 placebo with $A \in V$ | resolved | Refused in the §6 row (plan:556) and the §3 adapter text (plan:315-317). The refusal text is in nit 1 |
| minor 1 planner dispatch | resolved | `_plan_prepared` (`tmle.py:2278`, called at `2227`) calls `_plan_single` at `2284` (def `2313`). T-A12 is added (plan:417) |
| minor 2 retarget inputs | resolved for two-phase | The dispatch is keyed on `data.two_phase` alone, so a case-control result does not reach it (M2 below) |
| minor 3 stale §3 text | resolved | plan:303 and 335 |
| minor 4 stratum consumers | resolved, with a new defect | The centring reproduces $\hat V$ exactly. It also zeroes every reported score (M1 below) |
| minor 5 clipping against T-A2 | resolved | plan:140-143, 385 |
| nit tilt rank | resolved | plan:365-366 |

## Checks that pass (no finding)

- **Centring reproduces $\hat V$ under the library's convention.** `influence_variance` returns
  `np.var(ic, ddof=1) / n` (`inference/cluster.py:159`). Write $c_i = s_y(\mathrm{IC}_i -
  \overline{\mathrm{IC}}_y)$ with $s_y^2 = \frac{n_y}{n_y-1}\cdot\frac{n-1}{n}$. Then $\bar c = 0$,
  and $\frac{1}{n(n-1)}\sum_i c_i^2 = n^{-2}\sum_y \frac{n_y}{n_y-1} SS_y = \hat V$ (plan:248).
  `centre.py 3` prints `var match 6.5e-19`.
- **Covariance, contrasts and ratios.** `influence_covariance` uses `np.cov(..., ddof=1) / n`
  (`cluster.py:387`). The same per-stratum factors scale every cross-product, so the joint matrix
  is the stratified one (`cov match 5.4e-19`). The centring is linear, so a fixed linear contrast
  matches too (`contrast linear 2.2e-19`). The delta-method curve of a ratio is a linear
  combination of the arm curves with constant coefficients. `ratio_contrast` therefore reads the
  stratified rule as well.
- **Multiplier bands.** `simultaneous_bands` centres each curve globally and studentises by the
  stored SE (`inference/multiplier.py:806-830`). A stratum-centred curve already has mean zero.
  The per-stratum factors enter the variances and the covariances the same way, so the band's
  correlation is the stratified one. The bands are skipped under a t reference (`tmle.py:3907`).
  Design I is unclustered, because `id=` is refused (plan:97), so a cluster never meets the
  centred curves.
- **The rev 5 prevalence vector is correct as specified.** $u$ is orthogonal to the stratum
  indicators, so it has mean zero. It is also orthogonal to every reported centred curve. With
  $\sum u^2/(n-1) = 1$, adding $\sqrt n\,\sigma a_{0,j} u$ adds exactly $\sigma^2 a_{0,j}a_{0,l}$ to
  the covariance (`rev5 cov match 4.3e-19`). In the multiplier draws, the term $\sum_i \xi_i u_i$
  is one shared Gaussian shift, which is the right joint law for one estimated prevalence.
- **Interval forms do not read the added component badly.** A case-control outcome is binary
  (plan:107), so `outcome_family` is never `"gaussian"`. The skew-t interval and the Satterthwaite
  df (`influence.py:1346-1379`) never apply, and the arm means take the range-logit interval,
  which reads only the variance.
- **The `fit_mask` route for densities.** `fit_nuisances` holds one mask per nuisance
  (`observed`, `recorded`: `_nuisance.py:2776, 2868, 2994`). "The current mask and weights above
  0" is well defined at each call site.

## New findings

### M1 (major). Centring within strata sets every reported score to zero. The per-estimand score check then always passes, and the rule-widened margin is always zero

**Evidence.**

- `ParameterEstimate.score` is `np.mean(self.influence_curve)` (`inference/influence.py:2058`).
- `score_check` builds one `"influence curve"` row per estimand from `abs(estimate.score)`
  (`validation/score.py:777-794`, and `894` under the other rules). The docstring calls that row
  "the equation the" fit relies on (`score.py:602`).
- The interval of a widened estimate adds `abs(score)` to its half-width
  (`influence.py:1662-1678`, `_residual_margin`).
- The rev 5 curve $s_y(\mathrm{IC}_i - \overline{\mathrm{IC}}_y)$ sums to zero within each
  stratum, so its mean is exactly 0. `centre.py` prints the raw scores `[0.033 0.025 -0.065]`
  against centred scores of about `1e-17`.
- §6 lists the case-control `score_equations` and the `validate()` score check as supported
  (plan:554, 567). The influence-curve row of both is then blind on every case-control fit, and
  the `rule_widened` interval carries pass 2 forward (plan:340) while losing its margin.
- This is a major, not a blocker, because the fluctuation's own score rows remain in the check
  (`score.py:644-683`).

**Remediation.**

- Add the overall mean back: $c_i = s_y(\mathrm{IC}_i - \overline{\mathrm{IC}}_y) +
  \overline{\mathrm{IC}}$.
- The ddof-1 variance subtracts the mean, so $\hat V$, the covariance, the contrasts and the
  bands are unchanged, and the score is the raw one. `centre.py` prints `keep-mean var match
  6.5e-19 score kept True`.
- In T-B2, add a check that `estimate.score` equals the uncentred curve's mean, with a mutation
  that drops the added mean.

### M2 (major). The retarget dispatch is keyed on `data.two_phase`, so case-control `truncation_curve` and the `evalue` derived risk ratio lose the stratified variance and the prevalence term

**Evidence.**

- The retarget dispatch "sits inside `TMLE.retarget` / `_retarget_detailed` (`tmle.py:6520`),
  keyed on `data.two_phase`" (plan:328-334). The case-control record is
  `CausalData.case_control` (plan:363), a separate field.
- `truncation_curve` calls `estimator.retarget(result.data, repeat.nuisance, ...)`
  (`sensitivity/positivity.py:1654`). The derived risk ratio does the same
  (`sensitivity/_derived.py:47-61`).
- On a case-control result, both therefore take the shipped path, which stamps the raw curves:
  - the i.i.d.-row variance, which plan:244-246 shows is the wrong rule;
  - no prevalence term, so the interval is too narrow whenever `prevalence_se > 0`.
- §6 nevertheless lists case-control `truncation_curve` as "supported: retargets with the design
  weights and the case-control variance" (plan:561), and `evalue` as supported (plan:562).
- At the fit's own bound, `truncation_curve` would not reproduce the fit's SE. No test covers this,
  because T-A11 (plan:412-416) is two-phase only.

**Remediation.**

- Key the retarget dispatch on `data.two_phase or data.case_control`. On the case-control branch,
  rebuild the retargeted estimates by the same centring and prevalence construction as the fit.
- Add a T-B test with three checks. `truncation_curve` at the fit's bound reproduces the fit's
  estimates and SEs. At a second bound the SE uses the stratified rule. The `evalue` derived `rr`
  carries the prevalence term. A mutation that sends case-control through the shipped retarget
  fails each check.

### Minor

1. **The prevalence vector works, but a deterministic choice is simpler and holds in more
   places.**
   - The rev 5 vector is a seeded draw with the stratum indicators and every reported centred curve
     projected out (plan:357-360). That has four costs:
     - The seed is not named. With `random_state=None` the reported curves change from one refit
       to the next.
     - Orthogonality holds only for the curves projected out. A curve built later outside their
       span, such as a retargeted curve, gets a nonzero cross-term.
     - Each row's curve value gains noise that has nothing to do with that row. The influence plot
       and the influence-outlier diagnostic read it (plan:540, 567).
     - The centred curves have rank at most $n - 2$, so $u$ vanishes when $K \ge n - 2$. With
       $n = 1200$, `centre.py 1198` gives a residual norm of `1.6e-15`, and the plan has no
       refusal for that case.
   - The simpler route takes $u$ as the centred case indicator: $u_i = 1\{Y_i = 1\} - n_1/n$,
     scaled to ddof-1 variance 1. Every stratum-centred curve is orthogonal to every function of
     $Y$, so orthogonality holds by construction for any number of curves and for any curve built
     later. The construction needs no seed and no projection, and it leaves each row's rank within
     its stratum unchanged.
   - It is also the true direction of the error: an error in $\hat q$ moves only the case and
     control weights, which is a function of $Y$. `centre.py` prints
     `indicator cov match 4.3e-19`, and with M1's added mean, `indicator + kept mean: cov 2.2e-19
     score kept True`.
   - $a_{0,j}$ can then be read off each estimate's own uncentred curve:
     $a_{0,j} = \overline{\mathrm{IC}}_{1,j}/\tilde w_1 - \overline{\mathrm{IC}}_{0,j}/\tilde w_0$.
     This gives the ratio's $a_1/\psi_1 - a_0/\psi_0$ on its log curve automatically.
   - Whichever $u$ is kept, state it and its seed (if any) in §3.
2. **The classifier ratio route is not in the `fit_mask` list.**
   - Review 3's M1 remediation named "the classifier ratio route", and the rev 5 table says M1 was
     adopted. Plan:157-160 names "every cross-fit call" and the two density routes only.
   - `PolicySet.evaluate_by_classifier` takes no mask (`interventions/policy.py:4428-4438`). It
     calls `classifier_ratio(..., data.weights, folds, ...)` with no `fit_mask`
     (`policy.py:4573-4580`), although `classifier_ratio` accepts one
     (`learners/density_ratio.py:91`).
   - Its preflight also passes `np.ones(data.n)` to `check_declared_atoms` (`_nuisance.py:2633`).
     Its support warnings read every row's assigned dose (`policy.py:4524-4528`).
   - The MTP ratio routes are admitted (plan:79), but T-A7's added case is the density route only
     (plan:407).
   - Name `evaluate_by_classifier` (with its `classifier_ratio` call and its preflight) among the
     restricted routes, and add the classifier route to T-A7.
3. **No test checks the curve-level route itself.**
   - T-B2 (plan:426-430) checks $\hat V$ in expectation and the sum-of-squares decomposition.
     T-B3 (plan:431-433) checks the derivative and the reported variance against a Monte Carlo.
   - Neither checks what rev 5 added:
     - that the library's variance and `influence_covariance` of the stored curves equal $\hat V$
       and $\hat V + \sigma^2 a_0a_0^\top$ to rounding;
     - that a `contrast()`, a `ratio()` and the band's covariance read the same values.
   - The factor $\sqrt{(n-1)/n}$ is $O(1/n)$, and so is the cross-term of a non-orthogonal $u$.
     Both vanish in an expectation or Monte Carlo check, which is the blind spot CLAUDE.md warns
     about.
   - Add an exact in-sample check, with mutations that drop $\sqrt{(n-1)/n}$ and skip
     orthogonalisation. Each must fail at a floor above rounding.
4. **The estimate rebuild does not re-attach the MOVER components.**
   - Both rebuilds call `make_estimate` "carrying `covariance_rule`, `scale`, `log_psi`, `bounds`
     and `rule_widened` from pass 2, as `embedded` does" (plan:338-341, 346-348).
   - `make_estimate` returns an estimate without `components`. A bounded binary `ate` takes the
     MOVER interval only when its components are attached (`influence.py:1424-1455`). The fit
     attaches them in `_with_arm_components` (`tmle.py:8035, 8518-8562`), and the `embedded`
     pattern re-attaches them explicitly (`tmle.py:8170-8178`).
   - A rebuild that follows the plan's list therefore silently moves `ate` from MOVER to the
     identity interval on every binary-outcome fit of both designs. A rebuild that copied the old
     components instead would read the arms' uncorrected variances.
   - Add `outcome_family`, `inference` and the `with_components` step with the rebuilt arms to
     the carried list. In T-A7 or T-B2, assert `interval_scale == "mover"` on `ate`.

### Nit

1. The placebo refusal text (plan:556) says "the refitted sampling model would bias the weights".
   On the declared-π route no sampling model is refitted, and review 3 found that route
   unaffected.
   - Reword the reason to name the fitted-π routes, or support declared π.
   - Review 3 also asked for a test of this case. Name it: a refusal test of the refute call with
     $A \in V$, since T-A12 covers fit-entry refusals only.
2. Rev 5 is committed on the branch (96c3380d), not on plans `main`. `guide/process.md`
   ("Revising a plan") lands each revision on main before its review starts, so that the pinned
   commit survives a squash merge. Land it before rev 6, or pin rev 6 on main.

## Remediation (plan rev 6)

| finding | plan rev 6 |
| --- | --- |
| M1 centring zeroes the score | §3 Case-control: $c_i = s_{y_i}(\mathrm{IC}_i - \overline{\mathrm{IC}}_{y_i}) + \overline{\mathrm{IC}}$, so the score and `rule_widened` margin are kept; T-B2 checks the reported score equals the uncentred mean. |
| M2 retarget misses case-control | Retarget dispatch keyed on `two_phase` or `case_control`; the case-control branch rebuilds the curves (centring and prevalence component); §6 `truncation_curve` row updated; T-B3 adds the `truncation_curve` check with the shipped-retarget mutation. |
| minor 1 simpler $u$ | Adopted: $u$ is the centred case indicator scaled to ddof-1 variance 1; no seed or projection. |
| minor 2 classifier ratio route | `fit_mask` passed to `classifier_ratio` via `evaluate_by_classifier`; T-A7 runs on that route. |
| minor 3 no exact in-sample test | T-B2 and T-B3 gain exact in-sample identities to 1e-12, with the $\sqrt{(n-1)/n}$ and non-orthogonal-$u$ mutations. |
| minor 4 MOVER components | Rebuilt estimates re-attach rebuilt arms with `with_components` in both parts. |
| nit 1 placebo text | Text says "declared or refitted $\pi$"; T-A12 checks the refusal. |
| nit 2 rev on main | Rev 5 merges with rev 6 in plans PR #992 before review 5. |
