# X119 Over-time example notebooks, one notebook per part

One part per notebook, one thread and one PR each. Each part reads its review in `reviews/`,
applies X108 (e) before adding main-path text and uses X108 (f)'s shared "check the fit" block for a
longitudinal fit. Parts are independent.

## Parts

- **(a) `weekly-outcomes`** (`reviews/ex-weekly-outcomes.md`, 16). The sensitivity dropdown gives
  a wrong reason for the simulated-confounder refusal (WO-S2, WO-P2); unused `RegimeMean` plan
  means (WO-U1), balance over time, weight and overlap figures, the weight-cap curve, influence
  rows (WO-U2 to U4, U9); IPSI is described as a TMLE (WO-U6); main path 2,697 words.
- **(b) `sequential-offers`** (`reviews/ex-sequential-offers.md`, 12). Wrong "no study covers three
  offer levels" claim, wrong note number, probe logs predate the current interval, "slightly wide"
  claim; balance over time, figures, `truncation_curve`, tenure drop-one; the weighting-only
  baseline and end-of-study SDR (EC-46, EC-47); the weights figure (EC-20).
- **(c) `sequential-pricing`** (`reviews/ex-sequential-pricing.md`, 26). Protocol-reading text no
  longer matches the printed "No study protocol was recorded."; probe coverage counts use the old
  Wald interval while the page shows MOVER and skew-t; `ratio_trim` shown in its page (EC-28).
  Depends on the Fix-9 PR (MTP ratio route and reading): start after it merges.
- **(d) `schedules-and-intensity`** (`reviews/ex-schedules-and-intensity.md`, 17). No figures;
  never fits the all-high against all-low gap it quotes; the cross-fit refit it recommends is never
  shown; main path 2,618 words. The flat `truncation_curve` on the dose fit is a code question for
  X124.
- **(e) `model-based-over-time`** (`reviews/ex-model-based-over-time.md`, 16). No TMLE fit;
  refutation runs on the blip model rather than the reported g-formula (use `RegimeContrast`); the
  conclusion says a targeted plan was not estimated though the g-formula supports one (MBT-08, needs
  a truth extension); no figure (MBT-09). The blip helper and the study route for the structural
  fit (MBT-12) are X123.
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
