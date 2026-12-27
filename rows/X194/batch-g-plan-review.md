# Review of the batch G plan

_Fresh review, 2026-12-27 (UTC), of `batch-g-plan.md` at plans commit e7768372, read against cleverly-tmle 45645f68. The text below is unedited._

**Verdict — revise before implementation.**

**Blockers 0 · Major 3 · Minor 2**

## X194

No finding. The live fit retains RZ01, reports `experimental` and `sparse_arm_plugin`, and returns a confidence interval. The proposed documentation changes explain the correct override.

## X255

No finding. Both entry points reproduce the raw `AttributeError`. Constructor validation covers both, and the typed and flat controls agree.

## X297

**Minor — `rows/X194/batch-g-plan.md:69–75`.** Comparing instrumented and uninstrumented fits will miss a regression affecting both. Pin the witness’s selected penalties, estimate, one unsuccessful search solve and four converged finals independently. Also check fixed appendix with limits 1 and 2, where successful fits have exact counts (`riesz/min_distance.py:662–695`).

## X298

**Major — `rows/X194/batch-g-plan.md:90–101`.** Changing `_point_memory_prediction` alone leaves multi-level preview and admission inconsistent. `estimators/tmle.py:3197,3282` omit the level count that admission passes at `:4064`. I reproduced a three-term, two-level projection previewing **799,200** bytes and refusing against **6,458,400**. Pass the level count through `_plan_memory_note`. Count retained levels separately from the width of each level’s band. Add a two-level boundary test.

**Major — `rows/X194/batch-g-plan.md:95–105`.** The plan does not specify enough arithmetic to distinguish justified new refusals from overcharging. The affected fits are those whose explicit or available budget falls between the old and revised forecasts.

| Fit newly at risk | Is a larger forecast justified? |
|---|---|
| Unstratified, multi-term projection with Mammen or Rademacher bands, single or repeated | **Yes.** The observed buffer alone is `256 × 1,000 × 8 = 2,048,000` bytes, exceeding both 496,801 and 799,200. Mammen additionally needs `256 × 1,000 × (4 + 1) = 1,280,000` transient bytes. Repeats reuse the band workspace. |
| Normal multiplier bands | **Yes, with different arithmetic.** Three usable coefficients and 10,000 draws require up to `3 × 10,000 × 3 × 8 = 720,000` bytes for draws and standardization alone, plus stacked and centred curves. There is no 256-row multiplier buffer. |
| Band-off or band-ineligible projections | **Only for actual projection workspace.** I reproduced a ten-term, 1,000-row band-off fit admitted at 1,285,200 bytes. Its simultaneously live `own` and `spread` arrays alone occupy `2 × 1,000 × 10² × 8 = 1,600,000` bytes. Charging band memory would be wrong. |
| Stratified or multi-level projections already counted as multi-estimate | **Only for missing live storage.** The old guard already enables the band when the stem count exceeds one. Replacing one stem by three coefficients mechanically adds `3 × (3−1) × 1,000 × 8 × 1.35 = 64,800` bytes per draw per block before rounding, without establishing six additional independent vectors. |
| Wide unclustered projections | **No blanket increase.** For 466 terms the existing row triangle costs `10,000 × 466 × 467 / 2 × 8 = 8,704,880,000` bytes. Two rank-one pieces instead retain `10,000 × 2 × 466 × 8 = 74,560,000` bytes of factors. The old wide refusals already pass. |

Sources are `estimators/_memory.py:288–309,351–376`, `inference/multiplier.py:808–827,895–907,941–947,1831–1849` and `inference/_projection_leverage.py:345–348,1047–1055,1189–1193`.

Specify separate retained and transient formulas, including multiplier kind, cluster count and concurrent bootstrap work. Test independent live-byte lower bounds and an overcount control. The current buffer assertion alone cannot catch either an inflated forecast or missing non-band workspace.

**Major — `rows/X194/batch-g-plan.md:93–94`.** Removing evaluation from admission changes refusal precedence. A collinear low-level `TMLE.fit` with a one-byte budget currently raises `DataError` before the memory refusal. Deferring validation to `:8580` puts it after the guard at `estimators/tmle.py:5048`. Preserve validation precedence or explicitly declare and test the change. The study interface already validates at `study.py:5969`.

**Minor — `rows/X194/batch-g-plan.md:103–108`.** The old wide refusals and prediction-relative boundary checks already pass without fixing the omission. Keep them as controls. Add a fixed-budget regression that admits today, must refuse after the fix, and asserts zero learner calls. Update the existing triangle-count assertion at `tests/unit/test_point_memory_guard.py:341–352` to distinguish factor and packed storage.
