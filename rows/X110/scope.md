# X110 User guide: intervals, assessment, sensitivity and refutation

Pages: `docs/user-guide/results-assessment.md` (1,433 lines) and `reading-output.md`, plus the
interval paragraphs of `data-design.md` that point here. Review: `reviews/ug-analysis.md` (groups G1
and G2; ids UG-01 to UG-07, UG-13 to UG-16, UG-20, UG-21).

## Parts

- **(a) Intervals, the bootstrap and bands (one section others link to).** UG-01 (few-cluster
  floors are per family, not 10/20; same fix on `technical-reference/inference.md:525`, owned by
  X115), UG-02 (the simultaneous band is on by default; say why examples turn it off), UG-03
  (interval-scale exceptions, `interval_scale`, `effective_df`, the df column appears below 250),
  UG-04 (`reading-output.md` omits the skew-widened interval note), UG-13 and UG-20 (how to ask for
  the confidence level, the bootstrap and band options, with each option's label).
- **(b) Split `results-assessment.md`.** UG-21: read and save results; the assessment battery;
  sensitivity; refutation. Move contract paragraphs (support and load tables, simulated-confounding
  replay contracts, named tests) behind links to `validation-methods.md`. Reader review required.
- **(c) Refutation page content.** UG-15 (the four undocumented tests and the refutation
  arguments), UG-14 (generated-outcome process by outcome family), UG-06 (generated-outcome scope),
  UG-05 (`marginal_bounds` is in the refit class), UG-07 (drop the stale simulated-confounding stop
  counts; the owner-page count and a test that pins it go to X115).
- **(d) Checking your own configuration.** UG-16: `CoverageStudy` and `summarize_replications`,
  when to run them, the three numbers, and that the result does not change the support label.

Order: (a) can merge first. (b) and (c) are one rewrite and may be one PR. Cross-links to tutorials
(UG-22) for these pages land with X111 (c).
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

**X124 handoff (2026-11-25):** cleverly-tmle #756 dropped the refuter and stop counts from the technical reference; `results-assessment.md` lines ~1289-1296 still state counts and should drop or derive them the same way.
