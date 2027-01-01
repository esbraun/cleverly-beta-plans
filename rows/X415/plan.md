# X415 One invariance battery
Rev 1, 2027-01-01

## 0–2. Contract
BASE ab7b9df6ae9d323ca24831803b1a2ad1e06a211b. Read scope.md, audit.md for existing tests, evidence.md for measurements and cost.md for timings. Source locators below omit src/cleverly/. Follow CLAUDE.md:79 and docs/development/testing-strategy.md:140,187. No change to estimands, identification, influence functions, remainders, public refusals, docs, plotting or assessment capabilities. No new study or screen under guide/cautions.md §4.

## 2a. Early challenge
- Feasible. The search and 148 tests leave most cells open. The same fits can be paired, including with verified subject folds. Stop without building if review finds existing paired coverage of most cells. Block build if a mutation survives or an unowned mismatch remains.
- Cross-fitting and clustering get separate shuffles. Weights get scale and deletion. Compare all returned contrasts. The silent node and near-constant score exercise sparse support and refusal. Repeats, bootstrap refits, stored copies, deliberately empty arms and induced nonconvergence stay untouched. Never discard an unexpected nonconvergence.
- Hardest case X410 loses 2.65 baseline SE on an endpoint with no change to the point or status. Keep it visible. Challenge independently before code, then review the implementation under guide/early-challenge.md.

## 3. One module
Add tests/unit/test_estimator_invariances.py. Parametrize fresh pairs by route/change/design. Use probes/check.py:13,28,143,160,173,186,205 as the exact recipes including sample sizes, seeds, learner settings and columns. Build the transformed frames explicitly at the public inputs shown there. No source patching in CI. Reuse the builders' data helpers and copy their fit calls with a frame argument where needed. Remove their warning suppression. Keep shipped fold limits and n_jobs=1. No import from plans.

Every row gets B. Names are suffixes of fit_ in tests/unit/_capability_sweep_support.py:120–3413 except analytic rows in tests/unit/_riesz_kinds.py:50,145. Additional cells below are exhaustive. Dash means B alone. Use the overrides in check.py:53–69 for SDR, curve_projection and continuous_survival.

Family | Routes | Additional cells
---|---|---
Point | ordinary | S, point U Y A W fold, clustered B S C, multi_arm rename, X388, X381
Point | ctmle_ordered drtmle iptw analytic_ate | X356 on drtmle only
Longitudinal | ltmle | S, X382, X410 known failure
Longitudinal | ipsi gcomp ipw | S each
Longitudinal | sdr gformula analytic_regimen | -
Time to event | survival_drtmle survival_ctmle | -
Structural and blip | snmm blip_projection | -
Trial, mediation, dose | atmle mediation_interventional dose_response | -
Continuous | continuous_survival continuous_longitudinal | T on survival only
Effect modification | curve_projection curve_projection_drtmle curve_projection_ctmle_oat curve_ep | -
Exposure ranking | exposure_ranking exposure_ranking_drtmle exposure_ranking_ctmle | -

One representation change crosses all methods without changing learned inputs. Target further changes where their mechanisms differ, avoiding arbitrary refits of scale-sensitive learners or randomized histories. Functions wrapping the same engines share rows. fit_regimen and fit_mechanism are recursion components (longitudinal/sequential.py:1809,5867). Strategy, target and learner variants share their method.

Use tests/unit/test_sweep_coverage.py:116,155. Declare a method and result tag per B builder and assert both against covered(fit) on each side. Compare their unions exactly to method: and result: from universe(). Survival subclasses share longitudinal/tmle (longitudinal/drift.py:1717 and collaborative.py:2309), require their own builders too. Pin the engine: set from universe() separately in the table at build time, including full strategy suffixes. For a new tag require a B pair or an explicit row-owned reason, reject stale exceptions. Start with none. Also compare public estimator class names in estimators, longitudinal and survival __all__ with the table by selecting classes with callable fit, excluding CoxHazard and StratifiedNelsonAalen (hazard learners). No second source scan. Test guard by removing iptw and adding a fictitious method to the required set.

