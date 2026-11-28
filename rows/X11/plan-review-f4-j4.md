# Review of plan-f4-j4.md, rev 1

**Verdict: amend then implement.** Blocker 0, major 2, minor 6, nit 1.

Code read at cleverly-tmle 415fca9 (`git log --oneline -1` gives `415fca9 Merge pull request #880`). Every
file:line cited below was opened. Probes were run from the cleverly-tmle root with `PYTHONPATH=.`
and `.venv/bin/python`. The scratch scripts were deleted afterwards. The calibration script is
reproduced in finding 2 so the check can be rerun.

## Verified plan claims

| claim | verdict |
| --- | --- |
| `_refuse_learned_rule_level` `:329-353`, `_refuse_optimal_rule` `:356-385`, `_refuse_learned_rule_comparators` `:388-418`, `_FIT_WIDE_RULES` rows `:559-561`, imports `:26-31`, `learned_rule_splits` `:314-326`, `_INTERMEDIATE_REFUSAL` `:194-205` (`_simulated_confounding_request.py`) | correct |
| `_refuse_learned_rule_comparators` cites X11 (n2) although (n2) holds only bound work | correct (`:414`, roadmap `:877-890`) |
| defect: `OptimalRuleContrast(against=(NaturalCourse(),))` passes `_refuse_optimal_rule` and then raises "inconsistent optimal-rule parameter metadata" | correct. Probe 2 output: `ey_optimal_rule[learned rule] -> (invalid_declaration, 'simulated_confounding found inconsistent optimal-rule parameter metadata')`, `raised CapabilityError ...`. The cause is `len(regimes.names) > 1` (`:368`): the natural course is not in the regime set |
| `check_registered_target` fails on a comparator fit because the functional's target is `ate_optimal_rule`; `check_only_declared_axis` is the one shared check a level fit fails | correct. Probe 6 output: `opt_known ... functional.target ate_optimal_rule`, `check_registered_target FAIL`; `lr_level` and `opt_level`: only `check_only_declared_axis FAIL`. Cause: `_simulated_confounding_common.py:208` (`intermediate and axis == "arm"`), and the `interventions` slot at `:209` with `_AXIS_SLOTS` `:85-94` |
| the relearning replay passes repeat seeds only for `key.estimand == "ey_optimal_rule"` | correct (`simulated_confounding.py:2004-2008`) |
| the seed change makes an unseeded frozen replay reproduce the fit | correct. Check (unseeded `RandomForestClassifier(n_estimators=20, min_samples_leaf=20)`, `LearnedRuleValue()` on `_study(law_frame(n=403))`, `frozen_rule_replay(...).refit(data, random_state=0, frozen_folds=..., frozen_seeds=seeds)`): `stored 0.612619418651839 frozen+seeds 0.612619418651839 equal True frozen no seeds 0.6132557285660752 equal False` |
| probe 3: strata cells compute once the refusal is lifted | correct. Output: marginal `[0.63369, 0.54862, 0.57782, 0.59253]`, `[W2=0.0]` `[0.61742, 0.58091, 0.60528, 0.58086]`, `[W2=1.0]` `[0.64973, 0.5168, 0.55076, 0.60403]`. The gap range is wrong, see finding 4 |
| (f4c) is buildable: a frozen-rule refit runs beside comparators and a natural course | correct (my check). `frozen_rule_replay(r.estimator, freeze_learned_rule(r)).refit(r.data, random_state=0, frozen_folds=[folds])` reproduced every alias bit for bit on `fit_learned_rule_contrast_study` (`Static(0)` and a `Stochastic` offer) and on `fit_learned_rule_natural_course` |
| `FrozenLearnedRule` `learned.py:667-712` records `intermediate_level`; `freeze_learned_rule` `:777-811` fills it | correct |
| the refit holds Z at the level (`simulated_confounding.py:2147-2157`) | correct (`intermediate_value=result.intermediate_value`) |
| the two removed `Refusal` constants are at `learned.py:337-363` and in `__all__` | correct (`:84-85`) |
| `_refuse_learned_rule_intermediate_placebo` `refute.py:1696-1726`, its row `:1943`, `_placebo_null` `:1668-1683`, run `:6123-6126`, computed-projection withholding `:6270-6276`, `_learned_rule_reference` `:1499-1520` | correct |
| `_refuse_no_effect_null` treats `None` as refused, so a NaN marker is needed | correct (`refute.py:1728-1752`). `_placebo_null` has only these two callers (`:1735`, `:6125`) |
| the placebo permutes the whole column (no blocks), or draws with the arm shares | correct (`refute.py:887-904`, `:5097-5132`), so $A^\pi \perp (W, Z, Y)$ and $\theta_z = E_W E(Y \mid Z=z, W)$ is the value of every rule at $z$ |
| probe 7 numbers | reproduced exactly: `t vs ref 0.01` / `-1.3`, `t vs EnY -53.37` / `49.8`, ref 0.2903 / 0.7198, $\theta_z$ 0.295 / 0.7306 |
| shipped frozen and relearning replays and the learned-rule placebo shipped on exact witnesses only | correct (`validation-methods.md:2022-2061` cite only unit tests; `:3896-3897` puts every learned-rule placebo under "any other fit", descriptive) |
| F15 covers a treatment flip on any fit with an intermediate, learned-rule levels included | correct (`roadmap.md:2110-2118`) |
| plot lines `_confounding.py:790-801`, `:973-975` draw the intermediate axis | correct |
| the treatment-rules notebook is unaffected by the seed change | correct: its learned fit is seeded (`Runtime(random_state=13, ...)`, cell 18) with deterministic learners |
| sweep anchors `:535-570`, `:1273-1290`, `:1293-1311`, `:3171`, `:3349-3353`, `:3612-3631`, M1 `:3858`, M3 `:3945-3950`, M8 `:4001` | correct. The existing `optimal_rule+strata`, `+known_regimes`, `+intermediate` kinds are engine fits (probe 3: "needs identification metadata"), so the new study kinds are needed |
| tests that change (section 4.7) | correct, and complete for the removed names: `grep` of `OPTIMAL_RULE_REPLAY_*`, `learned_rule_level`, `learned_rule_comparators`, `learned_rule_placebo`, "no exact null" finds no other test |
| result classes, methods, families, estimands, support keys added: none | correct, except the new public field (finding 6) |

