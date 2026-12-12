# X130 split review 4: rows X131, X132, X133 after the review-3 remediation

2026-11-30. Convergence pass on the scope files (not plans) after the remediation of
`guide/learner-assessment/split-review-3.md` (review 3). Plans at main `6ca90701`; code at cleverly-tmle main
`69f2ff1e`. Read: `guide/decisions.md` (both 2026-11-30 lines), review 3 with its remediation
table, the three scopes, TRACKER rows 112 to 114, and
`git diff dc6069f7 6ca90701 -- rows/X131 rows/X132 rows/X133 TRACKER.md`. The code claims were
checked in the cleverly-tmle source.

## Verdict

**Approve.** All eight review-3 findings are resolved or properly declined, and the code claims
hold at `69f2ff1e`:

- `sensitivity/balance.py:649-679` is `_refuse_sequential`. It refuses only `gcomp` and
  `parametric_gformula` longitudinal fits and point fits that hold no `nuisance`.
  `balance_over_time` is reached only through `covariate_balance` (`balance.py:503-514`), so the
  one citation covers both tables' reach.
- Refusal H12 (`scope-and-refusals.md:661`) says that SDR and IPSI fit no hazard.
- `SurvivalCTMLE` (`longitudinal/collaborative.py:1608`) and `SurvivalDRTMLE`
  (`longitudinal/drift.py:1515`) subclass `LTMLE`. Both refuse any `survival_model` other than
  `"hazard"` (`collaborative.py:1877`, `drift.py:1769`), so both fit an event hazard. Both fit a
  censoring learner.
- `SequentialIPW` and `SequentialGComputation` are `_Baseline` engines (`estimator.py:11518`,
  `:11278`), not TMLEs. `SDR` and `IPSI` take a `censoring_learner`.
- The continuous-time survival family has only the TMLE walk, so "the continuous-time TMLEs"
  leaves no non-TMLE continuous fit unplaced.

No new finding would make a row's scope wrong or leave a user without a path. What remains is
three minors and four nits, which the Part A plans can absorb.

Counts: 0 blocking, 0 major, 3 minor, 4 nits.

## Findings

### m1. X132: on a non-TMLE fit, does the interval refusal raise or appear as a note?

- **Location.** `rows/X132/scope.md` (closed row; at plans ae1962b0f5), "What ships", "Tested balance", and "Scope of estimators".
- **Defect.** The scope says the SMD tables keep their reach and that "the new readings refuse ...
  with `API_REDIRECTION`". If the interval is a column of the same `covariate_balance` table, a
  raised `CapabilityError` would remove the table from `AdaptiveIPTW`, `SequentialIPW` and SNMM
  fits. That is the removal review 3 M1 ruled out. Review 3's fix said "the table says why its
  interval is absent", and the remediation did not carry that clause over.
- **Fix.** Add one clause. On those fits the table prints its SMDs, leaves the interval columns
  empty, and carries the `API_REDIRECTION` record as a note. The standalone inverse-weight test
  raises.

### m2. X133: the scope does not say whether CTMLE and DRTMLE fits get the test or are refused

- **Location.** `rows/X133/scope.md`, "What ships" ("cross-fitted `point` TMLE fits") and gate 2.
- **Defect.** The decision line counts `CTMLE` and `DRTMLE` as TMLE estimators. Gate 2's derivation
  covers the plain TMLE targeting step only. CTMLE selects its propensity collaboratively, and
  DRTMLE adds further targeting. So it is unclear whether a CTMLE or DRTMLE fit runs the test or
  refuses it, and with which reason. Review 3 m1 asked for the covered fits to be listed. The
  remediation added the `AdaptiveIPTW` refusal but not that list.
- **Fix.** Name the covered fits (`TMLE` and its cross-fitted presets). State that `CTMLE` and
  `DRTMLE` refuse, naming the missing derivation, unless gate 2 extends to them. The same list
  should name ATT and ATC beside "non-linear targets" as out of scope, since "What ships" covers
  arm means and the ATE only.

### m3. X132: the EP learner is neither covered nor refused

- **Location.** `rows/X132/scope.md` (closed row; at plans ae1962b0f5), Part A ("TMLE, CV-TMLE, CTMLE and DRTMLE") and "Scope of
  estimators".
- **Defect.** `EPMethod` (`methods.py:1786`) fits a treatment model out of fold and targets the
  outcome regressions. It is a point fit that holds a `nuisance`, so it passes
  `_refuse_sequential`. The 2026-11-30 decision line neither lists it as covered nor refuses it,
  and the scope is silent on it too. A user of the EP learner cannot tell whether the
  inverse-weight test applies.
- **Fix.** Have Part A's plan place `EPMethod` explicitly. It either joins the covered list or
  refuses with its reason. If the call is not clear-cut, relay it to Eric.

### N1. X131 Part C cites H12 for iterated-mean `LTMLE`

H12 is a refusal of the TMLE settings on `SDRMethod`, `IPSIMethod` and the baseline methods. It
says that SDR and IPSI fit no hazard. It says nothing about `LTMLE(survival_model="iterated_mean")`.
The claim is true, but the citation should cover only SDR and IPSI.

### N2. X132: the `API_REDIRECTION` refusal on sequential g-computation cannot be reached

