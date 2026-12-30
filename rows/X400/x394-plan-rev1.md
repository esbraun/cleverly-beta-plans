# X394 · Keep each reported parameter under its own name
Rev 1, 2026-12-30

## 0. Sources read

- Base `fcae02df915bfdb07c1e94d8c87d6d709453331f`. Below, Python paths start at `src/cleverly/` and E means `longitudinal/estimator.py`.
- [Scope](x394-scope.md), [original witness](collision.py), X389 and X390 archive entries dated 2026-12-30 and X389 independent change review, blocker 2. The overwrite predates the repair of component support.
- `CLAUDE.md`, Compatibility and Scientific changes, `docs/architecture-invariants.md:33,202` on independent checks and composing names forward, `docs/roadmap.md:227,366` on acceptance.
- `docs/development/contributing.md:152`, `testing-strategy.md:140,311` and `method-benchmarking.md:680` on tests and reruns. Planning rules in `guide/early-challenge.md`, `science.md`, `studies.md` (Sizing, Design rules, Red cells) and `step-prompts.md` section 1.

## 1. Scope and severity

Keep S2. A deliberately overlapping name can silently change a stored estimate and its interval. The defect is determined by declarations.
[Reproduction](probes/reproduce.py), 140 people, seed 0, split 17, two folds, `never=0`, `always=1` and `always vs never=(1,0)` at 2, gives 8 of 10 restricted keys.

| Read | Third level via accessor, 95% CI | Same name in estimates, 95% CI |
|---|---|---|
| RMST | 1.858529 [1.782276, 1.934782] | 0.057862 [−0.077604, 0.227467] |
| RMTL | 0.141471 [0.065218, 0.217724] | −0.057862 [−0.227467, 0.077604] |

Both read `experimental` with influence-curve inference. Only a sparse-influence warning fires. The later difference replaces the level, index and weights (E:3456–3478,3595–3608,11889–11920).
[Ordinary controls](probes/ordinary.py) touch 0/8 distinct-name fits across two orders, two study targets and labels `switch` and `switch vs usual`. All 4/4 clashing raw fits lose two levels.
`RegimeMean` keeps 4/6 restricted rows although `rmst` reconstructs the missing value here. `RegimeContrast` keeps 4/4. Narrowing comes too late (study.py:9958–9974).
An overwrite requires a duplicate key. No population frequency is known. See section 5 for the registered screen.

Refuse actual duplicate keys in preview and fit, including raw rows later hidden. Use `DataError` with `INVALID_DECLARATION` (exceptions.py:167).
Text for the witness is `Duplicate parameter 'rmst_regimen[always vs never @ t=2]' for level 'always vs never' and difference 'always' against 'never'. Rename one of these labels.`
Use the same pattern for other collisions, substituting the rendered key and the two role descriptions in generation order, quoting labels with `repr` and including cause, stratum, fold or position where relevant.
For exact time use `Duplicate survival parameter` as the opening. Keep existing earlier declaration errors. No new setting, reserved word, relabelling or migration.

## 2. Rule and statistical argument

Preserve every number with its interval wherever the public key identifies one coordinate. One dictionary slot cannot return both values above. Dropping the interval or marking the answer experimental still returns the wrong number. Renaming a stored key silently changes the lookup contract. Refuse only such conflicts.
No change to identification, fitting, influence curves, nuisance choices or support criteria. For grid spacings d, RMST is τ − Σ d F over prior nodes and causes, RMTL is Σ d F for one cause, differences subtract the reference.
The influence curve and remainder each take the same signed sums with zero constant (E:3575–3605). No estimated index, new linear remainder or new interval claim arises.

1. In each independently keyed collection generate names from the same declarations and formatters as the writer. Before insertion keep a local name → owner map. At the first duplicate raise the error in section 1, even when assignments or values agree. Never split, trim, normalize or deduplicate away an owner. Keep late duplicate checks as backstops.
2. Grid fits use final report labels in declaration order, then separable labels. Check uniqueness across both and across cause positions separately. Keep existing curve delimiter checks. Resolve the reference by its declared position (default first ordinary regimen), using its **final** label R.
   Only for nonempty `restricted_horizons`, for every other label A test exact membership of `f"{A} vs {R}"` in the level set. Report the first shared RMST key at the first restriction node. This covers all causes and horizons because every level and difference has the same suffix grid, each measure has its own head and appending one fixed reference is injective.
   Use `restriction(tau, prepared.n_times, prepared.time_grid, "RMST")` for the node. Preserve invalid-time errors. No restriction means no shared stored head. A self-pair is never generated.
