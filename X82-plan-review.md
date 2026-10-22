# X82 plan review (rev 1)

**Verdict: amend then implement.** The ladder and the per-part structure are sound. Three blockers
must be fixed in the plan before Part A starts: the registry scope, the longitudinal placebo
construction and the "exact" generated-outcome readings.

Counts: 3 blockers, 7 majors, 12 minors, 0 nits.

Reviewer: Opus, adversarial plan review, 2026-10-21. Code read at cleverly-tmle `4b11f391`.
DoWhy read at `2116d5cbace5a057937e03b2efba95c13140cc4c`. Scratch scripts and their output are in
`/tmp/claude-0/x82-review/` (`checks.py` to `checks4.py`, `checks*.out`). Each number below
names its script.

## Verified plan claims

| plan claim | verdict |
| --- | --- |
| placebo rule: `max(3 SE / sqrt(R), 1.5 SE)` (`refute.py:2166-2172`) | correct (`tolerance * std_error / 2` at `:2172`) |
| random common cause: mean shift within 3 SE (`:2204`) | correct |
| subset rule uses `sqrt(1/f)` (`:2224-2232`) | correct: `:2229` is `std_error * np.sqrt(1.0 / subset_fraction - 1.0 + 1.0)` |
| negative control within 3 control SE (`:2268`) | correct |
| `_DEFAULT_PERTURBATION_REPLICATES = 5`, `DEFAULT_OUTCOME_REPLICATES = 100` | correct (`refute.py:97-98`) |
| `RefutationTest.passed: bool`, `RefutationResult.__bool__` | correct (`refute.py:598`, `:754`) |
| `_refute_item` maps any failure to `FAILED`, else `PASSED` (`assessment.py:3395`) | correct (`assessment.py:3394-3401`) |
| SDR "same declarations as LTMLE (`assessment.py:576`)" | correct in substance. `:576` is `assessment_capabilities`, and the SDR branch is `:593-602` |
| inclusion rule fails only at two or fewer draws on one side, about `8e-27` | correct (`validation-methods.md:2124-2128`) |
| subset at `f = 0.7`: 1.20 SE versus 0.65 SE; 3.6 SE versus 2.0 SE | correct arithmetic. `checks.py` also shows that the shipped rule has no power against a halved SE: rejection rate 0.0000 over 2,000 data sets |
| subset reference `SE * sqrt((1/f - 1) n/(n-1))` for a linear statistic | correct and exact: `checks.py`, HT with known g, all C(14,10) subsets: SD 0.496799 = formula 0.496799 |
| independent subsets give uncorrelated deviations, so `(R-1) rho^2 ~ chi2_{R-1}` | correct. They are independent given the data. `checks.py`, DiM, n=2,000, R=20, 2,000 data sets: mean 18.958 (19), variance 37.45 (38), two-sided 5% rejection 0.0485 |
| DoWhy `test_significance` at `causal_refuter.py:182`; subset default 0.8 | correct |
| DoWhy refuter files in section 3.1 | incomplete: `partial_linear_sensitivity_analyzer.py` and `assess_overlap.py` are not mapped (m5) |
| DoWhy "Random Data" placebo = draw at the observed arm shares | wrong: DoWhy draws Bernoulli(0.5), uniform integers or categories, or N(0,1) (`placebo_treatment_refuter.py:100-145`, m4) |
| sweep matrix (section 2.2) | matches `reviews/x82/matrix.json` for the refute column. The four `reconfigured_*` kinds (refit refused, `assessment.py:1302-1305`) are not listed. They are user-modified configurations, so no finding |
| 2,000 trials put the 99% upper limit at about `alpha + 0.013` | approximately correct: two-sided CP 0.0639, one-sided 0.0625 at k=100 (`checks2.py`). But see M1 |
| X46 shows split noise at 0.66 to 0.70 | misread (m3) |
| sections 5.4 and 5.12 rely only on read sources | not quite (m8) |

## Findings

### B1 (blocker). The longitudinal placebo "one permutation of units applied to every node" cannot be built on censored or survival panels

