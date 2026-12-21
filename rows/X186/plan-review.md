amend then implement

X186 rev 1 at plans main `b48af9ebd774abe13f902ad163441d5e5d26ac58`, library `fbfcb13694e7ea7b97a41133b30e1a111b7b2ddd`. Blocker 1, major 1, minor 0, nit 0.

| Claim checked against the cited ranges | Verdict |
| --- | --- |
| Scope, grid_fit probe, T01.binary canonical, property, bootstrap and ordinary t-band paths | No finding. The audit is a paired label witness. The three study routes inherit the logistic default. The separate default-split fit does not establish ordinary coverage. |
| ATE identification, curve and armwise product remainder | No finding. Conditioning the residual on W gives the stated arm drift. No estimated-index swap in this ATE. No new interval or relaxation of DR restrictions. |
| Method shortcuts, engine spec, iterative, ruled, carried and one-step updates, bounds | No finding. Level and g truncation remain separate. Logistic shrink applies on the scaled outcome. |
| Effective use, C, DR, Riesz and exclusions | No finding on use. Analytic twin drops only Riesz settings. Linear Riesz also bypasses the clip guard (riesz/targeting.py:154–164). AdaptiveIPTW lacks an outcome solve. Live EP rule fitting shrinks nuisance predictions independently of outer kind. Frozen learning skips that step. A same-fit retarget reuses the learned regimes (tmle.py:8640), so preserve the original learning exposure. |
| No-learner, joint, MAR, design, projection and retarget routing | No finding. Use actual fits_outcome with the observed-law predicate where cached, as planned. |
| Exact keys, evidence and tests | Findings 1 and 2. The paired changed interval, key mutations, inactive clip and negative controls otherwise probe the right failures. |
| Estimate and summary | No finding subject to finding 1. Keep the bare keyword even across engines. Rowless classifications lose row evidence. The parser retains option names. |
| No study, plots, assessment, documentation and process | Existing measured cells suffice after correcting finding 1. No new operations, public settings, numerical inputs or verdict calculations. No sizing, power or comparator work. Searched docs and tests for X186 and submodel_alpha. Add the derivative-specific distinction below. No open questions. |
| Nuisance standard | No learner shipped or newly gated. LogisticRegression is the paired test fixture and a canonical nuisance, LinearRegression the continuous canonical fixture, and CellMeans the bootstrap fixture. EP loss identifies a procedure. No learner certification or new study arm. Preserve user ownership and validation links on learner pages. |

1. **Blocker — the derivative C-TMLE study uses a different measured bound.** Sections 3–5 would strip support from the study fits and keep support at the unmeasured engine default. In tests/studies/canonical_ctmle_derivative.py:95–96,247–296 the Python constructor explicitly passes 0.995. Its comparator and property paths use it (318,535 and ctmle_derivative_properties.py:351–359). support_cases.py:1413–1431 builds all five C10 cases from that constructor. _support_rows.py:2560–2605 gives them ordinary default options. By contrast canonical_ctmle_sequences.py:747–765,818–834 omits alpha on the Python side despite the R text at 426. Do not infer C09 from the comparator.

   Encode 0.995 on each C10 row, preserve existing kinds, limits and dispositions, and test every measured constructor against its own row. Test omitted and explicit 0.9995 as experimental for C10 and 0.995 as experimental for T01. Ensure the reason names submodel_alpha even when missing on the fit side and nearest-row selection ties. Reconcile docs/technical-reference/collaborative-tmle.md:529 and method-evidence/ctmle-derivative.md:31,83 with the public setting. Allow measured keys to change where necessary while retaining measured verdicts. No rerun needed for that correction.

2. **Major — the exact-match test ladder misses accepted narrow scalars.** methods.py:776–780 and tests/unit/test_point_targeting_settings.py:75 admit NumPy real scalars. Direct mixed equality can silently collapse a distinct value and _support.py:1277–1283 converts a float32 to text. Reproduction from the library root follows.

   ```powershell
   .venv/Scripts/python.exe -B -c "import numpy as np; from cleverly.estimators.tmle import TMLE; from cleverly._support import _option; x=TMLE(alpha=np.float32(.9995)).targeting_spec().alpha; print(x==.9995, float(x), type(_option(x)).__name__)"
   # True 0.9994999766349792 str
   ```

   Normalize narrow scalars losslessly before equality and option formation. Keep higher precision values distinct when narrowing would alias a measured value. Pin a float32 near each measured value and an equivalent float64 through actual construction, checking the numeric key and classification. Leave solver inputs untouched.

## Remediation for rev 2

| Finding | Decision | Plan sections changed | Reason for rejection |
| --- | --- | --- | --- |
| 1 (blocker) | Adopted | 0, 3-5, 7. Key all five C10 rows at 0.995, distinguish C09, preserve evidence and test both mismatch directions through the summary. | — |
| 2 (major) | Adopted | 3, 4, 6. Normalize accepted scalars exactly for matching and test numeric keys around both measured values. | — |