3. Exact time uses separate heads for levels, differences and ratios. For each time generate all arm × cause levels and each nonreference × cause comparison with both `ate_regimen` and `rr_regimen`. Use cause None for one event. Test potential ratios even when zero risks may later omit them, since each duplicates the corresponding difference pattern.
   Baseline only, for each requested cut-off generate RMTL for both arms then the ordered pair by cause and RMST for both arms then the pair without cause. Check these too. Two arms exclude a third arm equal to their pair, but a comma can move the boundary between arm and cause. With no cut-off skip these rows.
4. Incremental mediation checks the complete ordered block list before allocation, including the natural block, each shifted block and its natural-mediator block. Reject `natural` and any simultaneous L and `L|natural mediator`. The suffix alone is legal. Static mediation checks the three formatted arm blocks after validating codes.
5. Point fits check final policy names and expanded component names in separate collections. For strata check the actual requested marginal aliases followed by each stratum's aliases, including collisions within conditional rows. Compare full strings. No hypothetical extra estimands, folds, contrasts or strata.
6. Where a short label is reused under distinct full keys, preserve both outputs. Resolve metadata by role and the actual reference, as in longitudinal/_target_descriptors.py:285–296. A possible pair against a different reference never owns the fitted pair's metadata.

## 2a. Early challenge

1. **Can it work?** [Oracle](probes/oracle.py) renames only the third regimen and tracks truth by coordinate with identical safeguards. Needed +2 correct stored rows, recovered +2. All ten accessor values, intervals and support labels equal the clean fit. Membership matched exhaustive key duplication in 360 ordered declarations, 24 positive, zero errors.
2. **Routes.** [Prototype](probes/routes.py) intercepted static reference resolution in memory. Six refusals across preview and fit on ordinary and all-zero events plus both refit routes, zero regression calls. Safe refit 1.858529. One-value, sparse, zero-weight, clustered, repeated and frozen-fold routes get T1–T2 below. Empty or invalid data may refuse first. Unconverged fits, bootstrap arithmetic and replay on valid inputs stay unchanged.
3. **Three strongest attacks** from [attack.py](probes/attack.py), all with distinct declared names.
   - Two folds × two draws, 70 clusters, 20 zero weights, horizons 2 and 3 with bands and a byte round trip. 16/20 keys, 26 instead of 30 estimates per draw. RMST at 3 reads 0.246758 instead of 2.516878. A safe separator restores all 20.
   - Arms `a` and `a, b`, causes `c` and `b vs a, c`. All 12 risk and difference names distinct, only 17/18 after adding lost time at 1.5. Preview succeeds, late ValueError. Safe causes give 25 estimates including ratios and RMST.
   - Finite mediation law, `natural` replaces 0.4899902 with 0.4836403 and turns total −0.006350 into zero. With `x` and `x|natural mediator` the first direct effect becomes 0.0082334 instead of 0.0011556. Both previews succeed.
4. **Stop** on a missed duplicate, a new refusal of a unique report or a change to a correctly assigned value, interval or support record. After two failed rules or any necessary loss for ordinary users, return the measured trade-off to the owner.

## 3. Code and audit of names

Use a private shared duplicate check in `targets/base.py:131–212` accepting an ordered iterable of (rendered string, role description). Keep checks linear in emitted names. No new public API.

**Grid survival and longitudinal results**
- Fit and preview share E:9170,9619,10097. LTMLE and SDR store restrictions (E:13482,13813). Preserve method refusals (study.py:8401, longitudinal/drift.py:1791) and inherited checks (riesz/longitudinal.py:1102). For untuned declarations check after E:9837 before plan resolution, using `regimens` plus `separable` (longitudinal/separable.py:355–363). For tuned declarations check immediately after E:9882 in both modes, before E:9896. Apply the same check before E:8912 for placebo preflight.
- Use `_check_tuned_declarations` labels including `, fold average` and the corresponding reference position (longitudinal/regimen.py:1485–1488,1513–1524,2690–2697). Preserve existing raw and suffix duplicate errors. Check across separable boundaries too, since those entries stringify separately.
- Keep E:9806–9822 refusing ` @ t=` on curves and `, ` on competing curves. Distinct integer nodes cannot alias (E:1289–1298,1406–1435). Duplicate rendered causes can overwrite fit keys (longitudinal/data.py:953,4714–4724, E:1549–1556). Check after elimination, before fitting. MSM terms are distinct (msm.py:822–828), with the cause as final field (E:7674).
- Risk levels and differences have different heads (E:6408,6492–6494,6753,6816). Their shared inner text currently gives order-dependent study keys even without restricted storage. In `study.py:10032–10082` key the forward map by (scale, label), omit self-pairs and read `result.estimates[alias].scale`. Keep restricted keys structured.
- Use that role and fixed reference also in `longitudinal/_summary.py:284–300` and the contrast-only error at E:3315–3324. Today a contrast can display as a level or its sides split incorrectly. In `longitudinal/_structural_summary.py:105–114` match the actual reference (longitudinal/structural.py:1430,3420) instead of the first plausible pair. `ey_reference` is a separate head.
- [Blip probe](probes/blip.py) shows `A` with level `b:c` and `A:b` with level `c` overwrite 1.098714 with 3.066339 and 1.069618 with 3.067098. Validate `blip_name` globally across nodes × levels × features just after parsing in longitudinal/structural.py:2318,2932,3158, before the writes at 3376–3388.
- For projections check `blip_name` over nodes × `_blocks(node)` × features in longitudinal/blip.py:1501–1507 (both calls at 1329,2128), mirroring 1797–1827. Check intermediate term names per node there too (512–525,1666–1686), including literal `reference` versus a level so named. Today duplicate terms fail at MSM construction. Distinct horizons append unique integers. Individual feature duplicates already refuse (longitudinal/_blip_features.py:272–275).