## Check-by-check summary

1. Code claims: every anchor verified; no wrong anchor found.
2. Theory: the replay cells are the shipped estimator on a perturbed table, with no interval. The linear-remainder verdict passes: the reference is a cross-fitted TMLE of an arm mean, a product remainder (audit table row "TMLE, counterfactual means"). The first-order argument of section 2.3 is right. Finding 2 concerns how far the printed claim goes, not the algebra.
3. Sources: the plan relies on the repository's own contracts. The EIF of the arm mean and its product remainder are already stated for the shipped `ey` path, so no unread external source is needed. No finding.
4. Scope: standard steps, and the refusals are explicit. Finding 1 is a construction defect that would make a well-posed composition fail with the wrong error.
5. Tests: the nonzero witnesses cover the stratum mask, the contrast sign and columns, the freeze, the relearning, the level guard, the seeds and the reference. Findings 4, 5 and 8 cover the gaps.
6. Studies: the replays need no study, and neither does a descriptive placebo that reads an exact functional. The printed law claim of the level placebo does need one (finding 2).
7. Plots and assessment: the table is complete and its "unchanged" answers give reasons. Finding 6 covers the new field.
8. Docs: finding 3.
9. Open questions: answered at the end.
10. Row checks: answered at the end.

## Findings

### 1. major: the derived reference data is built with the placebo's `with_treatment`, which keeps A's arm declaration

Evidence. Plan section 3.5 builds `level_reference_data` as "`result.data` with the intermediate as
the treatment (`with_treatment(Z)`)". `CausalData.with_treatment` (`src/cleverly/data/causal_data.py:1908-1965`)
is the placebo's replacement. It requires the new column's codes to equal the existing
`arm_codes`, and otherwise raises `DataError(... "A replacement treatment must keep every arm")`
(`:1956-1963`). It keeps `treatment_name`, `treatment_levels` and every other treatment-side field
through `replace(self, treatment=a, ...)`. As a result:

