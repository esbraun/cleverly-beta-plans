# X168 progress

## Current state (2026-12-06 23:40Z)

- Audit thread "Audit discrete-time survival and competing risks". Pinned cleverly-tmle `main`
  7fec4e78. Venv: `python -m venv venv && pip install -e "cleverly-tmle[dev]"`; probes run from
  `rows/X168/probes/` (they import `_cells.py` from there).
- Done: [promises.md](promises.md) (C1), probes p01 to p19, [coverage.md](coverage.md) (every C1 to
  C5, C7 and T9 item has a verdict; C6 and the X145-dependent items are pending).
- Findings filed: X168-F1 (major, label: complete baseline positivity violation silent and
  `supported`), F2 (minor, string covariate raw ValueError), F3 (minor, H13 refusal names
  `algorithm=` on the study route), F4 (minor, `make_point_survival(dose=)` unvalidated; X183's module).
- Smoke: 10 configurations x 200 replicates, no alarm ([probes/p11_results.md](probes/p11_results.md)).
- In flight: findings review by a fresh subagent.
- Next: remediation of the review, plans PR, summary to coordinator; F1 fix-table entry once the
  review confirms it; scale cells (C6) when X145's harness lands, evidence to
  `rows/X137/audit-evidence-X168.md`.
