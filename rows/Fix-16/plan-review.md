# Fix-16 plan review (rev 1)

**Verdict: amend then implement.** The keyword, the refusal and the Bayes formula are right. Two
things must change before implementation starts: the interval and remainder claims for the
`"sampled"` route, and a study whose control cannot fail. Several compositions are also left to
the implementer that the plan has to decide.

Counts: 2 blockers, 9 majors, 7 minors, 1 nit.

Code read at `709e220`. Scratch scripts are under
`/tmp/claude-0/-home-user/651577b5-31c1-5d21-81c4-dc89927b52f1/scratchpad/review/` (`lawps.py`,
`time_sl.py`, `review_plugin.py`, `scan2.py`). The parent may delete them after reading.

## Verified plan claims

| claim | verdict |
| --- | --- |
| Section 1 witness: biases −0.011003, −0.049919, −0.029801; true m gives the truth to 4e-13 | **confirmed**. `witness.py` reproduces every number (2.5 s) |
| `data/weighting.py:1-100` contract: Psi(P_w), curve (w/w̄) D*_{P_w}; 175-240 sampling and case-control weights are the core case | confirmed (lines 13-77, 203-217) |
| `causal_data.py:428-438` and `point-treatment-tmle.md:1268-1271` already state the P_w reading | confirmed |
| `roadmap.md:1362` X62 (a) names the W-only condition | confirmed |
| `weighting.py:111-121` and `drtmle.py:576-584` say the mechanism "is the weighted fit", which is false for a declaration | confirmed |
| `tmle.py:1710-1724` `fit` docstring is silent on weights | confirmed |
| `test_learned_rule_ep.py:335-368` is the P_w reading (mass-as-weight rows, population g declared) | confirmed |
| `_nuisance.py:2375-2406` known branch, `KnownPropensity`, `mechanism_known=True` for IPSI | confirmed |
| `_nuisance.py:2862-2870, 3020, 3083-3087` leave-two-out and fold slabs read the declaration | confirmed, and see B3/M1: they branch on `isinstance(..., KnownPropensity)` |
| `drtmle.py:1103-1113` companion prepared with `weights=None` | confirmed |
| `tmle.py:1757`, `2001-2031`, `4787-4791`, `2285-2326`, `4863`; `base.py:158`; `tmle(...)` at 7149 | confirmed |
| `sequential.py:1428-1436, 1514-1519`; `preflight_known_mechanisms` 1779; `known_product_refusal` 1865 | confirmed |
| `longitudinal/data.py` `from_frame`, long form 1107, `with_known_mechanisms` 1333 | confirmed, but the list is incomplete (M3) |
| support-key sites `effect_curves.py:1619`, `targeting_curves.py:1127`, `ep.py:1311`, `iptw.py:1062` | confirmed. `drtmle.py:1138` is the companion check, not a support key |
| `positivity.py:1524,1650`, `omitted_variable.py:3155`, `_point_generated.py:772-980` | confirmed |
| "a rewritten treatment drops the declaration as today" (placebo, simulated confounding) | **wrong**: both re-declare (M7) |
| `RefusalReason.AMBIGUOUS_DECLARATION` / `USER_DECLARATION` | **neither exists** (m1) |
| support row `AI.known_weighted` backs the TMLE W-only case | it is the AdaptiveIPTW row (`_support_rows.py:3097`); the TMLE evidence is the E9 test alone (nit-level, folded into m7) |
| Bayes formula P_w(a\|W) = g0 m / Σ g0 m with m = E_P[w\|A,W] | **confirmed** (a two-line derivation; the witness checks it exactly) |
| Out-of-scope efficiency statement: projection (m(A,W) − E[w\|W])/w̄ · (blip_w(W) − ψ) | **confirmed**. E[w(Y − Q_w)\|A,W] = 0 kills the residual term, so the projection of (w/w̄)D* on T_A is the stated one |
| Linear-remainder verdict for TMLE: m̂ regresses w on observed (A, W), no estimated index | **confirmed for TMLE**; missing for DRTMLE and AdaptiveIPTW (M1) |
| W3 whole counts are feasible on `point_frame` | **confirmed**: the gcd of all 24 cell-arm-outcome counts is 10 (2 and 3 arms), so π ∈ {1, 1/2, 1/5, 1/10} keeps them whole |
| W10 law exists | `smart_frame(censoring=True)` (`_known_mechanism_support.py:338-421`) is usable, with the caveats in m3 |
| power: "\|bias\|/SE ≈ 1.1 at n = 20,000" for the control | **wrong law** (B2) |
| budget 10 CPU-h point, 5 CPU-h longitudinal | **underestimated** about 10x (M5) |

