# X142 part 2 pilot (2026-12-16, cleverly-tmle main 528e136b)

- `breakdown.py 20000 100 10`: per fold, the long table holds +11.4 designs of X (180k x 125),
  the learner fit adds 0.5; fit peak 13.8 designs; 18 s.
- `prof.py 30000 17` (X156's profile script with n and bins as arguments): 45.3 of 51.0 s in
  `_long_expansion`, 42.6 s of it in `ndarray.take`.
- `_long_expansion` alone on (66k, 355) with 34 hazards: column-wise 12.0 s; a row-block fill of
  the covariate block 1.7 s, `np.array_equal` to the column-wise table. On (6.6k, 355) with 167
  hazards: 5.8 s to 0.85 s, equal.
