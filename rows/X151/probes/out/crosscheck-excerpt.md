# Support cross-check, X151 excerpt (harness crosscheck --fuzz on the X151 fuzz run, cleverly-tmle 7fec4e78, 2026-12-07)

cleverly checkout: a clean worktree at `7fec4e78`

| measure | count |
| --- | --- |
| rows | 455 |
| studies | 216 |
| grid_pages | 207 |
| matrix_rows | 49 |
| emitters | 39 |
| supported_fits | 16 |


### classification matched a row but every estimate reads experimental (8)

- `('point-weights', 'ate', 'tmle', 'in_sample', ['T06'])`
- `('point-weights', 'rr', 'tmle', 'in_sample', ['T06'])`
- `('point-weights', 'or', 'tmle', 'in_sample', ['T06'])`
- `('point-weights', 'mean1', 'tmle', 'in_sample', ['T06'])`
- `('point-case-control', 'ate', 'tmle', 'in_sample', ['T-case-control.design-i'])`
- `('point-case-control', 'rr', 'tmle', 'in_sample', ['T-case-control.design-i'])`
- `('point-case-control', 'or', 'tmle', 'in_sample', ['T-case-control.design-i'])`
- `('point-case-control', 'mean1', 'tmle', 'in_sample', ['T-case-control.design-i'])`