## Findings

### B1 (blocker). The `"sampled"` interval and bias claims rest on a remainder that is first order when the outcome model is wrong

Evidence. Plan section 2 item 1 says the interval conditions are "outcome regression **or**
weight regression consistent, product rate". Section 7 gates `"sampled"` with the
**misspecified** outcome learner on bias at every n ("this is the DR claim the defect broke";
"any bias red blocks the merge"). The plan's own remainder (section 3),
E_{P_w}[(g_w − ĝ_w)/ĝ_w (Q_w − Q)], is a product. With Q wrong it is O(‖m̂ − m‖), so its size in
SE units is √n·r_n for the data-adaptive default weight learner. It grows with n. The interval
needs **both** nuisances consistent with an o(n^-1/2) product, as for any estimated-mechanism
TMLE. With Q wrong, the curve D* also omits the m̂ contribution. Even a parametric m̂ fitted by
least squares does not make D* conservative, because the projection argument needs the MLE of a
treatment model. Two more facts weaken the claim:

- When w reads Y, m(a,W) = E[w | a, W] is a function of Q0. On Law PS,
  m(a,W) = (1+a)e^{0.3W1}(1 + 1.5 Q0(a,W)). "Weight regression consistent, outcome regression
  wrong" therefore asks a learner to capture Q0's structure through w.
- The known-mechanism exactness that the defect "broke" cannot be restored under the sample
  reading. Ψ(P_w) needs E[w|A,W] or Q_w, and a known g0 does not identify either.

A correct implementation can therefore turn the bias gate red and block the merge for good. On a
law with a small Q error it can also pass for the wrong reason (B2).

Remediation. State the condition as "both consistent, product rate o(n^-1/2)" in sections 2, 3
and 8 and in every docstring. Gate calibration (SE-ratio band and coverage) and bias only on the
correct-outcome cells. Make the misspecified-outcome `"sampled"` cell `reporting`. If it is kept,
compute the predicted remainder before the run from the law and an oracle-perturbed m, as
`guide/linear-remainder-audit.md` section 2 asks. Say in the docs that `"sampled"` loses the
outcome-learner robustness of a known mechanism.

### B2 (blocker). The study's control cannot show its failure on Law PS; its power is copied from another law

Evidence. `lawps.py` fits Law PS at n = 2,000,000 with the main-terms logistic outcome learner,
once with g0 declared (`"weighted"`, the defect) and once with the oracle g_w. The paired
difference is the defect's bias. Command:
`cd /home/user/cleverly-tmle && PYTHONPATH=. .venv/bin/python <scratch>/lawps.py 2000000`. Output:

```text
2000000 truth 0.12839 {'weighted(g0)': (0.00048, 0.00046), 'oracle g_w': (-0.00016, 0.0005)}
paired defect bias 0.0006396394925970439
 n 1000 defect/SE 0.031
 n 4000 defect/SE 0.063
 n 16000 defect/SE 0.125
```

A run at n = 400,000 gives the same difference (0.0006). The registry's bias rule is
`standardized_bias = 0.25` empirical SDs (`tests/studies/evidence/registry.py:39`). A control
with bias 0.03 to 0.125 SD lies inside that margin at every n, and coverage moves by under 0.002.
So the "failure" control passes every gate, and the misspecified `"sampled"` cell is
uninformative too: the main-terms logistic model is nearly correct here, missing only
0.5·A·W1, so Q_w − Q is small whatever ĝ_w is. The plan's "|bias|/SE ≈ 1.1 at n = 20,000" is the
X11 probe's law, not Law PS. This breaks `guide/studies.md` "Power cells" (compute power on the
declared law).

