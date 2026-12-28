# X355 independent plan review

**Verdict — Revise before implementation.** The proposed diagnostic detects the motivating failure, but its interpretation as a bound on the effect of outcome-model error is unsupported. There are also routes where it would withhold an interval for the wrong reason.

**Counts — 3 blockers, 5 majors, 1 minor.**

## Findings

### 1. Blocker — The steps do not calculate the policy population

**Plan §2.2, steps 1–3, code items 1–2. Confidence high.**

I reproduced this with a two-visit survival fit, 2,000 patients, a binary baseline covariate \(W\), and no censoring. This is a plausible treatment-selection pattern.

- Half the patients have \(W=1\).
- The probability of initial treatment is .98 for \(W=1\) and .30 otherwise.
- Nobody who was initially untreated starts treatment later.
- The policy randomizes initial treatment equally and subsequently starts 80% of initially untreated patients with \(W=1\).
- The first event probability is .05, independently of treatment and \(W\).

The policy population entering the unsupported history has probability

\[
.5\times.5\times.8\times.95=.19.
\]

Among the actual surviving untreated patients, only 19 of 680 have \(W=1\). Step 1 averages over those patients.

| Route | Prototype \(U\) | Estimate | Plug-in SE | \(B\) | Proposed decision |
|---|---:|---:|---:|---:|---|
| Hazard paths | .189944 | .175089 | .009015 | 8.008 | Withhold |
| Iterated mean | .010615 | .202753 | .009347 | .457 | Show |

Both fits concern the same policy population. The iterated-mean result would retain an interval of (.185049, .221690).

An outcome-model error of .10 restricted to this missing history would shift the target by .019, or **2.03 iterated-mean standard errors**. That error is only about one quarter of the outcome standard deviation.

This example is stronger than the acknowledged covariate-support limitation in §2.6. There are 19 actual holders of the relevant preceding covariate and treatment history. The missing treatment is absent after the treatment history itself.

The same problem affects step-based survival probabilities when survival depends on baseline variables whose distributions differ between the observed and policy populations. Even the hazard calculation multiplies path mass by an observed-holder survival fraction.

**Smallest fix.** Either establish a policy-population calculation that transports the covariate and survival distributions correctly, or describe the existing calculation as an empirical support diagnostic and remove the quantitative bias guarantee. Add this example to T2 and T3. The proposed two-route distinction cannot justify the present guarantee.

### 2. Blocker — The working-model shift can underestimate the error by an arbitrarily large factor

**Plan §2.2, code item 5, `longitudinal/msm.py:312–318,1448`. Confidence high.**

The proposed calculation for a coefficient uses

\[
E_w|\lambda(W)|\;U\sigma.
\]

The relevant first-order shift for a uniform error of magnitude \(\sigma\) on missing histories is bounded instead by

\[
\sigma E_w\{|\lambda(W)|u(W)\},
\]

where \(u(W)\) is the conditional missing-history mass. These are generally different.

Consider a working model comparing the policy effect between two baseline subgroups. A subgroup constituting 10% of patients has a missing-history probability of .10. The other subgroup has none. This is plausible for a treatment introduced selectively among patients with a particular contraindication.

For the coefficient representing the difference between subgroups, the derivative weights of the affected policy cell are \(10\) and \(-1/.9\).

| Quantity | Value |
|---|---:|
| Marginal \(U\) | .01 |
| Mean absolute derivative | 2 |
| Outcome SD | .4 |
| Coefficient SE | .03 |
| Plan's shift | .008 |
| Actual shift under the specified error | .040 |
| Plan's \(B\) | .267 |
| Actual shift in SEs | 1.333 |

The interval stays under the proposed rule. Taking the absolute value before averaging, as T8a requires, still passes this erroneous calculation.

There is a second implementation problem here. The projection's numerator in the shipped code is `weighted_design`, namely \(h\phi\), under every link. The derivative of the inverse link enters the Jacobian. Code item 5's instruction to solve against \(\phi g'\) times the weight is incorrect if \(g'\) denotes an additional link derivative.

**Smallest fix.** Retain missing mass at the resolution at which the derivative varies, multiply before averaging, and use the shipped projection Jacobian and weighted design. If only marginal \(U\) is retained, use a conservative bound based on the largest applicable derivative. Test unequal subgroup sizes and concentrated missingness under identity and logit links.

### 3. Blocker — The fitted-tilt rule contradicts both T5 and the natural-course estimator

