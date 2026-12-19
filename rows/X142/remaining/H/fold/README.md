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

## State 2026-12-19 05:00Z (handoff)

- cleverly-tmle branch `claude/x142-h` (pushed, no PR): pB in TERMS; `part_h/` (cells, fit.out,
  constants, readings); extbox.out; CONSTANTS and FITTED regenerated; GLM allowance refit with
  `glm/allowance-h.jsonl` (`allow.py ../run/out glm`): 15.55 / 15.69 B, LTMLE fixed 0.19 MB,
  GLM_FACTOR 1.75, GLM_RANGE width 100. X166-F8's four GLM final cells now enter the fit
  (`GLM_SPENT_FILES`): against the part H bare constants the refit read one of them at 1.32,
  below 1.35; part H's two GLM final cells (1.45, 1.37) are the sealed set now.
- Waiting: the last default-library cells; then `allow.py ../run/out lib` into
  `part_d/allowance-h.jsonl`, ALLOWANCE_FILES, LEARNER_* refit (preview on 17 cells: LTMLE 12.85 MB +
  19.62 B, SDR unchanged, factor 3.75 holds; old finals stay sealed), LEARNER_RANGE width, the
  default-library docs paragraph, then implementation review and PR.

## State 2026-12-19 09:40Z

- Grid complete (886/886, grid branch 9535552b521). Default-library allowance refit:
  `allow.py ../run/out lib` -> cleverly-tmle `part_d/allowance-h.jsonl` (24 cells, 2 final). One
  resident cell (a-lib-mtp-w100-B40-n500-rss) recorded rss_children == rss_parent at one worker, a
  fork before exec counting the parent's shared pages; allow.py reads it at the parent's rise
  (49 vs 329 MiB) and keeps `rise_measured`. LTMLE 12.86 MB + 19.63 B, SDR 7.05 MB + 23.52 B;
  LEARNER_FACTOR 3.75 holds; LEARNER_RANGE width 100.
- cleverly-tmle claude/x142-h at 7a318ca45b: all Part H changes; guard suites pass (667 + 213).
  Implementation review running; then nox docs, docs_impact, PR.