Remediation. Redesign the law so that the defect is large: a stronger outcome misspecification,
for example a large A·W1 interaction or a nonlinearity in W1 that a main-terms model misses, and
a weight with strong A and Y dependence. Compute the control's exact-law bias in the design test.
Require it to exceed the 0.25-SD margin by a powered amount at the declared n. Declare the
control's failure reading (bias interval outside the margin) before the run.

### M1 (major). DR-TMLE, AdaptiveIPTW and the fold machinery are left to the implementer, and the chosen object type routes them silently to a different estimator

Evidence.
- Plan section 4 returns "a plain `Propensity` (not `KnownPropensity`)" for `"sampled"`. Every
  reader that tells known from estimated does so with `isinstance(nuisance.propensity,
  KnownPropensity)`: the leave-two-out slabs at `_nuisance.py:2862` (then 2880-2899 refit
  `treatment_learner`) and `fit_fold_mechanisms` at `_nuisance.py:3017-3021` and 3081-3087. The
  latter is called by AdaptiveIPTW (`iptw.py:1233`) and by DR-TMLE. So under `"sampled"` the
  production g is g0·m̂, while every slab refits `treatment_learner` by weighted classification.
  For TMLE that learner is the default library. With `NeverFit` it crashes. Either way the
  composition is silent.
- The companion branch at `_nuisance.py:2380-2387` stacks the raw declaration. Under `"sampled"`
  it would hand the companion g0, not g_w, unless the new branch rewrites it. The plan says
  "check whether ... well-posed, else refuse".
- The Q-guard leave-two-out decision is deferred to "plan rev 2 during implementation". An
  `IMPLEMENTATION_GAP` refusal must name a roadmap id (`_refusal.py:57-80`), which conflicts with
  the accepted "no new roadmap item".
- Linear-remainder verdict: the plan audits TMLE only. DR-TMLE (both guards) and AdaptiveIPTW fit
  reduced regressions on ĝ_w, an estimated index. That is exactly the exposed pattern of
  `guide/linear-remainder-audit.md`. A `"weighted"` fit is H2 and a `"sampled"` fit is not.
  AdaptiveIPTW withholds the interval for an estimated mechanism (`iptw.py:1095-1101`) only if
  `_has_known_keys` (`iptw.py:1059-1064`) reads the new predicate.

Remediation. Decide in rev 2, not during implementation. Recommended: under `"sampled"` refuse
DR-TMLE with a non-empty guard and AdaptiveIPTW, with `API_REDIRECTION`. The working call is "fit
without `treatment_probabilities=`; the weighted-loss treatment learner estimates the same P_w
mechanism". That needs no roadmap id and no new theory. `DRTMLE(guard=())` is the ordinary TMLE
and can stay. If instead they are wired, introduce a `TiltedPropensity` type that every
`isinstance` site handles explicitly: a per-fold and per-pair m̂ refit, and companion slabs
g0·m̂(companion). Give the per-path linear-remainder verdict (DR-TMLE: exposed, as any
estimated-g DR-TMLE; AdaptiveIPTW: withheld) and a test per path that fails if a slab uses the
treatment learner.

### M2 (major). Classification of `known_treatment is not None` sites is delegated, but several decide an interval, a caveat or an evidence match

Evidence. Beyond the sites the plan lists:
- `iptw.py:913`: class counts for positivity.
- `_support.py:555-562`: the AdaptiveIPTW mechanism-learner family reads
  `estimator.treatment_learner` when no declaration. Under `"sampled"` it must read
  `weight_learner`.
- `_support.py:600`: the in-sample learned-rule key `treatment_learner_family="known"`. C5a
  (Donsker) then depends on the weight learner.
