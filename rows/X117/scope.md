# X117 Technical reference: evidence pages, navigation and a nuisance-learner page

Pages: `docs/technical-reference/method-evidence/` (171 study pages, the index and the grid) and
the implementation matrix in `index.md`. Review: `reviews/tr-evidence-coverage.md` (12 findings).

## Parts

- **(a) Index and matrix hygiene.** TR-EV-01 (list the five off-grid studies instead of counting),
  TR-EV-02 (cites a test file that does not exist), TR-EV-03 (the `survtmle` node-bounds pairing
  ran), TR-EV-10 (link the 30 study pages the matrix omits, starting with the unweighted ordinary
  study and ATT/ATC).
- **(b) Pending-comparator accounting.** TR-EV-04 (the adaptive-IPTW record keeps a pending
  `drtmle` reference although the pairing study ran; the record edit is X124, the prose follows),
  TR-EV-05 (one list of every pending comparator, its study and its roadmap owner).
- **(c) Reader-facing wording.** TR-EV-06 (pages cite the private plans repo, plan ids and dated
  owner decisions: state the rule in the page's words), TR-EV-07 (titles describe methods
  generally; drop "canonical" for the subject and internal owner names such as RM18), TR-EV-08
  (status-of-this-page history paragraphs).
- **(d) Navigation by family.** TR-EV-09: captioned toctrees by family and a family column in the
  grid, with a test that places every page once.
- **(e) Nuisance learners page.** TR-EV-12: construction of each shipped learner, the checks that
  exist and what none of them establishes. X94 will build on it.

TR-EV-11 (variable importance study) is X125.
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

**X124 handoff (2026-11-25):** cleverly-tmle #756 changed `validation-methods.md` (new refusal rows, a future_treatment refuter row, no counts); part (b) reads the page as merged.
