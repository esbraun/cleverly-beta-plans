# X394 · Keep each reported parameter under its own name
Rev 2, 2026-12-30

## 0. Sources read

- Base `fcae02df915bfdb07c1e94d8c87d6d709453331f`. Below, Python paths start at `src/cleverly/` and E means `longitudinal/estimator.py`.
- [Scope](scope.md), [original witness](collision.py), X389 and X390 archive entries dated 2026-12-30 and X389 independent change review, blocker 2. The overwrite predates the repair of component support.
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
Keep existing earlier declaration errors. No new setting, reserved word, relabelling or migration.

## 2. Rule and statistical argument

Preserve every number with its interval wherever the public key identifies one coordinate. One dictionary slot cannot return both values above. Dropping the interval or marking the answer experimental still returns the wrong number. Renaming a stored key silently changes the lookup contract. Refuse only such conflicts.
No change to identification, fitting, influence curves, nuisance choices or support criteria. For grid spacings d, RMST is τ − Σ d F over prior nodes and causes, RMTL is Σ d F for one cause, differences subtract the reference.
The influence curve and remainder each take the same signed sums with zero constant (E:3575–3605). No estimated index, new linear remainder or new interval claim arises.

1. In each independently keyed collection generate names from the same declarations and formatters as the writer. Before insertion keep a local name → owner map. At the first duplicate raise the error in section 1, even when assignments or values agree. Never split, trim, normalize or deduplicate away an owner. Keep late duplicate checks as backstops.
2. Grid fits use final report labels in declaration order, then separable labels. Check uniqueness across both and across cause positions separately. Keep existing curve delimiter checks. Resolve the reference by its declared position (default first ordinary regimen), using its **final** label R.
   Only for nonempty `restricted_horizons`, for every other label A test exact membership of `f"{A} vs {R}"` in the level set. Report the first shared RMST key at the first restriction node. This covers all causes and horizons because every level and difference has the same suffix grid, each measure has its own head and appending one fixed reference is injective.
   Use `restriction(tau, prepared.n_times, prepared.time_grid, "RMST")` for the node. Preserve invalid-time errors. No restriction means no shared stored head. A self-pair is never generated.
3. Where a short label is reused under distinct full keys, preserve both outputs. Resolve metadata by role and the actual reference, as in longitudinal/_target_descriptors.py:285–296. A possible pair against a different reference never owns the fitted pair's metadata.

## 2a. Early challenge

1. **Can it work?** [Oracle](probes/oracle.py) renames only the third regimen and tracks truth by coordinate with identical safeguards. Needed +2 correct stored rows, recovered +2. All ten accessor values, intervals and support labels equal the clean fit. Membership matched exhaustive key duplication in 360 ordered declarations, 24 positive, zero errors.
2. **Routes.** [Prototype](probes/routes.py) intercepted static reference resolution in memory. Six refusals across preview and fit on ordinary and all-zero events plus both refit routes, zero regression calls. Safe refit 1.858529. One-value, sparse, zero-weight, clustered, repeated and frozen-fold routes get T1–T2 below. Empty or invalid data may refuse first. Unconverged fits, bootstrap arithmetic and replay on valid inputs stay unchanged.
3. **Attack.** Two folds × two draws, 70 clusters, 20 zero weights, horizons 2 and 3 with bands and a byte round trip. 16/20 keys, 26 instead of 30 estimates per draw. RMST at 3 reads 0.246758 instead of 2.516878. A safe separator restores all 20.
4. **Stop** on a missed duplicate, a new refusal of a unique report (except RegimeContrast narrowing a colliding restricted fit, even though 8/8 values, intervals and support labels survived on BASE in both orders, because the raw fit loses two levels) or a change to a correctly assigned value, interval or support record. After two failed rules or any necessary loss for ordinary users, return the measured trade-off to the owner.

## 3. Code and audit of names

Use a private shared duplicate check in `targets/base.py:131–212` accepting an ordered iterable of (rendered string, role description). Keep checks linear in emitted names. No new public API.