`_refuse_sequential` already refuses a `gcomp` fit with `INVALID_DECLARATION`, because the fit
estimates no treatment model, and this check runs before any new reading. Either drop sequential
g-computation from the `API_REDIRECTION` list, or say that the existing refusal stands for it.

### N3. X131 "Scope of estimators" parenthetical reads ambiguously

"(`LTMLE`, `SurvivalCTMLE`, `SurvivalDRTMLE`, `SDR` and `IPSI` for the censoring model, and the
continuous-time TMLEs)" can be read as all five being covered for the censoring model only. Part C
is precise. Mirror its split here: event model on hazard `LTMLE` and the two survival variants,
censoring model on all five.

### N4. Scope headers and TRACKER cite only the first split review

All three scope headers say "The split review is `guide/learner-assessment/split-review.md`". TRACKER row 112
also points there. Reviews 2 to 4 exist. "Split reviews `guide/learner-assessment/split-review*.md`" would cover
them.

## Status of review 3's findings

| finding | status | evidence |
| --- | --- | --- |
| M1 | resolved (wording in m1) | X132 "Tested balance" keeps the SMD tables' reach and makes the intervals, the family and the inverse-weight test TMLE-only. "Scope of estimators" names `AdaptiveIPTW`, `SequentialIPW`, sequential g-computation and the SNMM. Citation checked: `balance.py:649-679` is `_refuse_sequential`, and `balance_over_time` is reached only through it (`balance.py:503-514`) |
| M2 | resolved | X131 Part C: event model on hazard `LTMLE`, `SurvivalCTMLE` and `SurvivalDRTMLE`, which are hazard-only (`collaborative.py:1877`, `drift.py:1769`). Censoring model on every TMLE in the family. Conditioning set left to the plan. "Scope of estimators" refuses sequential g-computation and IPW. X132 Part B names both variants. H12 checked for SDR and IPSI (N1) |
| m1 | resolved in part (m2) | X133 cites the 2026-11-30 line, refuses `AdaptiveIPTW` and drops the one-step exit. The covered list (CTMLE, DRTMLE) is still missing |
| m2 | resolved | X133 "Validation study": level at most `alpha`, `alpha/2` expected at the boundary, mutation near 1/2 |
| m3 | resolved | X131 Part A: indicators read the observed status. In the swapped run an observed event, ties included, is a censored observation of the censoring time, which is the event-before-censoring rule |
| m4 | resolved | TRACKER rows 112 to 114 each say "TMLE estimators only (Eric 2026-11-30)" once |
| N1 | resolved | X131 Frame cites "the 2026-11-30 TMLE-only line", and "Scope of estimators" is dated |
| N2 | declined, acceptable | Remediation table gives the reason. Not a scope defect |

## Commands run

```text
cd /home/user/cleverly-beta-plans
git log --oneline -3
grep -n "2026-11-30" guide/decisions.md
grep -nE "^\| 11[234] \|" TRACKER.md
cat guide/learner-assessment/split-review-3.md rows/X131/scope.md rows/X132/scope.md rows/X133/scope.md
git diff dc6069f7 6ca90701 --stat -- rows/X131 rows/X132 rows/X133 TRACKER.md
git diff dc6069f7 6ca90701 -- rows/X131 rows/X132 rows/X133 TRACKER.md
cd /home/user/cleverly-tmle   # HEAD 69f2ff1e
sed -n 630,700p src/cleverly/sensitivity/balance.py; sed -n 490,515p src/cleverly/sensitivity/balance.py
sed -n 1222,1300p src/cleverly/sensitivity/balance_time.py
grep -rn "(LTMLE)\|(_SequentialEstimator)\|(_Baseline)" src --include=*.py
grep -n "survival_model" src/cleverly/longitudinal/collaborative.py src/cleverly/longitudinal/drift.py
grep -n "H12" docs/technical-reference/scope-and-refusals.md
sed -n 1400,1440p src/cleverly/assessment.py
grep -n "^class .*Method(" src/cleverly/methods.py; sed -n 1786,1800p src/cleverly/methods.py
grep -i censor in the SDR, IPSI and SequentialIPW docstrings (estimator.py:10405, 10714, 11518)
ls src/cleverly/survival/; grep headings in docs/technical-reference/continuous-time-survival.md
```

No scripts were needed: every check was a read or a grep. `/tmp/claude-0/x130-split-review4/` was
not used.

## Remediation

| finding | action |
| --- | --- |
| m1 | adopted: X132 table prints SMDs with empty interval columns and the `API_REDIRECTION` note on non-TMLE fits; the standalone test raises |
| m2 | adopted: X133 covers `TMLE` and its cross-fitted presets; `CTMLE`, `DRTMLE` refuse `IMPLEMENTATION_GAP` naming the derivation unless gate 2 extends; ATT, ATC out of scope |
| m3 | adopted: X132 Part C's plan places `EPMethod` (an `effect_modification` fit), relayed to Eric if unclear |
| N1 | adopted: H12 cited for SDR and IPSI only |
| N2 | adopted: sequential g-computation keeps its `INVALID_DECLARATION` |
| N3 | adopted: event and censoring split mirrored |
| N4 | adopted: headers and TRACKER cite `split-review*.md` |

Also: `MediationTMLE` (X5) added to the decision line; X132 Part C covers its `g` and `g_delta`;
X131 and X133 say why they do not apply.
Verdict was approve; no further split review.
