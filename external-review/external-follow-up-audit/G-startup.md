# Superseded startup checkpoint for G

The [reviewed report](G.md) takes precedence. This earlier note records the initial checkout mismatch and the unfinished examples probe.

# External follow-up audit findings

- Auditor: Codex (GPT-6), local Windows fallback
- Date: 2026-12-19
- cleverly-tmle commit: e42b72ba6b8aea7dde178f4c02ab8eb85654a62e
- PyPI version checked: none in G (wheel comparison belongs to A)
- Machine: Windows 11 build 26300, 16 logical CPUs, 31.69 GiB, Python 3.13.18, NumPy 2.5.5, pandas 3.1.2, SciPy 1.18.1, scikit-learn 1.10.0. Shared host, OMP/OpenBLAS/MKL each 1, serial fits.
- Time spent: ongoing. Workstreams run: G only

## Summary

Checkpoint for lead. The pinned commit is readable via git show, but the shared library checkout has so far reported 6725cfdb5ef5656f1b59738b4ca8f6917e1bb556. No imports until the checkout matches. First deterministic probe in probes/G/examples.py covers the published E-value example, the omitted-variable multiplier and conditional binary marginal bounds. No Monte Carlo runs. No conclusions yet.
