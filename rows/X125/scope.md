# X125 Registered study of variable importance

`variable_importance` ships and is presented on reader pages, but no registered study measures it
(TR-EV-11 in `rows/X125/reviews/tr-evidence-coverage.md`). It fits the causal estimator once per
candidate covariate and adjusts the p-values by Benjamini and Hochberg, a repeated-sampling
multiplicity claim.

## Scope

1. Source read first (local research thread): whether Benjamini-Hochberg controls the
   false-discovery rate under the positive dependence between candidate fits that share data, and
   what the variable-importance estimand's influence curve is per candidate.
2. A declared study with null, non-null and correlated-null candidates, measuring the
   false-discovery rate and power of the adjusted p-values and the coverage of each candidate's
   interval, at margins the design review sets.
3. Support rows and an evidence page; X114 (a) and X122 (d) then read the label from it.

A missing theorem blocks only the claim it affects: until then the false-discovery claim reads
experimental.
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