**Plan §§2.2, 2.6, code item 4, T5, `ipsi.py:390–448`. Confidence high.**

I fitted the same two-visit treatment design as finding 1, with an uncensored binary end outcome. I used a constant-probability treatment learner. This is a deliberately simple learner, but an intercept-only propensity model and natural-course comparator are ordinary inputs.

The prototype tilts empirical conditional shares. The plan specifies the actual fitted tilted probabilities instead.

| Odds multiplier | Prototype \(U\) | Fitted probability of first level 0 | Fitted probability of second level 1 | Proposed \(U\) |
|---|---:|---:|---:|---:|
| 2 | 0 | .218027 | .499625 | .108932 |
| 1 | 0 | .358000 | .333000 | .119214 |

The treatment history `(0,1)` has no observations.

For multiplier 1, the fit returned

```text
estimate       0.1745
sample mean    0.1745
plug-in SE     0.008488869503810646
```

The proposed rule gives \(B\approx5.33\). It would withhold the interval for the natural course even though the estimate is the empirical outcome mean. In the uncensored natural-course case, the IPSI mechanism term cancels the outcome-model extrapolation.

This also disproves the general statements that a tilt never asks for a missing level, that \(U\) is independent of the learner, and that tilts at every visit give \(U=0\).

**Smallest fix.** Separate known-policy and incremental-intervention support semantics. Do not count smooth fitted probabilities at a tilt as evidence of unsupported outcome-model dependence without deriving the sensitivity of the complete IPSI estimator. Preserve a test for a tilt followed by a known policy or fixed intervention, and add the natural-course cancellation test above. Revisit the all-tilt studies before accepting §5.

### 4. Major — The cutoff is a sensitivity convention, and its stated coverage guarantee is too strong

**Plan §§2.1–2.2, especially lines 64–66 and 121–133. Confidence high.**

The normal calculation itself checks out:

\[
P(|Z+b|\le1.96)=\Phi(1.96-b)-\Phi(-1.96-b).
\]

| Fixed standardized bias | Coverage |
|---:|---:|
| .5 | .920908 |
| 1 | .829934 |

However, this calculation requires a fixed standardized bias, a correctly standardized normal error, and no selection effect from deciding whether to show the interval. The proposed decision uses the fitted risk and estimated SE from the same sample. The calculation provides no general conditional coverage guarantee among the intervals retained.

There are two additional issues.

- A missing history has no residual observations there, but changing predictions there can change earlier regressions, targeting, the distribution of the influence curve, and its SE. Absence of the final residual alone does not establish SE invariance.
- \(U\delta\) is a useful decomposition of a specified target perturbation when the policy mass is correct and the remaining outcome law is held fixed. It is not generally the bias of an arbitrary fitted estimator. Finding 1 supplies an actual counterexample to the claimed bound using the proposed \(U\).

The choice of .5 is defensible as a sensitivity convention. The evidence does not establish its optimality or a .92 coverage floor for retained fits.

**Smallest fix.** State the normal calculation with its assumptions, label .5 as a chosen tolerance, and distinguish an assumed perturbation from an estimated bias. Remove the unconditional and conditional guarantees unless independently established.

### 5. Major — Gradient propagation is local, and the ratio and nonlinear routes need stronger tests

**Plan §2.2, code item 5, T8a, `inference/results.py:1923–2033`. Confidence high.**

The absolute-gradient sum is sound for linear contrasts when the component shifts are valid bounds. For nonlinear functions it is a first-order approximation.

For example, consider a plausible rare-event comparison with numerator risk .04, numerator shift .0098, and log-ratio SE .5. Assume negligible uncertainty and no missing histories in the denominator.

| Calculation | Result |
|---|---:|
| First-order log shift | .2450 |
| First-order \(B\) | .4900 |
| Exact downward log shift, \(-\log(1-.0098/.04)\) | .2810 |
| Exact shift in SEs | .5621 |

The proposed rule shows the interval. The stated perturbation can move it beyond the cutoff.

The shipped ratio API also has four combinations of `kind` and `view`. The required absolute derivatives with respect to a risk \(p\) are:

| Route | Absolute derivative |
|---|---:|
| Risk ratio | \(1/p\) |
| Survival ratio | \(1/(1-p)\) |
| Risk odds ratio | \(1/[p(1-p)]\) |
| Survival odds ratio | \(1/[p(1-p)]\) |

