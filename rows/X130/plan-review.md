# X130 plan review (rev 1)

**Verdict: amend then implement.** Plan read at plans main `22ed9b3` (`rows/X130/plan.md` rev 1);
code at cleverly-tmle `69f2ff1e`. Reviewer: Opus plan review, 2026-11-30.

Counts: **3 blockers, 7 majors, 9 minors, 2 nits.**

The scope, the split into four parts, subsampling as the SE check and the choice not to estimate a
rate are sound. The amendments are three. The drift reading is presented as a direct reading of
the remainder, but it is blind to a nuisance that converges to the wrong limit (B1). The
learned-law truth cannot reuse `PlasmodeLaw.means`/`PointTarget` over an external population as
the plan says (B2). The smoothing control tests a mechanism its pipeline does not have (B3).
Scratch scripts cited below are in `/tmp/claude-0/x130-review1/` (`drift_sim.py`,
`c2st_null.py`).

## Verified plan claims

| claim (plan section) | verdict |
| --- | --- |
| `refute.py:851` `_KNOWN_TESTS`, `:866` `_GENERATED_TESTS` | correct |
| `refute.py:2196` `_validate_plasmode_eligibility`; weights text at `:2199` | correct (the text is at 2200-2201) |
| `refute.py:3463` `_run_empirical_refits`, with checkpoint, progress and failures | correct; it also has a `refit_estimator` hook (`:3472`) that drift and swaps can use |
| `refute.py:3896-3931` `_CopyFolds`; `:3925-3930` frozen folds and seeds options | correct |
| `refute.py:3969` "no theorem covers" a refit bootstrap | correct (`:3969-3970`) |
| `refute.py:4211` `_generated_outcome_test`; `:4731` `_subset_record`; `:5686` `refute` | correct |
| "the `refute` default stays 20 at one fraction" | 20 refits correct; **the default fraction is 0.7** (`refute.py:5692`), which conflicts with the "at most 0.5" verdict rule (M5) |
| `_readings.py:166-195` subset reference; `:220-229` statistic; `:269-292` bands 0.20, (0.85, 1.15), (0.88, 0.99); `:330-337` `truth_variance` | correct; `DEFAULT_BAND_REPLICATES = 400` (`_readings.py:38`) |
| `_point_generated.py:22` `PLASMODE_G_BOUNDS`; `:932-945` categorical floor and renormalize; `:992` `means` | correct |
| `PlasmodeLaw.means` and `PointTarget` can be reused over an external population "with weights 1/N" | **wrong**: see B2 |
| `nuisance.py:339-394` Bonferroni slope rule; `:1325-1358` continuous report; `:1391` `_recalibration` | correct; the continuous report already carries an untested `regression_slope` (`:1345`, `:1473`) |
| `_fitting.py:216` `accepts_groups`; `crossfit.py:1135` `resolve_n_folds`; `_planned_refits.py:351` | correct |
| `assessment.py:542` `ASSESSMENT_CAPABILITIES`; `:3602` `DiagnosticsFacade`; `:5772-5831` `include_refits` | correct |
| `_longitudinal_plasmode.py:106` `LongitudinalPlasmodeLaw` | correct |
| [6] sec. 3.1: `N(1/2, 1/(4 n_te))` | correct for **one** train/test split (arXiv v4 p. 3, read here); the plan's 5-fold cross-fit is beyond it (M3) |
| Power: `R >= 106`, power 0.93 at `R = 120` | `R >= 107` (106.5); 0.931 by normal approximation, 0.934 exact chi-square (nit N1) |
| A 0.3 SE bias lowers coverage to 93.8% | it is **93.96%** (nit N1) |
| `P(>= 25 of 30)` is 0.98 at 0.95 and 0.84 at 0.90 | it is **0.997** and **0.927** (m7) |
| Binomial 95% range at 200 around 0.05 is [0.02, 0.09] | [0.02, 0.08]; `P(in [0.02, 0.09]) = 0.985` (fine) |
| `b = 1/2` factor `1/(sqrt 2 - 1) = 2.41` | correct arithmetic; its use as a bound is wrong (B1) |
| Shrunk smoothing keeps mean and covariance | true only for the continuous block marginally, before reflection and atoms (M2) |
| `E[eps | A, W] = 0` exactly | correct (R2: no finding on centring) |

