# X114 New user-guide pages: variable importance, run time and memory, plots

Evidence: `rows/X114/reviews/ug-inventory.md` UG-P1, UG-P2, UG-P3; `rows/X114/reviews/x107-workflow.md`
W-16; `rows/X114/reviews/tr-evidence-coverage.md` TR-EV-11.

## Parts

- **(a) Rank candidate exposures (variable importance).** A guide page with one runnable example,
  explicit adjustment sets, the multiplicity statement, `keep_fits=False`, the fit preview and the
  assessment surface. The page states the support label it gets; until X125 registers a study, the
  adjusted p-values' false-discovery claim reads as experimental and the page says so.
- **(b) Run time and memory.** One decision page: preview (`planned_fits`, `planned_refits`,
  `variable_importance_plan`), shrink (`sample_limit`, `keep_fits`, fold counts), parallelize
  (`n_jobs`, thread limits `set_thread_limit`/`get_thread_limit`/`refresh_thread_pools`), limit
  memory (`max_memory_bytes`, the X106 guards), resume (`checkpoint=`).
- **(c) Which plot answers which question.** Keyed by result family; display limits (`max_points`,
  `max_rug_points`, `max_intervals`, `page`), `notes(fig)`, `style`, `PALETTE`. Coordinate with X92.

Each page needs a PRELUDES entry for its fences and a link from `capabilities.md` (X109 (a)).
## How to work this row

- Source: the documentation review of 2026-11-25, run against cleverly-tmle main `d30703e` (0.2.8),
  one review thread per page group or notebook. The review files sit in the `reviews/` folder named
  below. Each finding has an id, the page and line, the evidence and a proposed fix.
- Re-check every finding against current main before editing: code has moved since `d30703e`, and a
  reviewer's "guess" is not a finding until it is confirmed.
- One PR per part unless the part says otherwise. Plan, review, implement, review, then merge on
  green CI (guide/process.md). Docs-only parts need no study.
- Follow cleverly-tmle `CLAUDE.md` "Documentation writing" and the documentation procedure:
  `python -m tests.prose`, judge each finding, `--update` the ledger, `nox -s docs`, and the reader
  review for a rewritten data-scientist page. Borrow refusal, interval, label and study facts from
  their owner pages by link (writing-for-readers.md, "Facts a reader page borrows").
- Describe methods generally, keep TMLE first, and write no "alpha" or "beta".
- A finding that turns out to need a code change goes to X124 (a message, docstring or record that
  misstates the code) or X123 (an option or call the public API does not reach), not into a docs PR.