- `_support.py:782`: the `known_mechanism` qualifier.
- `evalue.py:1081-1085`: the linear-remainder note is added to a DR-TMLE E-value only when
  `known_treatment is None`. A `"sampled"` DR-TMLE, which is exposed, would silently lose the
  caveat.
- `validation/_interpretation.py:281-283, 309`: the refutation fingerprint drops
  `treatment_learner` and marks `known_mechanism=True`. Under `"sampled"` it must add
  `weight_learner` and read False.
- `validation/longitudinal.py:1304, 1404`: the nuisance report omits declared nodes. A
  `"sampled"` node left out of `known_treatment_nodes` would request a `_treatment_report` from a
  node that has no treatment model.
- `positivity.py:1524` reads the declaration.
- `refute.py:4650` and `_point_generated.py:980` build `KnownMechanism(values, "array")`
  directly, so `law` would default to `None` beside weights.

Remediation. Enumerate every site in rev 2 with its decision: the new predicate, the raw test,
or carry `law`. Make `KnownMechanism.law` impossible to leave `None` on weighted data, or define
what `None` means downstream. Add one test per inference- or evidence-determining site: the
AdaptiveIPTW status, the E-value note, the support keys, the refutation fingerprint and the
longitudinal validation omissions.

### M3 (major). The entry list misses the study designs and three data constructors

Evidence. `PointTreatment` (`study.py:597-605`), `LongitudinalTreatment` (`study.py:1231-1238`),
`TimeToEvent` (`study.py:1446`, weights 1543, declarations 1548-1552) and `LongPanel`
(`study.py:1751`, 1848-1849) carry `weights` and the declarations. So do `CausalData.from_arrays`
(`causal_data.py:603-623`), `LongitudinalData.from_time_to_event`
(`longitudinal/data.py:1408-1425`) and `longitudinal/panel.py` (`from_long_panel`, 100-101,
462-463). `PointTreatment._check_prepared` compares declarations (`study.py:793-801`) and must
compare `law`. Once the refusal is in the data layer, every `CausalStudy` with weights and a
declaration refuses, and the text names a keyword the design does not accept.

Remediation. Add `mechanism_law` to the four design classes, `from_arrays`, `from_time_to_event`
and the long-panel path. Compare it in `_check_prepared`. Extend W1 to every entry, including the
designs.

### M4 (major). The call-site inventory misses the long-horizon tests and study module

Evidence. A pytest plugin wrapped `CausalData.__init__` and `LongitudinalData.__init__` and
recorded each test that builds weighted data with a declaration (`review_plugin.py`). Command:
`PYTHONPATH=.:<scratch> .venv/bin/python -m pytest -q -p review_plugin -n 2 -m "not slow"
tests/unit/test_long_horizon_exact.py tests/unit/test_long_horizon_mutations.py
tests/unit/test_long_horizon_design.py tests/unit/test_weighted_estimand_longitudinal.py
tests/unit/test_known_node_mechanisms.py` (307 passed, 111 s). Hits: 18 test functions in
`test_long_horizon_mutations.py` (431 constructions), `test_long_horizon_exact.py`
(`test_saturated_fits_return_the_g_formula_and_the_eif`,
`test_the_frame_route_matches_on_a_mutated_law`) and `test_long_horizon_design.py:398`. The
cause: `tests/studies/long_horizon_common.py:466` defaults `probabilities=True` and passes
`weights=` (line 523). The registered study module `tests/studies/long_horizon_mutations.py:296`
does the same. These are mass-as-weight frames
(`tests/discrete_law_longitudinal_horizon.py:577-601`), so they are `"weighted"` (P_w) uses. A
first run over the 57 unit files with declaration and weight tokens timed out after the
AdaptiveIPTW files at 295 s, so the inventory is still not proven complete.

Remediation. Add these sites. Build the inventory in implementation by running the fast suite
once with the new refusal in place: every refusal is a missed site. That is the complete
inventory, and grep is not.

### M5 (major). The study is undersized for its own gate, and the budget is off by about 10x

