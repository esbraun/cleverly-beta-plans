# X122 New tutorials for shipped methods that no example fits

Evidence: `reviews/ex-coverage.md` (the library-wide coverage map, 33 findings), plus pointers in
`rows/X112/reviews/ug-time.md` X-2, `rows/X122/reviews/ug-effects.md` CE-P1,
`rows/X116/reviews/tr-other-methods.md` MP4, `rows/X114/reviews/ug-inventory.md` UG-P1.
One thread per new tutorial (Eric, 2026-11-09), each following "Which checks a page runs" in
`docs/development/example-notebooks.md`, with a callback and simulated data of a known answer.

## Parts

- **(a) Exact event times and competing risks** (EC-10, L). The continuous-time survival fit: risk
  curves for two causes, labels, restricted means, the risk ratio, refute and the band, and what it
  refuses. Move the generator `plots.ipynb` builds inline into `cleverly.datasets`. After X6 part D
  so the bootstrap reads its final label.
- **(b) Conditional effects with intervals** (CE-P1, L). Linear and cosine coefficients with
  intervals, the heterogeneity test, the band, `assess_score` with the paired comparison,
  `targeting_curve`, an indicator modifier; a controlled-direct-effect curve in Go deeper.
- **(c) Sampling weights, strata and missing treatment values on a point treatment** (EC-11, M),
  using `make_biased_sample` and `make_longitudinal_weighted`.
- **(d) Ranking candidate exposures** (EC-12, M). Variable importance with explicit adjustment sets
  and the multiplicity limit; pairs with X114 (a).
- **(e) Choosing learners** (EC-13, M). The default library, a small declared super learner, its
  weights and cross-validated risks (`plotting.learners`), screening many covariates. Slow-tier
  cells or stored output, since the default fit is expensive.
- **(f) A learned rule over two decisions** (EC-42, TR-20, M). `LTMLE(regimens=LearnedRegimen())`,
  its record and its refusals; or a Go deeper section of `discharge-to-readmission` if the X120 (b)
  thread prefers.

Also from the coverage map, owned by the notebook rows: figures not yet drawn (EC-20 to EC-24),
checks not yet shown (EC-25, EC-26 with a generator that has a pre-treatment measure, EC-37, EC-50),
survival options (EC-30 to EC-34), estimands and policies (EC-40 to EC-47), fitting options (EC-27
to EC-29, EC-36). Each is named in its notebook's part in X118 to X121.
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

## Findings X108 discharges

X108 (delivered, see cleverly-tmle `docs/roadmap-delivered.md`) fixed these shared findings; a part of this row does not redo them:
EC-01, EC-02, EC-03 (index and contributor tables).
