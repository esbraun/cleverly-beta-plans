# X142 part H: folding the grid (row thread)

Inputs: the grid records `../run/out/` (branch `claude/x142-h-grid`) and X106 part D's fit input
`recal-input.jsonl` (plans `6e0b8606d97^:rows/X106/D/evidence/2026-11-25-j2d-recal/`).

1. `trule.py`: the T rule fixed before the run. All four routes read a T 4 rise 0.96 to 0.98 times
   the T 2 rise per counted bin, so the term is `pB` (width x bins), not `TpB`.
2. `hrecal.py recal-input.jsonl ../run/out h-input.jsonl`: part D's input with the four continuous
   families' 640 rows replaced by this grid's rows of the same cells (part D's family labels kept),
   plus 78 width, T-pair and off-shape rows; the six sealed final cells and default-library cells out.
3. `fit.py` (NOTES item 7: `h_width`, `h_tpair` counted as fitted) with pB in the guard's TERMS,
   `J2D_MARGIN=1.35 J2D_RELATIVE=<six continuous> J2D_CEILING=3.5 J2D_CEILED=<four>`, on the four
   families' 716 rows: `fit-h.out`, `constants-h.json`. Fitted 1.35 to 3.50; checked 1.35 to 1.62.
4. `extbox.py constants-extbox.json h-input.jsonl > extbox-h.out` (part D's constants for every other
   family, as their peaks are part D's): only the four families' fitted width moves, 17 to 100;
   floor check none.
5. `readings.py`: width cells, shipped constants 0.70 to 3.06, refit 1.35 to 3.38; sealed final
   width cells 1.12 and 1.13 shipped, 1.85 and 1.70 refit.
Next: allowance refits (GLM now; default library when the last seven cells land), generate.py,
docs tables, review, PR.