**Exact times and mediation**
- Share a generator beside `survival/result.py:863–965` mirroring 1107–1139,1182–1209 and `survival/longitudinal_result.py:1121–1164`. Call after `survival/engine.py:1780` and `survival/longitudinal.py:1959` with reference first. Today duplicate CIF, contrast or restricted keys raise only at assembly (result.py:979,1075 and longitudinal_result.py:1108). Panel fits have no restricted rows. Float tokens round-trip (_survival_time.py:4–6).
- In `estimators/mediation.py:1058–1068` use `incremental_block_names` (185–205). The present raw uniqueness test misses overwrites feeding subtraction at 1451–1486 and study keys at study.py:6562–6573. Check static AA, AC, CC with `block_name` after 1107–1112. For distinct printed arms they cannot coincide by cancellation or length. Direct, indirect, total and ratio effects have independent stems (166–221,1393). Both modes check before nuisance work (1211–1219,1294–1299).

**Point estimates, auxiliary maps and strata**
- Point levels, differences, odds and risk ratios use distinct heads and one reference, or one fixed learned side (targets/builtin.py:626–636,702–734,883–925,952–988,1044–1112, estimators/tmle.py:9426–9450). A bare `ratio` or `total` as an arm cannot replace them.
- In `estimators/tmle.py:5160` after target filtering, shared by preview, fit and AdaptiveIPTW (6484–6498, estimators/iptw.py:1192–1195), check requested built-in names. Repeat for newly requested retargets at 10012 and estimators/iptw.py:1756, using retained axes. Extract a pure generator of (alias, coordinate) from `study.py:9733–9848` for use with declarations or resolved axes, including learned orientation, terms, binary collapse only where `targets/base.py:768–780` collapses, then `stratum_alias` with `data/causal_data.py:1421`. Preserve custom target behavior.
- [Routes](probes/routes.py) shows `a][S=1` merging with the conditional row of `a`. TMLE raises late (estimators/tmle.py:928–943,10363). Unchecked writes can replace conditional entries (12316–12325, estimators/iptw.py:2089–2091). `a][S=9` still gives six rows for S=0,1.
- Use `estimators/_tuned_policies.py:283–298,764,988–1007,1052–1085` to share final labels. Append `, stratum caps` only for stratified tuned maps, then `, fold average` for fold targets including fitted policies. For fitted policies skip the caps suffix. Check final labels even without strata. In `check_point_tunings` at 856 also check expanded names, replacing each fold target with `name [fold k]` for k=1 through actual fold count, leaving others raw (interventions/fitted.py:242). [Three folds](probes/policies.py) give late errors on fold 1 and the average, success on fold 4 (interventions/policy.py:4504,4582).
- Prevent unrequested pairs from replacing fitted pairs in `estimators/_arm_leverage.py:868–884` and `estimators/_estimand_kinds.py:197–211,240–249`. With labels `("a","b vs c","a vs b","c")` the latter returns codes (2,3) even for (0,1). Key counts by the declared pair. Pass the resolved reference code into `_codes_read` (estimators/tmle.py:10012,10492 and estimators/iptw.py:1756,1856). Compose only comparisons to that reference, using regime positions for interventions and arm codes otherwise. Omit unknown arms as today.
- For ambiguous matches at estimators/_estimand_kinds.py:460–515 use the same alias → coordinate map. Read a level whole and a contrast in reported order. Keep the existing kind tests and unknown fallbacks. In sensitivity/omitted_variable.py:689–698 both learned directions currently compete. Generate only the reported direction, known first iff the rule is reference, natural first iff `_natural_course_flip()` (estimators/tmle.py:9423–9450). Fixed-reference maps in _support.py:3826,6100 and sensitivity/missingness.py:359,388–391 already select one orientation.

