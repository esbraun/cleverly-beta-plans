# X151 S1 result

Run 2026-12-06 in the X151 thread at cleverly-tmle `7fec4e78`, declaration plans `8d9ec14`
(design reviews 1 and 2 beside this file), 16 cells x 1,000 replicates, no errors. Output of
`python analyze.py <out>`:

| cell | R | errors | J | J_eff | supported share | coverage (99% CP) | SE ratio (99% boot) | predicted ratio (iid giant, from pieces) | bias / MC SE | leverage-adjusted coverage (normal) | leverage-adjusted SE ratio |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| iid_single | 1000 | 0 | 2000 | 2000.0 | 1.000 | 0.947 (0.926, 0.964) | 0.977 (0.928, 1.036) | nan | -0.7 | 0.948 | 0.977 |
| iid_giant0.1 | 1000 | 0 | 1801 | 95.7 | 1.000 | 0.948 (0.927, 0.964) | 1.009 (0.956, 1.068) | 0.995 | +1.1 | 0.951 | 1.014 |
| iid_giant0.3 | 1000 | 0 | 1401 | 11.1 | 1.000 | 0.941 (0.919, 0.959) | 1.006 (0.946, 1.071) | 0.953 | +0.6 | 0.951 | 1.057 |
| iid_giant0.5 | 1000 | 0 | 1001 | 4.0 | 1.000 | 0.890 (0.862, 0.914) | 0.840 (0.791, 0.897) | 0.862 | -0.8 | 0.912 | 0.967 |
| iid_giant0.7 | 1000 | 0 | 601 | 2.0 | 1.000 | 0.779 (0.743, 0.812) | 0.686 (0.649, 0.727) | 0.698 | +0.4 | 0.853 | 0.963 |
| iid_giant0.9 | 1000 | 0 | 201 | 1.2 | 1.000 | 0.470 (0.429, 0.511) | 0.349 (0.329, 0.371) | 0.379 | -1.4 | 0.708 | 0.785 |
| iid_equal201 | 1000 | 0 | 201 | 200.9 | 1.000 | 0.957 (0.938, 0.972) | 0.997 (0.946, 1.057) | nan | +0.9 | 0.957 | 0.997 |
| iid_fewlarge | 1000 | 0 | 100 | 10.9 | 1.000 | 0.920 (0.895, 0.941) | 0.978 (0.920, 1.035) | nan | -0.3 | 0.926 | 1.021 |
| iid_giant0.9_insample | 1000 | 0 | 201 | 1.2 | 0.000 | 0.541 (0.500, 0.582) | 0.418 (0.392, 0.446) | 0.436 | -0.5 | 0.773 | 0.948 |
| iid_fewlarge_insample | 1000 | 0 | 100 | 10.9 | 0.000 | 0.916 (0.891, 0.937) | 0.962 (0.910, 1.020) | nan | -0.2 | 0.922 | 1.004 |
| re_equal100 | 1000 | 0 | 100 | 100.0 | 1.000 | 0.940 (0.918, 0.958) | 0.980 (0.933, 1.035) | nan | -1.3 | 0.940 | 0.980 |
| re_fewlarge | 1000 | 0 | 100 | 10.9 | 1.000 | 0.925 (0.901, 0.945) | 0.956 (0.902, 1.015) | nan | +1.7 | 0.928 | 1.000 |
| re_giant0.5 | 1000 | 0 | 1001 | 4.0 | 1.000 | 0.863 (0.833, 0.890) | 0.814 (0.765, 0.869) | nan | +0.1 | 0.886 | 0.935 |
| re_giant0.3 | 1000 | 0 | 1401 | 11.1 | 1.000 | 0.926 (0.902, 0.946) | 0.939 (0.889, 0.998) | nan | -0.5 | 0.932 | 0.986 |
| iid_tenlarge | 1000 | 0 | 110 | 36.4 | 1.000 | 0.938 (0.916, 0.956) | 1.004 (0.943, 1.075) | nan | -1.1 | 0.940 | 1.014 |
| re_tenlarge | 1000 | 0 | 110 | 36.4 | 1.000 | 0.945 (0.924, 0.962) | 1.019 (0.958, 1.085) | nan | +1.7 | 0.945 | 1.029 |

G0 controls valid: True {'iid_single': (0.947, np.float64(0.977)), 'iid_equal201': (0.957, np.float64(0.997)), 're_equal100': (0.94, np.float64(0.98))}
G1 cells' errored replicates: {'iid_giant0.7': 0, 'iid_giant0.9': 0, 'iid_fewlarge': 0, 're_fewlarge': 0, 're_giant0.5': 0}
G1 confirming cells (supported, coverage 99% upper < 0.90): ['iid_giant0.7', 'iid_giant0.9', 're_giant0.5']
VERDICT: blocker confirmed
M1 (reported) iid giant cells, prediction from the measured curve variances inside the 99% SE-ratio interval: {'iid_giant0.1': np.True_, 'iid_giant0.3': np.True_, 'iid_giant0.5': np.True_, 'iid_giant0.7': np.True_, 'iid_giant0.9': np.False_, 'iid_giant0.9_insample': np.True_}

## Reading

- **Verdict: blocker confirmed** (G0 controls valid; G1 fires on `iid_giant0.7`, `iid_giant0.9`
  and `re_giant0.5`, each labelled `supported` on every replicate). Filed as
  [X151-F1](../../../../external-review/library-audit-2026-12-06/findings/X151-F1.md).
- **Mechanism (M1).** The cluster variance loses the dominant cluster's share: the prediction
  from measured pieces lands inside the 99% SE-ratio interval at shares 0.1 to 0.7 and on the
  primary M1 cell `iid_giant0.9_insample` (0.436 in (0.392, 0.446)). The cross-fitted 0.9 cell
  misses (0.379 against (0.329, 0.371)), read as declared: the mass mechanism plus a fold-level
  nuisance component (one 180-row fit shared by all giant rows).
- **For the fix.** The shortfall tracks the largest cluster's share, not the effective count
  alone: `fewlarge` and `re_fewlarge` (J_eff 10.9, largest share 0.15) cover 0.920 and 0.925,
  `tenlarge` (J_eff 36.4) covers 0.94, while `giant0.5` (share 0.5) covers 0.86 to 0.89. A
  leverage-adjusted variance (each squared sum over 1 - N_j/n) brings the iid SE ratio to about
  0.96 up to share 0.7 (coverage still 0.85 there) but not at share 0.9 (coverage 0.71
  cross-fitted, 0.77 in sample), nor the `re` law at 0.5 (0.886): a dominant cluster's own variance is not estimable, so a correction alone cannot
  carry the `supported` label there. The fix plan needs a theory-backed condition on the largest
  cluster's share (the bounded-size assumption of the cited theorem fails) before any threshold.
