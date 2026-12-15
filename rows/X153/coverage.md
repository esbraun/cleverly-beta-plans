# X153 coverage

Pinned cleverly-tmle `952a8ccf` for p01-p06 and the first scale cells; `5535a74b` (main,
2026-12-15) for p03 (rerun), p07-p09 and the later cells. The C-TMLE and DR-TMLE code changed
between the two pins only in error types (X169-F4, X147-F13) and the scikit-learn port; every
candidate finding was rechecked at `5535a74b`. Findings are in
`external-review/library-audit-2026-12-06/findings/X153-F<n>.md`.

## Promises (C1, from [promises.md](promises.md))

| id | verdict |
| --- | --- |
| P1 targets ate, ey, ey1, ey0, rr, or | pass (p02) |
| P2 selection_estimand refusal | pass (p03) |
| P3 deterministic path | pass (p02, every strategy) |
| P4 `planned_fits` exact / upper bound | pass (p02 spy learners; smoke-greedy 40,912 = 40,912) |
| P5 work counts and "Search work" line | pass (p02) |
| P6 selector paths withhold SE/CI/p; derivative reports TMLE status | pass (p02, p07) |
| P7 `id=` refusals; clustered `available_methods` | pass (p03) |
| P8 fold targeting, cv_evaluation refused | pass (p03) |
| P9 stratify_by="treatment" | pass (p03) |
| P10 cross-fitted continuous needs q_bounds | pass (p03) |
| P11 selection-split arm preflight | pass (p03) |
| P12 selection_split labels and fold count | X153-F5 (misleading reason for 1-based labels) |
| P13 lambdas | pass (p03) |
| P14 patience | pass (p03) |
| P15 ordering/candidates names | X153-F3 (unknown candidates name, raw error), X153-F4 (repeats accepted) |
| P16 oat refuses treatment_adjustment; selectors search W_g | pass (p03) |
| P17 incremental | X153-F6 (docs disagree on the reason) |
| P18 omitted-variable outputs | pass (X175 p06/p13; X175-F1 fixed in #1028) |
| P19 retargeting holds the selection; continuation score zero | pass (p04: discrete-path psi equals a hand TMLE on the chosen set to 1e-13 after the documented `g_bounds`) |
| P20 search size and cache bounded or guarded | X153-F1 (cache, blocker), X153-F2 (cost statement, major) |
| P21 equations (8), (9), (10) solved | pass (p01: in sample, foldwise, pooled, about 1e-11) |
| P22 curve D = D* - D*_Q - D*_g; psi = plug-in | pass (p01: 1.8e-15) |
| P23 guard=() equals TMLE | pass (p01, bit for bit) |
| P24 crossed guard | pass (p01) |
| P25 foldwise refusals | pass (p05) |
| P26 slot refusals | pass (p05) |
| P27 DR-TMLE `planned_fits` upper bound | pass (p05: 14, 240, 370 against bounds 308, 1,560, 1,540; R0 1,010 and 3,080 against 3,170 and 3,080) |
| P28 DR-TMLE fit multiplier | pass, information: about 100 fits per TMLE fit at R0 (1,010), 53 s, overhead 39 s, 0.5 GB |

## Common checklist

| item | verdict |
| --- | --- |
| C1 promise inventory | done, promises.md |
| C2 correctness | pass. p01 (DR-TMLE exact identities), p04 (C-TMLE hand TMLE on the selected set; 200-draw Monte Carlo on an instrument law, truth 0.1800: greedy bias +0.0004 (MC se 0.0026), OAT +0.0013 (0.0024), TMLE with all covariates +0.0016 (0.0035); greedy SD 0.037 against TMLE's 0.049, the promised gain from leaving the instrument out). The TMLE-vs-one-step ladder is X145's shared check |
| C3 input edges | pass for n below folds, 1% treated, constant/duplicated/separating covariates, NaN/inf, category/string/bool covariates and a rare level, string/bool treatment, constant outcome, p > n, polars and pyarrow, dotted names, zero and negative weights (p07); X153-F7 (derivative raises a bare ValueError on a sparse arm and on separation) |
| C4 refusals | p03 and p05: every refusal names what is missing before the first learner, except X153-F3 (raw error) and X153-F7 (bare ValueError, after the fits). DR-TMLE's `method="drtmle"` string route refuses with the wrong message: X182-F4 (owned by X147), not refiled |
| C5 labels | pass. Selector paths read their C01/C05 rows or experimental with a nearest row; derivative and in-sample TMLE take `sparse_arm_plugin` below the in-sample floor as documented (p08); DR-TMLE takes the arm floor and score-failure labels (p07). No composition read `supported` without a row |
| C6 scale | X153-F1 (memory), X153-F2 (time); evidence in `rows/X140/audit-evidence-X153.md`; DR-TMLE within thresholds at R0 |
| C7 API | pass: summary, to_frame, repr, plot, save/load round trip (psi and summary equal) for greedy, ordered, oat, derivative and DR-TMLE; NumPy global RNG and warning filters unchanged (p07). guard="Qg" as a string is accepted as two letters (nit, not filed) |

## Type checklist T2

| item | verdict |
| --- | --- |
| selection path deterministic and reported | pass (p02) |
| size and cache bounded or guarded | X153-F1, X153-F2 |
| fit count stated before it runs | `planned_fits` exact; the statement of scale is X153-F2; p09 checks whether the default-library `CostWarning` fires |
| DR-TMLE extra targeting leaves its score equations solved | pass (p01) |

T1 items that apply to these estimators (targets, truncation reported and applied, cross-fitting
folds) pass through p01, p02 and p04; the rest of T1 is X146's.
