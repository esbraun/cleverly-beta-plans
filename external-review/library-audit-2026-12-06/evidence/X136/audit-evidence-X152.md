# X152 scale evidence for X136

X152 (point estimand extensions: natural-course mean, PAR, PAF with complete and missing outcomes,
controlled direct effect, known treatment mechanism), X145 harness, route
`external-review/library-audit-2026-12-06/evidence/X136/X152-scale/x152_routes.py` (specs and records in [X152-scale](X152-scale/)), n = 100,000, p = 100, pin cleverly-tmle `7f92b9e2`.

- R0 (L0), 8 cells: [R0-table.md](X152-scale/records/R0-table.md). Peak 1.12 GB or less
  (2.1 designs above the input), library overhead 13 s or less, fits counted equal planned.
- R1 (CatBoost), 5 cells: [R1-table.md](X152-scale/records/R1-table.md). Wall 69 to
  230 s, peak 1.42 GB or less (3.0 designs), overhead 9 s or less, fits equal planned.
- No chokepoint for X136 to X143. One X152 finding: X152-F1 (major, the complete-outcome natural
  course fits 20 learners it never reads), fixed in the X152 thread.