Using the existing variance machinery should recover these derivatives, but T8a exercises only a generic ratio. A hard-coded \(1/p\) implementation could pass.

For arbitrary smooth contrasts, a vanishing first derivative can also hide a nonzero finite perturbation. The problem is intrinsic to the claimed guarantee.

**Smallest fix.** Specify first-order sensitivity explicitly, or evaluate the finite perturbation endpoints for monotone ratios, handling boundaries where the log is undefined. Test all four ratio routes, a nonlinear contrast, and a cancellation of shared component means. Keep the linear contrast calculation.

### 6. Major — The cost tables do not measure the cost of the proposed rule

**Plan §2.2, `probes/cost3.py:1–21`, `sound.py:28–42`, `harm3.py:5–15`, `results.md`. Confidence high.**

The first table uses

\[
\widehat{\mathrm{SE}}_{\rm proxy}
=\sigma\sqrt{\overline{W_T^2}/n}.
\]

This is not the survival influence-curve SE, even for the probe's simple constant-hazard law. It replaces a sum of visit-specific residual contributions by a terminal weight moment.

I checked individual seed-0 draws of the supplied law against a population calculation for that law. The latter integrates the squared sequential weights over the normal baseline variable, with separate event residuals at each visit.

| Visits | \(n\) | Treatment parameters | Policy | Probe \(B\) | Population-variance benchmark \(B\) |
|---:|---:|---|---|---:|---:|
| 6 | 200 | `(0,.5,0)` | .5 | 1.523 | 1.493 |
| 6 | 200 | `(-1,.5,2)` | .9 | .835 | .219 |
| 5 | 200 | `(-1.5,1,3)` | .5 | 2.642 | .123 |

The last two are deliberately demanding policies from the plan's own grid. Under poor overlap, the empirical squared weight moment is particularly unstable. The population benchmark is a diagnostic comparison, not a claim that a particular finite-sample fitted SE must equal it.

The fitted cost table has separate discrepancies:

- `results.md` says its \(B\) was obtained with \(\sigma=.5\). The plan uses the fitted risk SD. At risk .20 the substitute inflates \(B\) by 25%.
- `sound.py` and `soundeven.py` calculate symmetric plug-in intervals even for withheld results. They identify withholding by `inference != "influence_curve"` instead of checking whether the status actually supplies inference.
- `harm3.py` also scores symmetric intervals. The shipped risk intervals can be transformed. The independent fit in finding 1 has a reported interval of (.185049, .221690), whereas its symmetric Wald interval is approximately (.184433, .221073).

Consequently, the assertions about how many intervals would newly disappear and whether those exact intervals would have covered are insufficiently established.

**Smallest fix.** Label the first table as a proxy screen. For the fitted tables, save the actual \(U,\hat\psi,\mathrm{SE}\), status, `supplies_inference`, and reported limits for each draw. Count actual newly withheld intervals and score their actual old limits. Include the .9 policy among fitted examples, since it can be the worst case in the proxy grid.

### 7. Major — The registered-study count cannot support the proposed stopping decision

**Plan §§2a, 5 and 8, `probes/horizon.py`, `horizon32.py`, `clusters.py`, `rows.py`. Confidence high.**

There are four distinct gaps.

**The long-horizon maxima are extrapolations.** `horizon32.py` fits only the first \(M\) draws. The recorded command has \(N=40,M=3\). It multiplies all 40 values of \(U\sqrt n\) by the median fitted conversion factor of those three. Therefore the quoted maxima are not the maxima of 40 fitted \(B\)'s.

Moreover, the script calls `C.fit` with its defaults. `tests/studies/long_horizon_common.py:469–486` defaults to one fold and default learners. The registered property route in `long_horizon_properties.py:596–618` selects the actual estimator, learners, fold count and mechanism settings. This is consequential for a cell specifically testing cross-fitting and overfitting.

**The few-cluster screen is not an upper bound.** A clustered variance need not exceed its independent-row counterpart, and a contrast's SE can be much smaller than either mean's. For example, with \(n=1,000,\ U=.005,\ \sigma=.4\), the screen gives .158. A contrast with SE .002 gives \(B=1\). This is exactly the type of correlated contrast the plan recognizes in §2.2.

The supplied `clusters.py` also covers only `k3_l3`, unequal clusters, one estimator/mechanism combination, and cluster counts 10, 14, 16, 20, 30 and 39. It does not reproduce the four- and six-cluster figures as supplied.

