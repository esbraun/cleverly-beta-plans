# X109 User guide: capability map and configuration reference

Pages: `docs/user-guide/index.md`, `capabilities.md`, `methods-learners.md`. Review:
`reviews/ug-inventory.md` (18 findings, plus an inventory of the public API in its section 1 and
the post-2026-10-25 coverage table in section 3).

## Parts

- **(a) Rebuild `capabilities.md` as a task and method map.** UG-U1 (the whole time-to-event
  family is missing), UG-U2 (ATT/ATC, known mechanism, natural course with PAR/PAF, learned and
  optimal rule values, dose-response curve, targeting curves and external scores, variable
  importance), UG-S3 (what is unimplemented versus tracked; separable and controlled direct effects
  ship; the `riesz_tmle` row), and section 5 item 4 (replace restated fact blocks with links).
  One table "question | estimand | where to read", sourced from the technical matrix.
- **(b) Configuration reference in `methods-learners.md`.** Learners: UG-U5 (every `ModelSpec`
  slot, who reads it, its default; screening and the density ratio). Intervals and runtime: UG-U4
  (`Inference` and `Runtime` fields and defaults, including the band default). Targeting and folds:
  UG-U7 (all `Targeting` fields), UG-U8 (`targeting_scheme="fold"`, `fold_evaluation`), UG-S2
  (`repeats` combines by the mean for learned rules). Methods: UG-U3 (the three baseline method
  objects, survival routes of DR-TMLE and C-TMLE, continuous time takes `TMLEMethod` only), UG-U9
  (C-TMLE strategies and selection settings), UG-U10 (DR-TMLE, adaptive IPTW and adaptive TMLE
  options), UG-U11 (longitudinal-only settings), UG-S1 (`cluster=` on the design, `id=` only on the
  engine). May split into the four sub-parts above, one PR each.
- **(c) Engine-only options.** UG-U6: after X123 routes them, document the route; until then, list
  the options only the engine classes take.

Neighbouring observation (results-assessment says to turn on a band that is on by default) is
owned by X110 (UG-02).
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