## Findings

### B1 (blocker). The drift reading is blind to inconsistent nuisances, and cell 3 expects it to track bias

Section 1 calls drift "a direct reading of the size of the second-order remainder". Section 2.3
says `Delta(f) = R_2(nf) - R_2(n)` and extrapolates `R_2(n)` with a power law `C m^{-b}`. A
nuisance that converges to a wrong limit has `R_2(m) = R_inf + C m^{-b}` with `R_inf != 0`.
Halving its training data hardly moves it, so `Delta` reads only the part of the remainder that
vanishes and says nothing about the asymptotic bias. The plan states this for the per-nuisance
curves ("a misspecified parametric model settles ... on the wrong function") but not for
`Delta`. Study cell 3 then expects the flag to fire on P-mis (main-terms GLMs for both
nuisances) "at rates the declaration computes from their known biases". Drift does not depend on
bias in that way, so that rate cannot be computed, and the cell fails for the wrong reason.

Evidence: `drift_sim.py` runs a cross-fitted AIPW with main-terms GLM outcome and propensity on a
law with a quadratic and an interaction, `n = 2000`, 150 data sets, 5 share draws each:

```
bias/SE mean = 13.125; coverage = 0.000
Delta(1/2)/SE mean = 0.046 sd = 0.054; Delta(1/4)/SE mean = 0.153
b=1/2 bound 2.41*Delta(1/2)/SE: mean = 0.112; share of reps with bound > 0.3: 0.080
```

The bias is 13 SE and coverage is 0, yet the `b = 1/2` bound is 0.11 SE. The flag would fire on
at most 8% of data sets, and on fewer once its interval must also exclude 0.3 SE. The
"bound" is also not a bound. For `b > 1/2` it overstates `R_2(n)`; for `b < 1/2` (the failing
regime) it understates it, by a factor of 2.2 at `b = 1/4`. It is a point extrapolation at
`b = 1/2`. Two more gaps: with `r = 5` the `t_4` half-width is 1.24 share-draw SDs
(`t_{0.975,4}/sqrt 5`), and the plan computes no power for the flag. And `(P_n - P_0)(D_f - D_1)`
is shared by all share draws, so the Monte Carlo interval is conditional on the data and misses
that term.

Remediation:
- Restate drift as a reading of the **vanishing part** of the remainder, the sensitivity of the
  estimate to nuisance training size. Say in `summary()` and in the docs that drift is blind to
  a nuisance that is consistent for the wrong function, and that the learned plasmode and the
  swaps are the tools for that case.
- Call the `b = 1/2` number an extrapolation, not a bound, and say which side it errs on for
  `b` above and below 1/2.
- Recast cell 3. P-mis is a **negative control that drift must not be read as clearing**: declare
  that drift does not flag it and that the report's wording says why. Add a pipeline whose
  failure is a slow rate (for example kNN or a shallow-tree outcome with an undersmoothed
  propensity, consistent but slow) as the positive control. Its expected flag rate comes from a
  direct simulation of `Delta`, not from its bias.
- Choose `r` from a computed power for the flag at a declared `Delta`, and state that the
  interval is conditional on the data.

### B2 (blocker). The learned-law truth cannot reuse `PlasmodeLaw.means` and `PointTarget` over an external population as stated

Section 2.1 says that over the population of `N` covariate draws, `PlasmodeLaw.means` and
`PointTarget` compute the target "as a finite sum with weights `1/N`". Section 3 says `means`
"accepts an external population and per-point arm means". Both miss what the code reads per
support row:

- **ATT/ATC.** `PlasmodeLaw.means` weights each point by `self.probabilities[:, code]`
  (`_point_generated.py:1031-1034`), the frozen `g` at the **support** rows. On the population
  the weight must be `g~(a | W~_j)` after the overlap knob and the clip. "Weights `1/N`" is wrong
  for these estimands.
- **Natural course, tilts and policies.** The mixture `self.probabilities` (`:1038-1042`) feeds
  `_natural` and `InterventionLaw.density`, and needs the population `g~`.