**The study inventory is incomplete.** In addition to the plan's declared outstanding work, the following concrete routes need disposition:

| Source under `tests/studies` | Relevant route |
|---|---|
| `canonical_hazard_time_varying.py:102–108` | Three-arm categorical modified policies |
| `canonical_ipsi_repeated.py:111–118,329` | Repeated-outcome incremental policies |
| `canonical_categorical_incremental.py` and `categorical_incremental_common.py:240–275` | Longitudinal multilevel IPSI |
| `inverse_weight_calibration_longitudinal.py:598` | Incremental-intervention fits |
| `_learner_assessment_longitudinal_laws.py:664–682` | IPSI through the study API |
| `refuter_calibration_longitudinal.py:534–536` | IPSI, including natural course |

Searching `POLICY_TYPES` alone misses `Incremental`, which is outside that tuple. Finding 3 makes an automatic exemption for these routes unsafe. The categorical hazard study is distinct from `canonical_hazard_time_varying_multinode`.

**The stopping criterion changes within the plan.** Section 2a says loss of a licensed interval ends the row. Section 5 allows losses if no verdict or floor could change. Those decisions differ even for one lost licensed interval well inside a study's coverage margin.

Examining all registered seeds only where the small preliminary sample had \(U>0\) can also miss rare losses. For example, a true per-draw loss probability of 1% has a 94.1% chance of producing zero losses in six draws.

**Smallest fix.** Make the first deliverable a complete manifest of study, registered cell, estimator, policy, seed and estimand. Give each a justified exemption or evaluate its actual decision. Compute derived quantities under the registered configuration. Record warning-sensitive verdicts separately. Choose one stopping criterion before counting, including a worked passing and failing gate. Until then, the claimed absence of a stopping result is unknown.

### 8. Major — Some routes have incorrect or missing semantics

**Plan §§1, 2a, 3–4. Confidence high for IPW and Riesz, medium for the replay implications.**

**Sequential IPW.** The new reason tells users the estimate depends on an outcome model in the empty histories. `longitudinal/estimator.py:13980–14001` and `baselines.py:603–709` specify a weighted-outcome estimator. There is no such outcome model.

For a simple Horvitz–Thompson example, let 20% of policy mass be unsupported, with outcome mean .5 on supported and unsupported histories. The supported contribution is .4 against a target of .5, despite identical outcome means. A Hájek estimator normalizes differently and can return .5 in the same example. The claimed error mechanism does not describe either generally.

**RieszLTMLE.** Section 2a treats this route as refusing known policies. I tried the direct estimator with the two-visit binary outcome panel, two folds, and both the direct and analytic representers. Both reached fitting and raised:

```text
KeyError: 1.0
riesz/longitudinal.py:679
longitudinal/sequential.py:5690
longitudinal/sequential.py:5071
```

This is an existing failure, not a regression introduced by the proposed change. It disproves the assumption that the route has an established policy refusal. T9 does not actually list the promised refusal checks.

**Data-dependent policies and mixed nodes.** `estimator.py:8533–8549` resolves tuned plans separately for different repeated draws. `regimen.py:1667–1693` resolves fitted policies by fold. A single preflight \(U\) requires an explicit proof that the categorical assignments entering the calculation cannot change across those draws, or a per-draw calculation. The plan also skips mixed nodes for history construction but only explicitly skips continuous nodes and tilts in the warning implementation. The mixed classifier route stores a zero-column probability matrix, while the mixed density route stores categorical-cell probabilities (`sequential.py:1920–1980`). Neither can automatically be treated as an ordinary categorical policy probability matrix.

**Smallest fix.** Give IPW an estimator-appropriate support reason. Add actual preflight refusal tests for the purportedly excluded estimators, including direct Riesz calls. Explicitly classify fitted policies, fold-average plans, mixed density nodes and mixed classifier nodes in the implementation and test matrix. Use per-draw support where assignments change.

### 9. Minor — The warning threshold and its probe are described inconsistently

**Plan §2.4, code item 8, `sequential.py:917–949`, `probes/warnb.py`. Confidence high.**

The shipped threshold reads the selected lower bound and Kish effective sample size. The .01 lower limit belongs to the automatic case. An explicit bound can differ.

At \(n=2,000\), the automatic term is approximately .0147. At an explicit lower bound of .05, a treatment probability of .03 is below the actual threshold. It is above both the plan's stated automatic threshold and `warnb.py`'s hard-coded .01.

