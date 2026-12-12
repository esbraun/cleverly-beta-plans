# X169-F2 selection-move comparison

Records per tree: 850 (cap 25).
- old: `{"tree": "/tmp/x169-moves/old", "commit": "4b50873de94cbe4dd3f7d6e39c4c5cadf49bfef4", "dirty": false, "python": "3.13.14", "numpy": "2.5.4", "scipy": "1.18.1", "sklearn": "1.9.1", "blas": "scipy-openblas 0.3.34.106.0", "cap": null, "block_rows": null}`
- new: `{"tree": "/tmp/x169-moves/old", "commit": "4b50873de94cbe4dd3f7d6e39c4c5cadf49bfef4", "dirty": false, "python": "3.13.14", "numpy": "2.5.4", "scipy": "1.18.1", "sklearn": "1.9.1", "blas": "scipy-openblas 0.3.34.106.0", "cap": 25, "block_rows": null}`

## Identity columns (verdict)
- `error_type` differs on 0 records
- `moves` differs on 0 records
- `selected` differs on 0 records
- `g1_selected` differs on 0 records
- `g2_selected` differs on 0 records
- `dropped_terms` differs on 0 records
- `clipped` differs on 0 records
- `n_steps` differs on 0 records
- records with an error in either tree: 0

## Estimates and standard errors
- largest |old - new| of `psi[risk_regimen[a1 @ t=2]]`: 0
- largest |old - new| of `se[risk_regimen[a1 @ t=2]]`: 0
- largest |old - new| of `psi[risk_regimen[a0 @ t=2]]`: 0
- largest |old - new| of `se[risk_regimen[a0 @ t=2]]`: 0
- largest |old - new| of `psi[ate_regimen[a1 vs a0 @ t=2]]`: 0
- largest |old - new| of `se[ate_regimen[a1 vs a0 @ t=2]]`: 0
- non-finite on one side only, or differing non-finite values: 0
- value gaps above 1e-12: 0; worst 0 at None

## Risks, margins and fold paths
- largest relative cv_risk gap (identical identity columns): 0
- largest relative train_risk gap: 0
- relative selection margin: min 7.76e-08, 1st percentile 9.39e-07; records with a margin under 100x the largest gap: 0
- fold-path flips (relative cv_risk move above 1e-06 with the same selection): 0 []

## Was the alias code exercised (records with a nonzero dropped-term count)
- or10_qcorrect: 0 of 50
- or10_qcorrect_crossfit: 0 of 50
- or10_qcorrect_n500: 0 of 50
- or10_qwrong: 0 of 50
- or15_binarized: 0 of 50
- or15_qcorrect: 0 of 50
- or15_qcorrect_glower: 0 of 50
- or15_qcorrect_n2000: 0 of 50
- or15_qcorrect_n500: 0 of 50
- or15_qwrong: 0 of 50
- or1_qcorrect: 0 of 50
- or1_qcorrect_n500: 0 of 50
- or1_qwrong: 0 of 50
- s2_or10_qcorrect: 0 of 50
- s2_or10_qwrong: 0 of 50
- s2_or15_qcorrect: 0 of 50
- s2_or15_qwrong: 0 of 50

**Verdict:** ROUNDING ONLY: every identity column equal; estimates and SEs within 1e-8.
