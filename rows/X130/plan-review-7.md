# X130 plan review 7 (rev 7)

**Verdict: implement.** Plan read at plans main `6ca90701` (`rows/X130/plan.md` rev 7), against
rev 6 at `dc6069f7`; code at cleverly-tmle `69f2ff1e`. Reviewer: Opus repeat plan review,
2026-11-30. Narrow scope: review 6's findings, its remediation table, and what the rev 7 diff
touched (the non-TMLE refusal bullet, the capability table, "Bandwidth", the 0.968 rate, test 8,
the P-slow tuning sentence, the budget's retune cost and section 8).

Counts: **0 blockers, 0 majors, 1 minor, 3 nits.**

All nine review 6 findings are addressed. The non-TMLE list is complete against the shipped
classes. The non-TMLE fitted methods in `methods.py` are `AdaptiveIPTWMethod` (`:2326`) and the
three `_BaselineMethod` subclasses, `GComputationMethod`, `IPWMethod` and
`ParametricGFormulaMethod` (`:3070`, `:3122`, `:3201`). The longitudinal classes behind them are
`SequentialGComputation`, `SequentialIPW` and `ParametricGFormula` (`longitudinal/estimator.py:11278`,
`:11518`, `:11810`). The only `structural` method is `StructuralNestedMean`
(`longitudinal/structural.py:1262`; `_FAMILY_METHODS["structural"] == ("snmm",)`,
`assessment.py:354`). `EPMethod` (`:1786`) is the one other method, and rev 7 assigns it to Part
D's plan. Its family's `refute` row is unavailable today (`CURVE_REFUTE_REFUSAL`,
`assessment.py:990-996`), so Part A's ladder cannot reach an EP fit in the meantime. The
`OPERATION_REFUSALS` precedent works for the new row. `assessment.py:1416-1430` makes the row
unavailable before the method gate, and `_method_gated` (`:2468-2472`) returns an unavailable row
unchanged. So the redirect survives, where a new `learners` row on the point family's default
methods would otherwise get `INVALID_DECLARATION` (`records.py`).

The one defect is in the new text. The SNMM is given "no alternative", but an `API_REDIRECTION`
`Refusal` must name one. Review 6 N5 and the decision both point the SNMM to LTMLE or SDR (m1).

Scratch scripts are in `/tmp/claude-0/x130-review7/`.

## Verified rev 7 claims

| claim (plan section) | verdict |
| --- | --- |
| non-TMLE list: `AdaptiveIPTW`, the SNMM, `SequentialGComputation`, `SequentialIPW`, `ParametricGFormula` (1, refusals) | complete against the shipped method classes (`methods.py:1464-3299`) and estimator classes (above); `_FAMILY_METHODS["longitudinal"]` holds `gcomp`, `ipw`, `parametric_gformula` beside `tmle`, `sdr`, `ipsi` (`assessment.py:353`) |
| the capability row carries the redirect, copied as `OPERATION_REFUSALS` is at `assessment.py:1416` (1, refusals) | works: the row is set unavailable before `_method_gated`, which passes it through (`records.py`: `api_redirection` kept; the same row left open on the default point methods gets `invalid_declaration`) |
| tuple `subset_fraction` refused on non-TMLE fits, scalar `subset` unchanged (1; 6 table) | consistent. The point `refute` row admits `adaptive_iptw` (`records.py`), and the `longitudinal` and `structural` rows are available (`assessment.py:658`, `:748`), so the ladder's refusal is a request-time one on an open row (N1) |
| EP assigned to Part D's plan | adequate: `effect_modification`'s `refute` row is unavailable, so neither ladder nor plasmode runs on an EP fit before Part D |
| 0.968 with the SE ratio alone (2.1 "Readings"; test 4) | correct (`rates.py`: 0.9679 to 0.9685 at `V_T` = 0, the stop and `0.01 s^2`, MC SE 0.0009; ratio plus coverage 0.967-0.968) |
| retune about 24,000 fits and 5 CPU-h (5 budget) | correct: 4 x 2000 + 200 x 80 = 24,000; 2.8 + 2.2 = 5.0 CPU-h at review 6's rates (`records.py`) |
| P-slow red rate 2% at steps of 0.03, 5% at 0.01; P-ok 4% with continuous `tau` (5) | matches review 6 (`tune6.py`: 0.020, 0.052; `tau_cont.py`: 0.043) |
| test 8: `epsilon = 0.01` on a four-cell law at `d_c = 8` reaches the cap | correct for both laws on every seed: share at `2 h_Scott` 0.042-0.055 (Gaussian), 0.042-0.053 (log-normal) (`cap_eps.py`) |
| realism cost as the jitter share `h^2/(1 + h^2)`, printed (2.1 "Bandwidth") | correct as the noise share of the within-cell variance when `S_c = Sigma`; one clause overstates what is kept (N3) |
| section 8: both rows write `methods-learners.md`, the second merges | resolves review 6 N4 |
| rev 7 on plans main | correct (`6ca90701`, commit `47447b67`) |

## Findings

### m1 (minor). The SNMM redirect has no alternative, which an `API_REDIRECTION` cannot carry

Location: section 1, "What is refused", first bullet ("no alternative for the SNMM").

`Refusal.__post_init__` raises `TypeError` for an `API_REDIRECTION` with no alternative
(`_refusal.py:96-100`). `records.py` confirms that. The way out the code offers, `NO_ALTERNATIVE`, says "No call in this package answers this
request". That contradicts the code's own meaning ("The message points to a working call",
`_refusal.py:44-46`). It also contradicts the decision, which refuses non-TMLE fits "with
`API_REDIRECTION` to a TMLE method". No record in `src/` pairs the two. Review 6 N5 proposed
`LTMLE` or `SDR` for the SNMM, because they fit its static levels and contrasts. The SNMM's own
records already redirect there ("Fit the regimen with LTMLE or SDR.", `structural.py:161`). The
remediation table marks N5 adopted and gives no reason for the change.

