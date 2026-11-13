# Fix-5 plan review 3 (rev 3, plans `fb2bef8`)

**Verdict: implement.** Every finding of review 2 is resolved, and the remediation adds no blocker
and no major. Four minors remain, each cheap enough to fix during implementation.

Counts: 0 blocker, 0 major, 4 minor, 0 nit.

Reviewer: Opus, 2026-11-12. Code at cleverly-tmle `1136744`. Commands ran from
`/home/user/cleverly-tmle` with `.venv/bin/python`. `P=/home/user/cleverly-beta-plans/rows/Fix-5/probes`.

## Review 2 findings

| finding | status |
| --- | --- |
| B1: fixed-capacity learner, no consistency | **resolved.** `σ̂² = max(σ̂²_IC, σ̂²_pw)` (3.3). The argument is sound: σ̂ ≥ σ̂_IC in every sample, so the interval contains the default one, coverage is at least the default's at every n, and coverage is asymptotically at least nominal wherever the default is valid, with no condition on the variance learner. For a contrast or a smooth ratio, `max(λᵀΣ̂_ICλ, λᵀΣ̂_pwλ) ≥ λᵀΣ̂_ICλ`, so the nesting holds there too. The probe numbers under the max match my review 2 recomputation (law B 0.947 to 0.980, law P d5 0.982 to 0.986). Witness 11 tests the nesting |
| B2: no gate fails when too wide | **resolved.** The SE-ratio clause has red-narrow at lo < 0.93, red-wide at lo > 1.25, `conservative` at hi > 1.07, and calibrated otherwise. The controls show each failure: SE × 0.70 gives 0.73 to 0.82, below 0.93; SE × 1.40 gives 1.46 to 1.64, with lo far above 1.25 at half-widths of 0.04 to 0.05. The license text comes from the gated reading |
| M3: learned ratio with a misspecified Q | **resolved.** The condition is stated in 3.3, the `pricing_learned_*` cells are reporting, and the `G39` notes carry the condition. See minor 2 for the width |
| M4: full form unmeasured; negative variances | **resolved.** The shipped `σ̂²_pw` is the diagonal form probe 5 measured, which the max makes legitimate. The fallback takes the IC variance below `1e-12 · σ̂²_IC` or when not finite, `variance_source` is recorded, the kind stays `wald_policy`, and witness 4 forces the path. No non-positive value occurred in the screen (`d3_nonpos` and `d5_nonpos` are all 0 in `r3_screen.parquet`) |
| M5: screen tuned on the gated laws | **resolved.** The screen runs on law P `price_down` at three nodes, `price_up` at five, and law B `p2` and `p3`, none of which gates an option row, and `G39.*.tau3 wald_policy` stays experimental for that reason. The preview reproduces (`r3_screen_summary.py $P/r3_screen.parquet`): worst cell under the max 1.092 for d3 (`price_down` at three nodes, `ey`) and 1.050 for d5 (`price_up` at five nodes, `ey`). The held-out configurations are light-tailed (Wald CV 0.02 to 0.09), so the screen cannot rank the learners on heavy-tail width. Under the max that affects width only, and the gated SE-ratio clause reads the width; no finding |
| M6: consumers | **resolved.** I opened the cited lines: `results.py:95` (`covariance_rule`), `:198` (`smooth_contrast`), `:315` (`transform_estimate`), `:795` (`ratio_contrast`), `:1207` (BCa); `influence.py:796` (the `covariance_rule` field), `:1690` (repeats median); `estimator.py:1951` (`covariance`), `:1983` (`contrast`), `:2101` (`ratio`); `multiplier.py:576`; `study.py:2998`. Each is what the table says. Gaps are in minor 3 |
| m7 to m10 | resolved: the M2 reading is declared (6.4), the Fix-9 trigger is coverage or SE ratio, the in-use warning note is kept, and open question 6 is put as a change of criterion |

## Minor findings

### 1. MINOR: the 1.25 too-wide cap was set after the probes

**Evidence.** Probe 5 and 6 read 1.24 to 1.27 under d3 and 1.13 to 1.17 under d5 on law P `tau5`,
and the cap of 1.25 sits between them.

**Remediation.** State in 6.4 that the cap was chosen after these readings, with the reason (about
a third more sample), so the declaration does not read as pre-registered blind.

### 2. MINOR: the `G39.*.tau5` license covers learned-classifier fits whose measured width exceeds the plan's own cap

**Evidence.** The license comes from the exact-ratio cells. The key cannot tell `OracleRatio` from
a learned classifier, and the learned reporting cells read SE ratio 1.36 to 1.42 under the max.
That is above the 1.25 at which 6.4 refuses a license. Coverage is protected by the nesting, so this
is a width cost, not a validity problem.

**Remediation.** Have the note say plainly that on the learned route the measured SE ratio is about
1.4, which the study's rule would read as too wide.

### 3. MINOR: two consumers are missing from 4.9

**Evidence.**

- `LTMLE(msm=...)` (`longitudinal/estimator.py:54, 275-281`; `longitudinal/msm.py:822, 1200`)
  builds coefficient variances from stacked curves. It is neither refused in 4.2 nor carried in
  4.9.
- The new estimate fields (`variance_source`, the shared `PolicyCovariance` that `contrast()`
  reads) must survive `result.save()` / `cleverly.load()` and `serialize.dumps()` / `loads()`.
  Otherwise `contrast()` after a load fails or falls back silently.

**Remediation.** Refuse `msm=` under the option (new code, before any learner), or carry the max
for each coefficient. Add a save/load round-trip witness for an option estimate's `contrast()`.

### 4. MINOR: section 1's text overstates the guarantee for learned ratios

**Evidence.** Section 1 says the option's interval "contains the default one". That is true. But a
reader page that quotes "covers <study reading>" next to it would imply the same coverage on the
learned route, which 3.3 excludes.

**Remediation.** Keep the condition sentence of 3.3 beside the coverage figure in
`longitudinal-tmle.md` and in the user-guide row.

## Checks with no finding

- The coverage argument for the max, including contrasts, ratios, `transform=` (variances scale by
  `slope²`, so the max carries over) and the repeats median.
- The SE-ratio clause, its controls and its declared readings. The coverage floor at 1,653 of
  1,800 and 925 of 1,000 is verified.
- The fallback and `variance_source`: the kind does not change on fallback, and diagnostics report
  the share.
- The held-out screen design and its rule.
- Labels: `G39.*.tau5` default stays experimental; `tau3 wald_policy` stays experimental; the
  `G24` note; no reserved ids.
- The budget, about 63 CPU-hours: the screen costs 3.2, and `tau2` replaces `tau3`.