The probe also uses a reconstructed risk mask instead of the shipped warning's exact risk rows.

**Smallest fix.** Call `at_risk_lower` and `at_risk_threshold` directly, use the actual risk mask, document the explicit-bound case, and add unequal-weight and explicit-bound tests to T10.

## What I checked and found sound

| Check | Result |
|---|---|
| Independent feasibility calculation | **No finding.** The motivating late-start case is detectable. |
| Stopping at the first unsupported prefix | **No finding** for the ordinary late-start calculation. |
| Normal fixed-bias arithmetic | **No finding.** The reported .92 and .83 figures are correct under the stated mathematical assumptions. |
| Linear contrast propagation | **No finding** for the absolute-gradient sum given valid component bounds. It is conservative when shared errors cancel. |
| Scope of the existing categorical support check | **No finding.** Node-level presence does not establish presence after every history. |
| Event timing in the masks | **No finding.** `following(k)` includes events at \(k\), while the next risk set excludes them. |
| Keeping point estimates and influence curves | **No finding** in the before/after prototype check below. |
| Existing separable, collaborative and drift restrictions | **No finding** in the declarations inspected. |
| Whole-sample diagnostic alongside the existing training-complement check | **No finding** as a design choice. It does not establish fold-specific coverage. |

### Independent feasibility and bitwise check

I used seed 1, the three-visit late-start law, 2,000 observations, and the actual hazard fit. I calculated the missing prefixes directly, without using the prototype's history coding.

The three first-missing prefixes have policy masses .15, .105 and .03 before survival weighting.

| Late-start probability in the data | Hand \(U\) | Prototype \(U\) | Estimate | Plug-in SE | \(B\) |
|---:|---:|---:|---:|---:|---:|
| 0 | .23702459559296307 | .2370245955929614 | .22940076590774305 | .008584683058160032 | 11.6086 |
| .15 | 0 | 0 | .2817861496063796 | .011251109307100486 | 0 |

For each fit, I ran the library before importing the prototype and again after importing its logging hook.

```text
                       missing case    overlap case
psi bytes                  equal          equal
plugin_std_error bytes     equal          equal
influence_curve bytes      equal          equal
ci bytes                   equal          equal
```

The positive-overlap case supplies the requested unchanged-fit comparison. The missing case confirms that computing the diagnostic itself need not alter numerical estimation. The prototype does not implement the proposed status.

## What I could not check

- There is no final implementation of the new status, gradient records, warning or inference propagation. I could not verify their actual behavior through serialization, jackknife, replay, bootstrap, bands, repeated fits or working-model composition.
- I did not run suites, studies or the supplied simulation grids. The registered margins, floor movements and reported simulation frequencies remain independently unverified.
- Some supplied probes depend on `policy_arm.py`, `dropped.py` or other material outside the permitted plan files. I did not access those dependencies.
- The sandbox had Python 3.12.14 and scikit-learn 1.8.0. The probe report describes Python 3.13. The numerical checks above are from this run.
- I read only the prescribed portion of the plan. I did not read sections 10–12 or any other review or progress file.

## Commits reviewed

| Repository | Commit |
|---|---|
| `cleverly-tmle` | `e5b8b2c150a38a60751e254287242d42d00a8319` |
| `cleverly-beta-plans` | `d728d8137bacf0df30f0f4dd3032e9bd73730388` |

## Reproduction record

### Tools and commands

One persistent Bash shell, accessed through shell execution and its existing session's standard input. Commands below are in short form, grouping repeated source searches and excerpts. No app, connector, browser, `gh`, secondary shell session or delegated agent was used. No push or posting occurred.

