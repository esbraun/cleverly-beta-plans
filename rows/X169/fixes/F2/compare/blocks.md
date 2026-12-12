# X169-F2 selection-move comparison

Records per tree: 850 (cap 25).
- old: `{"tree": "/tmp/x169-moves/old", "commit": "4b50873de94cbe4dd3f7d6e39c4c5cadf49bfef4", "dirty": false, "python": "3.13.14", "numpy": "2.5.4", "scipy": "1.18.1", "sklearn": "1.9.1", "blas": "scipy-openblas 0.3.34.106.0", "cap": null, "block_rows": null}`
- new: `{"tree": "/tmp/x169-moves/new", "commit": "4934a8ef2a1286320db09316615f233b08ea8e3d", "dirty": false, "python": "3.13.14", "numpy": "2.5.4", "scipy": "1.18.1", "sklearn": "1.9.1", "blas": "scipy-openblas 0.3.34.106.0", "cap": 25, "block_rows": 512}`

## Identity columns (verdict)
- `error_type` differs on 0 records
- `moves` differs on 4 records
- `selected` differs on 1 records
- `g1_selected` differs on 1 records
- `g2_selected` differs on 1 records
- `dropped_terms` differs on 0 records
- `clipped` differs on 0 records
- `n_steps` differs on 3 records
- records with an error in either tree: 0

## Estimates and standard errors
- largest |old - new| of `psi[risk_regimen[a1 @ t=2]]`: 4.49e-05
- largest |old - new| of `se[risk_regimen[a1 @ t=2]]`: 0.000335
- largest |old - new| of `psi[risk_regimen[a0 @ t=2]]`: 2.71e-11
- largest |old - new| of `se[risk_regimen[a0 @ t=2]]`: 8.92e-12
- largest |old - new| of `psi[ate_regimen[a1 vs a0 @ t=2]]`: 4.49e-05
- largest |old - new| of `se[ate_regimen[a1 vs a0 @ t=2]]`: 0.000227
- non-finite on one side only, or differing non-finite values: 0
- value gaps above 1e-12: 40; worst 0.000335 at ('or1_qcorrect_n500', np.int64(8), 'a0')

## Risks, margins and fold paths
- largest relative cv_risk gap (identical identity columns): 0.0681
- largest relative train_risk gap: 4.49e-08
- relative selection margin: min 7.76e-08, 1st percentile 9.36e-07; records with a margin under 100x the largest gap: 845
- fold-path flips (relative cv_risk move above 1e-06 with the same selection): 16 [('or10_qcorrect_n500', 7, 'a0'), ('or15_binarized', 4, 'a0'), ('or15_binarized', 4, 'a1'), ('or15_binarized', 5, 'a0'), ('or15_binarized', 5, 'a1'), ('or15_binarized', 14, 'a0'), ('or15_binarized', 14, 'a1'), ('or15_binarized', 19, 'a0'), ('or15_binarized', 19, 'a1'), ('or15_qcorrect_glower', 21, 'a0'), ('or1_qcorrect_n500', 1, 'a0'), ('or1_qcorrect_n500', 1, 'a1'), ('or1_qcorrect_n500', 8, 'a0'), ('or1_qcorrect_n500', 15, 'a0'), ('or1_qcorrect_n500', 15, 'a1'), ('or1_qcorrect_n500', 17, 'a1')]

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

**Verdict:** IDENTITY DIFFERS on 5 records (0 non-finite mismatches): regenerate survival-ctmle on the new code.

| scenario | replicate | arm | column | old | new |
| --- | --- | --- | --- | --- | --- |
| or10_qcorrect_n500 | 16 | a0 | moves | (None, ('g1', 'W5'), ('g1', 'W1'), ('g2', 'A'), ('g2', 'W2'), ('g1', 'W3'), ('g1', 'W2'), ('g1', 'W4'), ('g2', 'W1'), ('g2', 'W4'), ('g2', 'W3'), ('g2', 'W5')) | (None, ('g1', 'W5'), ('g1', 'W1'), ('g2', 'A'), ('g2', 'W1'), ('g2', 'W4'), ('g2', 'W3'), ('g2', 'W5'), ('g2', 'W2'), ('g1', 'W3'), ('g1', 'W2'), ('g1', 'W4')) |
| or10_qcorrect_n500 | 16 | a0 | n_steps | (0, 0, 0, 0, 1, 2, 3, 4, 5, 5, 6, 7) | (0, 0, 0, 0, 1, 2, 3, 4, 5, 6, 7, 8) |
| or10_qcorrect_n500 | 16 | a1 | moves | (None, ('g1', 'W5'), ('g1', 'W1'), ('g2', 'W1'), ('g2', 'W4'), ('g2', 'W5'), ('g2', 'W2'), ('g1', 'W2'), ('g2', 'W3'), ('g1', 'W3'), ('g2', 'A'), ('g1', 'W4')) | (None, ('g1', 'W5'), ('g1', 'W1'), ('g2', 'W1'), ('g2', 'W4'), ('g2', 'W5'), ('g2', 'A'), ('g1', 'W2'), ('g2', 'W3'), ('g1', 'W3'), ('g2', 'W2'), ('g1', 'W4')) |
| or10_qcorrect_n500 | 16 | a1 | n_steps | (0, 0, 0, 0, 0, 0, 1, 1, 1, 2, 3, 4) | (0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 2, 3) |
| or15_qcorrect_n500 | 12 | a0 | moves | (None, ('g2', 'A'), ('g2', 'W2'), ('g2', 'W5'), ('g2', 'W1'), ('g2', 'W4'), ('g1', 'W3'), ('g1', 'W5'), ('g1', 'W1'), ('g1', 'W2'), ('g1', 'W4'), ('g2', 'W3')) | (None, ('g2', 'A'), ('g2', 'W2'), ('g2', 'W1'), ('g2', 'W3'), ('g1', 'W3'), ('g1', 'W5'), ('g1', 'W1'), ('g1', 'W2'), ('g1', 'W4'), ('g2', 'W4'), ('g2', 'W5')) |
| or15_qcorrect_n500 | 12 | a1 | moves | (None, ('g2', 'W2'), ('g2', 'W3'), ('g2', 'A'), ('g2', 'W1'), ('g2', 'W5'), ('g1', 'W3'), ('g1', 'W5'), ('g1', 'W2'), ('g1', 'W1'), ('g1', 'W4'), ('g2', 'W4')) | (None, ('g2', 'W2'), ('g2', 'W3'), ('g2', 'W4'), ('g2', 'W5'), ('g2', 'W1'), ('g1', 'W3'), ('g1', 'W5'), ('g1', 'W2'), ('g1', 'W1'), ('g2', 'A'), ('g1', 'W4')) |
| or15_qcorrect_n500 | 12 | a1 | n_steps | (0, 0, 0, 0, 0, 1, 2, 3, 4, 5, 6, 7) | (0, 0, 0, 1, 1, 2, 3, 4, 5, 6, 7, 8) |
| or1_qcorrect_n500 | 8 | a1 | selected | 9 | 0 |
| or1_qcorrect_n500 | 8 | a1 | g1_selected | ('W3', 'W4', 'W5') | () |
| or1_qcorrect_n500 | 8 | a1 | g2_selected | ('A', 'W1', 'W2', 'W3', 'W4', 'W5') | () |