**Grid survival and longitudinal results**
- Fit and preview share E:9170,9619,10097. LTMLE and SDR store restrictions (E:13482,13813). Preserve method refusals (study.py:8401, longitudinal/drift.py:1791) and inherited checks (riesz/longitudinal.py:1102). For untuned declarations check after E:9837 before plan resolution, using `regimens` plus `separable` (longitudinal/separable.py:355–363). For tuned declarations check immediately after E:9882 in both modes, before E:9896. Apply the same check before E:8912 for placebo preflight.
- Use `_check_tuned_declarations` labels including `, fold average` and the corresponding reference position (longitudinal/regimen.py:1485–1488,1513–1524,2690–2697). Preserve existing raw and suffix duplicate errors. Check across separable boundaries too, since those entries stringify separately.
- Keep E:9806–9822 refusing ` @ t=` on curves and `, ` on competing curves. Distinct integer nodes cannot alias (E:1289–1298,1406–1435). Duplicate rendered causes can overwrite fit keys (longitudinal/data.py:953,4714–4724, E:1549–1556). Check after elimination, before fitting. MSM terms are distinct (msm.py:822–828), with the cause as final field (E:7674).
- Risk levels and differences have different heads (E:6408,6492–6494,6753,6816). Their shared inner text currently gives order-dependent study keys even without restricted storage. In `study.py:10032–10082` key the forward map by (scale, label), omit self-pairs and read `result.estimates[alias].scale`. Keep restricted keys structured.
- Use that role and fixed reference also in `longitudinal/_summary.py:284–300` and the contrast-only error at E:3315–3324. Today a contrast can display as a level or its sides split incorrectly. In `longitudinal/_structural_summary.py:105–114` match the actual reference (longitudinal/structural.py:1430,3420) instead of the first plausible pair. `ey_reference` is a separate head.
- Share one private role and fixed-reference helper across these readers and validation/refute.py:2791,2868 (plasmode and simulated outcome), validation/_learner_longitudinal.py:268 (IPSI tilts). Compose names forward. Keep differences distinct from levels without restrictions too.
- Standalone derived contrasts, unstored restricted means, total incidence, bands, serialization and presentation-only joins introduce no shared fitted slot. Preserve them.

**Review split.** [X400](../X400/scope.md) owns all remaining work in rev 1 including T3, blips, exact times, mediation, point policies and strata. Treat AdaptiveIPTW strata loss as silent (5/6, 0.4153 replaced by 0.7779). Assert point arm codes directly since none of 18 clustered intervals moved.

## 4. Tests

- T1. Turn the reproduction and both orders into direct LTMLE and SDR and study preview/fit tests (study.py:9282–9299,9874–9916). Assert invalid declaration, shared key and both operands with zero calls to learners, tuner and fitted rule. Include default and explicit references, separable and fold-renamed sides, a nonreference pair, `a vs a`, no restriction and `switch vs usual`. Remove the guard to see the failure.
- T2. Compare safe runs by coordinate with the clean oracle through repeats, frozen refits (E:12075–12097), weights, clusters, bands, save/load, replay, bootstrap draws and component support (E:11922–11974,15887–15947). Check both restriction limits 2 and 3, rejected 1 and 4, spacing 1 versus 7 with points and endpoints scaling sevenfold. Check ordinary study keys and summary in both orders.
- Test the RegimeContrast exception and the four accepted look-alikes in review-probes/contrast.py. Check the three names in review-probes/plasmode.py for both validation routes (level 1, its contrast 1, always contrast 2) and review-probes/ipsi.py (level tilt 0.5 versus pair 2, 1).

## 5. Studies

[Screen](probes/studies.py) using `tests/studies/evidence/registry.py:610` found 0/249 registrations flagged. Read all manifests, 613 scenarios (3,241 cells), 4,240 summary and 420,964 property rows, 35 blip aliases and 299 literal inputs. Also generated the shared exact arm grid and both panel grids and checked the actual mediation interventions (`tests/studies/_mediation_incremental_law.py:91–96`).
No longitudinal study sets restricted_horizons. Dynamic labels absent from records remain unverified.
Zero predicted moves or reruns, no invalidated gate, new support claim, red cell or Recorded before entry. No new study, 0 study CPU-hours and no shards. Timed registry smoke 58.34 CPU seconds (0.0162 hours), attack loop 3.45 seconds. Recheck after implementation against these same declarations.

## 6. Plots and assessment

No new kinds, options, keys or matrix entries. Valid arrays and bands stay intact, corrected keys follow their owners and refits repeat the checks.

## 7. Docs

Update `docs/user-guide/survival-fitting.md:49` and affected API docstrings (study.py:3117,3155). Show a working rename with a separator. Explain the RegimeContrast exception there and in the handoff. No roadmap entry.

## 8. Order

Independent challenge first. Then failing tests, shared name checks, role-aware reads, targeted tests and docs, independent change review. X389/X390 are already present. No other dependency.

## 9. Open questions

None requiring a decision. Keep post-fit display aliases legal because they never compete for a stored slot.