```bash
HISTFILE=/dev/null bash --norc --noprofile -i
stty -echo
export HOME=/dev/shm TMPDIR=/dev/shm PYTHONDONTWRITEBYTECODE=1
export GIT_TERMINAL_PROMPT=0 GIT_PAGER=cat
cd /dev/shm
git clone -q --filter=blob:none --no-checkout \
  https://github.com/esbraun/cleverly-tmle.git tmle
cd tmle
git fetch -q origin main
git sparse-checkout init --no-cone
printf '/*\n!/tests/canonical/*/\n' > .git/info/sparse-checkout
git checkout -q e5b8b2c150a38a60751e254287242d42d00a8319

cd /dev/shm
git clone -q --filter=blob:none --no-checkout \
  https://github.com/esbraun/cleverly-beta-plans.git plans
cd plans
git checkout -q d728d8137bacf0df30f0f4dd3032e9bd73730388 \
  -- rows/X355/scope.md rows/X355/probes
git show d728d8137bacf0df30f0f4dd3032e9bd73730388:rows/X355/plan.md |
  sed '/^## 10\. /,$d' > rows/X355/plan.md
cd rows/X355

df -h /dev/shm
python -V
which rg
git -C /dev/shm/tmle rev-parse HEAD
wc -l plan.md scope.md probes/*
grep -n '^#' plan.md
cat scope.md
nl -ba plan.md | sed -n '22,178p'
sed -n '179,348p' plan.md
head -5 plan.md
tail -3 plan.md

export R=/dev/shm/tmle P=$PWD/probes
export PYTHONPATH=$R/src:$R:$P
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -c 'import numpy,scipy,pandas,sklearn'
python -c 'import sklearn; print(sklearn.__version__)'
python -m pip --version
ls "$R"
grep -A20 '^dependencies' "$R/pyproject.toml"
python -c 'import late2'
export PYTHONPATH=/dev/shm/deps:$PYTHONPATH
python -m pip install -q --no-deps --target /dev/shm/deps narwhals
python -c 'import late2'
python -m pip install -q --no-deps --target /dev/shm/deps cloudpickle
python -c 'import late2'

cat "$P"/{proto2,late,late2,cost3,benign,count,derived,sound}.py
cat "$P"/{horizon,horizon32,clusters,tilt,tilt2,harm3,rows}.py
cat "$P"/{warnb,held2,t2}.py "$P/results.md"
head -15 "$P/soundeven.py"
tail -15 "$P/soundeven.py"
rg -n 'def |B=' "$P/doses.py"

cd "$R"
git rev-parse HEAD
```

Source inspection used `cd`, `ls`, `rg -n`, `rg -l`, `grep`, `sort`, `head`, `tail`, `sed -n` and `cat`. The following is the grouped equivalent of the source-selection commands, including the routes and study files inspected.

```bash
cd "$R"
rg -l 'Stochastic\(|JointPolicy\(|RiskRatioTilt\(|Incremental\(|Shift\(' \
  tests/studies | sort
rg -l 'FittedPolicy\(|ModifiedPolicy\(|Scale\(|Piecewise\(' tests/studies

cd "$R/src/cleverly/longitudinal"
ls
rg -n 'policy|tilt|following|carry|fitted|tuned|has_policy|mtp' regimen.py
rg -n 'policy|threshold|treatment_observed|RegimenFit' sequential.py
rg -n 'slot|path|q=' hazard.py
rg -n 'projection|weighted_design|link' msm.py
rg -n 'tilt|policy|def ' ipsi.py
rg -n 'policy|ipw|psi' baselines.py
rg -n 'policy|tilt|stochastic|regimens' \
  blip.py structural.py collaborative.py drift.py \
  learned.py separable.py frequency.py
rg -n 'at_risk|following|regimen_masks' data.py
rg -n 'class |fits:|ratio|contrast|rmst|isotonic|policy|tuned|repeat|replay' \
  estimator.py
rg -n 'stack|ratio|contrast|transform|functional|median' \
  ../inference/{results,influence,multiplier}.py
rg -n 'policy|stochastic|regimen|static|tilt' ../riesz/longitudinal.py
rg -n 'has_policy|known stochastic|Stochastic|class RieszLTMLE' ../riesz
rg -n 'POLICY_TYPES|FittedPolicy|categorical' ../interventions/policy.py

sed -n '871,952p;1090,1162p;1225,1248p;1865,1890p;1905,1990p' sequential.py
sed -n '1000,1048p;1180,1255p;1362,1475p;1663,1697p;1935,1958p' regimen.py
sed -n '2635,2715p' hazard.py
sed -n '303,342p;1410,1475p' msm.py
sed -n '390,448p' ipsi.py
sed -n '4935,4966p' data.py
sed -n '2964,2990p;4974,5012p;8528,8558p;9170,9235p;13980,14020p' estimator.py
sed -n '1441,1535p;1960,2050p' ../inference/results.py
sed -n '786,851p;1085,1138p' ../riesz/longitudinal.py
sed -n '999,1020p' ../interventions/policy.py

cd "$R/tests/studies"
rg -n 'Incremental|Stochastic|IPSI|LTMLE|DynamicRegimen|ModifiedPolicy|Shift|Scale|Piecewise|FittedPolicy' \
  canonical_{ipsi_repeated,categorical_incremental,known_mechanism,stochastic_regimes,stratified_incremental_msm,mtp_tuning,mtp_tuning_extensions,hazard_time_varying,sequential_baselines}.py \
  categorical_incremental_common.py _learner_assessment_longitudinal_laws.py \
  refuter_calibration_{longitudinal,band}.py \
  inverse_weight_calibration_longitudinal.py \
  _learned_rule_contrast_comparators_law.py learned_rule_contrast_comparators.py \
  riesz_study_tools.py
rg -n 'fit|n_folds|mixlast|crossfit_overfitting|calibration|draw' \
  long_horizon_{common,properties}.py
rg -n 'warning|miss|floor|cover|fail' few_cluster_longitudinal_designs.py
sed -n '469,506p' long_horizon_common.py
sed -n '565,631p' long_horizon_properties.py
sed -n '568,607p;1498,1530p' few_cluster_longitudinal_designs.py
sed -n '76,125p' canonical_hazard_time_varying.py
sed -n '93,135p' canonical_sequential_baselines.py
head -25 canonical_stratified_incremental_msm.py
history | wc -l
```