Evidence.
- Calibration. The registry's band is the 99% interval of the SE ratio inside [0.93, 1.07]
  (`registry.py:55`). Normal-approximation pass probability under perfect calibration
  (`python -c` in the session):

  ```text
  800 0.177 | 1000 0.421 | 1600 0.834 | 2000 0.936 | 2400 0.977 | 2800 0.992 | 3200 0.998
  family of 4: R=1000 0.031, R=2400 0.911, R=2800 0.969
  ```

  This matches the guide's 0.16 at R = 800 and 0.80 at R = 1,600 within approximation. At the
  plan's R = 1,000 a correct cell passes with probability about 0.4. Coverage alone (lower
  Clopper-Pearson bound ≥ 0.90; 1% quantile of p̂ = 0.933) is not the binding rule.
- Budget. One default regression super learner fit (HGB, RF with 300 trees, LassoCV, 10 inner
  folds) on 12,800 rows took 28.8 s single-threaded (`time_sl.py`). A 5-fold cross-fitted weight
  regression at n = 16,000 is therefore about 145 s. Point cells: 2 outcome learners × R × (145 +
  about 35 + about 10) s is about 106 CPU-h at R = 1,000, or 53 if the weight fit is shared
  across the two outcome learners. At the sized R it is 2.5x to 3x more. The longitudinal cell
  adds a weight regression per node. The plan says 10 + 5 CPU-h and "under 24 h on 4 cores".
- The longitudinal cell has no declared gates.

Remediation. Size R in the design test for a family pass probability of at least 0.95 over the
gated calibration cells (about 2,800 per cell for four cells). Re-budget with the measured fit
time, or declare a cheaper weight learner. A declared parametric or small-library weight learner
is legitimate if the claim is scoped to it, but the default-learner claim then needs its own
cell. Declare the longitudinal gates and their R.

### M6 (major). The weight-regression masks have no witness: the fixed learner bypasses training

Evidence. W4, W5, W8 and W10 use "a fixed `weight_learner` that returns the law's m". Such a
learner ignores `sample_weight`, the fit rows and the folds. Three implementation errors would
then pass every planned test:
- fitting m̂ **weighted**, which estimates E[w² | A, W] / E[w | A, W];
- fitting on all rows instead of the rows at risk at node t;
- ignoring `fit_rows` in a fold-restricted longitudinal call (`sequential.py:1418-1420`).

Remediation. Add exact-law tests with a trainable saturated learner, a cell-mean regressor that
honours `sample_weight`, so that the unweighted fit returns m exactly. Add mutation controls: the
same learner trained with weights w must miss the truth by more than 1e-3, and a node-t learner
trained on rows not at risk must miss. Add a cross-fitted `"sampled"` W9 variant with the
trainable learner on `ReplicaFolds`.

### M7 (major). Plots and assessment: eight plots and several operations are unanswered, and two statements contradict the code

Evidence.
- `cleverly.plotting.__all__` (`plotting/__init__.py:49-67`) has `bootstrap`, `calibration`,
  `confounding`, `forest`, `notes`, `sensitivity`, `targeting` and `zipper` besides the seven the
  plan answers.
- The operations table omits the truncation curve, `variable_importance`, the effect and
  targeting curves (whose `known_mechanism` keys the plan itself cites), score assessment and the
  missingness tilt (reachable with `delta=`).
- The placebo refuter does not drop the declaration. It re-declares the empirical arm shares
  (`refute.py:4637-4650`). Simulated confounding re-declares the flipped mechanism through
  `with_known_mechanism` (`simulated_confounding.py:1989-2000`), which would hit the new refusal.
  Both are correct under either reading for a reason worth stating. For the placebo, A′ is
  independent of (W, A, Y) in the sample, so E[w | A′, W] = E[w | W]. For simulated confounding,
  U is independent of w given (A, W), so P_w(A_sim | W) = flip(g_w). The placebo can therefore
  declare `"weighted"`, and simulated confounding must carry `law`.

Remediation. Answer every plot and operation with a named test or a reason. Correct the two
statements and specify the `law` each re-declaration sets. The sweep kinds are named; keep them.

