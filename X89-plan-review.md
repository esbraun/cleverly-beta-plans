# X89 plan review (rev 1), Opus medium, 2026-10-24

Reviewer: Opus medium subagent of the planning thread pxm3c4, read-only, against cleverly-tmle
main b276350. Verdict: **REVISE**. Remediation: X89-plan.md rev 2 (the table at the end says how
each finding was handled).

## Findings

| # | level | finding | fix asked |
| --- | --- | --- | --- |
| 1 | BLOCKING | The `showwarning`-wrapper recorder sees only warnings that pass the user's filters and the once-per-location registry, is process-global (not thread-safe), and never sees warnings raised in joblib/loky workers (`utils/parallel.py:map_parallel`; `_nuisance.py:1125`, `sequential.py:4236`, `sdr.py`, `ipsi.py`, `reduced.py`, `ctmle.py:3541`). 45 `warnings.warn` sites in 22 files, many plain `UserWarning` | record at call sites through one helper with a `ContextVar` recorder that then calls `warnings.warn` (keep `_caller_outside_package()` from `inference/sparse.py:417`); workers return records as data; say which classes count; tests: same fit twice, `n_jobs` 1 vs 2, `ignore`/`error` filters, warning location unchanged |
| 2 | BLOCKING | Header "Support label: supported" contradicts `docs/user-guide/results-assessment.md:64-90` (support column only when experimental; `repr` carries `[experimental]`) and `tests/unit/test_support_label.py::TestAGoldenCopy` (supported fit stays unmarked, golden `tests/unit/golden/rm42b/origin_main.json`); one header value is wrong for a mixed result | keep the per-row label, unmarked when supported; restate the golden witness on the structured summary, not by regenerating the golden; update the user-guide table |
| 3 | BLOCKING | Fixed "std. error"/"95% CI" columns conflict with the inference-status invariant (`architecture-invariants.md:251-262`): spread names come from `spread_columns()`/`spread_name`, non-inferential estimates are starred, a diagnostic bootstrap SD prints as `bootstrap_sd` with a range | take labels from `spread_name`/`STATUS_RECORDS` mapped to plain words; amend the invariant text in T0; add a diagnostic-status fixture |
| 4 | MAJOR | Inventory misses: `BootstrapResult.summary(name, alpha, ...)` is a computation (`inference/bootstrap.py:171`, called by `inference/results.py:838`); `CausalResult` Protocol; `IdentifiedEffect.summary_lines()`; `influence_frame()`; `repeat_spread()` dicts; `incidence_total()`; `Replayability`; `AssessmentCapability`/`capabilities`; the facades' default repr; `tipping_gamma()` (bare float) and `missingness_tilt()` (bare frame); component records `NuisanceModelReport`, `StructuralDiagnostics`, `RegimeSupport`, `AdaptiveIPTWFit`, `MSMRegimenFit`, `SuperLearnerDiagnostics`; parallel `describe()` text APIs | add each with a summary / short repr / unchanged decision |
| 5 | MAJOR | Changing `contrast`/`ratio`/`rmst` returns breaks callers that read `ParameterEstimate.psi`/`.ci`; same caution for `robustness_value`, `truncation_curve`, `available_methods` (12 notebooks/pages). "Code cells unchanged so notebooks pass" is false where a return type changes | give `ParameterEstimate` a `summary()`; a thread that changes a return type greps `docs/` and runs the slow notebook test for each affected stem |
| 6 | MAJOR | File ownership: T3 and T5 both claim `validation/`; unowned `methods.py`, `assessment.py` capability/replayability/facades, `learners/super_learner.py`, `_support_rows.py` ("(X20)" at :2203, :2234); T0's recorder wiring touches T1's and T5's files; T1 vs T0 on TMLEResult header facts; `protocol=` removal unassigned (25 call sites) | assign each; T0 changes all four `summary` signatures in one PR |
| 7 | MAJOR | Header labels, note codes and the verdict vocabulary are shared facts across parallel threads; one registry file edited by five PRs conflicts | T0 ships the canonical vocabulary; per-thread fixture modules discovered by the contract test |
| 8 | MAJOR | Contract checks can pass vacuously: fidelity compares a value with its own copy; one-row swap control; note checks see only fired notes; `<script>` must come through a user string; coverage scan misses classes without `summary()`; negative assertions pass after relabelling | parse display strings against `to_frame()`; fixtures with 2+ distinct rows plus a column-swap control; every `Note.code` exercised or literals scanned; scan `__all__` and `to_frame`/`to_dict` classes; pair negatives with positives |
| 9 | MAJOR | Roadmap-id regex false-positives on user names (`X1`, `T2`, `G1`) and misses `L0`-`L3`, `B0`-`B5`, `BP` | apply only to cleverly-authored strings with user names replaced by placeholders |
| 10 | MAJOR | "Backed by a simulation study" is false for rungs: L2 can be an exact reference with no simulation (`validation/refute.py:12-14, 507`) | four-value plain evidence column from one mapping; word the reading per rung |
| 11 | MAJOR | Mock-up notes break the note rules: the unmeasured-confounding note is a standing caveat and points to an operation that may be unavailable; the in-sample note fires as boilerplate on correctly specified linear learners | gate or move to full detail; say how in the T0 design note |
| 12 | MAJOR | T5 is not straightforward (assumption wording, return-type change, simulation verdicts) | Opus medium, or split a Sonnet tooling slice |
| 13 | MAJOR | AGENT-BRIEF merge rule names an Opus high implementation review | raise, or record the user's exception |
| 14 | MINOR | Counts: `repr(IdentifiedEffect)` 1,231 characters; 11 header fact lines; 486 `.summary(` calls in 123 test files; `IdentifiedEffect.summary()` already lists assumptions one per line | correct |
| 15 | MINOR | `__contains__` keeps only `in` asserts; 49 sites use `.splitlines()`/`.count()`, 12 use `==` | budget, or make `Summary` a `str` subclass |
| 16 | MINOR | Per-value significant figures give inconsistent decimals between an estimate and its CI | decimals per column from the std. error's magnitude; keep the residue stabilisation of `test_diagnostic_summary_stability.py` |
| 17 | MINOR | `_assessment_cache.py:86` keys arguments by `repr(value)`; lossy reprs collide | configuration dataclasses keep their full repr; add a test |
| 18 | MINOR | `_repr_html_` must be cheap and silent (summary computes `score_verdict`, `base.py:1808`); `summary(alpha=)` only where `wald_ci` can recompute; name clash with `BootstrapSummary`/`EstimandSummary`; roadmap-row wording vague | address |