- On a treatment with more than two arms at a level, which the contract admits as experimental
  (`point-treatment-tmle.md:2591`, "more than two arms"), `with_treatment(Z)` raises an unhandled
  `DataError` rather than R3. The plan also says those fits "run through the same code".
- On a binary A whose levels are not 0 and 1 (for example `("control", "treated")`), the reference's
  estimates are labelled `ey[control]` and `ey[treated]`. Reading `ey[z]` then fails or relies on
  code order, and its name is A's name.
- A restriction declared on A's mechanism (`with_treatment_covariates`, `causal_data.py:1867`)
  would carry over to Z's mechanism.

W-p2 cannot see any of this: every fixture codes A as 0.0/1.0, like Z.

Remediation. Build the derived `CausalData` from scratch: W, then Z under its own name, levels and
codes as the treatment, then Y, weights, cluster and strata. Declare no known mechanism and no
treatment-covariate restriction. Read the alias by Z's level label. Let any refusal of that build
reach R3 through `level_reference_refusal`. Add two witnesses to W-p2: a fit whose A is coded
`("control", "treated")`, and a three-arm A at a level. Each must give the manual `TMLE` fit on
$(W, Z, Y)$ bit for bit.

### 2. major: the level placebo's printed detail claims the t keeps its reference law, a large-sample claim with no registered study

Evidence. Section 3.5 prints "its first-order term is the draws' own, so the t keeps its reference
under the rate conditions of both fits", and section 2.3 concludes that the one-sample t "keeps the
reference law it has with $E_n[Y]$". That is a statement about the null distribution of a statistic.
`method-benchmarking.md:435-436` puts "repeated-sampling, large-sample, and flexible-learner claims"
in a registered study, and so does `roadmap.md:272` ("its own evidence"). Section 5 claims
"no registered study" because the reading is descriptive, but the printed sentence is more than
descriptive. The evidence offered is one dataset (probe 7).

The algebra is sound: the reference's own sampling error $P_n D_\theta$ is shared exactly with the
permutation mean of the draws and cancels (row check (a)). My repeated-data check agrees in
aggregate but not per level. I ran 40 datasets per law at $n = 2000$, 20 draws each, with the
reference fitted as section 3.5 specifies.

```text
strong     z 0.0 K 40 mean t 0.231 sd t 1.336 share|t|>2.093 0.100
strong     z 1.0 K 40 mean t -0.037 sd t 0.872 share|t|>2.093 0.000
strong     pooled mean 0.097 sd 1.130 reject 0.050 (t_19 sd 1.057, reject 0.05)
confounded z 0.0 K 40 mean t 0.373 sd t 1.072 share|t|>2.093 0.075
confounded z 1.0 K 40 mean t -0.068 sd t 0.751 share|t|>2.093 0.000
confounded pooled mean 0.152 sd 0.946 reject 0.037
```

Command: `PYTHONPATH=. .venv/bin/python tcal.py {strong|confounded} 40`. The script loops over
seeds 100 to 139. Each iteration fits `T.fit_cde(frame, interventions=[T.Static(1)])`. It fits the
reference as `TMLE(outcome_learner=T.outcome_learner(), treatment_learner=LogisticRegression(max_iter=1000), n_folds=5, cross_fit=True, cv_evaluation=True, simultaneous=False, random_state=0, estimands=("ey",)).fit(frame, outcome="Y", treatment="Z", covariates=T.COVARIATES).single()`.
It patches `_placebo_null` to the reference and `learned_rule_placebo` to `None`, as probe 7 does,
then calls `refute(res[z], estimand=T.NAME, tests=("placebo",), n_replicates=20, random_state=seed)`
and computes $t = (\bar\psi - \hat\theta_z)/(s/\sqrt{20})$. The confounded law is the strong-Z law
with $\mathrm{logit}\,P(Z=1) = 0.2 + 0.6A - 1.5W_1$. The MC SE of the t's SD at K = 40 is about
0.12, so the per-level SDs of 0.75 and 1.34 sit 2 to 2.5 MC SE from 1.057. This is a pilot, not
evidence that the law holds or fails. It shows that one probe cannot carry the claim.