- **Strata.** `self.strata == target.stratum` (`:1036`) is indexed by support row, so each
  population point needs its source row's stratum.
- **Row-indexed targets.** `PointTarget` arrays have length `n`, not `N`:
  - `InterventionLaw.values` holds a regime evaluated on the fitted rows
    (`RegimeSet.evaluate(declarations, data, ...)`, `refute.py:3305-3307`).
  - `transition` is `(n, K, K)`, built from `frame` at `refute.py:3231-3242`.
  - `ContrastProjection.design` is `spec.design`, the basis at the fitted rows
    (`refute.py:3089-3093`).
  - `Projection.design` and `weights` are `(n, K, p)` (`_point_generated.py:127-150`).

  A dynamic rule or basis of a continuous covariate must be re-evaluated at `W~`. Mapping each
  population point to its source row's values would silently give a different estimand.
- **Ratio targets** read on the log scale (`refute.py:4292-4310`), so the batch-means variance
  must be of `log` truth (delta method), not of the truth.

Remediation:
- Build the population as a `CausalData` of `W~` with the fit's column names and the source
  rows' strata. Rebuild the `PointTarget` on it with the same builder `refute` uses, so regimes,
  policies and bases are evaluated at `W~`.
- Pass population arrays of `g~` (knobbed, clipped) for the weights and the mixture.
- Refuse explicitly, with text, a target whose per-row law cannot be evaluated at a new `W`, such
  as a user-supplied per-row stochastic regime array. Offer `covariates="empirical"`, where the
  existing finite sum is exact.
- Add a nonzero witness for each kind: ATT with a heterogeneous effect and nonuniform `g`, a rule
  of a continuous covariate, a projection on a continuous modifier and a ratio. Each one's
  smoothed truth must match a closed form, with a mutation (source-row lookup) that fails.

### B3 (blocker). The smoothing control uses an in-sample pipeline, which has no folds to leak across, and its fallback reason does not apply to this design

The reason given for smoothing is that duplicates "land in different folds" and flatter a
memorizing learner. The study's control runs `covariates="empirical"` on **P-ins, an in-sample
fit**, which has no folds, so that mechanism cannot act. The control may show no drop for reasons
unrelated to the claim, and the declared red-cell reading would then drop the claim on evidence
that cannot bear on it.

The fallback is also unsound. "Keep only the overlap reason of [2] sec. 2.1" fails because in
this design `A~` is redrawn from the frozen, **clipped** `g~` at every copy (section 2.1, Treatment).
A duplicated point therefore has propensity `g~(W)` inside the clip, not 0 or 1. Athey et al.'s
point is about bootstrapping `(W, A)` jointly. The existing plasmode redraws `A` too
(`_point_generated.py:1078-1082`).

Remediation:
- Run the control on a **cross-fitted** memorizing pipeline (for example a cross-fitted TMLE with
  a random-forest or 1-NN outcome), measured by direct simulation like the others.
- Reword the reason: the empirical law gives a memorizer exact matches (zero bias at about 26% of
  units in a draw of `n` from `n` points) that a continuous law would not.
- Drop the [2] overlap reason, or limit it to the `(W, A)` bootstrap, which this design does not
  use.
- Make the red-cell reading "the docs drop the memorization claim and state no reason to smooth
  beyond realism, which the C2ST reads".

### M1 (major). The truth-variance adjustment inflates coverage, and the cap on `N` makes it material at large `n`

`band_readings` adds `V_T` to the bias interval, which is right because the truth error is one
shift shared by all draws, and leaves the SE ratio alone, which is right because the ratio does
not read the truth. For **coverage** it widens each draw's interval to
`1.96 sqrt(se_r^2 + V_T)` (`_readings.py:399-400`). That measures the coverage of a different,
wider interval and biases the reading upward. It does not account for a shared shift.

With `N = 20n`, `V_T <= var(tau)/(20n) <= SE^2/20` for an ATE, so the inflation is at most
`P(|Z| <= 1.96 sqrt(1.05)) = 0.955`. The cap `N <= 2 000 000` breaks that once `n > 100 000`. At
`n = 10^6`, `V_T/SE^2` can reach 0.5, and coverage reads `P(|Z| <= 2.40) = 0.984`, which makes an
undercovering pipeline look like it passes. ATT, a ratio of means, can have a larger `V_T`.