On statsmodels fidelity the reviewer found the right elements taken (Summary object, text/HTML,
two-column header, one parameter table, conditional numbered notes, one class), and the plain
labels, dropped `z` and one-line repr justified.

## Remediation (rev 2)

| # | handled |
| --- | --- |
| 1 | Adopted: section 6.5 call-site helper `cleverly._warnings.warn` with a `ContextVar` recorder, worker records returned as data, counted classes listed, four tests |
| 2 | Adopted: no support fact in the header; per-row marking kept; `TestAGoldenCopy` restated on the structured summary in T0; user-guide table updated in T0 |
| 3 | Adopted: spread labels from `spread_name`/`STATUS_RECORDS` through one plain-word map; invariant amended in T0; diagnostic-status fixture |
| 4 | Adopted: section 3 rows and the decision table in section 3.1; `BootstrapResult.summary` renamed `interval` in T1 |
| 5 | Adopted: `contrast`/`ratio`/`rmst` keep returning `ParameterEstimate`, which gains `summary()`; return-type changes keep mapping or frame access, and the thread runs the slow notebook tests of affected stems |
| 6 | Adopted: section 8 ownership table; T0 owns the `protocol=` removal in all four signatures; `_support_rows.py` text owned by T1 |
| 7 | Adopted: T0 ships `_summary.vocabulary` (labels, note codes, evidence words); per-thread fixture modules |
| 8 | Adopted: section 8.2 rewritten |
| 9 | Adopted: check runs on cleverly-authored strings only, user names replaced, pattern extended |
| 10 | Adopted: evidence column with four plain values from one mapping in T3 |
| 11 | Adopted: section 5 notes rewritten and gated; T0 design note states each trigger |
| 12 | Adopted: T5 on Opus medium; tooling reprs stay in T5 (too small to split) |
| 13 | Not adopted: Eric's current project instructions (newer than AGENT-BRIEF) say Opus medium does implementation reviews and never Opus high. Plan states this |
| 14 | Adopted: counts corrected |
| 15 | Adopted: `Summary` is a `str` subclass whose value is `as_text()` (section 6.1) |
| 16 | Adopted: section 6.2 |
| 17 | Adopted: configuration dataclasses keep their generated repr; T0 test on the cache key |
| 18 | Adopted: `_repr_html_` renders a cached summary and computes no new diagnostic; no `alpha=` on `summary()` in this row; class named `Summary` is private-module and the public name in docs is "the summary"; X89 is a TRACKER row, not a `docs/roadmap.md` row |

## Re-review of rev 2 (174b5a8), Opus medium, 2026-10-24

Verdict: **APPROVE WITH CHANGES**. Findings 1 to 18 resolved (13 accepted as stated: the newer
project instructions assign implementation reviews to Opus medium). New findings, all applied in
rev 2.1:

| # | level | finding | handled |
| --- | --- | --- | --- |
| N1 | MAJOR | The recorder would capture warnings the library silences on purpose (bootstrap replicates `inference/bootstrap.py:758`, simulation `validation/simulation.py:898`, structural refits `longitudinal/structural.py:1744, 2538`, crossfit re-draw `learners/crossfit.py:838`), turning resample warnings into notes on the main fit | `_warnings.suppressed()` at the four sites; nested fits record only on their own result; bootstrap test (6.5 item 5) |
| N2 | MAJOR | `_summary_facts()` on method classes lands in `methods.py`, a T5 file, while T1 writes the overrides | hook on the estimator side in `estimators/*.py` (T1); T5 keeps only `MethodAvailability`/`available_methods` in `methods.py` |
| N3 | MAJOR | A `tipping_gamma()` object breaks `is None` and `:.3f` callers (survey notebook, battery test); `robustness_value()` keys depend on the inference status | `tipping_gamma()` keeps `float | None`, explained in the parent report; mapping keeps the full status-dependent keys |
| N4 | MAJOR | A `str` subclass echoes as a quoted escaped line in a console | `Summary.__repr__` returns the text; exempt from the one-line repr check; read-only attributes, pickle round trip test |
| N5 | MINOR | Reclassifying `UserWarning` sites is scope creep | dropped; categories unchanged |
| minor | MINOR | 3.1 vs 8.3 on who fixes doc cells; `interventions/tuning.py` unowned; L1 wording; no general parametric-learner classification | 3.1 follows 8.3; `tuning.py` to T2; L1 says no pass or fail; allow-list in the vocabulary, unknown learners count as flexible |
