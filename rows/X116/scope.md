# X116 Technical reference: method pages

Reviews: `reviews/tr-point.md` (5), `reviews/tr-longitudinal.md` (17),
`reviews/tr-other-methods.md` (10). Reader: a statistician.

## Parts

- **(a) Point-treatment pages** (`point-treatment-tmle.md`, `cv-tmle.md`, `collaborative-tmle.md`,
  `adaptive-tmle.md`, `adaptive-iptw.md`). S1 (the declared-rule interval on every inference scale,
  including MOVER and skew-t; say whether the quoted coverage rows use the composed half-width),
  S2 (study S6 has a result), M1 (each page names the interval shape a reader will see), M2
  (`cluster_variance=` row; the docstring disagreement goes to X124), M3 (`selection_estimand` is
  `ctmle_estimand` on the engine). Also tr-scope S1's copy at `point-treatment-tmle.md:2630`.
- **(b) Longitudinal pages** (`longitudinal-tmle.md`, `sequential-baselines.md`,
  `structural-dynamic-effects.md`, `parametric-gformula.md`). ST1 (DR-TMLE has a survival
  derivation; intro-table row), ST2 (bootstraps of the baselines, the g-formula, SDR and IPSI give
  percentile and BCa intervals and a sup-t band, experimental; the three docstrings go to X124),
  ST3 (only LTMLE has lower floors; others keep 20), ST4, ST5, ST6, ST7, ST8 (retired labels RM42b,
  X44), ST9 (memory claims cite the private plans repo: cite committed tests or move the records
  into `tests/canonical/`), MU1 (`cluster_variance="jackknife"`), MU2, MU3 (study links), MU4
  (settings tables), MU5, MU6, MU7.
- **(c) Survival pages.** tr-other MU1 (refute cost tools), MP1 (settings by route table with
  `MEASURED_DEFAULTS`), MP2 (hazard learners and the Cox separation warning; the jump-bound text at
  `continuous-time-survival.md:593-620` is stale since #732), MP3 and tr-longitudinal MP1 (a home
  for the drift-corrected survival TMLE in the DR-TMLE pages, with refusals and diagnostics). W1:
  when X6 part D lands, its PR updates the bootstrap sentences.
- **(d) Dose, MSM, conditional and DR-TMLE hygiene.** tr-other ST1 (the npcausal comparison ran:
  12 of 12 truth rows, 3 of 6 paired, three red cells owned by X93; the upper-dose SE is
  conservative), ST2 (retired ids RM19, RM13, RM27, X83), MU2 (cross-links between the continuous
  MSM and the dose-response curve), MU3 (known-score redirect row; the scope-page copy is X115
  (d)), MU4 (MSM assessment table).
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
