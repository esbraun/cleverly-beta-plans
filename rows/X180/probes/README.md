# X180 probes

Run each from the cleverly-tmle clone (`/home/user/cleverly-tmle`, `.venv/bin/python <probe>`), at
pinned main `4e57880a`. Outputs are scratch (`/tmp/audit-X180`); results are summarised in
`../coverage.md` and the findings.

| probe | checks |
| --- | --- |
| p01_matrix_state.py | every plot-matrix family: `forest`, `curve`, `result.plot()`; outcome, stray figures, rcParams, learner fits during the plot, time |
| p02_empty_and_leaks.py | empty MTP and incremental results; figures left by plots that raise |
| p03_sorting.py | x order on unsorted policies, doses and horizons |
| p04_figure_registration.py | returned figures stay registered with pyplot; cost of a loop of plots |
| p05_nonfinite_and_labels.py | forest on NaN, inf, zero and negative variance, huge values, many rows, non-finite truth |
| p06_dollar_names.py | a column name with `$` signs through labels and `savefig` |
| p07_sensitivity_confounding_zipper.py | sensitivity and confounding plots: state, refits, order, degenerate grids |
| p08_zipper.py | zipper at 12, 1,000 and 10,000 replications |
| p09_curve_scale.py | conditional effect curve at n = 100,000 (rug), draw and SVG time, RSS |
| p10_style_notes_ax.py | `style()` restore on exception, `notes` on a foreign figure, palette contrast, `ax=` |
| p11_slot3_labels.py | slot-3 series carry direct labels |
| p12_labels_in_notes.py | notes say experimental exactly when the drawn estimate or band is, and agree with `summary()` |
| p13_forest_numbers.py | forest points and intervals equal the result's `to_frame` |
| p14_curve_numbers.py | curve values equal reported numbers and stored bands |
