# Review of plan-f4-j4.md, rev 4

**Verdict: amend then implement.** Blocker 0, major 2, minor 3, nit 1.

A narrow repeat review. It checks the rev 4 fixes (`git -C /home/user/cleverly-beta-plans diff b187ef0 e303d77`)
and the code they touch, and nothing else. Everything earlier reviews accepted stays accepted. The
code is cleverly-tmle 415fca9. Probes ran from the cleverly-tmle root with
`PYTHONPATH=. .venv/bin/python` on the `test_learned_rule_intermediate.py` fixtures (`cde_frame`,
`cde_tmle`, `FIT`). The scratch scripts were deleted afterwards, and each probe is described below
in enough detail to rerun.

Probe 9 reproduces exactly: every `shared-one`, `var` and `refit` difference is `0.0` on both
tables, in all three configurations.

## Previous findings

| # | r3 finding | status in rev 4 | evidence |
| --- | --- | --- | --- |
| 1 | major: R6 runs after the shared learners in `TMLE.fit` | resolved, no finding | 3.7 places the check in `_intermediate_preflight`, after `_preflight_fit_configuration`. `_fit_prepared` (`tmle.py:2113`) and `_plan_prepared` (`:2252`) both call that method before `_prepare_shared` and `_plan_draw`. `_single_preflight` keeps the same order for `refit`. W-r6-1 spies through `fit`, the study and `refit` |
| 2 | major: refusing the whole call refuses an identified level | resolved, no finding. Detail follows the table | probe 9 plus probe 10 below. No registered study reaches the changed route |
| 3 | major: no mask for a cell without an observed outcome | resolved, no finding | the mask adds `data.delta == 1`, and W-r6-6 uses the r3 table with a control. One correction to r3's "Studies" paragraph: `canonical_cde_tmle.py:164` and `cde_tmle_properties.py:144` do fit with `delta="Delta"` beside `intermediate="Z"`, so the Δ mask does meet registered study data. Section 5's commit-4 check, which runs the masked check on every level study's data at its recorded seeds, covers this. The expectation of none still holds, but the check is load-bearing, so it must not be skipped |
| 4 | minor: without strata, R6 refuses an identified known-regime fit | resolved for known regimes. The new "otherwise" branch misses the projection, see new finding 1 | — |
| 5 | minor: bootstrap bypasses R6, jackknife status change | the bootstrap part is resolved (3.7, W-r6-8). The jackknife part rests on a premise from r3 that was wrong, see new finding 2. The bootstrap wording and the seed fallback are new findings 3 and 4 | — |
| 6 | nit: `WeightSpec` fields | resolved, no finding | 3.5 reads `d.weight_spec.kind` and `d.weight_spec.estimated` |

**Finding 2 in detail. Can the `levels` argument move a registered study? No.** There are two
reasons.

1. No registered study takes the study route at a level. Every level study calls `TMLE.fit(...,
   intermediate="Z")` directly: `canonical_cde_tmle.py:158`, `cde_tmle_properties.py:138`,
   `_learned_rule_intermediate_law.py:223` (which `learned_rule_intermediate(_properties)` and the
   optimal-compositions `intermediate` setting use), `ovb_limit_coverage.py:288` and
   `projection_evidence.py:573`. The one `CausalStudy` in `projection_evidence.py:604`
   (`fit_projection`) declares no intermediate. `support_cases.py` fits nothing. `TMLE.fit` keeps
   `levels=(0.0, 1.0)`, so those paths keep the same draws, seeds and nuisance fits.