Remediation:
- Size `N` adaptively: extend the population, in chunks, until `V_T <= 0.01 SE^2`, and refuse
  with text if memory forbids it. Evaluating a frozen learner is cheap next to 400 refits.
- For the learned law, either pass `truth_variance` only to the bias reading, or replace the
  coverage reading by the union of its Clopper-Pearson intervals at `T ± 1.96 sqrt(V_T)`.
- Use the i.i.d. variance of the per-point contributions (or of the ratio's influence terms)
  rather than 20 batch means: the population draws are i.i.d., so batch means only lose degrees
  of freedom (see m3).

### M2 (major). The shrunk smoothing distorts the joint law of discrete and continuous columns, and Scott's `h` oversmooths in high dimension

- The shrink centres at the **global** `xbar`, while a draw keeps its row's discrete cell. So
  `E[X~ | cell c] = xbar + (xbar_c - xbar)/sqrt(1 + h^2)`, not `xbar_c`. The dependence between
  discrete and continuous covariates, which is confounding structure, is attenuated by
  `1/sqrt(1 + h^2)`. The within-cell covariance becomes `(S_c + h^2 Sigma_pooled)/(1 + h^2)`.
- Reflection into the observed range and the unjittered atoms both move the mean and covariance,
  so the claim "keeps the mean and covariance" and unit test 1 (a closed-form truth for linear
  `m~` "within 4 batch-means SEs", with `N >= 200 000`) will fail on any bounded column.
- `h = n^{-1/(d+4)}` is chosen for density estimation. At `d = 20`, `n = 1000`, `h = 0.75`, and
  at `d = 50`, `h = 0.88`, so the jitter is a large share of the covariance. The plan's own
  reason (breaking ties) needs a much smaller `h`, and [2] sec. 2.1 (`sources-local.md` sec. 6)
  warns that kernel methods do poorly in high dimension.

Remediation:
- Shrink within cell about `xbar_c`, pooling only small cells. Call the moment claim marginal and
  pre-reflection.
- Choose `h` for the stated purpose, for example a fixed fraction of the median nearest-neighbour
  distance, or `min(Scott, c)` with `c` declared. Report `h` and the C2ST on `W` alone so the
  user sees the distortion.
- Let unit test 1 use unbounded columns with no atoms, and add a separate test for reflection.

### M3 (major). The C2ST null is extended beyond its reference, and the test has no stated power against the departures that matter

[6] sec. 3.1 derives `N(1/2, 1/(4 n_te))` for one shuffled train/test split (arXiv v4 p. 3,
read here: "split it into the disjoint training and testing subsets ... `n_te t` follows a
Binomial(`n_te`, 1/2)"). With 5-fold cross-fitting, each held-out accuracy depends on labels used
to train the other folds, so the summed terms are not independent Bernoullis. Unstratified folds
also leave class imbalances that bias the accuracy below 1/2. The finding rests on the reference's scope, not on a
measured miscalibration. A null check (`c2st_null.py`: 5-fold HGB, `2n = 400` to `600`, 80 to 150
seeds) did not finish within the 250 to 280 s limit, twice, so no number is reported. The
implementation must measure the null itself.

Power: a classifier must detect, from `n` rows, a difference in `E[Y | A, W]` that moves the
estimator by a fraction of its SE. That is a shift of order `sigma/sqrt(n)` against noise
`sigma`, far below what a two-sample test can see (null SD 0.011 at `n = 1000`, 0.0056 at
`n = 4000`). The C2ST can see a gross departure (smoothing, a wrong noise law), not a departure
that biases the estimate. The plan prints it beside the verdict, which is honest, but it gives no
power and drops RealCause's weak baseline ([3] Table 2), which the source table cites as the way
to show power.

Remediation:
- Use the reference's single stratified split (half train, half test, `n_te = n`), or keep the
  cross-fit and get the null from a label permutation (a fixed, declared number of refits counted
  in `planned_refits`).
- Print the C2ST of a deliberately weak generator (linear Gaussian per arm) beside each real
  generator, as [3] does, so a pass can be read against a test that is known to reject.
- Run a C2ST on `(W_real, A~, Y~)` (real covariates, generated treatment and outcome) to separate
  the smoothing from the outcome and treatment models.
- State in the report that the C2ST cannot see departures at the scale that moves the estimate.
- Strengthen unit test 7: "95 of 100 within 2.5 SD" passes with a variance 30% too large
  (`P(|Z| > 2.5/sqrt 1.3) = 0.028`). Test the null rejection rate at 5% over enough seeds.

### M4 (major). Study cell 1 builds P-ok from the default generators' classes, and the pipelines' true status is not tied to the bands

P-ok's Super Learner holds "splines" and "gradient boosting", the classes of the default `smooth`
and `rough` generators. By [1] (sec. 3.1, after eq. 4), and by the plan's own warning, P-ok is then
nearly correctly specified on both generated laws, so its agreement rate measures that and not the
tool.

"True status" is fixed by direct simulation but not mapped to the band rule. P-ins at true
coverage 0.90 lies inside the (0.88, 0.99) band and its "true status" would be pass. P-mis's bias
at `n = 1000` may sit near the 0.10 SD at which the 400-draw bias interval just fits the band
(half-width `1.96/sqrt(400) = 0.098` SD).

Remediation:
- Give P-ok members that are not the generators' classes (or run both arms, and declare that
  reading).
- Declare true status by the same bands applied to the direct simulation (`R = 2000`), and
  require each pipeline to sit outside (or inside) its band by a declared margin at both `n`,
  retuning L1/L2 until it does.

### M5 (major). The subset ladder's verdict rule conflicts with the default 0.7, and the size cell assumes an exact size the estimator does not have at finite `n`

The verdict reads "the fraction closest to 1 among those at most 0.5", but `refute`'s default
`subset_fraction` is 0.7 (`refute.py:5692`; `docs/user-guide/refutation.md:72`). Either the
default call loses its verdict, contrary to "existing callers see no change", or 0.7 is exempt,
in which case the rule has no reason. The reference is exact for the linear term at **any**
fraction, so the cut at 0.5 needs a stated reason or should go.

Cell 2's size rule, [0.02, 0.09] for P-ok, assumes rejection at exactly 0.05. A valid pipeline
at finite `n` has a small excess variance at `m = n/2` (nuisance fitting and seed noise). Exact
chi-square power at `R = 120`:

```
rho 1.05 -> 0.128;  rho 1.10 -> 0.339;  rho 1.25 -> 0.934;  rho 0.80 -> 0.924
```

(command in "Commands" below). A P-ok with `rho = 1.05` fails the size cell. Cell 2's "real
failure" rule equates the conditional `rho` at `n/2` with `1/(true SE ratio at n)`. That holds
only if the scaled spread is the same at `n/2` and `n` and
`Cov(psi_S, psi_n) = Var(psi_n)`, which the plan does not state.

Remediation:
- Settle one rule for which fraction carries the verdict, consistent with 0.7.
- Measure P-ok's conditional `rho` at each fraction in the direct simulation and declare the
  expected rejection rate from it, not from 0.05. Do the same for P-ins, and state the assumption.

### M6 (major). A known treatment mechanism (and the known-score ATT) is not handled under smoothing

The existing plasmode carries a per-row `KnownMechanism` (`_point_generated.py:1125-1134`), and
`held_weights` reads it for the `known_score` ATT (`:731-745`). Under smoothing, a per-row known
probability attached to a jittered `W~` is no longer `P(A | W~)`. The plan does not say whether
the learned law draws `A` from the known mechanism or from `e`, nor what the refit's
`known_treatment` holds.

Remediation:
- Declare it: with a known mechanism, draw `A` from it per source row and accept only a mechanism
  that is constant or a function of the discrete columns under smoothing.
- Otherwise refuse with text and point to `covariates="empirical"`.
- Refuse a `known_score` ATT/ATC under smoothing for the same reason, and add the refusal to
  section 1.

### M7 (major). Users cannot take the semi-synthetic copy away, though Eric asked for tools that run on one

Eric asked for tools users run "on their own data or on a synthetic or semi-synthetic copy"
(`guide/decisions.md`, X129). The plan's learned law lives only inside
`refute(..., "learned_plasmode")`. A user cannot draw a copy with a known truth and run their own
analysis on it: their own `CoverageStudy`, the `learners()` checks or a second estimator.
X129 sec. 4 item 1 also asks for "an outcome surface `m(a, W)` from a cross-fitted fit **or a
user callable**". The plan accepts a covariate sampler callable but not an outcome-surface
callable.

Remediation:
- Make `LearnedLaw.fit(result)` return a public frozen law with `draw(n, seed) -> CausalData` and
  `truth(estimand)` (with its `V_T`), usable as a `CoverageStudy` generator.
- Accept `Generator(outcome=callable(a, W))`.
- Add a docs example of running `learners()` on a drawn copy.

### m1 (minor). The plan's assessment declarations do not match the declaration system

- `ASSESSMENT_CAPABILITIES` families are point, longitudinal, structural, augmented_trial,
  effect_modification, continuous_survival, **continuous_longitudinal** and dose_response
  (`tests/unit/test_assessment_contract.py:263-292`).
- Section 6 lists "exposure ranking" and "`CausalStudy`", which have no static rows, and lumps
  continuous_longitudinal into "continuous-time survival".
- `test_assessment_contract.py:263` must add `learners` to `expected`, and the plan's test 13
  cites `test_documentation_capability_map.py`, which maps method families to `capabilities.md`
  and is unrelated.
- `tests/unit/_capability_sweep_support.py` `sweep_arguments` (`:3934-3953`) must give `learners`
  cheap arguments. The sweep runs `assess(include_refits=True)` on every kind, and the default
  `learners()` is about 26 refits, so the module's group must stay within `tests/ci-budget.json`.

Remediation: one row per static family, with continuous_longitudinal named. Say how exposure
ranking and `CausalStudy` route (to their candidate or point rows). Name the contract test and
the sweep arguments.

### m2 (minor). Code sites a new test must reach are missing from section 3

- `validation/_refute_checkpoint.py:38-44` `CHECKPOINTED_TESTS` must add `learned_plasmode`. The
  800-refit test and the 240-refit subset ladder need checkpointing, and `subset` is not in the
  list today, so "checkpointing ... come with it" is not automatic.
- `_summary/vocabulary.py:893-1010` needs the test's labels and descriptions.
- `tests/unit/test_refusal_test_names.py:34-46` requires a row in the `validation-methods.md`
  refuter table for every `_KNOWN_TESTS` name.

### m3 (minor). Unit test 1's batch-means check is flaky by construction

"The batch-means SE within 20% of the SE from 50 independent populations": the relative SD of a
19-df SE estimate is about `1/sqrt 38 = 0.16`, and of the 50-population SD about
`1/sqrt 98 = 0.10`. Their ratio has a relative SD of about 0.19, so the test fails about 29% of
seeds (`P(|Z| > 1.05)`). Remediation: use the i.i.d. variance (M1) and test it against many
populations with a computed tolerance.

### m4 (minor). `_TrainingShare` details

- Wrap the **whole** learner (the Super Learner, not its members), so inner folds and the
  meta-learner see only the share.
- Keep row order at share 1 and consume no random draws, so test 9's exact reproduction holds.
- Declare `sample_weight` and `groups` in `fit` and forward `groups` only when
  `accepts_groups(inner)`, since `accepts_groups` inspects the wrapper's own signature
  (`_fitting.py:216-235`).
- Forward `predict_proba`, `classes_` and sklearn tags, and stay cloneable.
- Draw the share by group on a clustered fit, and stratify every class of a categorical target,
  not only a binary one.
- Say what CTMLE's step selection and DR-TMLE's secondary regressions train on under the share.
- Say what a learner-identity check (X129's Donsker marker, the generator-equals-analysis warning)
  sees through the wrapper.

### m5 (minor). Noise pool: ties, the knob and the variance scale

- Define the `k`-nearest pool with a stable tie rule (by `|m_j - mu|`, then row index). Frozen
  means from boosting are piecewise constant, so ties are common. The truth for a bounded outcome
  and the draws must use the same rule.
- Under the effect knob, say which mean indexes arm 1's pool: the pre-knob `m~(1, w)`, so that
  the noise structure comes from the original surface.
- Out-of-fold residuals around the in-sample frozen mean carry the generator's out-of-fold error,
  so `Var(eps)` is about `sigma^2 + E(m^(-k) - m)^2`. That is conservative for the noise but
  flatters the bias reading (lower signal to noise). Print the ratio of generated to real
  `Var(Y | A)` per arm as a realism reading.
- State that `m~` for a binary outcome is the clipped one in the truth too.

### m6 (minor). The outcome calibration slope should copy the propensity's design

Use per-fold intercepts and a cluster-aware sandwich, as `_recalibration` does
(`nuisance.py:1391-1420`), for the WLS slope too. Plain WLS with an HC SE ignores folds and
clusters. Adding outcome models to the Bonferroni family changes the critical value of the
existing propensity findings (`_critical_value(eligible)`, `nuisance.py:330`). Say so in the docs
and release notes, and update any test that pins the propensity's level label.

### m7 (minor). Cell 1's pass probabilities are miscomputed

`P(>= 25 of 30)` is 0.997 at a 0.95 agreement rate and 0.927 at 0.90, not 0.98 and 0.84 (0.711 at
0.85). The reset rule "if the pilot shows 0.90" rests on the wrong number. Recompute it in the
declaration and set the reset threshold from the corrected values.

### m8 (minor). The small-fraction rule at small `n`

`max(200/n, n^{-1/3})` gives 0.40 at `n = 500` (`b = 200`), so the ladder is (0.5, 0.4), two
nearly equal rungs, and neither is in "the theorem's regime". Remediation: run the second rung
only when `b <= n/4` (or a declared ratio), and otherwise say that the data are too small for a
`b/n -> 0` reading. Label a rung "theorem regime" only when `b/n` is small.

### m9 (minor). The docs list is incomplete

Missing from section 7:
- `docs/technical-reference/scope-and-refusals.md`: the new `IMPLEMENTATION_GAP` and
  `INVALID_DECLARATION` refusals, and those of B2 and M6.
- The `validation-methods.md` refuter table row, which a test enforces.
- `docs/api/sensitivity-validation.md` and `docs/api/object-index.rst`: `LearnedLaw`,
  `Generator`, `LearnerAssessment`.
- `docs/api/results-assessment.md`: `DiagnosticsFacade.learners`.
- `docs/user-guide/run-time-and-memory.md`: the refit costs.
- `docs/user-guide/refutation.md:72`: the subset fraction sentence.
- `refutation.md:395-398` and `:516`: the per-family and per-test tables.
- `docs/technical-reference/evidence.md`: the new study's instrument.
- `docs/examples/learner-choice.ipynb`: the natural home of the example.

Run `python -m tests.docs_impact` at handoff as usual.

### N1 (nit). Arithmetic

`R >= 107`, not 106 (`((1.96 + 1.2816)/log 1.25)^2/2 + 1 = 106.5`). A bias of 0.3 SE gives
coverage 93.96%, not 93.8%.

### N2 (nit). Section 6, AdaptiveIPTW

"Supported except drift's targeting reading" is unclear. AdaptiveIPTW has no outcome model, so its
remainder is not a product, and section 2.3's theory does not cover it. Either drop drift for it,
or state its reading.

## Row checks

- **R1.** Truth under the same law: same in intent, but see B2 (ATT/ATC weights, mixtures,
  strata, row-indexed targets), M6 (known mechanism), M1 (the truth variance and coverage), M2
  (reflection and atoms in the closed form) and m5 (binary clip, knob pool). For `truth_variance`:
  right for bias, unused and correctly so for the SE ratio, inflating for coverage (M1).
- **R2.** Centring is exact: the pool is a function of `(A, W)` alone and the residuals are
  frozen, so subtracting the pool mean gives `E[eps | A, W] = 0` exactly. Ties and the variance
  scale are in m5.
- **R3.** Under the rate regime the order argument for cross-fitted TMLE and CV-TMLE holds:
  `(P_n - P_0)(D_f - D_1)` is `O_P(n^{-1/2} ||D_f - D_1||)`, of smaller order than a remainder
  that matters. The reading fails for inconsistent nuisances, and the "bound" and the flag are as
  in B1. Wrapper interactions are in m4.
- **R4.** The hypothesis at 1/2 is stated correctly. The power arithmetic is right to rounding
  (N1). The size assumption and the 0.7 conflict are in M5, the small-`n` rule in m8.
- **R5.** M3.
- **R6.** Against X129 sec. 4:
  - Item 1: M7 (user outcome callable, exportable copy).
  - Item 2: replaced by subsampling, accepted.
  - Item 3: narrowed from `n/16` to `n/4`, and the X129 product-of-exponents flag dropped. The
    plan's reason (successive differences measure settling, not accuracy) is sound. State that
    the narrowing is deliberate. No finding.
  - Item 4: no finding.
  - Item 5: Part A covers the outcome calibration, Part B the density and ratio checks. No
    finding.
  - Item 6: no finding.
  - Item 7: no finding.
- **Check 4 (scope).** Nothing trades statistical quality for study time except the drift `r = 5`
  with no power computed (B1). The 400-draw question is rightly left to the design review.
- **Check 5 (witnesses).** The tests have witnesses for centring, heteroscedasticity, knobs and
  drift. Missing: witnesses for the row-indexed and weighted truths (B2), and a control for the
  wrapper's stratification (m4).

## Open questions

- **Q1.** Settled. No finding.
- **Q2.** 400 draws per generator: agree. It is the bands' calibrated minimum
  (`DEFAULT_BAND_REPLICATES`), and `plan_only` shows the cost.
- **Q3.** Two generators by default: agree, provided the study's P-ok avoids their classes (M4).
- **Q4.** A 0.3 SE drift threshold: not yet answerable. Recast the flag as in B1 first, then set
  the threshold from the slow-rate control's computed power, not from coverage arithmetic.

## Commands

```
# arithmetic (scipy)
cov at bias 0.3 SE: 0.9396274099022602
R needed: 106.51095307217373
120 power normal approx 0.9308999763093613
exact chi2 power R=120 rho 1.25 0.9337 | 1.05 0.1277 | 1.1 0.3389 | 0.8 0.9237
P(>=25/30) at .95: 0.9967  at .90: 0.9268  at .85: 0.7106
binom 200 .05 95% range: 0.02 0.08; P(in [0.02,0.09]) 0.9851
c2st null sd n=1000 0.01118; n=4000 0.00559
small-fraction rule: n=500 -> 0.4 (b=200); 1000 -> 0.2; 4000 -> 0.063 (b=251); 1e6 -> 0.01 (b=10000)
t_4 0.975 = 2.776; half width / sd over 5 draws = 1.242
```

`python -I /tmp/claude-0/x130-review1/drift_sim.py` prints the B1 output above.
`c2st_null.py` (M3) timed out and gave no result.

## Remediation (plan rev 2, 2026-11-30)

Every finding was adopted. Section numbers are those of `plan.md` rev 2.

| finding | outcome | where |
| --- | --- | --- |
| B1 drift | adopted: reframed as the vanishing part of the remainder, blind spot stated, bound becomes an extrapolation, P-mis declared blind, P-slow positive control, adaptive r | drift section, study controls |
| B2 truth | adopted: population CausalData, target rebuilt by refute's builders, population g~ weights and strata; per-row targets refused; witnesses per target kind | truth section, tests |
| B3 control | adopted: cross-fitted 1-NN pipeline (P-mem); reason reworded to exact copies; overlap reason dropped; red-cell reading reworded | covariate law, study |
| M1 | adopted: adaptive N, V_T enters the bias reading only | truth section |
| M2 | adopted: within-cell centring, nearest-neighbour bandwidth | covariate law |
| M3 | adopted: single-split C2ST, weak baseline, three variants, limits stated | realism check |
| M4 | adopted: P-ok from non-generator classes; true status set by the bands with a margin | study |
| M5 | adopted: verdict at the largest rung (0.7); size cell uses measured rho | SE check |
| M6 | adopted: known-mechanism rule plus refusal | generator |
| M7 | adopted: public FrozenLearnedLaw, callable outcome | API |
| m1 to m9, N1, N2 | adopted | folded into the sections they name |