Evidence: `LongitudinalData.treatment` is "`nan` where the unit had already been censored"
(`longitudinal/data.py:393`), and also past an absorbing event (`data.py:2124-2126`). A
whole-trajectory permutation gives an at-risk unit the `nan` treatment of a donor who left
earlier. The permuted panel is then not valid data. Stratifying the permutation by the follow-up
pattern does not repair it. The pattern is a function of the event and censoring process, so
`A'` then depends on `Y` and the null is lost. The 5.1 claim "this holds with censoring and
competing risks" therefore has no construction behind it. Part C would implement it wrongly or
not at all.

Remediation: define the longitudinal placebo law so that a full `T`-node trajectory exists for
every unit and is independent of the data. Then mask it by the observed at-risk pattern. Two
constructions keep the null exact:

- (a) Draw `Ā'` from a declared covariate-free Markov model of the treatment, fitted to the
  observed treatment transitions. This keeps treatment persistence, which matters for the
  positivity of static regimens.
- (b) Permute each node's treatment among the units at risk at that node. This null is also
  exact, but it destroys persistence. The positivity of `always`/`never` then falls to
  `prod_t p_t`, which inflates the placebo SE and moves size.

State the choice, prove the null for it (including competing risks and repeated outcomes), and
add an exact-law witness on a panel with early censoring.

### B2 (blocker). The generated-outcome reports are not exact for SE ratio and coverage once the target's influence curve has a covariate-only part

Evidence: the reports hold `(W, A)` (or `(W, L, A, C)`) fixed and redraw only `Y`. The truth is
then the sample-conditional functional, for example `mean_i f(W_i) + tau*a` (5.5). The fit's
reported SE estimates the unconditional variance, which includes `Var(Qbar(a, W))`. Given the
held covariates, that component is fixed. A correct estimator therefore reads an SE ratio above
1 and over-coverage.

`checks2.py` section 4 shows it. The setting is n=1,000, a level `E[Y^1]` with `Y = W + 0.5A + eps`,
a known-g AIPW and 4,000 outcome draws. It gives a draw SD of 0.0500 against a reported SE of
0.0595, an SE ratio of **1.190**, and coverage of the conditional truth of **0.978**.

The shipped scope (Gaussian, additive `ate`/`att`/`atc`) is exact, because the covariate part
`Qbar1 - Qbar0 - psi` is 0 under a constant additive effect. The following scope is not exact:

- Part E's levels, ratios and binomial outcomes;
- CDE and MSM targets;
- the longitudinal static levels in 5.5;
- the plasmode process of 5.6, which keeps `W`.

The section 4.2 and 5.5/5.6 claim "L2 by construction" is therefore wrong outside the shipped
scope. A verdict could fail a correct estimator, or pass a mis-sized one through over-coverage.

Remediation: per target, either (a) restrict the L2 readings to bias (exact), and compare the
draw SD with the conditional SE, which is the SD of the `Y`-residual part of the fit's influence
curve over `sqrt(n)`, or (b) generate `W` too: plasmode `W` from a declared fitted law, with a
Monte Carlo truth. Add a witness: a stub estimator with a perfect unconditional SE on a level
target must read SE ratio about `sqrt(1 + Var f / sigma^2)`. A mutation control must fail when
the report uses the unconditional SE on a held design.

### B3 (blocker). A family predicate licenses verdicts on fits that the study did not cover

Evidence: section 4.1 item 1 matches a `VerdictEvidence` row on `fitted_method`,
`assessment_family` and the parameter axis. Section 8.2 calibrates each family at one law, one
`n`, and one learner set per configuration (cross-fitted or in-sample). The size of every rule
moves with configuration:

- 5.3 states that fold noise drives the subset upper tail at moderate `n`;
- 5.1 states that an in-sample overfit learner drives placebo rejections;
- the negative control's "family coverage evidence" is coverage on the primary law, not on the
  control law that the user declares.

A user fit at n=200 with an in-sample booster therefore receives `passed`/`failed`, licensed by a
cross-fitted GLM cell at n=2,000. The `test_verdict_evidence.py` check that "every row's family
predicate matches at least one sweep kind" tests liveness, not coverage. The "mutation control"
in item 5 ("a rule that sets `passed=True` without a registry row fails the test") names no
mechanism.