Remediation. Keep the reading descriptive, as planned. Do not print a law claim. The detail and
`validation-methods.md` should say that the reference is the TMLE of $E_W E(Y \mid Z = z, W)$
estimated on the same rows, that it is the value of every rule at $z$ under the placebo law, and
that the reading is descriptive. Section 2.3 can stay in the technical reference as the reason for
choosing an efficient reference, labelled as the design argument under the rate conditions, not as
a calibration result. W-p4 stays as a single-seed witness of the reference's direction. A sentence
that the t keeps its law would need a registered refuter-calibration row. Open question 4 already
assigns that to a later study, so the plan should not state the claim now.

### 3. minor: the docs list misses pages that state the removed refusals

Evidence. `grep -n simulated_confounding docs/technical-reference/scope-and-refusals.md` finds two
more places. Line 116 (the value of the optimal rule) says "`simulated_confounding` beside known
regimes, with strata or with an intermediate" is `implementation_gap`, and "The replay ... does not
rebuild known regimes, strata or a level of an intermediate". Lines 1054-1063 say the fit-wide
stops include "the learned-rule and optimal-rule compositions that no witness checks (X11)". Also:

- the `validation-methods.md:2036-2042` witness table needs the new seed witness;
- the `simulated_confounding.py:1855-1857` docstring sentence "A learned-rule fit keeps the fit's
  folds and each row's realized rule" needs "and repeat seeds". Section 3.3 edits only the refusal
  sentence;
- the comment at `simulated_confounding.py:2002-2005` describes the seeds of the relearning replay
  only;
- the `_capability_sweep_support.py:540` docstring says `simulated_confounding` "refuses the level
  by name (X11 (j4))".

Remediation. Add these to section 7. Edit scope-and-refusals rows 113 and 116 together with the
(n2) plan.

### 4. minor: W-f4s3's margin rests on a gap range that probe 3 does not show

Evidence. Section 4.1 says the stratum cells are "0.03 to 0.13 apart (probe 3)". In my rerun of
probe 3, the `[W2=0.0]` and `[W2=1.0]` cells differ by 0.032, 0.064, 0.055 and 0.023. The smallest
gap is 0.023 and the largest 0.064.

Remediation. Declare the margin at about half the smallest gap observed on the witness fixture
(about 0.01 on this one), and record the observed gaps beside it, as the margin rule of section 4
requires.

### 5. minor: R3's witness W-p6 names a configuration that may be unreachable

Evidence. W-p6 builds "a fold with no row at Z = z" through a split plan. The learned-rule fit at
level $z$ uses the same folds and $q(z \mid A, W)$, so it is unclear whether the fit admits such a
plan while the derived TMLE's `_refit_configuration_refusal` (`tmle.py:4234`) refuses it. That
preflight reads configuration and data, not fold contents. If no such configuration exists, R3 is
defensive and W-p6 tests nothing real.

Remediation. Before writing W-p6, find by probe a configuration that the fit admits and the
derived estimator's preflight refuses, and record it. If none exists, mark R3 as defensive and
test it by patching the preflight, as other defensive rows are tested. After finding 1, the build
of the derived data is a second source of R3 and needs its own case.

### 6. minor: a new public field is added while section 3.6 says no public name changes

Evidence. Section 6.4 adds `SimulatedConfoundingResult.rule_replay`. That class is a public frozen
dataclass documented under `Parameters` (`simulated_confounding.py:259-290`). The CLAUDE.md
docstring rule requires every field to be documented there, or numpydoc fails the docs build.

Remediation. Add the `Parameters` entry for `rule_replay` and list it in section 3.6. Or derive the
reading from the stored request without a new public field.

### 7. minor: no witness that a comparator or contrast alias gets its fit's reading line

Evidence. Section 3.3 moves `learned_rule_reading` and `optimal_rule_reading`
(`simulated_confounding.py:523-540`) from the alias prefix to `rule_replay`, so that
`ey_known_regime[...]` and `ate_*_rule[...]` get a reading. Section 4 tests the readings only
through the existing shipped alias tests (`test_optimal_rule_sensitivity.py:842-846`). A dispatch
that routed a comparator alias of an optimal fit to the frozen replay would still pass W-f4r2 if
the manual refit used the same route.

