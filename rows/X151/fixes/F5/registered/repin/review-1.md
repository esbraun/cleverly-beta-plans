# Design review 1 of the re-pin at ATT_ARM_FLOOR = 24 (Opus, 2026-12-10)

Reviewed tmle 9029c60edc..1c0fea8348 (patches in this folder). RUN blanked in the brief (B1).

- B2: the gated 12-cell ATT pool vs 0.945 at D7's R passes with probability 0.62 (0.39 at 2x):
  its point estimate (0.9414) is under the null, so a pass would be luck.
- The shortfall is composition, not floor: the k=6 mixture (mix6_noid, ATT6_0.9_noid) covers
  about 0.91-0.92 near the floor; the steep-tail mirror (SATT0.02_4, SATT0.015_3) about 0.935 at
  every c_lab, including above 40. Without them, [24,48) covers 0.954.
- Recommended E1: claim D7's gated cells minus the families D7 rule 4' filed (8 cells); gate rule
  1' (pass 0.974) and the 0.945 two-band pool (0.975) on them; report the 12-cell pool and the
  [F,4F/3) band (M2: [24,32) pooled 0.933); file the excluded families red, owner X151.
- Alternative: floor 40 (pool 0.907, supported share 0.827 -> 0.619, steep tail unfixed).
- M3: FAMILY_BAR 0.95 unattainable with near-null ATT gates (~0.89 under E1; 0.934 even if every
  base reading were perfect). M4: rule 3'(a) att 0.968; doubling the rule 3' cells' R gives 0.984.
- Minors m1-m6: list all pool cells in the docstring; 2 vs 3 bands immaterial (0.617 vs 0.609);
  declare first-N design weights; confirm att_weight mutation count at 24 in the smoke; note
  mix6/ATT6 lose ~360 supported fits between 20 and 24; label the clustered ATT stratum report-only.
- Decisions for Eric: scope (E1 or floor 40) and how FAMILY_BAR treats the ATT gates.

## Remediation (2026-12-16, after Eric's three cards)

| finding | resolution |
| --- | --- |
| B1 | `RUN` stays blank until the floor-24 commit merges; the row thread sets it then. |
| B2, E1 | Eric chose E1: `ATT_POOL` holds the 8 cells; the k=6 mixture and steep-tail families are reported cells (`ATT_FILED`, X151-F15/F16); D7's rule 1' gates the 8 cells (forecast 0.974), the pool 0.975 (tmle 9b25b9a3). |
| M2 | The 8-cell and D7's 12-cell `[F_att, 4F_att/3)` bands are reported (`att_reported`, 210b5f3f). |
| M3 | Eric chose to keep `FAMILY_BAR` 0.95 and state the forecast: 0.888 in the declaration, pinned by `test_the_family_forecast_is_the_stated_one`. |
| M4 | The rule 3' cells run at twice `R` (rule 3' (a) on the ATT 0.984). |
| M1, M5 | Covered by E1 (pool membership and weights) and the re-read of the bands at `F_att`. |
| m1 | The docstring lists the pool cells. |
| m2 | Immaterial (0.617 vs 0.609), noted in the docstring. |
| m3 | First-`N` design weights declared in the docstring. |
| m4 | See review 2, M1: `att_weight` now reads the fits it newly supports. |
| m5 | The loss of about 360 supported mix6/ATT6 fits between 20 and 24 is noted. |
| m6 | The clustered ATT stratum is labelled report-only. |