Remediation:

- Add the calibration axes to the predicate: cross-fit or in-sample, inference status, and the
  minimum `n` and effective sample size the study covered, plus the outcome family for the
  negative control.
- Keep the test descriptive outside them, and print the calibrated configuration in the scope
  sentence.
- Make `test_verdict_evidence.py` require that each L2 row's predicate matches the fits that
  the named study cells actually built. Record their configuration in the study artifact.
- Make the enforcement concrete: run `refute` on every sweep kind under an empty registry, and
  assert that every `passed` is `None`.

### M1 (major). The size criterion fails a perfectly calibrated cell too often, and the power cells are not sized

Evidence (`checks2.py`, `checks3.py`): the rule is "99% CP upper limit at most 0.07". At 2,000
trials it passes a cell of true size 0.05 with probability **0.859** (two-sided CP; 0.915
one-sided). That is below the plan's own "at least 0.95" and the brief's 0.90. Under true size
0.055 the probability is 0.525. Part B has at least 18 null cells (3 families x 2 configurations
x 3 rules). All of them pass under perfect calibration with probability 0.859^18, about 0.06
(0.161 at 12 cells, 0.026 at 24). Reaching 0.95 per cell needs about 2,600 trials (0.944 at
2,500, 0.978 at 3,000).

The power floor (99% lower limit at least 0.80) passes a cell of true power 0.85 with
probability 0.479 at 400 trials and 0.851 at 800 trials.

The placebo mutation "refit with the original treatment column" gives `R` identical refits (same
data, same seed, `refute.py:2140-2147`). So `sqrt(R) zbar = sqrt(R) z0`, and its power is
0.661 at `psi/SE = 0` and 0.788 at 1.0. A power of 0.85 needs `|psi|/SE >= 1.47`, and 0.90 needs
1.72. A family law with a small effect cannot show the failure.

Remediation:

- Size each null cell from the computed pass probability, and declare the family-wise reading.
- Compute each power cell's exact-law power in the design test (brief, F1 lesson), and pick
  laws whose effect gives the mutation power.
- Declare the in-sample-overfit cell as reporting, not gating, because its power is unknown.
- Decide whether to add a lower size bound (m11).

### M2 (major). L2 needs a theorem or standard step, and several V cells have none

Evidence: the ladder (section 1) requires "a decision rule whose reference distribution is stated
by a cited theorem or a standard step". Three cells lack one.

- (a) Placebo. A conditional-on-data CLT for a *refitted* estimator under random relabelling is
  not a standard step. Hoeffding's combinatorial CLT and Chung and Romano (2013) cover linear and
  studentized two-sample statistics with fixed scores. Here the nuisances are relearned on every
  permutation. The plan offers no fallback if R1 finds nothing.
- (b) Footnote 1 and table 6 give C-TMLE selector paths `V` on the plug-in SE. That SE has no
  validity theory: `working_mechanism_plugin` in `LINEAR-REMAINDER-AUDIT.md`, and
  `ctmle.py:729-731`.
- (c) `SequentialGComputation` and `SequentialIPW` have an interval only when every regression
  is a GLM (`longitudinal/baselines.py:3-8`; roadmap F35). Table 6 still gives them `V` for
  placebo and subset, and both rules studentize by that SE.

Remediation:

- (a) Write the fallback: the placebo stays L1 unless R1 returns a result or the plan writes the
  derivation. Also consider the SE-free location rule of Q1 below, which needs only conditional
  normality across permutations.
- (b, c) Restrict `V` to fits whose reported SE has validity theory. Elsewhere use the SE-free
  placebo location rule. The subset test then stays descriptive.

### M3 (major). The plan never states the linear-remainder exposure of the intervals it reads

Evidence: `grep -n "linear-remainder\|linear remainder" X82-plan.md` returns nothing. The brief
rule "Check every interval against the linear-remainder pattern" binds every plan that ships or
reads an interval. Four readings here depend on one:

