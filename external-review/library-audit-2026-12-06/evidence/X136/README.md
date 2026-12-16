# X136 evidence kept after the row closed

Row X136 (covariate-matrix copies, memory preflight and saved size on point-treatment routes)
closed on 2026-12-16. Its code merged in cleverly-tmle #1022 (A1), #1057 (A2), #1086 (B1), #1161
(B2a), #1172 (B3, the point memory guard) and #1174 (C, a saved result stores the data once).
These files outlive the row because findings X150-F8, X160-F2, X160-F3, X161-F1 and X162-F2, the
audit rows' coverage files and X137's evidence still cite them.

- `audit-evidence-<ID>.md`: what each feeding audit row measured on the point routes.
- `X150-scale/`, `X152-scale/`, `X160-scale/`, `X162-scale/`: the harness cells, routes and
  records behind those findings (`X162-scale/b2a/` holds the B2a acceptance cells).
- `probes/`: the probes the evidence names (`sdr_route.py` is X164's route).
- `A4-calibration/`: the harness cells and `point_route.py` behind B3's margin and factors. The
  shipped records are in cleverly-tmle `tests/diagnostics/x136_point_memory/`.
- `B4/fitted_probe.py`: the B4 probe below.

## B4: the scope's remaining copies (assessed 2026-12-16 on main 443ce1d6)

None needs a fix.

- **Exposure ranking's kept data.** Already fixed on main: kept fits hold no design, and
  `_CovariateStore` (`exposure_ranking.py`) keeps each covariate column once for the whole run
  and rebuilds a candidate's design on request, byte for byte.
- **Mediation's per-fold predictions on every row.** These are `n x arms` arrays per fold, a few
  columns against a design of hundreds, and the pseudo-outcomes need them. B2a measured the whole
  mediation fit at 2.6 designs above the data (`X162-scale/b2a/`).
- **`to_frame` per fitted-policy fold.** `FittedPolicy.fit` takes a frame by contract. The probe
  (n = 50,000, p = 100, continuous treatment, 3 folds, logistic learners, `n_jobs=1`, tracemalloc)
  reads 13.72 designs at peak with a `FittedPolicy` against 13.47 with the same fixed `Shift`:
  0.25 designs, inside the binned density's own peak. That 13.5-design peak of a continuous
  treatment belongs to the binned density's hazard table, which X142 owns (fix-table 9z,
  X158-F9); B3 refuses a memory budget on continuous treatments for that reason.

The row's plan, reviews and progress log are in git history before the close.