### M8 (major). Docs: missing pages, and a causal claim the `"sampled"` example needs

Evidence. Pages that state the W-only condition, or a known-mechanism claim beside weights, are
missing from section 8:
- `docs/technical-reference/adaptive-iptw.md:129` (S6, "known mechanism only");
- `docs/technical-reference/dr-tmle/supported-estimands.md:89,139` (the transport argument);
- `docs/technical-reference/natural-extension-verdicts.md` rows (u) IPSI weights and (al)
  AdaptiveIPTW weights;
- `docs/user-guide/longitudinal.md:78,844`;
- `docs/user-guide/data-design.md:79-104` (name it; it is the page the plan asks the implementer
  to find);
- `docs/workflow.md:68`;
- `docs/user-guide/survival.md:468`.

Separately, the user-guide paragraph is to cite "post-randomization weights" that read the
outcome. When randomization happened in the sample and w reads Y, A is not independent of Y(a)
given W under P_w, because the tilt ∝ g0(a|W) w(W, a, Y(a)) does not factor. Ψ(P_w) is then a
statistical functional with no causal reading in any population. `weighting.py:36-41` already
requires identification under P_w. With w reading only (A, W) the factorization holds.

Remediation. Add the pages. In the `"sampled"` docs, say that a weight reading the outcome
gives a parameter without a causal reading unless identification holds under the tilted law.
Use a non-response or analytic weight on (A, W) as the plain-words example. Run the prose
procedure.

### M9 (major). Open question 2: the regression of w with a floor is the weakest of three ways to use the design

Evidence. The `"sampled"` route regresses the heavy-tailed w on (A, W) with a continuous learner,
floors at 1e-8·w̄, and forms a ratio. Squared loss on w can go negative, and a floored m̂(0, W)
sends ĝ_w to 0 or 1. So "positivity comes from the design" (OQ2) does not hold for the
estimator. The plan's argument for g0·m̂ ("with W-only weights m is flat in A") covers a regime in
which the user passes `"weighted"`. In the regime where `"sampled"` is used, m̂ carries all the
difficulty, and when w reads Y it is as hard as Q. Two alternatives were not compared:

1. Drop the declaration and fit `treatment_learner` by weighted loss. This is shipped, it
   composes with every fold path, and it needs no new keyword or nuisance study.
2. Use the identity r(a | W) := m(a,W)/Σ_a′ m(a′,W) = P_v(A = a | W) with v = w / g0(A | W).
   This is a **weighted classification** of A on W, then ĝ_w ∝ g0·r̂. Checked exactly on
   `point_frame(2)` with w = wt(1+A)(1+2Y): maximum error 1.1e-16. It keeps the design's g0, needs
   no floor, outputs probabilities, and reuses the classification, cross-fit, companion and
   leave-two-out machinery with weights v in place of w. That also shrinks M1.

Remediation. Compare the three in rev 2 on statistical grounds: design information, positivity,
loss and composition. Option 2 is recommended unless a reason is shown against it; option 1 is the
simplest fallback. Put the choice on Eric's decision card beside OQ1.

### m1 (minor). Refusal reason

Neither `AMBIGUOUS_DECLARATION` nor `USER_DECLARATION` exists (`_refusal.py:49-53`). Use
`INVALID_DECLARATION`: the condition states the failure, and no alternative or roadmap id is
required (`_refusal.py:57-80`).

### m2 (minor). Longitudinal preflight scope

The plan applies `preflight_known_mechanisms` (`sequential.py:1779-1862`) to `"weighted"` only.
Only the product-bound check concerns truncating known values. The finite check, the
zero-probability contradiction and `_refuse_unidentified_regimens` concern the declaration's
support. They hold for `"sampled"` too, because g_w = 0 if and only if g0 = 0 when m > 0. Keep
them for both readings.

### m3 (minor). Longitudinal conditioning and the W10 weight

