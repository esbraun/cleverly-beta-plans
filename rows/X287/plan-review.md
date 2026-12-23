implement

# X287 plan review, revision 1

Plans main `cc28b632400d9e153dddac04dee94ac52aa64cda`, plan commit `853006700af3`. Code `29ac96dbf4810380447fa3cb180ca5039a3d71da`. Fresh review against scope and guide/step-prompts.md §§0 and 2. No prior decisions.

Blocker 0 · Major 0 · Minor 0 · Nit 0

| Plan claim | Verdict |
| --- | --- |
| Evidence for T01.binary | Verified. `_support_rows.py:379–387` grants the kind by P1. `full_refit_bootstrap_properties.py:187,232–253,290,326–334` pairs ATE truth with the attached ATE interval. `canonical_full_refit_bootstrap.py:91` disables the control. No marginal score. |
| Evidence for T31 | Verified independently. `_support_rows.py:143–158,2029–2037` admits P1 through P3. `known_mechanism_properties.py:179–198,355` reads the raw ATE interval against ATE truth. Its measurement therefore survives an attachment-only correction. The evidence pages record the respective cells at lines 81 and 98. |
| Theory and scope | Pass. Under the stated identification assumptions the arm curve centers at the intervention mean and subtraction gives the ATE curve. The product remainder has the stated sign and vanishes with true known assignment. No estimated-index conditioning swap from the linear-remainder audit. Common random shifts cancel in the difference, so its coverage cannot establish either marginal claim. Withholding attribution while retaining the interval meets scope. |
| Public target identity | Pass. `_support.py:2034–2042` groups both arm spellings with ATE. `targets/builtin.py:618–630,699–709,1118–1150` expands ey to labelled levels. `targets/base.py:151–183,742–754` and `estimators/tmle.py:10809–10815` collapse the ordinary binary difference to ate. Exact equality on direct output keys excludes every level. `targets/__init__.py:286–289` normalizes request order, so the decisive witness is divergent labels in the same fit. |
| Gate placement | Pass. `estimators/tmle.py:5116–5146` passes one classification. `inference/results.py:2126–2257` has output identity after the family lookup. Narrowing provisional supported percentile records there preserves P1 exclusions, including mixed RR, and prior experimental reasons. A derived contrast called ate cannot enter this direct path (`results.py:938–945,1918–1941`). |
| Counts and exports | Pass. `results.py:1742–1750,1763–1822` retains the exact 200 requested and usable, zero failures and .05 alpha check with existing tolerance. Experimental parents retain selection diagnostics without a measured setting. `_summaries.py:161–168,603–615` and `influence.py:3079–3082` consume the corrected support, including the reason in percentile exports. |
| Regression design | Pass. `test_bootstrap_intervals.py:85–110` supplies independent quantile and raw checks. `test_bootstrap_percentile_support.py:24–35,53–117` uses the G01 carrier from `test_ltmle_bootstrap.py:286–296`. A genuine point ATE carrier keeps the setting matrix discriminating. Separate requests, joint outputs, expanded ey, known-g non-P1 and derived controls catch omitted or overbroad restrictions. No weakened assertion proposed. |
| Studies and nuisances | Pass. No new cell, changed numerical path, or broadened claim requiring sizing, controls, comparator or rerun. CellMeans for Q and g (`full_refit_bootstrap_properties.py:287–288`), OutcomeGLM and the DeclaredOnly sentinel (`canonical_known_mechanism.py:249–265,295–296`), and LogisticRegression in the classification fixture serve existing studies or tests. The plan ships no learner, reads no learner settings for support, certifies none and changes no learner guidance. |
| Plots and assessment | Pass. No new result class, method, engine, family, estimand, option or support key. Plot, refutation, validation and sensitivity inputs stay fixed. No new matrix or sweep case. |
| Documentation and sources | Pass. Checked `roadmap.md:225–233,364–377`, `architecture-invariants.md:10–15` and the cited development sections in contributing, testing-strategy and method-benchmarking. The request-level text in `inference.md:1745–1758` and the point scope in `full-refit-bootstrap-and-derived-contrasts.md:123–130` need the proposed clarification alongside known-treatment-mechanism. The user guide already describes necessary settings and individual labels (`reading-output.md:272–279`). Searches of docs and tests for X287 and both cell IDs found no other conflicting rule or roadmap entry. No new external source claim. |
| Open questions | None. Both rows need the restriction. The T01.binary whole-request gate remains independently necessary. |

## Findings

No finding. Static source review only. No tests or studies run.
