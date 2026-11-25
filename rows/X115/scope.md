# X115 Technical reference: shared inference, validation and scope pages

Pages: `docs/technical-reference/index.md`, `evidence.md`, `inference.md`,
`validation-methods.md`, `scope-and-refusals.md`, `natural-extension-verdicts.md`,
`hard-stop-review.md`. Reviews: `reviews/tr-core.md` (10 findings), `reviews/tr-scope.md` (18
findings). Reader: a statistician.

## Parts

- **(a) Stale statements.** tr-core S1 (vector-MTP comparator is comparator-backed; check
  `ate_policy`), S2 (the refuter ships ten operations; add the `future_treatment` row and the
  defaults), S3 (the continuous-time replay refusal is `SURVIVAL_UNDERFLOW` at 1e-250; X6 has no
  part (a)), S4 (band default by estimator: on for point and sequential estimators, opt-in for
  continuous-time and survival DR-TMLE, refused for survival C-TMLE); tr-scope S2 (cluster floors
  per family), S3 (simulated-confounding rule counts), S4 (which survival and continuous-time fits
  replay after X106 part H), S5 (47 verdict rows), S6 (X91 (d) shipped), S7 (`nu2_estimator`
  default `"auto"`); `inference.md:525` floor simplification (UG-01 in `rows/X110`); the
  owner-page simulated-confounding count (UG-07). Where a count drifts, replace it with a list or
  add the test that pins it.
- **(b) Shared inference sections.** tr-core P1 (a "Bootstrap" section: percentile and BCa,
  dropped replicates, clusters, weights), U3 (the five `variance_source` values and where each rule
  is defined), U1 (the continuous-time E-value path), U5 (default gamma grid).
- **(c) Assessment coverage by result family.** tr-core U2: one table of which operations each of
  the seven result families runs, generated from `ASSESSMENT_CAPABILITIES` and pinned by a test.
- **(d) Refusal and status indexes.** tr-scope S1, M1, P1 (data-tuned caps run; table of tuned-cap
  refusals with ids X64, X75), M2 (all inference statuses, pinned to the Literal), M3 (known-score
  ATT/ATC refusal; also the DR-TMLE and C-TMLE known-score redirect, MU3 in
  `rows/X116/reviews/tr-other-methods.md`), M4 (two-arm-only estimators), M5 (separable,
  node-law and clustered simulated-confounding refusals), M6 (sampled refute, checkpoint and
  `planned_refits` refusals), M7 and P3 (continuous-time bootstrap and a status table tied to the
  code), P2 (survival DR-TMLE refusal table).
- **(e) Verdict page.** tr-scope P4: decide dated audit or living index, and act on it.
- **(f) Small additions.** tr-core U4 (link the DR-TMLE follow-up foldwise studies).

`scope-and-refusals.md` is also touched by X116 (d); land the two in order or split by section.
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

**X124 handoff (2026-11-25):** cleverly-tmle #756 rewrote the science-stop prose and refusal rows of `validation-methods.md` and dropped the counts in `scope-and-refusals.md`; #764 merged the two policy-ratio truncation rows into one. Part (a) starts from that text.