- the negative-control rule (5.7) reads the fit's own interval;
- the E-value and tilt limits read it (5.9, 5.11);
- the DR-TMLE and C-TMLE OVB limits (5.10) read it;
- Part I covers `AdaptiveIPTW`.

The audit records DR-TMLE (all guards, MAR, composite) and `AdaptiveIPTW` as exposed, and states
that no registered DR-TMLE cell can detect the term. A DR-TMLE negative-control `V³` cell would
then rest on coverage evidence that cannot see the bias.

Remediation: add a section that gives each interval-reading cell's exposure, and use H1, H2 or a
known mechanism where the audit requires it. DR-TMLE negative-control and limit readings stay
L1/D except in those cases. Each Part B/G DR-TMLE cell needs one non-H1 law with an estimated
index.

### M4 (major). Scope: known calculations are excluded or missing

The plan omits or wrongly excludes three items that have known calculations.

- **X66 is missing.** "Simulated confounding beyond X47 and X48" (`docs/roadmap.md:1495-1514`)
  lists natural extensions with a zero-strength reproduction witness. Examples are other
  methods (e)-(g), PAR/PAF under DR/C-TMLE (h), and other links and regime classes. Neither
  section 6, section 7's absorb list, section 9 nor Q4 names it. Eric's rule includes them, or
  requires an exclusion with a reason.
- **Learned-rule placebo.** Under `A'` independent of `(W, Y)`, every rule, including a
  relearned one, has the value `E[Y]`. Each learned-rule contrast is therefore exactly null, and
  the X11 objection ("a refit relearns the rule ... a different target", the matrix row
  `learned_rule`) does not apply to the placebo. Only subset, random common cause and the
  generated outcomes need the frozen-rule replay.
- **MSM placebo** (Q6): the null is computable, so a blanket refusal is wrong. The MSM in
  `msm.py:606-700` takes an arbitrary design `phi(a, V)` and weight `h(a, V)`. Under the placebo,
  `Q_a(V) = E[Y | V]` for every `a`. With a product weight `h(a,V) = h1(a) h2(V)` and a tensor
  design with an `a`-intercept, the projection of a function of `V` alone is
  `(P_V Q) ⊗ 1`, so every treatment coefficient is exactly 0. Otherwise the null is
  `beta_null = argmin sum_a E[h(a,V)(E[Y|V] - phi(a,V) beta)^2]`. That is a projection of an
  estimable regression, which makes a two-estimate comparison with a joint influence curve. The
  plan applies the refusal to longitudinal MSMs only, but point MSMs (`TMLE` column) have the
  same structure.

Remediation: add X66 to the scope and the roadmap edit. Add learned-rule contrasts to the placebo
row. Replace the MSM refusal by the exact-zero case plus the computed null, for point and
longitudinal MSMs, with a witness that uses a non-tensor design.

### M5 (major). Generated outcomes for survival, competing risks and repeated outcomes are undefined

Evidence: 5.5 defines only `f(W) + sum_t tau_t A_t + eps`, which is a single end-of-study `Y`.
Table 6 claims `V` for "LTMLE (incl. survival, competing, repeated, MSM)". An absorbing event
process needs a declared hazard. The held `(L, A, C)` history does not exist after a unit's
original event (`nan`, `data.py:386-393`). So "hold the history, regenerate the event" fails for
any unit whose generated event comes later than its original one.

Remediation: generate a survival or competing outcome only through the plasmode process, which
generates the history. Alternatively, restrict the held-history form to a generated event that
can only occur before the original exit, which needs its own exact truth. Mark the cells that
remain undefined `X`.

### M6 (major). The random-common-cause and bootstrap "shift" mixes fold noise into the descriptive statistic

Evidence: the shift is the mean refit minus the *original* estimate (`refute.py:2202-2203`). The
refits use `seed = resolve_assessment_seed(...)`. For the default unseeded fit, that seed is a
fresh draw (`utils/random.py:19-23`; default `random_state=None`, `estimators/base.py:160`). The
original fit's folds therefore differ from the refits' folds, and "shift / SE" measures
fold-split noise as much as sensitivity to the noise column. 5.2 keeps this as the L1 statistic.