## 4. Assertions and changes
- Compare by mapped key sets, never by order as in the probe. B casts the first observed 0/1 column in A,A1,Y,X1,W,event order to bool (nullable boolean if missing). Assert changed dtype and equal values and masks. S uses permutation 23, C reverses whole cluster blocks, fold reverses within the five assignments of random_partition(seed=23). Assert nonidentity, same subjects per fold after inverse permutation and identical returned plans' assignments. Never transplant a bound fingerprint (learners/crossfit.py:572). Compare scalar summaries independent of order.
- Point U uses 3+8W1, Y uses 7+4Y, A swaps arms, W multiplies by 7. Use point() exactly. Map ATE and endpoints by /4 for Y, negate and reverse endpoints for A, SE by absolute factor. Multi-arm maps sorted levels to a,b,c, translate level tokens including reference back. T multiplies event and censoring times and horizons by 8. Map time keys back and divide restricted means, differences, errors and limits by 8. Risks unchanged (survival/result.py:1234,1254). Fixed time origin zero.
- X356 compare cate_projection[v] times .9 for 98.2+.9v, X388 msm[V] times 1e-6. Apply positive factors to SE and limits too. Do not compare a shifted intercept as if it were unchanged. Use tests/unit/test_drtmle_projection_coding.py:47 and test_projection_units.py:92. Include the two normalized rank boundary pairs in evidence.md via msm.check_projection_rank (msm.py:209), require DataError on both at 50001.
- X381 hold the nuisance fit via test_score_silent_cells.py:571. Compare calibration[S] times 8 at 17 spacings. At 16 both raise DataError. Keep the floor pair as a directional guard (first finite slope, second DataError). No prose assertions. X382 compare risk_regimen[a @ t=2] in both recursions, n=585 to k=468, as evidence.md and check.py:125–133. Assert raw SE squared equals node plus influence variance before conversion. Check node reach 1/3 or 5/18 respectively to 1e-8 absolute.
- X410 use both recursions and order 4 only, same key. Require finite outputs, risk 1/6 within 1e-9, unchanged status and warnings. Only if the SE and interval comparison fails with a smaller shuffled SE and nested interval, call pytest.xfail with X410, design and both vectors. If equal, pass and report the obsolete exception for removal when X410 lands. Every other difference fails normally. For any new defect record severity and minimal replay in its own row before adding a similarly narrow exception.
- For every selected estimate compare psi, supplies_inference, inference and support.label, interval scale, SE and both CI limits when available (inference/influence.py:3934,3973,4036). Otherwise require identical withholding and CapabilityError on access where the property refuses. Compare result status and inference_status when present. Compare ranking entries by candidate and parameter. For curves compare in_sample by subject, status and inference_status (effect_curves.py:1108), and underlying estimates when exposed. No invented interval.
- Compare emitted library warning category multisets and stored category/count multisets separately (_warnings.py:54), never text. After X413 replace retired labels by sorted caution, reason, count and affected column, including missing-count state. Keep withholding reasons and distinguish plain interval, cautioned interval and no interval. Preserve current warnings until then.
- Require finite values and identical shapes. For each mapped component use absolute gap <= 1e-6 times baseline SE, no relative-to-point term. For zero SE, withheld points and unitless curve values use 64 eps times max(1,abs(base)) instead. Derivation and correction in evidence.md. Print route, change, key, field, both values, gap and allowance. Mutate a limit by two allowances, remove a warning and flip a status to check the comparator.

## 5–9. Delivery
Use every (tests/tiers.py:643), cost.md plus two 2x2 rank checks. No new markers or budget edits. Run the module alone on locked 3.13 and the full interpreter matrix in CI. Repeat the three isolated reversions in evidence.md against the module and require the named failures, then restore clean sources. No library repair here. Open question whether to wait for X413. Proceed now with the BASE contract and switch atomically when labels retire.
