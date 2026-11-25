# X123 part (g) plan review (plan-g.md rev 1)

**Verdict: amend then implement.** 0 blocker, 2 major, 9 minor, 7 nit.

Reviewer: cloud subagent, 2026-11-25. Code read at `/home/user/wt-x123-a` (branch `claude/x123-a`,
HEAD `5120148c4`, main `6e5779da` plus part (a)). Probes ran with
`PYTHONPATH=/home/user/wt-x123-a/src /home/user/cleverly-tmle/.venv/bin/python <script>`, from
`/tmp/claude-0/x123/scratch-g/` (`r1.py` to `r4.py`, next to the planner's `p2.py` to `p5.py`).
Every probe printed `cleverly.__file__ = /home/user/wt-x123-a/src/cleverly/__init__.py`.

The theory holds. On a fixed grid the restricted mean is a fixed linear combination of risks the fit
targets, so the plug-in of the targeted risks is its TMLE and its curve is the same combination. The
remainder is a finite sum of the risks' product remainders. Refusing the drift engine is right. The
support design (separate level and difference kinds) is right, and the evidence the plan cites is in
the committed artifacts. What needs amending is the code plan. Two consumers of a longitudinal result
are not covered: the truncation replay and the structured keys. Several stated behaviours are also
wrong in detail.

## Verified plan claims

| plan claim | where | verdict |
| --- | --- | --- |
| A `RegimeContrast` study result cannot give an RMST: `KeyError: "unknown regimen 'one'; this fit reports []"` | `study.py:7144-7153` (prefix narrowing), `estimator.py:2339-2349` (`_levels`), `:2588-2590` | confirmed. `r4.py` printed `RegimeContrast rmst KeyError "unknown regimen 'one'; this fit reports []"` |
| `rmst`/`rmtl` arithmetic and `_linear` (repeat rule, derived bootstrap) | `estimator.py:2544-2846` | confirmed. Spacings are $g_k - g_{k-1}$, $k = 2..m$, paired with $F(g_{k-1})$. That is the plan's $\sum_{k=1}^{m-1}(g_{k+1}-g_k)F(g_k)$ |
| Uneven-grid value $7 - 1.5F(1) - 1.5F(2.5) - 3F(4)$ | test 1 | confirmed numerically. `r2.py`, grid `(1, 2.5, 4, 7)`: `rmst_regimen[one @ t=4] 3.2446304023536303`, manual `3.2446304023536303`. The name carries node 4, not τ = 7 (finding 2) |
| `_restriction` texts and the unit or wide `K + 1` rule | `estimator.py:2544-2577` | confirmed. It raises `ValueError`. `DataError` subclasses `ValueError` (`exceptions.py:163`), so moving it to identify keeps `except ValueError` callers working |
| `combine_support` checks one kind for every derived estimate | `_support.py:184-249`; `smooth_contrast` passes `kind="derived"` at `inference/results.py:542` | confirmed |
| `G14.survival` kinds `_LONG_BAND`, cells `survival_t5`, `rmst_5` | `_support_rows.py:4537-4545` | confirmed |
| `G11.nodes4` and `G12.nodes4` | `_support_rows.py:4495-4519` | confirmed. Both **already** list `derived` (`_LONG_BOOTSTRAP_UNBANDED`, `_LONG_DERIVED`, `:4141-4146`), so RMSTs there read supported today. The new kinds keep that label. No other survival row lists `derived`, so changing `rmst`'s kind demotes nothing (`grep -n "_LONG_DERIVED\|_LONG_BOOTSTRAP\|\"derived\"" _support_rows.py`: only G01, G02, G11.nodes4, G12.nodes4 and the G55 end-of-study rows) |
| Cell numbers | `tests/canonical/*/properties.csv` | confirmed: `rmst_5` 0.94896 / 1.0019 / 9,600, both controls pass; `rmst_survival` 0.949 / 0.9973; `rmst_contrast_survival` 0.94675 / 1.0047; `rmst_crossfit` 0.95275 / 1.0375; `rmst_contrast_crossfit` 0.95475 / 1.0348; 4,000 each; all `passed=True`. Also present and not mentioned in the plan: `boot_rmst_survival` 0.93475 / 0.9888 (G11.nodes4's bootstrap RMST cell; finding 5) |
| `rmst_rd` 0.9446, 0.9958, 3,200; "25 gated rows" | `continuous_survival_functionals/{properties,summary}.csv` | numbers confirmed (0.9446875, 0.99584, 3200). `summary.csv` has 25 rows, of which 9 are `rmst`/`rmtl` (nit 4) |
| Exact-time engine: field docs, construction checks, follow-up check, `restricted_weights / tau` | `survival/engine.py:423-428, 587-591, 1366-1376, 1385-1391` | confirmed |
| `ContinuousSurvivalResult` refuses an undeclared τ (`OFF_GRID_SHARE` 0.40) | `survival/result.py:1749-1762`, `:765` | confirmed. Its alternative names only the engine refit (finding 6) |
| Continuous route offers `tmle` only | `study.py:6145-6172` | confirmed |
| R-g1 site | `study.py:5027-5033` | confirmed |
| `_identify_continuous` requires `horizons=` | `study.py:4874-4878` | confirmed |
| Separable block in `available_methods` | `study.py:6084-6100` | present. Its comment says it *replaces* an earlier reason on purpose, not "keeps precedence" (nit 6) |
| `ENGINE_ONLY["restricted_horizons"]`, R10 text | `methods.py:1339-1350` | confirmed |
| R10 tests, `_STUDY_SET`, reach test | `test_method_engine_options.py:627-640, 642-661, 763-777, 780-806` | confirmed. LTMLE and SDR are already in the reach test, and `restricted_horizons` passes it today through `set(ENGINE_ONLY)` |
| `RMST_REFUSAL` text and its false reason | `drift.py:1311-1317`, `drift.py:9-14` | confirmed |
| `SurvivalCTMLE` inherits the parameter from `LTMLE` | `collaborative.py:1717-1844` | effectively yes. It has its own `__init__`, and `**refused` passes `restricted_horizons=` through to `LTMLE.__init__` (nit 1) |
| Requested horizons change no risk | planned LTMLE docstring | **false for `survival_model="hazard", targeting="one_step"`** (finding 3). True for iterated mean, the iterative hazard walk and SDR (`r1.py`, `r3.py`) |
| E-value: without a new refusal the branch could read an RMST difference as a Gaussian mean difference (`evalue.py:768`) | 3.5 | **false** (finding 4) |
| `truncation_curve` refits through `_refit_template` | 3.2, section 6 | **false** (finding 1) |
| `ParameterKey` restricted key carries `horizon=τ` | 3.1 | inconsistent with every other key (finding 2) |
| Sweep and plot anchors | `_capability_sweep_support.py:2807, 2826`; `test_plotting_result_matrix.py:79-90, 432-442, 863-874` | confirmed. No binned study kind exists to act as the "same study without the field" twin (finding 7) |
| Doc anchors | survival.md `:114`, `:291`; results-assessment.md `:158-161`; methods-learners.md `:257-261`; longitudinal-tmle.md `:1960-2011`; continuous-time-survival.md `:338`, `:593`; scope-and-refusals.md `:724`; evidence.md `:571`; roadmap.md `:692-718` | confirmed. The page list misses two pages (finding 8) |
| Theory, identification, influence curve, remainder | section 2 | confirmed. The bound $0 \le \mathrm{RMST}^{bin} - \mathrm{RMST} < \max_k(g_k - g_{k-1})$ holds because node $k$ covers $(g_{k-1}, g_k]$ (`study.py:1540-1542`), so $T^{bin} \ge T$. The unit-grid $\tau = K + 1$ case also stays under one gap. SDR's citation (Díaz et al. 2023, Theorem 4) matches `estimator.py:9667-9673` and `sdr.py:30, 45`. The linear-remainder verdict passes the audit: LTMLE and SDR have no reduced regression on an index, the drift engine (the one exposed path) is refused, and CTMLE's interval is already withheld |

## Findings

### 1. major: the truncation curve runs a replay, not a refit, and the replay raises on a stored restricted name

Plan 3.2 says `_refit_template` carries the field, "so `refit` ..., and through it `refute`,
`truncation_curve` and the bootstrap replicates, report the same names". Section 6 marks
`truncation_curve` supported "(the refits report the restricted names, test 8)".

Evidence. `longitudinal_truncation_curve` (`estimator.py:12119`) calls `_refit_bound(result, draw,
bounds)` (`:12264`, `:12276`; `_ratio_trim_curve` does the same at `:12051`, `:12071`). `_refit_bound` (`:11564`) replays the
recursion and rebuilds the estimates through `_estimates`. It then runs:

```python
missing = [name for name in result.estimates if name not in reported.estimates]
if missing:
    raise RuntimeError(f"longitudinal replay at bounds {bounds} omitted reported parameters {missing}")
```

(`:11712-11716`). `_fitted_replay_matches` (`:11772-11805`) also compares fitted and replayed
estimates name by name. A restricted name that `fit` adds after the recursion is never in
`reported.estimates`, so every truncation curve on a result with the field raises `RuntimeError`.
The refit template plays no part here. It is also `copy.copy(self)` (`:8322-8335`), so the
attribute is carried without any change, and test 8's mutation ("drop `restricted_horizons` from
`_refit_template`") cannot be written as stated.

Remediation. In 3.2, make `_refit_bound` rebuild the restricted estimates from the replayed risks
with the same function `fit` uses, before the `missing` check, and make `_fitted_replay_matches`
compare them. Another option is to drop restricted names from both sides and have the curve
compute them per row. Either way, section 6's `truncation_curve` row must say which. Test 8 then
asserts that a truncation curve row exists for the RMST name. Rewrite its mutation control as "set
`template.restricted_horizons = ()` in `_refit_template`" for `refute`, and add "skip the
restricted rebuild in `_refit_bound`" for `truncation_curve`. Audit the other whole-estimate
consumers in the same step: `validation/score.py:772` (finding 9), `validation/nuisance.py:1140`
(repeat spread, which reads `repeat_spread()`) and `sensitivity/positivity.py:1574`.

### 2. major: the restricted keys and names would mix grid times with node indices

Plan 1.1 names the outputs `rmst_regimen[d @ t=τ]`. Plan 3.1 gives a restricted `ParameterKey`
`horizon=τ` and widens the annotation to `float | int | None`. Plan 3.2 records τ in
`restricted_index`.

Evidence. On a gridded fit a parameter name keeps the **node index**
(`longitudinal-tmle.md:1003`: "A parameter name keeps the node index"). `rmst` names by `node`
(`estimator.py:2690-2693`, `_index(label, None, node, True)`). Every risk key carries the node
index (`study.py:7221-7230`, from `parameter_index`). `r2.py` on grid `(1, 2.5, 4, 7)` printed
`rmst_regimen[one @ t=4]` for `rmst("one", 7.0)`, with risk keys `horizon` = 1, 2, 3, 4. Under the
plan, one result would hold `risk_regimen[one @ t=4]` with `horizon=4` and `rmst_regimen[one @ t=4]`
with `horizon=7.0`. Both keys describe grid time 7, while a key with `horizon=7` would read as node 7.
Test 7 checks only that the key set equals the estimate set, so nothing would catch it. The lookup
by `(regimen, versus, cause, τ)` would also miss `rmst("one", 7)` against a stored `7.0`, or a unit
grid's integer node against a float.

Remediation. Store the node index `m` from `_restriction` in `ParameterKey.horizon` and in
`restricted_index`, and keep `horizon: int | None`. Normalize every lookup through `_restriction`.
Give the restricted rows of `to_frame()` their grid time in the `time` column (`estimator.py:3479-3486`
fills `None` today for a name outside `parameter_index`). Correct 1.1, 3.1 and the docs: the name
carries the node index, and τ is the grid time. Add a test 7 assertion on an uneven grid that a
restricted key's `horizon` equals the risk key's `horizon` at the same grid time.

### 3. minor: on the one-step hazard walk, extra horizons move the declared risks

Plan 3.2's LTMLE docstring says the field "changes no risk". Section 5 says moving the sum "changes
where it runs, not what it returns".

Evidence. `r3.py`: the held five-time `TimeToEvent` from `p3.py`'s law, `LTMLE(survival_model="hazard",
targeting="one_step")`, risk at t=3 with `horizons=(3,)`, `(1, 2, 3)` and `None`:
`0.38415750521778763`, `0.3841549469951105`, `0.3841530199439618`. The iterated mean and the
iterative hazard walk (`r1.py`) and SDR (`r3.py`) give identical values for all three horizon sets.
On that walk, the study's expansion of `horizons=` therefore changes the risks at the declared
horizons relative to the same study without the field. The engine docstring already says this for
the continuous walk (`engine.py:427-428`). The estimate is still a TMLE, because every risk below τ
is targeted. Only the stated invariance is wrong.

Remediation. Change the docstring and the survival.md text to say that on the one-step hazard walk
the extra times join the walk and move the risks slightly, as with exact times. Pin it in test 7
with a one-step hazard fit. Also say in the docs that each regimen and cause costs $K(K+1)/2$
sequential regressions on the iterated mean (`longitudinal-tmle.md:1000-1001`), so a τ late on a
fine grid is expensive. `planned_fits` already counts it through `_longitudinal_engine`.

### 4. minor: the E-value is already refused on every binned restricted name, and the stated reason is wrong

Plan 3.5 adds a refusal "Without it the branch selection could read an RMST difference as a
Gaussian mean difference (`evalue.py:768`)".

Evidence. A `LongitudinalResult` never reaches `:768`. `_select_evalue` (`evalue.py:600-640`) sends
a non-point result either to `_select_time_to_event`, which needs a pair of names in
`parameter_index`, or to the F16 refusal. `r4.py` printed, on both study results, for the string
`"rmst_regimen[one vs zero @ t=5]"`: "an E-value on a TimeToEvent fit reads the risk ratio of two
reported risks at one horizon ...". For the pair of RMST names it printed: "[...] are not risks this
fit reports". Restricted names stay out of `parameter_index` (plan 3.2), so both refusals keep
firing.

Remediation. Keep the new wording if it reads better, but cut the false rationale. Test 15 then
pins the refusal text and does not claim to prevent a misread. Dropping the code change and testing
the existing refusal is also fine.

### 5. minor: the derived bootstrap's kind is not decided, and an existing test pins it

Plan 3.3 adds `support_kind` to `smooth_contrast`, `linear_functional` and `median_derived`.

Evidence. A derived estimate's bootstrap summary takes its support from
`derived_bootstrap`, which hard-codes `combine_support(..., kind="derived")`
(`inference/results.py:1366`). The plan does not touch it. `tests/unit/test_ltmle_bootstrap.py:501`
asserts `"licenses no derived estimate" in derived.bootstrap.support.reason` for `rmst("always", 3)`.
`median_derived` needs no keyword, because its per-draw function (`linear_functional`) already
stamps the support (`results.py:704-781`).

Remediation. Decide which it is. Either the restricted kinds also govern the RMST's percentile
interval (pass `support_kind` into `derived_bootstrap` through `with_derived_bootstrap`; G11.nodes4
then licenses it through `boot_rmst_survival`, which needs to be in its cells), or the bootstrap
keeps `derived`, and the PR states it. List `test_ltmle_bootstrap.py:501` among the tests to
update. Drop the `median_derived` keyword.

### 6. minor: the exact-time refusal of an undeclared τ still sends a study user to the engine

Plan 1.4 leaves `ContinuousSurvivalResult.rmst`/`rmtl` unchanged.

Evidence. A study on `TimeToEvent(grid="continuous")` returns a `ContinuousSurvivalResult`
(`study.py:7094-7098`). Its refusal of a τ outside `restricted_horizons` has the alternative
"Refit ContinuousSurvivalTMLE with restricted_horizons=(τ,)." (`survival/result.py:1757-1762`). A
study user is therefore pointed away from the estimand field this part adds. Part (a)'s scope
names exactly this kind of route-blind advice (LS-S2). R-g9 fixes the binned counterpart.

Remediation. Add "or declare restricted_horizons=(τ,) on RegimeMean or RegimeContrast" to that
alternative, as R-g9 does, and assert it in test 10.

### 7. minor: the binned sweep kinds have no twin that exists

Section 6 gives the twin of `study_time_to_event_restricted` and `..._contrast` as "the same study
without the field". No such kind exists: `KINDS` holds no binned `TimeToEvent` study kind.
`STUDY_TWINS` (`_capability_sweep_support.py:2807-2813`) maps a study kind to an **engine** kind.

Remediation. Either add `study_time_to_event` (the study without the field) as a kind and as the
twin, or follow the `STUDY_TWINS` convention with an engine twin. The engine twin would be
`LTMLE(..., restricted_horizons=(τ,))` on the same data, which also checks study and engine parity
of the new field. Name the chosen kind and add it to `STUDY_TWINS`.

### 8. minor: two pages are missing from the docs list

`grep -rln "restricted_horizons\|\.rmst(\|RMST\|restricted mean" docs README.md` also returns:

- `docs/api/plotting.md:136-137`: "`curve(result, measure="rmst")` ... draws the restricted means at
  the times in `restricted_horizons=`". Plan 3.5 changes the binned curve, so this page must
  describe both routes.
- `docs/roadmap.md:1590` (X62 (g)) gives the RMST under `SurvivalDRTMLE` the reason "the joint
  curve of separately targeted horizons for a band or the RMST". R-g5 replaces that reason, so the
  roadmap must change with it (finding 10).

`docs/technical-reference/inference.md:295, 448, 452` list `rmst()` among the derived rules. A
stored restricted mean follows the same rules, so these lines need only a check. `inference.md:63`
says the continuous restricted mean takes the range-logit interval. The binned one stays on the
identity scale (`estimator.py` via `linear_functional`, and the measured cells use the identity
Wald interval: `full_refit_bootstrap_properties.py:318`). survival.md should not imply that the two
routes share an interval form.

### 9. minor: four witnesses are missing, and section 6 misreads `score_equations`

- Lookup: test 6 uses one τ, so a lookup that returns the wrong stored τ passes. Declare
  `restricted_horizons=(τ1, τ2)` and compare each stored value with its computed one.
- RMTL difference sign: tests 2 and 3 check the RMST difference against truth and the RMTL levels
  per cause, but nothing checks the RMTL difference's sign (`rmtl` subtracts the reference at
  `estimator.py:2830-2834`). Add the RMTL difference against `grid.rmtl_truth` to test 2, with the
  `versus` mutation applied to it too.
- `bootstrap.draws` entries: plan 3.2 writes restricted names into `bootstrap.draws` "by
  `linear_function`". Test 6 checks the derived percentile interval, which `with_derived_bootstrap`
  rebuilds from the risks' draws. A wrong weight in the stored draws column would pass. Assert
  `result.bootstrap.draws[rmst_name]` equals the weighted sum of the risks' draws.
- `score_equations` iterates every estimate (`validation/score.py:772`), so a restricted mean gets
  a row with its own `estimate.score`, the mean of the combined curve. Section 6 says it "lists the
  risks' equations". Pin the actual rows, and say in the technical reference that this row is the
  combination of the risks' scores.

Also: `forest` panels by scale only (`plotting/_forest.py:5, 22`), so a stored RMST (time units)
and the risks share one "level" axis. The test only checks that the names appear. Either keep
restricted names out of the default forest of a result that also holds risks, or assert a separate
panel. The continuous engine result has the same mix today, so record it as a limit if it is not
fixed here.

### 10. minor: R-g5's condition says a restricted mean of the drift fit is not "derived"

By linearity it is derived, exactly as for LTMLE, whenever every horizon below τ is targeted. The
real reason to refuse is the one the plan gives in its rationale: the drift reductions regress
residuals on estimated indices (`drift.py:9-14`), which is the linear-remainder pattern. The
linear-remainder audit does not cover this path (the drift engine postdates it; `grep -n -i "drift\|SurvivalDRTMLE" guide/linear-remainder-audit.md` finds only the DR-TMLE missing-outcome rows), and adding a target to it is out of this part's reach.

Remediation. Condition: "SurvivalDRTMLE reports no restricted mean. Its drift correction regresses
residuals on scalar indices of the initial fits (Díaz 2019, Section 5), a pattern whose remainder
has not been audited for any new target." Keep the alternative. Update `test_survival_drtmle.py:766`
(it matches "restricted mean survival time") and roadmap X62 (g). Recording SurvivalDRTMLE as an
unaudited path is outside (g), so pass it to the tracker as a note rather than blocking this part.

### 11. minor: the binned curve should not lose times it can still compute

Plan 3.5 draws only the stored estimates on a result with `restricted_horizons`. On an engine
result, or a study result with `horizons=None`, every risk is present. Today `_restricted`
(`plotting/_curves.py:1432-1467`) draws every grid time, and the plan would cut that down to the
declared τ. Draw the stored value where it exists, and compute the rest where the risks are present.
Fall back to stored values only when the risks are not.

## Nits

1. `SurvivalCTMLE` has its own `__init__` (`collaborative.py:1717`). The parameter reaches `LTMLE`
   through `**refused`, so say so instead of "inherits".
2. `BackdoorMeanContrast.expression`'s longitudinal branch is at `study.py:3374`, not `:3367-3368`.
3. `rmst_crossfit` coverage is 0.95275. Write 0.9528 or 0.953, not 0.9527.
4. "25 gated rows, all `rmst`/`rmtl` levels and differences": 25 rows in all, 9 of them restricted
   means. Reword.
5. `EXAMPLE_TARGETS` lists `cleverly.RegimeContrast` (`test_documentation_api.py:55`) and not
   `RegimeMean`. Section 7 can state this instead of "if".
6. The separable block replaces earlier reasons on purpose (`study.py:6099-6101`). Say that R-g5 and
   R-g6 apply after the existing blockers and do not override them. Do not cite the separable block
   as the precedent.
7. R-g8: a `RegimeContrast` result holds risk differences, and an RMST difference is linear in them
   ($-\sum_k \Delta_k \mathrm{RD}(g_k)$). R-g8 could compute the difference instead of refusing. The
   refusal is acceptable, but say why it was chosen (one code path through levels).

## Answers to the open questions

- **Q1 (field or new classes).** Field. It agrees with plan-a-review Q2, and on the exact-time route
  the risks and restricted means are targeted jointly, so one declaration is the honest one. The
  keys need the `measure` field and the node-index convention of finding 2.
- **Q2 (refuse the baselines).** Refuse. Decision 2026-11-14 bars extending non-TMLE estimators.
  Their engine `result.rmst()` stays.
- **Q3 (narrow the exact-time result).** No. Keep the convention for this part.
- **Q4 (incremental or modified policies).** Out of scope. Those estimands carry no such field, so
  nothing needs refusing.
- **Q5 (`SurvivalDRTMLE`).** Keep the refusal, with the condition of finding 10.
- **Q6 (engine-route label change).** Accept. State it in the PR and the release notes. It also
  covers the one-event RMTL difference on `G14.survival`.

## Checks with no finding

- Check 2 (theory): estimand, identification, influence curve and remainder are right. The
  linear-remainder verdict passes. The interval ships only on LTMLE and SDR rows with measured
  cells.
- Check 4 (scope): every extension is linearity of targeted risks. Point, end-of-study and repeated
  designs, drtmle and the baselines are refused explicitly. No choice trades quality for study time.
- Check 6 (studies): no new study is needed. `rmst_5`, `rmst_survival`, `rmst_contrast_survival`,
  `rmst_crossfit` and `rmst_contrast_crossfit` measured `result.rmst` on the same engine path
  (`point_survival_properties.py:297-298`, `full_refit_bootstrap_properties.py:315-318`), with the
  identity Wald interval. The exact-time route builds the call that `continuous-survival-functionals`
  measured.

## Commands behind the numbers

```text
$ PYTHONPATH=/home/user/wt-x123-a/src .venv/bin/python r1.py     # iterated_mean and iterative hazard
iterated_mean (3,)      ('risk_regimen[one @ t=3]', 0.3841503800922528, 0.028980872518011534)
iterated_mean (1, 2, 3) ('risk_regimen[one @ t=3]', 0.3841503800922528, 0.028980872518011534)
iterated_mean None      ('risk_regimen[one @ t=3]', 0.3841503800922528, 0.028980872518011534)
hazard (3,) / (1, 2, 3) / None   0.3841575046860278 (all three)
$ ... r3.py                                                      # one-step hazard walk and SDR
hazard one_step (3,)      0.38415750521778763
hazard one_step (1, 2, 3) 0.3841549469951105
hazard one_step None      0.3841530199439618
sdr (3,) / (1, 2, 3) / None  0.3841459764088675 (all three)
$ ... r2.py                                                      # grid (1, 2.5, 4, 7)
risk keys horizon: 1, 2, 3, 4
rmst_regimen[one @ t=4] 3.2446304023536303 ; manual 3.2446304023536303
rmst_regimen[one vs zero @ t=4] -0.8822961713923902 experimental None
$ ... r4.py                                                      # E-value and the contrast read
RegimeMean/RegimeContrast 'rmst_regimen[one vs zero @ t=5]' -> _EValueRefusal "an E-value on a TimeToEvent fit reads the risk ratio of two reported risks at one horizon ..."
RegimeMean/RegimeContrast (rmst pair) -> _EValueRefusal "[...] are not risks this fit reports"
RegimeContrast rmst KeyError "unknown regimen 'one'; this fit reports []"
$ python3 (csv) over tests/canonical/*/properties.csv            # cell numbers in the table above
```