Remediation: compute a same-seed baseline refit without the column, and report the shift against
it. Report the seed-only spread beside it. Apply the same to `bootstrap_stability`. Add a witness
on an unseeded cross-fitted fit.

### M7 (major). The longitudinal study budget is likely underestimated by about 10x

Evidence: 8.3 gives 41 fits per trial. With about 2,600 null trials (M1), 6 methods, survival,
competing and repeated variants (about 15 configurations), and 2 fold configurations:

- the null cells alone are about 3.2M fits;
- at the plan's 1 to 20 s per fit, that is about 900 to 18,000 CPU-hours, against the stated 300
  to 900;
- on the 4-vCPU cloud VM, 900 CPU-hours is about 9 days of wall time.

Remediation: count the configurations and compute the budget in the plan now. Move unaffordable
configurations to 8.4 before the declaration, with the consequence "stays descriptive".

### Minor findings

| # | finding | evidence | remediation |
| --- | --- | --- | --- |
| m1 | The 4.3 subset witness "difference in means at a known g ... within float tolerance" is not exact. DiM is a ratio of sums | `checks.py`: DiM exact SD 0.490143 against formula 0.435779; HT with known g 0.496799 = 0.496799 | use the IPW/HT linear statistic with known g for the exact witness |
| m2 | The reference uses `f`, but the code draws `m = max(20, int(f n))` units (`refute.py:2224`) | code | use `m/n` in `rho` |
| m3 | The X46 "0.66 to 0.70" values are the spread of a three-draw median against a single draw on one fixed sample. They do not measure fold noise relative to SE | `method-evidence/repeated-cross-fitted-longitudinal.md:123-130` | cite a fold-seed SD over SE, or drop the number |
| m4 | DoWhy "Random Data" draws Bernoulli(0.5), uniform categories, or N(0,1) for floats, not the observed arm shares. So section 11's "matching implementation" holds for `permute` only. A continuous-treatment draw is undefined, and N(0,1) would break MTP support | `placebo_treatment_refuter.py:100-145` | state the draw law per treatment kind, and label the draw mode as a deliberate departure |
| m5 | `partial_linear_sensitivity_analyzer.py` and `assess_overlap.py` are not mapped in 3.1 | DoWhy file list | add the rows (partial-linear: excluded, no partially linear estimator; overlap: same as OverRule) |
| m6 | (Q4) A pre-treatment control that is (near) a function of the adjustment set gives an estimate of exactly 0. It passes for the wrong reason, because the component vanishes. A control that is in the primary fit's adjustment set gives a guaranteed false alarm, because the control fit loses a measured confounder | analysis | refuse both, with a cross-fitted residual-variance floor for the first. Add a nonzero witness |
| m7 | The future-treatment negative-control exposure: the conclusion is right, but the stated reason conflates the two parts. The causal effect of `A_{t+1}` on `Y_t` *is* 0 by time order. The *association* given `W` is nonzero under feedback. Under a declared no-feedback design (schedule fixed at baseline) the calculation is known, as for a negative-control outcome | 3.2 row | rewrite the reason, and either include it under a declared no-feedback assumption or record the exclusion as a choice |
| m8 | Two claims rely on unread sources: "no general bootstrap-validity theorem covers ..." (5.4, R2 pending) and "the calculation and its estimator are published" (5.12, R4 pending) | sections 5.4, 5.12 | phrase both as pending R2/R4 |
| m9 | Section 9 sends the ATT/ATC E-value to R3, but R3's question does not ask it | sections 9, 10 | add it to R3 (Ding and VanderWeele 2016, the published supplement on effects among the exposed) |
| m10 | A plasmode Monte Carlo truth with `10^6` histories has an SE of `10^-3` SD (`sqrt 2` times that for a contrast). That is comparable to the bias MC SE `SE/sqrt(R)` at n of about 10^4, so the "exact" bias test over-rejects | 5.6 | add the truth's MC variance to the bias test's denominator, or use exact enumeration |
| m11 | The size criterion has no lower bound. A grossly conservative rule passes size | 8.2 | report the lower limit, and declare whether a conservative cell gates |
| m12 | Subset fold noise: the plan accepts upper-tail over-rejection on cross-fitted fits | 5.3 | restrict the original fold labels to the subset (a `SplitPlan` slice) so that the refit does not redraw folds. Then measure what remains |

