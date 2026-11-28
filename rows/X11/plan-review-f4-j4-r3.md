# Review of plan-f4-j4.md, rev 3

**Verdict: amend then implement.** Blocker 0, major 3, minor 2, nit 1.

Narrow repeat review. It checks the rev 3 fixes (`git -C /home/user/cleverly-beta-plans diff d03a205 c57050b -- rows/X11/plan-f4-j4.md`)
and reviews the new R6 in full. Everything earlier reviews accepted stays accepted. Code is
cleverly-tmle 415fca9. Probes ran from the cleverly-tmle root with `PYTHONPATH=. .venv/bin/python`
on the `test_learned_rule_intermediate.py` fixtures (`cde_frame`, `fit_cde`, `FIT`). The scratch
scripts were deleted afterwards. Each probe below is described well enough to rerun.

Probe 8 reproduces exactly. Part 1 at Z = 1 gives `ey_learned_rule[learned rule][W2=1.0]` 0.5248
(0.511, 0.538) with epsilon 0 for that stratum, and `ey_known_regime[always 1][W2=1.0]` 0.3749.
Part 2 at Z = 1 gives 0.4752 (0.429, 0.521). The shipped behaviour is a defect: the target is not
identified there and a number with an interval comes back. R6 is the right kind of fix. Findings
1 to 4 are about where it sits and what it covers.

## Previous findings

| # | r2 finding | status in rev 3 | evidence |
| --- | --- | --- | --- |
| 1 | blocker: plain part prints "against the exact null" | resolved, no finding | 3.5 builds the level's plain part in its own branch ("beside the estimated reference {ref}", no null, no degrees of freedom), `_placebo_record` takes `level_reference`, and W-p4's negative check drops the exemption and also bans "p-value" |
| 2 | major: R3 misses the reachable failure | the check is designed correctly (it uses `arm_share` on Z per stratum code, which the targeting step at `tmle.py:7099-7112` also uses). It is no longer reachable from a public fit once R6 lands as written. See new finding 2 | — |
| 3 | minor: from-scratch build drops labels | resolved, no finding | probe: `cde_frame(800, 0)` sorted so the first row has `W2 = 1`, fitted with `strata=["W2"]`, `cv_evaluation=False`. `from_arrays(..., strata=np.array([d.strata_levels[c] for c in d.strata], dtype=object), strata_names=d.strata_names, ...)` gave derived levels `((1.0,), (0.0,))` equal to the fit's, `codes equal True`, and labels `['W2=1.0', 'W2=0.0']` on both. The module's assertion holds |
| 4 | minor: printed p-value | resolved, no finding | 3.5 sets `statistic_pvalue=None` at a level. W-p4 asserts it |
| 5 | nit: build arguments | resolved apart from a field name, new nit 7 | — |

## New findings

### 1. major: in `TMLE.fit`, R6 in `_single_preflight` runs after the shared nuisance learners

Evidence. `_fit_prepared` (`tmle.py:2109-2133`) runs `_intermediate_preflight` (`:2808-2830`), then
`_prepare_shared` (`:2125`), which fits every nuisance learner for both levels (`:2847-2860`). Only
after that does it call `_fit_single` per level, and `_fit_single` is where `_single_preflight`
runs (`:3601`). The base estimator shares nuisances (`_shares_nuisances_across_levels`,
`:2832-2840`), so `TMLE.fit(..., intermediate=)` and every study fit (`study.py:7880`,
`estimator.fit(self._study.data)`) meet R6 only after the learners. The paths 3.7 lists as
"before any learner" are either planning paths (`:2267`, `:2283`, `:2980`) or this post-learner
call (`:3601`). W-r6-1 asserts zero learner calls for the stratified table, so as written it fails.
The gate does not pass for a wrong reason, but the plan's placement claim is false. One more
issue: 3.7 puts R6 *before* `_preflight_fit_configuration`. In `refit` and `planned_refit`, R6
would then preempt every configuration refusal. In `fit`, the configuration refusal comes first,
from `_intermediate_preflight`. So the two paths would order the refusals differently.

Remediation. Call the check from `_intermediate_preflight`, after `_preflight_fit_configuration`,
for the levels the call fits. `_plan_prepared` reaches it through the same method (`:2249`). Keep
the call in `_single_preflight` for `refit` and `planned_refit`, also after
`_preflight_fit_configuration`, so the order is the same on every path. Then W-r6-4 holds by
construction. Have W-r6-1 spy on learners for both `TMLE.fit` and the study fit.

### 2. major: refusing "the call as a whole" refuses an identified level that the request reads, the remedy names an option that does not exist, and R3's data source becomes unreachable

Evidence. Every public level fit fits both levels: `_fit_prepared` loops over `levels = (0.0,
1.0)` (`:2122`), and the study fits both and then selects `result_set[functional.intermediate]`
(`study.py:7880-7885`). Take `LearnedRuleValue(intermediate=0)` or `ControlledDirectEffect`
at level 0 on probe 8 part 1. It reads only level 0, which is identified (every stratum holds
both arms at Z = 0). The shipped fit returns 0.5532 (0.49, 0.615). Under R6 as written, level 1
fails, so this request is refused. The remedy "Fit only a level ... (intermediate=0)" names no
real option. On `TMLE.fit`, `intermediate=` is the column name. On the study estimand the user
has already passed `intermediate=0`. The only single-level route is `TMLE.refit(data,
intermediate_value=0.0)` (`tmle.py:2944`), which W-r6-1 ("at level 0 alone"), W-r6-2 and W-p6
("fitted at level 0 only") would silently depend on. There is a consequence for R3. A public fit
that passes R6 holds every arm at both levels of Z in every stratum, so it holds both levels of Z
in every stratum. R3's data check then never fires on such a fit. The source rev 3 calls
"reachable" is reachable only through `refit`.

