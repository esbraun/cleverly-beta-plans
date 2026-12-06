# X150 progress

## Current state

- 2026-12-06: audit phase started. Pinned cleverly-tmle `main` 7fec4e78. Venv: Python 3.13,
  `cleverly[dev]` + CatBoost 1.2.10, NumPy 2.5.5, pandas 3.1.2, scikit-learn 1.9.1.
- Probes in `probes/` (run from that folder with the cleverly-tmle venv). `_law.py` holds the
  oracle law and learners. p02/p04: oracle exact identities for mean, ATE, RR, OR, ATT, ATC in
  sample all match a hand TMLE to 1e-9.
- Next: promises.md (C1), cross-fit and option probes, C3/C4 edge cases, C5, C7.
- Scale cells (C6) wait for X145's harness.