Remediation. Add a witness. On the (f4b) fit, the `ey_known_regime[...]` and
`ate_optimal_rule[...]` surfaces carry `optimal_rule_reading` and not `learned_rule_reading`. On
the (f4c) fit the reverse holds. Also check `rule_replay` on each.

### 8. minor: the (f4c) and level frozen replays have no fold-weight or `repeats=2` relearning case

Evidence. Section 4.5 lists the anchor, the manual refit, the contrast identity, the freeze, R2
and R4. The shipped frozen replay's fold-weight witness (folds of 81 and 80 rows,
`validation-methods.md:2042`) is not repeated for a fit beside comparators, where the comparator
columns enter the same fold-weighted record.

Remediation. Extend the fold-weight witness to one (f4c) alias: the rule cell is the mean of fold
values, not the row-weighted mean. It is cheap.

### 9. nit: W-f4r5's "named floor" for the comparator cell

Under `simultaneous=False`, each column is targeted separately, so the comparator cell should match
exactly between the frozen-rule and relearning replays. State whether it is `1e-12` or a floor,
from the probe.

## Open questions

1. Ownership of `_refuse_learned_rule_comparators`: agree, this plan owns it as (f4c). My check shows the frozen refit beside comparators and a natural course reproduces the fit bit for bit. Tell the (n2) plan's author so that neither plan edits it twice.
2. X11 header wording: agree. The proposed text matches `roadmap.md:272`. Say in the PR body that a roadmap rule is reworded.
3. Frozen replay seeds: adopt. Verified: the frozen refit with seeds reproduces an unseeded RF fit exactly, and without them it moves 6.4e-4. Document it as a behaviour change (finding 3) and in the release notes of the next release.
4. Verdict for the learned-rule placebo: agree, no verdict. By the same rule, no printed law claim (finding 2).
5. Readings: not needed for this plan. The arm-mean EIF and product remainder are the shipped `ey` contract.
6. Reference report: agree, mirror the fit. Strata at a level already force the stacked report (X28), so the mirror is always defined.
7. Treatment axis at a level: agree, keep F15 (row check (c)).

## Row checks

(a) Yes, the reference is the right null value. Under a whole-column permutation (or the share draw),
$A^\pi \perp (W, Z, Y)$, so $E(Y \mid A^\pi = a, Z = z, W) = Q_z(W)$ for every $a$, and every rule's
value at $z$ is $\theta_z$. The reference's own variance does not change the null spread to first
order. For a fixed rule $d$, $E_\pi[1\{A^\pi_i = d(W_i)\}] = p_d$, so the permutation mean of the draws'
first-order term is $P_n D_\theta$, the reference's own term. The difference is
$E_\pi R^\pi - R_{\rm ref}$ plus terms of order $1/n$ from the fold-wise hypergeometric shares. The
denominator is the spread across permutations, which holds the data, so the reference is a
constant there, as $E_n[Y]$ is. The aggregate check in finding 2 agrees (pooled rejection 0.050
and 0.037). The plan may argue this as a design reason. It may not print it as the t's law
(finding 2).

(b) The change is right and works (verified above). The plan documents it in section 7 and open
question 3, but misses the docstring, the comment and the witness table (finding 3).

(c) Consistent. The (j4) text says "flip the treatment or the intermediate", which the intermediate
axis satisfies. F15 (`roadmap.md:2116-2118`) names "the treatment axis on a fit with an
intermediate", a missing identification argument that a learned rule does not remove. The flip
should not ship.

(d) Coherent. The comparators are fixed functions of $W$, and no cell moves $W$, so the frozen
arrays equal a re-evaluation on the perturbed table. The relearned rule, each comparator and their
contrasts come from one refit on one perturbed table. That is exactly what a fresh fit of the same
estimator on that table reports, so each contrast is the relearned rule's value minus the
comparator's value under the same perturbed law. The R5 freeze check guards only against a
stateful callback.
