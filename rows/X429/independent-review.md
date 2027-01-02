# X429: independent review of the build

**Verdict: clear.** 0 blockers, 0 majors, 0 minors. Read at cleverly-tmle `5015ee8d`, against `cbdafb5c`.

- `_iptw_tilt` divides each calibration direction by its weighted mean absolute value before the bounded solve and turns the coefficients back afterwards. The solved equation is the same one, so the estimand, the curve and the variance are untouched. A direction that is zero on every row keeps the factor 1.
- **Far smaller and larger units.** The plan's review found the shipped estimate wrong near 1e-9. I multiplied the outcome by 1e-9, 1e-14, 1e9 and 1e13 ([extreme_units.py](independent-review/extreme_units.py)): no fit reaches its round limit, and the estimate and standard error differ from the rescaled fit by 7e-16 relative or less.
- **The looser line of one test is right.** The refit test now compares at a relative 1e-9. The outer loop stops at a relative score of 1e-10, so two fits whose solver path differs agree to that order; the largest move is 6e-12.
- The build's own mutations make three of the four new tilt cases fail.