**No shared stored slot**
- Standalone contrasts and ratios can repeat display text across calls. They read the requested inputs and return a fresh estimate without inserting it (E:2961,3195–3206,3270–3286, estimators/base.py:1498–1521,1778–1800, estimators/mediation.py:556–593,654). Same for unstored RMST/RMTL (E:3467–3478). Point support checks the forward native interval (estimators/base.py:1633–1648). Keep exact-time reverse `derived:` fallback and explicit ratio masking refusal (survival/result.py:1478–1504,1545–1555,2055–2062).
- `incidence_total` is temporary and `total` a column (E:3919–3939). Bands read full estimate keys, excluding restricted means and exact ratios (study.py:9963, survival/longitudinal_result.py:1165–1170, _support.py:7107–7118). They inherit earlier loss only. Serialization preserves the maps as supplied (estimators/serialize.py:118,195,322,347).
- Plot labels, diagnostics and synthetic truth do not insert fitted parameters (plotting/_curves.py:707–725, plotting/_continuous_curve.py:139, sensitivity/balance.py:939, datasets/exact_times.py:174–207, datasets/longitudinal.py:697). Validation may report an ambiguous description as unnamed (validation/_fit_record.py:58–81). Leave presentation-only joins outside the stored-key check.

## 4. Tests

- T1. Turn the reproduction and both orders into direct LTMLE and SDR and study preview/fit tests (study.py:9282–9299,9874–9916). Assert invalid declaration, shared key and both operands with zero calls to learners, tuner and fitted rule. Include default and explicit references, separable and fold-renamed sides, a nonreference pair, `a vs a`, no restriction and `switch vs usual`. Remove the guard to see the failure.
- T2. Compare safe runs by coordinate with the clean oracle through repeats, frozen refits (E:12075–12097), weights, clusters, bands, save/load, replay, bootstrap draws and component support (E:11922–11974,15887–15947). Check both restriction limits 2 and 3, rejected 1 and 4, spacing 1 versus 7 with points and endpoints scaling sevenfold. Check ordinary study keys and summary in both orders.
- T3. Use the remaining probes as paired regression cases with clean renames. Include exact panel contrasts, reverse ratios and zero risks, each mediation overwrite in both orders, blip and stratum aliases, policy suffixes and a four-label clustered point contrast. Compare values, influence arrays, SEs, intervals, labels and owner codes with a small absolute tolerance (1e−10 for numeric comparisons). Require early errors with fit spies and keep late guard mutations (tests/unit/test_continuous_survival_functionals.py:884–928, test_continuous_longitudinal.py:1270).

## 5. Studies

[Screen](probes/studies.py) using `tests/studies/evidence/registry.py:610` found 0/249 registrations flagged. Read all manifests, 613 scenarios (3,241 cells), 4,240 summary and 420,964 property rows, 35 blip aliases and 299 literal inputs. Also generated the shared exact arm grid and both panel grids and checked the actual mediation interventions (`tests/studies/_mediation_incremental_law.py:91–96`).
Only continuous-survival-functionals spelled out restricted names in the screen. The same arms and causes cover continuous-survival-early-interval (tests/studies/continuous_survival_early_interval.py:247–252). The five studies with conditional rows lacking a corresponding marginal in the screen have ordinary stratum suffixes. This is a declaration screen. Dynamic labels absent from the records are unverified. No replicate tables needed.
Zero predicted moves or reruns, no invalidated gate, new support claim, red cell or Recorded before entry. No new study, 0 study CPU-hours and no shards. Timed registry smoke 58.34 CPU seconds (0.0162 hours), attack loop 3.45 seconds. Recheck after implementation against these same declarations.

## 6. Plots and assessment

No new kinds, options, keys or matrix entries. Valid arrays and bands stay intact, corrected keys follow their owners and refits repeat the checks.

## 7. Docs

Update `docs/user-guide/survival-fitting.md:49`, `survival-exact-times.md:237`, `docs/technical-reference/point-treatment-tmle.md:110` and affected API docstrings including `study.py:3117,3155,4108`. Show a working rename with a separator. No X394 entry in `docs/roadmap.md`.

## 8. Order

Independent challenge first. Then failing tests, shared name checks, role-aware reads, targeted tests and docs, independent change review. X389/X390 are already present. No other dependency.

## 9. Open questions

None requiring a decision. Keep post-fit display aliases legal because they never compete for a stored slot.