State that the retention tilt conditions on the retention node's parents, (H_t, A_t). The SMART
frame orders A1 before C1, and the declared r1 reads L0 alone (`_known_mechanism_support.py`
`SMART_C1`). Under P_w the retention depends on A1 whenever w reads A1. The W10 weight must be a
function of observed data only: L1, A2 and Y are NaN on censored units (`_smart_row`). Write
W10's P_w truth as a longhand g-formula on P_w; `smart_truth` is unweighted.

The at-risk question raised in the brief: the conditioning event includes C_{<t} and
event-freedom, and tilting changes probabilities but not support, so the at-risk set is the same
rows under P and P_w. No finding there.

### m4 (minor). Provenance handling

Python study-module hashes are not gated (`docs/development/method-benchmarking.md`, "What
makes a study stale", table row `study_module_sha256`). `tests/canonical/provenance-revisions.md`
holds declared differences of **reference** sources only. Adding `mechanism_law="weighted"` to
`canonical_adaptive_iptw.py`, `survival_node_bounds_law.py`, `long_horizon_common.py` and
`long_horizon_mutations.py` needs no row there, and a row for an ungated source has nothing to
declare against. Record the result-neutral judgement in the PR. W2's bit-for-bit test is its
evidence.

### m5 (minor). OQ1 argument and degenerate declarations

A default of `"sampled"` does not "degrade" the case-cohort reading; it biases it (the plan's own
W3 mutation control expects an error above 1e-3). Fix the sentence. Declarations whose every
value is 0 or 1 coincide under both readings: for example the node-1 retention of 1 at
`survival_node_bounds_law.py:419-423`. The refusal could skip them. Either way, say which.

### m6 (minor). Law PS truth

The truth must use Q_w(a,W) = E[wY | a, W]/m(a,W) and P_w(W) ∝ E[w | W] p(W), not Q0. Using Q0
gives 0.19368 against the correct 0.12855 (`lawps.py`, first and second runs at n = 400,000).
Compute it in the design test from both formulas, and assert that they differ, as a guard.

### m7 (minor). Citation slips

`AI.known_weighted` is the AdaptiveIPTW row (`_support_rows.py:3097`, case
`support_cases.py:2973`), not TMLE evidence. `drtmle.py:1138` is the companion check, not a
support-key site. Also correct the effect and targeting curve lines if moved.

### n1 (nit). Name

`"weighted"` / `"sampled"` invites confusion: case-cohort *sampling* weights are the
`"weighted"` case. Consider `treatment_probabilities_hold_in: Literal["weighted_population",
"sample"]`, or `mechanism_population="target" | "sample"`.

## Open questions

1. **Required or default?** Required, beside weights. On statistical merits either default is
   silently wrong for one reading (the `"sampled"` default biases the P_w reading; m5). The
   reading is not identifiable from data. Exempt degenerate (0/1) declarations, or state that the
   refusal fires on them.
2. **g0 × m̂ or a direct estimate of g_w?** Neither as written. Use the weighted classification
   r̂ = P_v(A | W) with v = w/g0 and form ĝ_w ∝ g0·r̂ (M9). Weighted classification of g_w without
   the design (option 1) is the fallback.
3. **Name.** See n1.

## Check-by-check summary

| check | result |
| --- | --- |
| 1 code claims | all opened; two wrong statements (M7), one nonexistent enum (m1), entry and site lists incomplete (M2, M3) |
| 2 theory | Bayes formula, longitudinal factors and efficiency statement right; interval condition wrong (B1); per-path linear-remainder verdict missing (M1) |
| 3 scope | DR-TMLE, AdaptiveIPTW, companion and fold slabs undecided and silently rerouted (M1); OQ2 alternative (M9) |
| 4 tests | training masks unwitnessed (M6); W3 feasible; W10 feasible with m3 |
| 5 studies | control powerless (B2); undersized and over budget (M5); the misspecified-Q gate unsupported (B1) |
| 6 plots and assessment | incomplete (M7) |
| 7 docs | incomplete, plus the causal-reading caveat (M8) |
| 8 open questions | answered above |
| 9 call-site inventory | long-horizon sites missed (M4); provenance handling (m4) |
