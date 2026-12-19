# External follow-up audit findings

- Auditor: Codex (GPT-6), workstream R
- Date: 2026-12-19
- cleverly-tmle commit: e42b72ba6b8aea7dde178f4c02ab8eb85654a62e
- PyPI version checked: none (source regressions only)
- Machine: shared Windows 11 build 26300, 16 logical CPUs, 31.69 GiB RAM (4.80 GiB available at first check), Python 3.13.18, NumPy 2.5.5, pandas 3.1.2, SciPy 1.18.1, scikit-learn 1.10.0, pytest 9.2.0, psutil 7.2.2, CatBoost 1.2.10. One worker, OMP, OpenBLAS, MKL and NumExpr each limited to one thread.
- Time spent: shared session, workstream R continuation. Same machine, ~7.43 GiB available at restart.

## Summary

Supplement to [R.md](R.md) for the earlier IDs without completed tests in the first pass. The first three historical symptoms did not recur in these reconstructed cases. The checks below compare results for fixed inputs, with no coverage inference or registered reruns. They leave the earlier TSV counts unchanged.

## Regression of earlier fixes

Run from the plans root using `../efa-env/Scripts/python.exe -B external-review/external-follow-up-audit/probes/R/continuation_routes.py ../efa-src`. [Probe](probes/R/continuation_routes.py) prints the expectation, result and warning types. All 15 comparisons completed without warnings.

| earlier id | still reproduces? | close variant fails? | EFA id |
| --- | --- | --- | --- |
| X151-F11 | No. At n=1,600 with declared two-phase probabilities (in sample and cross-fitted), cross-fitted case-control and 32-PSU JK1 refit, toggling learner retention changed the presence of the store and preserved psi, finite SE and support exactly. JK1 SE 0.02646638. | No for estimated two-phase sampling, in-sample case-control or 16 PSUs (SE 0.02655083). Both JK1 results experimental. | — |
| X157-F10 | No. Two-node binary longitudinal fit matched G10.rr_tilt at 0.25 and 0.5. Delta 2 lost the row and read experimental. | No. Moving to 0.249 or 1.001 also lost the row, citing rr_delta. This checks label routing only. | — |
| X175-F1 | No. Benchmarking W1 for ate[S=1] reproduced the independent short fit's psi, nu² and sigma². Using marginal psi instead would miss by 0.2426579. | No for binary Y or weighted continuous Y (marginal gaps 0.0521961 and 0.2335078). | — |
