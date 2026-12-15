# X169 coverage (plan sections 2 and 3)

Pinned cleverly-tmle `main` 4b50873d. Verdicts are **pass**, a finding id, **n/a** with the
reason, or **owned** by another row's finding or study. The probes are in `probes/`, and each one
prints its own evidence. `SurvivalDRTMLE` (`drift.py`) was audited by X168. Its lines here cite
X168 and add only the gaps.

## C1 Promise inventory

| item | verdict |
| --- | --- |
| inventory of the surface's promises | pass: [promises.md](promises.md) |
| support rows read | pass: G50 (`_support_rows.py:7529-7640`); a 20-node design reads experimental with "differing on treatment" (G50 covers 2 nodes), which is correct |
| tutorials | n/a: the roster assigns no tutorial that fits `SurvivalCTMLE` |

## C2 Correctness against the promise

| item | verdict |
| --- | --- |
| known truth | pass: p01 at n 8,000, p 5, horizon 10. The truth is a risk difference of -0.1058; the estimate is -0.0955, plug-in SE 0.0109, z 0.94. `SurvivalDRTMLE`: X168 (`coverage.md` line 34) |
| exact identities, the targeted fit solving its score | pass: `tests/unit/test_survival_ctmle.py`, 69 passed at the pinned commit (the invariants table checks 1 to 10 of `collaborative-tmle.md`) |
| step-bounded fit labelled `supported` short of its score | n/a for step bounds (`step_bound`, `stopping`, `iterate` refused near `collaborative.py:1937`); the residual `max_iter=20` stop short of tol is owned by [X182-F10](../../external-review/library-audit-2026-12-06/findings/X182-F10.md), which names `SurvivalCTMLE` |
| invariances | pass (review 1, n 400, `selection_folds=3`): swapping the reference arm gives identical risks and exactly negated contrasts; permuting rows with the split permuted moves estimates by at most 5.6e-16 |
| TMLE against one-step | n/a: `one_step` is refused for this method |
| nonzero witness | pass: the deliberate-mutation tests in `test_survival_ctmle.py` |
| determinism, seeds, `n_jobs`, `keep_learners`, save/load, study vs direct | pass: p02 |
| `max_memory_bytes` chunked path agreement | n/a: refused by design (documented); see X169-F2 |
| repeated sampling | owned: the G50 study (points only, pooled) and G51 for `SurvivalDRTMLE` (X168 line 35) |
| point-only accessors raise; contrasts by the delta method; `ratio(view="survival")` | pass: p03 |

## C3 Input edge cases

| item | verdict |
| --- | --- |
| shared survival container cases (codes, times, NaN, string columns) | owned: X168 / X163 (the container is shared; string columns are X163-F1) |
| no censoring at a node; all censored at a node | pass: `test_survival_ctmle.py` (held-node records `NO_CENSORING`, `ALL_CENSORED`) |
| duplicate or constant covariate, separation, 2% treated, float32 | pass (review 1, n 300): each fits with a named warning (dropped covariate; candidates that did not converge or reached separation; positivity), reads `experimental`; float32 gives identical results |

## C4 Errors and refusals

| item | verdict |
| --- | --- |
| refusal table fires before any learner with `CapabilityError` | pass: the refusal tests in `test_survival_ctmle.py`; p02 (`rmst` on a contrast, `max_memory_bytes`) |
| `SurvivalDRTMLE` `simultaneous=True` | code pass (`BAND_REFUSAL`); docs wrong: X169-F3 |
| setting checks raise library errors | **X169-F4**: `_validate_settings` raises plain `ValueError` |
| `planned_fits` raises the same refusal as `fit` | to check in the X169-F1 fix, whose `planned_fits` change adds the test |

## C5 Support-label honesty

| item | verdict |
| --- | --- |
| label against support rows | pass: p01, p02 (experimental with the G50 reason; `working_mechanism_plugin`) |

## C6 Scale

| item | verdict |
| --- | --- |
| default usability, R0 and R1 | **X169-F1**: unusable, about 7.9 days per horizon at R0 on one core (158 days at the default 20 horizons; serial selection, 2 days or more per horizon on 4 cores). R0 cell: see below |
| `planned_fits` against the work | **X169-F1**: counts only the initial hazards (1 direct, 10 or 60 through the study), against M(M+1)/2 + 1 targeting solves per path |
| per-refit cost | measured, no verdict: each candidate is one candidate build plus one hazard targeting solve, linear in n (57 ms at 2,000, 222 ms at 8,000) and flat in p up to w 20; the ratio to one fit and the p ladder exponents are acceptance cells of the X169-F1 and F2 plans |
| peak memory | **X169-F2**: the full-set censoring candidate peaks 5.24 GB above the input at R0 (about 4.9 stack copies); the initial pooled hazard fit's memory is X168-F5's (shared survival fit) |
| memory guard | documented absent; X169-F2 adds one |
| `SurvivalDRTMLE` R0, exponents, count | owned: X168 (`coverage.md` line 95, pass); its memory is X168-F7 |

R0 probe cell: see the `X169-ctmle-R0-probe` line in [X140 evidence](../X140/audit-evidence-X169.md).

## C7 API consistency

| item | verdict |
| --- | --- |
| argument names and defaults against `LTMLE` and `CTMLE` | pass: shared keywords are accepted only at their defaults, each with a named refusal (D Notes, tests) |
| result surface: `summary`, `to_frame`, `plot`, `selection` | pass: p02 |

## T2 Collaborative variants

| item | verdict |
| --- | --- |
| path deterministic under `random_state`, reported | pass: p02 (`result.selection` per (arm, horizon)) |
| size and cache bounded or guarded | cache pass (it holds coefficients only, keyed by branch and term set; at most M(M+1)/2 entries per branch); guard: X169-F2 |
| fit count stated before it runs | **X169-F1** |
| `SurvivalDRTMLE` score equations solved | owned: X168 (correctness witness, line 34) |

## T9 Survival curves

| item | verdict |
| --- | --- |
| curves in [0, 1] | pass: p02 (`curve()`) |
| monotone where promised | n/a: the reference says the curve is not forced to rise (each horizon is selected separately) |
| RMST | pass (review 1): exact on a contrast when every horizon below tau was fitted; refused with refit advice when one is omitted |
| `ratio(view="survival")` | pass: equals (1 - r1)/(1 - r0) exactly (review 1) |
