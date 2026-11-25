# X123 progress

One dated entry per step, newest last.

- 2026-11-25: row opened.
- 2026-11-25: claimed by cloud thread "Close public API gaps the docs need". Part (c) extends the structural nested mean model, which the 2026-11-14 decision bars unless a TMLE row needs it; asked Eric. Planning (a), (b), (d), (e), (f).
- 2026-11-25 06:24Z: Eric dropped part (c) (decision card): no study route or blip helper for the structural nested mean model; docs document the current route.

## Part (g) implementation notes (branch claude/x123-g)

- Score rows (plan 3.6, test 16): the longitudinal score_equations lists one solver row per node,
  not one per estimate, so no restricted row is added; test 16 pins that the rows equal those of
  the fit without the field and that the check passes. The tech-ref page states the weighted-sum
  identity instead.
- Added `LongitudinalResult.restricted_weights` beside `restricted_index`: a narrowed contrast
  study result keeps no level risks, and the truncation replay needs the stored combination.
- Engine refuses before any learner a tau whose lower grid times horizons= omits
  (MethodConfigurationError, invalid_declaration).
- rmtl on a SurvivalDRTMLE result refuses with RMST_REFUSAL too (plan named rmst only).
- RegimeMean/RegimeContrast normalize restricted_horizons at construction (R-g4 fires there).
- Summary meanings and a contrast-only curve panel were added.
- Release notes: no draft file exists for the next version (notes are drafted at release time per
  releases.md), so the G14 label change is to be stated in the PR body and the release notes then.
- Drift engine as an unaudited path for new targets: tracker note still to be filed (outside g).