## Answers to section 13

1. **`zbar` or the coverage share?** Neither alone. `zbar` mixes two defects. A location defect is
   bias on the permuted law. A scale defect is `se*` mis-sized on the permuted law. Its
   reference also needs a valid SE (M2). Use the SE-free location statistic
   `t = mean_r d_r / (sd_r d_r / sqrt R)` against `t_{R-1}`, where `d_r` is `psi*_r - null`, on
   the log scale for ratios. Given the data the `d_r` are i.i.d., so the statistic needs only
   approximate normality across permutations. Report `mean se*_r / sd psi*_r` beside it as a
   descriptive scale check. The coverage share has lower power, as the plan says.
2. **Both tails of `subset`?** Yes, at `alpha/2` each, because the lower tail detects an SE that
   is too large. `checks4.py`: power 0.988 against `rho = 0.5` at R=20. Fix the fold-redraw noise
   at the source (m12) rather than drop a tail.
3. **R = 20?** Keep 20 for the opt-in refit call. At R=5 the placebo detects only a bias of
   1.25 SE or more (80% power), against 0.63 SE at R=20. The subset power against a halved SE
   falls from 0.984 to 0.596, and against a doubled SE from 0.988 to 0.253 (`checks4.py`). The
   study must calibrate at the shipped default.
4. **Pre-treatment control.** The adjustment exclusion is not enough. See m6.
5. **DR-TMLE and C-TMLE OVB under a declared consistent mechanism.** The calculation is known.
   With a consistent full-covariate representer, `nu^2` is consistent. `sigma^2 = E(Y - Qbar)^2`
   is at least the truth under a wrong `Qbar`, so the point bound is conservative. The centre
   needs the fit's *own* DR condition, which is a separate assumption, and the report must name
   both. Ship the point bound as descriptive (`D⁶`, as planned). Make no limit claim, because the
   DR-TMLE influence curve is linear-remainder-exposed (M3). On this basis, including the bound
   is sound.
6. **MSM placebo with modifiers.** The refusal is too broad. See M4. The null is exactly 0 for
   tensor designs with product weights, and otherwise it is a computable projection.

Further answers to the review's checks:

- **5.2: is "descriptive forever" right?** Yes for a verdict on the shift. Its limit is
  degenerate and its law is set by the learner. There is one calibrated option the plan missed.
  Run the exact generated-outcome report on the data with the noise column appended. That
  measures, with an exact reference, whether the irrelevant column degrades bias and coverage.
- **5.9: point-treatment survival E-value.** Sound. `1(T <= t)` is a binary outcome, and the
  declared condition (U confounds treatment and event only; censoring at random given A, W) makes
  the full-data risk ratio identified. State whether competing-risk cumulative incidences are
  included (the same argument applies). The limit needs registered survival risk-ratio coverage.
- **5.5/5.6: dynamic, MTP, stochastic and IPSI need a generated history.** Correct for
  longitudinal policies. A pure noise or `f(W)` outcome (`tau = 0`) still gives an exact null
  for every policy, as table 6's dummy row assumes. Longitudinal static contrasts with
  censoring are exact. Static *levels* fail B2.
- **5.1: the placebo null.** Exact for:
  - MAR outcomes and missing treatment (with permutation among recorded rows, `A'` is
    independent of `(W, Y)` given recorded);
  - CDE;
  - dynamic, MTP, stochastic and incremental contrasts;
  - SNMM blips.

  The null is not exact for MSMs (see M4). Longitudinal panels need B1. The R1 pending item is
  a conditional CLT for a refitted estimator under random relabelling, with
  `sqrt(n) E[psi* | data] -> 0` and the variance ratio going to 1.
