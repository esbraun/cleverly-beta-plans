# X157-F3 fix plan review 1 (rev 1), 2026-12-07

Reviewer: fresh agent on the review model, medium effort, against cleverly-tmle `bcaa3232`.
Verdict: **revise**. Findings, each folded into rev 2:

1. Table right for listed rows; missing G29.g1 and G29.g2_g5 (parametric g-formula, tilt regimens,
   `Incremental(2.0)` only, `canonical_parametric_gformula.py:214, 225`). Add at ratio 2.
2. Longitudinal `RiskRatioTilt` row `G10.rr_tilt` has the same defect with its own statistic
   (only delta 0.25 measured; max/min is the wrong measure). Filed as X157-F10, fixed in the same PR.
3. No mediation `SupportKey`: `mediation_support` (`estimators/mediation.py:190-275`) needs its own
   `tilt_ratio` argument and measured maximum beside `MEDIATION_MEASURED`.
4. Row `limits` never reach an unmatched fit (`_support.py:2853`), and `_named_axis` prints a float
   as a bare name and decides "differs" by `==`: add a dedicated reason sentence and one shared
   coverage predicate for `differing_axes` and `_named_axis`.
5. G33.cross_fitted takes 2: no per-kind ratio mechanism, and the `nine_tilts` pointwise cell is an
   expected-fail control (0.79). Note the band cell's superset grid in `test_band_cell_mapping.py`.
6. The planned mutation control does not bite (0.5 and (2, 0.5, 1.5) have ratio exactly 2). Use
   below-limit witnesses and the listed ratio-definition witnesses; cover the `CausalStudy` route
   and `G34.msm`.
7. Docs: list the pages that state the conditions; no generated tables regenerate.
