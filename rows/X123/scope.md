# X123 Public API gaps the documentation needs

Code row. Options and calls that ship on an engine class but that `CausalStudy` and the typed method
objects do not reach, so a reader who follows the guide cannot use them, or a message advises a
keyword the reader's route refuses. Each part needs a plan and review; a part that adds a new
inference claim needs its own evidence or reads experimental.

## Parts

- **(a) Route engine-only options through the method objects.** UG-U6
  (`rows/X109/reviews/ug-inventory.md`): `bootstrap_interval`, `variance` (including
  `"policy_weighted"` and the continuous-time `"switched"` choice), `cluster_variance="jackknife"`
  (tr-longitudinal MU1), `max_memory_bytes`, and on continuous-time fits `hazard_library`,
  `censoring_library`, `restricted_horizons`, `norm`, `tilt` (tr-other-methods MP1). Today they
  raise `MethodConfigurationError: unsupported tmle option(s)`. Route each through the right
  config group (`Inference`, `Runtime`, `ModelSpec`, `Targeting`), or refuse it with a typed
  refusal that names the engine route. Fixes the `SparseInfluenceWarning` advice
  (`inference/sparse.py:407`, `:414`) that names `bootstrap_interval='bca'` to `TMLEMethod` users
  (LS-S2).
- **(b) The dose-response curve in `CausalStudy`.** `DoseResponseTMLE` is "not wired" into the study
  API (dose-response P2, UG-10); wire it with its protocol, labels and assessment surface.
- **(c) Dropped (Eric, 2026-11-25 06:24Z, decision card).** It would extend the structural nested mean model, which the 2026-11-14 decision bars; the docs keep `snmm()` outside `CausalStudy` and the `contrast` route, and say so (X119 model-based-over-time part, X112). Original text: **The structural nested mean fit on the study route.** `snmm()` takes no protocol, so its
  result has no protocol fingerprint and identify does not list it (MBT-12); add the route, and a
  helper that returns a blip effect for named feature values with its interval.
- **(d) A typed learned-rule contrast.** `RegimeMean`/`RegimeContrast` refuse a `LearnedRule` item
  (TR-14, TR-5); add the contrast of a learned rule's value against a known regime if its interval
  follows from the shipped influence curves, otherwise refuse it explicitly and say what is missing.
- **(e) An E-value figure.** `EValue` has no plot; `plots.ipynb` hand-draws it with a private
  helper (PL-M5, PL-S6). Ship a public figure in `cleverly.plotting`.
- **(f) A known randomization probability in the trial-with-external-data design.** TR-U2
  (`rows/X113/reviews/ug-effects.md`): decide on the merits whether the design takes the trial's
  known treatment probability; if not, refuse the field with a typed refusal.

Contrasts between declared dose pairs (dose-response U4) go to roadmap item X95 as a new part, not
here.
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

## Part (g): restricted means in CausalStudy (added 2026-11-25)

Eric chose on 2026-11-25 to add part (g): a restricted mean survival (and restricted mean time lost) estimand on the `CausalStudy` route for time-to-event questions, so a study user gets what the engine already ships (`ContinuousSurvivalResult.rmst`/`rmtl`, `result.rmst(d, tau)` on binned grids). The plan-a review (Q2) states the reasoning: a restricted mean joins the targeting equations, so it belongs on the estimand declaration, not a method field; the registered `continuous-survival-functionals` study already licenses the engine path. When (g) lands, part (a)'s R10 refusal changes to point at the new estimand.
