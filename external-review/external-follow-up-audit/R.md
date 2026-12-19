# External follow-up audit findings

- Auditor: Codex (GPT-6), workstream R
- Date: 2026-12-19
- cleverly-tmle commit: e42b72ba6b8aea7dde178f4c02ab8eb85654a62e
- PyPI version checked: none (source regressions only)
- Machine: shared Windows 11 build 26300, 16 logical CPUs, 31.69 GiB RAM (4.80 GiB available at first check), Python 3.13.18, NumPy 2.5.5, pandas 3.1.2, SciPy 1.18.1, scikit-learn 1.10.0, pytest 9.2.0, psutil 7.2.2, CatBoost 1.2.10. One worker, OMP, OpenBLAS, MKL and NumExpr each limited to one thread.
- Time spent: ~0.1 h so far; workstreams run: R

## Summary

Checkpoint for lead. The prior findings directory contains 33 blockers and 82 majors. X150-F5 is a separate alarm and X176-sources is a source note. Many prior repro commands refer to uncommitted row scripts. I am matching those cases to pinned targeted tests and reconstructing probes where needed. No library execution while the checkout reports 6725cfdb rather than the requested pin.

## Regression of earlier fixes

Run `python -B external-review/external-follow-up-audit/probes/R/inventory.py` from plans to list every in-scope ID, matching prior script basenames and candidate pinned unit tests mentioning the ID. A textual match alone does not verify a fix.