The independent scripts were written with shell heredocs and short `sed` variants under `/dev/shm`. Execution commands were:

```bash
cd "$R"
python /dev/shm/a.py
python /dev/shm/b.py
python /dev/shm/c.py
sed 's/Incremental(2.)/Incremental(1.)/; ...' /dev/shm/c.py | python
python /dev/shm/d.py
sed '...replace parameter list with second pair...' /dev/shm/d.py | python
python /dev/shm/e.py
sed '...use AnalyticRepresenter and print traceback...' /dev/shm/e.py | python
sed '...print direct-representer traceback...' /dev/shm/e.py | python
sed 's/except Exception.*/except Exception: raise/' /dev/shm/e.py |
  python 2>&1 | tail -18
```

### Independent probe scripts, short form

**A. Hand calculation and bitwise comparison**

```python
from late2 import *

def run(st):
    r = fitc(draw_c(2000, 1, st), mk(*P), "hazard",
             simultaneous=False)
    return r.estimates["risk_regimen[late @ t=3]"]

before = [run(0), run(.15)]
import proto2 as z

for st, old in zip((0, .15), before):
    d = draw_c(2000, 1, st)
    u = 0
    for h, mass in [("01", .15), ("001", .105), ("101", .03)]:
        f = np.ones(len(d), bool)
        s = 1
        for i, a in enumerate(h, 1):
            f &= (d[f"A{i}"] == int(a)) & (d[f"C{i}"] == 1)
            if i < len(h):
                s *= 1 - d.loc[f, f"Y{i}"].mean()
        if not f.any():
            u += mass*s
    new = run(st)
    print(st, u, z.LOG[-1], new.psi, new.plugin_std_error, new.ci,
          u*np.sqrt(new.psi*(1-new.psi))/new.plugin_std_error)
    for k in ("psi", "plugin_std_error", "influence_curve", "ci"):
        print(k, np.asarray(getattr(old, k)).tobytes() ==
                 np.asarray(getattr(new, k)).tobytes())
```

**B. Policy-population counterexample and fitted tilts**

The shared data-generation and fit setup for B, C and E follows.

```python
from late import *
from cleverly.interventions import Incremental
from cleverly.longitudinal import IPSI
import proto2 as z

g = np.random.default_rng(91)
n = 2000
w = np.arange(n) % 2
a = (g.random(n) < np.where(w, .98, .3)).astype(int)
b = a*g.integers(0, 2, n)
y = g.binomial(1, .05, n)
v = g.binomial(1, .18, n)
d = pd.DataFrame(dict(W=w, A1=a, A2=np.where(y, np.nan, b),
                      Y1=y, Y2=np.maximum(y, v)))

def q(h):
    p = np.where(np.asarray(h["A1"]) == 0,
                 .8*np.asarray(h["W"]), .5)
    return np.c_[1-p, p]

reg = DynamicRegimen("x", (
    mk(.5, .3, .8).plan[0],
    Stochastic(q, "b", density_kind="known")))
print(pd.crosstab(w[(a+y)==0], b[(a+y)==0]))
print(.5*.8*.5*.95)
```