The likely reason is that the SNMM's blip parameters have no TMLE counterpart. The tools, though,
check a pipeline's learners, and the user can run them on an LTMLE or SDR fit of the same static
levels. Fix: give the SNMM the alternative "Fit the static levels and contrasts with LTMLE or SDR
and run the tools there". If the row wants to say that the blips have no counterpart, add that
sentence to the condition.

### N1 (nit). Name where the records live, and which row carries them

Location: section 1, first refusal bullet ("The capability row carries the same reason"); section
3, file table.

Only the new `learners` row can carry the redirect. The `refute` row must stay available on these
fits, because the scalar `subset` test and the other tests still run there. So `learned_plasmode`
and the tuple `subset_fraction` are refused when the call is made, in `refute.py`, as is
`planned_refits` (test 17). Review 6 m1 also asked section 3 to name the places. That is still
missing: `estimators/iptw.py:266` (`OPERATION_REFUSALS` gains `learners`, or a sibling record
module), the `assessment.py:1416` block extended to the `learners` row, analogous blocks keyed on
`config.estimator` for the three baselines and on the `structural` family, and the
subset-fraction check in `refute.py`. Add one row or one clause for each.

### N2 (nit). The before-Part-C bullet and Part C's paragraph still read as covering the baselines

Location: section 1, the fourth refusal bullet ("On a longitudinal fit before Part C:
`IMPLEMENTATION_GAP` ..."); Part C ("`learners()` runs per node on longitudinal fits").

The first bullet and the table now give the baselines `API_REDIRECTION` from Part A. The fourth
bullet still says, in general terms, that every longitudinal fit gets the gap record, which tells
a baseline user that the tools are coming. Fix: say "On an `LTMLE`, `SDR` or `IPSI` fit before
Part C", and "on `LTMLE`, `SDR` and `IPSI` fits" in Part C. Review 6 m1 asked for both.

### N3 (nit). "Keeps each cell's mean and covariance" overstates it

Location: section 2.1, "Bandwidth".

Three sentences earlier, under "Covariates", the plan gives the within-cell covariance as
`(S_c + h^2 Sigma)/(1 + h^2)`, equal to `S_c` only when the cell covariances are equal. Fix: "keeps
each cell's mean (and its covariance when the cell covariances are equal)". The share
`h^2/(1 + h^2)` is likewise exact in that case and approximate otherwise. The sentence also says
"The report prints" twice in a row; merge the two.

## Review 6 findings: status

| finding | status in rev 7 |
| --- | --- |
| M1 ladder on non-TMLE fits | resolved: tuple refused, scalar unchanged, table column and refusal bullet updated; the docs bullets (`refutation.md` per-family table, `scope-and-refusals.md`) already cover it |
| m1 redirect timing, reach, row | resolved for timing (from Part A), the g-formula, EP and the row record. The SNMM has no alternative (m1). Section 3 and the Part C wording are not updated (N1, N2) |
| m2 realism sentence | resolved (jitter share, printed; N3 on one clause) |
| m3 0.963 | resolved (0.968, verified) |
| N1 retune cost | resolved (24,000 fits, 5 CPU-h, verified) |
| N2 step dependence | resolved |
| N3 test 8's law | resolved (verified on both laws) |
| N4 `methods-learners.md` ownership | resolved |
| N5 `Refusal` split | resolved except the SNMM's alternative (m1) |

## Commands

```
git -C /home/user/cleverly-beta-plans diff dc6069f7 6ca90701 -- rows/X130/plan.md

cd /home/user/cleverly-tmle
.venv/bin/python -I /tmp/claude-0/x130-review7/rates.py     # SE ratio alone 0.968 against ratio plus coverage 0.967 (review 6 m3)
.venv/bin/python -I /tmp/claude-0/x130-review7/records.py   # no-alternative redirect raises; the method gate keeps an unavailable redirect row; retune cost (m1, review 6 m1 and N1)
.venv/bin/python -I /tmp/claude-0/x130-review7/cap_eps.py   # share at 2 h_Scott on test 8's laws, n = 1000 (review 6 N3)
```

Every script ran in under 5 seconds. `cap_eps.py` reads `/tmp/claude-0/x130-review4/sib_cells.py`.

## Remediation (rev 7.1)

| finding | action |
| --- | --- |
| m1 SNMM redirect | adopted: `LTMLE` or `SDR` for the SNMM's static levels and contrasts, as its own refusals redirect |
| N1 where the redirect lives | adopted: only the `learners` row carries it; `learned_plasmode` and the tuple `subset_fraction` raise in the eligibility check; section 3 rows for `refute.py` and `assessment.py` name the places |
| N2 Part C fits | adopted: `LTMLE` (survival variants included), `SDR` and `IPSI` in the refusal bullet and the Part C paragraph |
| N3 covariance | adopted: "and its covariance when the cell covariances are equal" |

Also in rev 7.1 (coordinator relay, X5 thread): `mediation` (`MediationTMLE`, X5) joins Part D and
the section 6 table, with the ordering rule for its `learners` row.
Verdict was implement after these fixes, with no further review.