Remediation. Decide per level. Option one is a `levels` argument on `_fit_prepared`, which
`_prepare_shared` already takes (`levels`, `:2843`). The study passes its own level, and
`TMLE.fit` keeps both levels and refuses with R6 when either fails. The R6 remedy then names
the study estimand at the other level, or `refit(..., intermediate_value=)`. Option two has the
result set hold the failed level's refusal and raise it when that level is read. Either way, a
request for the identified level runs and equals the shipped value at `abs=1e-12`, and R3's data
source stays reachable through the study at level 0. W-p6 should build its fixture that way. If
neither option is taken, relabel R3's data source as defensive, build W-p6 with `refit`, and say
in 2.4 that R6 refuses a study request at an identified level.

### 3. major: R6 misses a cell with rows but no observed outcome

Evidence. With `delta=`, the level fit reads E(Y | A = a, Z = z, Delta = 1, W). 3.7 counts rows
with A = a and Z = z whatever their Delta. Probe: `cde_frame(800, 0)` with `D = 0` and `Y = NaN`
on all 254 rows with (A = 1, Z = 1), and `fit_cde(f, {**FIT, "delta": "D"}, cv_evaluation=False,
cross_fit=False, learned_rule=None, estimands=("ey", "ate"), missingness_learner=LogisticRegression())`
gives at Z = 1 `ey[1]` 0.5752 (0.562, 0.589) and `ate` 0.0376 (-0.028, 0.105). That is the same
defect as probe 8: a number for a target with no data in its cell, here with a narrower interval
than the other arm's. R6 passes this table. Learned-rule and cross-fitted CDE fits refuse `delta=`
already (F27 and the cross-fit CDE refusal), so the reachable case is the arm CDE without cross-fitting.

Remediation. When `data.delta` is set, add `data.delta == 1` to the cell mask. Phrase the
condition as "no positive-weight observed outcome with {treatment} = {arm} and {intermediate} =
{z}". Add a W-r6 case with the table above, plus a control in which one observed row in the cell
passes.

### 4. minor: without strata, R6 refuses a known-regime fit that is identified and correct today

Evidence. 2.4 requires every arm "also for a fit of one static regime that reads one arm only",
and gives `_strata.py:644` as the reason. That rule is about the stratum targets
(`refuse_empty_stratum_folds`), and nothing like it applies without strata. Probe:
`cde_frame(n, 0)` with `Z = 0` on every `A = 0` row, so the (A = 0, Z = 1) cell is empty, fitted
with `learned_rule=None, interventions=[Static(1)]`, `cv_evaluation=False`. At Z = 1 it gives
`ey_regime[always 1]` 0.4409 (0.382, 0.502) at n = 800 and 0.4107 (0.399, 0.422) at n = 20,000.
The intact table gives the same values to four places, as it should, because Static(1) at Z = 1
reads only the (1, 1) cell. R6 would refuse it, naming arm 0.

Remediation. Without strata, require only the arms the targets read: all arms for a learned
rule, an optimal rule or an arm estimand, and for known regimes the arms with positive regime
density on some row (known regimes read W only, so this is a data check that needs no learner).
Keep every arm per stratum, which matches `absent_arm_error`. If the plan keeps the rule
conservative, 2.4 should say it refuses an identified target and why, cite no stratum rule as the
reason, and add a witness of the refusal.

### 5. minor: bootstrap replicates bypass R6, and jackknife refits change status

Evidence. 3.7 says the bootstrap refits "meet the same check". `_bootstrap_point_estimates`
(`tmle.py:8208-8245`) calls `_nuisances` and `_retarget_detailed` directly, with no
`_single_preflight`. A replicate that empties a cell still enters the bootstrap distribution with
an extrapolated value. The cluster jackknife refits through `refit` (`:3920-3929`), so after R6 a
left-out cluster that empties a cell becomes a recorded failure, and the estimate withholds its
interval (`jackknife_refit_plugin`, `:3946-3953`). That is the right outcome, but it is a change
to shipped output that section 5 and the release-notes sentence do not mention.

Remediation. Either call the check per replicate and treat its `DataError` as the bootstrap treats
any failed replicate today, or drop "bootstrap" from 3.7 and record the gap. Name the jackknife
status change in the PR body and release notes.

### Studies (R6): no finding

Evidence. The registered level studies are `canonical_cde_tmle`, `cde_tmle_properties` (smallest
n 500), `learned_rule_intermediate(_properties)`, the `intermediate` setting of
`learned_rule_optimal_compositions`, `ovb_limit_coverage` O2 and `projection_evidence` (smallest
n 2,000 or more otherwise). All draw Z and A from expit laws with positivity, and none combines
strata with an intermediate: X28 refuses that under the `cv_evaluation=True` the learned-rule
studies use. `support_cases.py` only prepares data and resolves estimands (`_build`,
`:318-337`), so no fit reaches R6. No study can move unless finding 3's Delta mask meets a study
cell with no observed outcome, which these laws make negligible.

The implementer's check stays, extended with the Delta mask of finding 3.

### 6. nit: `weight_spec` has no `weights_type` field

`WeightSpec` holds `kind`, `estimated`, `name` and `scale` (`data/weighting.py:380-383`). 3.5
should read "`weights_type=d.weight_spec.kind`, `weights_estimated=d.weight_spec.estimated`".