```python
for mode in ("iter", "hazard"):
    z.MODE = mode
    o = dict(outcome_learner=lr(), treatment_learner=lr(),
             n_folds=1, random_state=0, simultaneous=False)
    if mode == "hazard":
        o.update(survival_model="hazard", targeting="iterative")
    else:
        o.update(pseudo_learner=LinearRegression())
    r = LTMLE({"x": reg}, horizons=[2], **o).fit(
        d, outcome=["Y1", "Y2"], treatment=["A1", "A2"],
        baseline=["W"])
    e = next(iter(r.estimates.values()))
    print(mode, z.LOG[-1], e.psi, e.plugin_std_error, e.ci,
          z.LOG[-1][1]*np.sqrt(e.psi*(1-e.psi))/e.plugin_std_error)
```

I also checked fitted logistic probabilities for the missing second arm.

```python
print(lr().fit(np.c_[w, a], b).predict_proba([[0, 0], [1, 0]]))
```

They were approximately \(3.26\times10^{-5}\) and \(3.45\times10^{-5}\), both positive despite zero observed holders.

**C. All-tilt and natural-course check**

Using B's data setup, I ran the following in fresh Python processes for multipliers 2 and 1. The initial exploratory fit also used `lr()` as the treatment learner.

```python
from sklearn.dummy import DummyClassifier

z.MODE = "tilt"
d["A2"], d["Y"] = b, v
for delta in (2., 1.):
    r = IPSI([Incremental(delta)],
             outcome_learner=lr(),
             treatment_learner=DummyClassifier(),
             pseudo_learner=LinearRegression(),
             n_folds=1, random_state=0, simultaneous=False).fit(
        d, outcome="Y", treatment=["A1", "A2"],
        baseline=["W"], time_varying=[[], []])
    e = next(iter(r.estimates.values()))
    f = next(iter(r.repeats[0].fits.values()))
    print(e.psi, v.mean(), e.plugin_std_error, z.LOG[-1])
    print([p[0] for p in f.policy],
          f.policy[0][0, 0]*f.policy[1][0, 1])
```

**D. Individual cost-law draws and survival variance benchmark**

```python
from cost3 import *
from scipy.stats import norm

x, wt = np.polynomial.hermite_e.hermegauss(60)
wt /= wt.sum()

cases = [
    (4, 200, (-1, .5, 2), (.9, 0)),
    (6, 200, (0, .5, 0), (.5, 0)),
    (3, 200, (-1.5, 1, 3), (.5, 0)),
    (5, 200, (-1.5, 1, 3), (.5, 0)),
    (6, 200, (-1, .5, 2), (.9, 0)),
]

for T, n, gl, ql in cases:
    D, proxy = sim((T, n, gl, ql, 0))[-2:]
    M = [np.ones_like(x), np.zeros_like(x)]
    V = 0.
    for k in range(T):
        G = [ex(gl[0]+gl[1]*x+gl[2]*(i-.5)) for i in range(2)]
        M = [sum(M[i]*(ql[0] if j else 1-ql[0])**2 /
                 (G[i] if j else 1-G[i])/.97
                 for i in range(2)) for j in range(2)]
        V += (wt @ sum(M))*.95**k*.05*.95*.95**(2*(T-k-1))
    sigma = np.sqrt(.95**T*(1-.95**T))
    print(T, D, proxy, D*sigma/np.sqrt(V), np.sqrt(V/n))

print([norm.cdf(1.96-b)-norm.cdf(-1.96-b) for b in (.5, 1)])
```

Here `sim` is the supplied single-draw function. Its study driver was not run. The benchmark uses the constant .05 event hazard and .97 retention probability of that function, with the stated constant policies.

**E. Direct Riesz policy route**

Using B's common setup:

```python
from cleverly.riesz.longitudinal import (
    RieszLTMLE, AnalyticRepresenter
)

d["A2"], d["Y"] = b, v
for p in (reg, DynamicRegimen("x", mk(.5, .3, .8).plan[:2])):
    for extra in ({}, {"representer": AnalyticRepresenter()}):
        try:
            r = RieszLTMLE(
                {"x": p}, n_folds=2, random_state=0,
                simultaneous=False, outcome_learner=lr(),
                pseudo_learner=LinearRegression(),
                treatment_learner=lr(), **extra
            ).fit(d, outcome="Y", treatment=["A1", "A2"],
                  baseline=["W"], time_varying=[[], []])
        except Exception as err:
            print(type(err), str(err)[:300])
```

I repeated the failing calls with traceback printing to locate the targeting failure. No test or study runner was invoked.