2. Where the route does change (`study.py:7881`), one level alone equals that level of the
   two-level fit bit for bit at both levels. Probe 9 covers level 0 only, where the primary level
   of `_requested_levels` (`_nuisance.py:2252-2264`) is the same either way. At level 1 alone the
   primary becomes 1.0, which moves the probe and companion designs (`_nuisance.py:2962`, `:2974`)
   and `fold_rules` (`:3086`) to level 1. Probes are refused beside an intermediate
   (`_tuned_policies.py:196`), the companion is DRTMLE's, which refuses `intermediate=`
   (`drtmle.py:1716`), and `at_level` swaps the fold rules and regimes (`_nuisance.py:997-1015`).
   Probe 10 confirms it. It is probe 9's comparison, `r._prepare_shared(prepared, (lvl,),
   estimands)` then `_fit_single`, run at **both** levels. It takes the maximum over estimates of
   |Δpsi| + |Δvariance| + max|Δinfluence curve| + |Δci|, and on `cde_frame(800, 0)` it gives
   `0.0` at both levels for each of these:
   - stacked learned rule with `strata=["W2"]`;
   - stacked `Static(1)` with strata;
   - the fold-evaluated learned rule, with `repeats=1` and with `repeats=2`;
   - the arm CDE `estimands=("ey","ate")` cross-fitted;
   - the same with `outcome_by_arm=True`;
   - the same in sample with `delta="D"` on 15% missing outcomes;
   - the same in sample with `n_bootstrap=20`, where the bootstrap intervals are equal too;
   - the CDE projection `EffectModification(CDE_BASIS, CDE_MODIFIERS, "difference")`.

   The outcome model's `predict_designs` are predicted one design at a time unless
   `stack_predictions` is set, and that is set only for dose nodes (`_nuisance.py:1359`, `:3056`).
   So the set of levels requested cannot perturb the predictions in floating point. Cache keys are
   not involved: the study keeps no fit cache, and `assessment_cache` is per result. Refuters
   refit one level through `refit(..., **_intermediate_option(result))` (`refute.py:5924`), so they
   do not re-meet the other level's cells.

**The bootstrap on data with no empty cell.** The change is data-only and draws nothing, so a
replicate whose resample keeps every cell is unchanged. Replicate seeds come from
`SeedSequence(random_state).spawn(n_replicates)` (`inference/bootstrap.py:724`), which neither the
level nor the loop order touches, and `_run_draws` drops a raising replicate without redrawing
(`:860-890`). The replicates that change are those whose *resample* empties a cell of data that
passes R6 (new finding 3). No registered level study sets `n_bootstrap` (grep over the twelve level
study modules finds none).

**R6's arms through `RegimeSet.evaluate`: no finding for known regimes.** `RegimeSet.evaluate`
(`interventions/base.py:1052-1097`) runs `refuse_regime_densities` and then
`intervention.density(data)`. It reads data only and fits nothing. The shipped `_regimes` already
makes the same call on the same data (`tmle.py:6035`, `:6048`), and a bootstrap replicate makes it
on the replicate. So the early call can raise only what the fit would raise later, and it adds no
refusal for a fit that reads no empty cell. `NaturalCourse` has no density, but it is admitted only
beside a learned rule, which takes the every-arm branch. The implementer should pass the regimes
with a density only, not `self.interventions` raw.

## New findings

### 1. major: the arms rule's "otherwise" branch reads no arm for the CDE projection, so R6 misses it

Evidence. 1.2, 2.4 and 3.7 give every arm "for a learned rule, an optimal rule or any arm
estimand (`ey`, `ate`)", and "otherwise the union over the known regimes". A projection fit at a
level resolves to `('cate_projection',)` with `interventions=()`. Probe 11: `_intermediate_preflight`
on `cde_tmle(cv_evaluation=False, learned_rule=None, effect_modification=EffectModification(CDE_BASIS,
CDE_MODIFIERS, "difference"))` prints `estimands ('cate_projection',) interventions ()`. So the union
is empty, and the check reads no arm. The shipped fit has the defect R6 exists to fix. Probe 12
drops every (A = 1, Z = 1) row of `cde_frame(800, 0)` and gives at Z = 1
`cate_projection[(intercept)]` -0.0122 (-0.082, 0.058) and `cate_projection[W1]` 0.3938 (0.264,
0.523), both with `influence_curve` intervals, for a contrast whose (1, 1) cell holds no rows. The
intact table gives -0.1089 and 0.2687. `projection_evidence` is a registered level study of this
fit.

Remediation. Invert the default: every arm for every target, relaxed to the arms with positive
density only when every resolved target is a known-regime value or contrast (`ey_regime`,
`ate_regime`). Add a W-r6 case with probe 12's table: the projection at level 1 raises R6 naming
arm 1, and level 0 runs unchanged. Add a mutation control in which the old "otherwise" rule fails
it. Section 5's commit-4 check then also covers `projection_evidence`'s data, which it lists
already.

### 2. major: W-r6-8's jackknife case and the jackknife release note describe an output no TMLE fit can produce

Evidence. `TMLE._jackknife_configuration_refusal` (`tmle.py:1638-1684`) refuses
`cluster_variance="jackknife"` on every point `TMLE` at 415fca9:
- fold-evaluated: the "a fold-evaluated estimate ..." learner refusal;
- learned rule, repeats, IPSI or projection: the learner refusals;
- in sample: F28;
- stacked: X54 (`cluster_jackknife.py:135-152`);
- every other `_assessment_method`: the engine refusals.

Probe 10's jackknife case shows it on this fixture. In sample it raises "is refused for an
in-sample TMLE", stacked "is not yet offered for a stacked cross-fitted TMLE", and with
`cv_evaluation=True` the fold-evaluated learner refusal. So "a clustered fit whose (1, 1) cell sits
in one cluster records that cluster's jackknife refit as failed and reports status
`jackknife_refit_plugin`" cannot be built, and sections 5 and 8 announce a shipped-output change
that cannot occur. The premise came from review r3 finding 5. It was wrong, and this review
withdraws it.

Remediation. Drop the jackknife case from W-r6-8 and the jackknife sentence from section 5, from
the 6.1 operations table row and from the release-notes line in 8. In 3.7, say that any later
jackknife refit meets R6 through `refit` and that the path is unreachable today. If the X54 work
admits the stacked jackknife before this PR merges, add the case back then, on whichever PR lands
second.

### 3. minor: the bootstrap change happens on data R6 admits, not "on data R6 refuses"

Evidence. Section 5 says "Two shipped outputs change on data R6 refuses: a bootstrap replicate that
empties a cell is now dropped". The point fit's data passes R6, so the change happens on admitted
data whose resample empties a cell. For a stratified fit that means a stratum whose resample keeps
an arm but not at Z = z, which `absent_arm_error` does not catch today. Such a replicate returns an
extrapolated value in the shipped code (`_bootstrap_point_estimates`, `tmle.py:8208-8245`, has no
cell check). After the change it is dropped and counted. A cell of two rows is emptied in about
e^-2, or 14%, of resamples.

Remediation. Reword section 5 and the release note: "on data R6 admits, a bootstrap replicate whose
resample empties a cell the fit reads is now dropped and counted in `n_failed`; the interval is from
the replicates that ran". Name in the PR body the unit tests that bootstrap a level fit
(`test_bootstrap_resolved_estimands.py:46`, `test_planned_fits.py` with `n_bootstrap=2`) as run and
unchanged.

### 4. minor: W-r6-5's seed fallback is unneeded and would itself change shipped bootstrap output

Evidence. W-r6-5 says "if the bootstrap draws differ, the implementer keys each level's bootstrap
seeds by the level". They cannot differ. Both levels call `run_bootstrap(random_state=self.random_state)`
(`tmle.py:3836-3845`), whose draws are `SeedSequence(random_state).spawn(n)`
(`inference/bootstrap.py:724`). Probe 10's `n_bootstrap=20` case gives identical intervals at
both levels. Keying the seeds by level would change the shipped two-level fit's bootstrap draws.

Remediation. Delete the fallback. W-r6-5 asserts equality, and a failure there is a defect to
report, not a reason to re-seed.

### 5. minor: the study routing now reaches a tutorial notebook, while 4.8 and 8 say no notebook is affected

Evidence. `docs/examples/population-impact.ipynb` estimates
`ControlledDirectEffect(intermediate=1.0, ...)` through `visit_study.identify(...).estimate(...)`
(cells at `:776-787`), and `intermediate=0.0` at `:1596`. After rev 4 those calls go through
`_fit_levels(data, (z,))`, at level 1 alone for the first. 4.8 says "No notebook or callback
changes, so the `slow` tier is not needed", and section 8 says the work "touches no notebook" for
the 0.2.9 release thread. Probe 10 makes an output change unlikely. The notebook's own learners and
data are a different path, though, and R6 could refuse its data.

Remediation. In commit 4, run `pytest -q tests/unit/test_documentation_runtime.py -k population-impact -m slow`,
and fix 4.8 and the section 8 paragraph to say so. The same goes for the study-level examples in
`docs/user-guide/conditional-effects.md:453-458` and `estimands.md:254`, which the fast documentation
tests run.

### 6. nit: W-p6's design omits the intermediate

W-p6 reads `PointTreatment(strata=("W2",))`. It needs `intermediate="Z"` and the stacked override.
Probe 13: `PointTreatment(outcome="Y", treatment="A", adjustment=("W1","W2"), intermediate="Z",
strata=("W2",))`, `LearnedRuleValue(intermediate=0.0)`, `estimate(..., cv_evaluation=False,
random_state=0, n_folds=5)` with the fixture learners, gives `ey_learned_rule[learned rule]` 0.5532,
equal to the r3 value.
