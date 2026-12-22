# X231 pilot, 2026-12-22

cleverly-tmle `4940e26b`, Python 3.13, scratch scripts in this folder. n = 2,000, five folds, one
split, GLM learners, Gaussian outcome. A pilot: it chose the correction, so its draws are excluded
from the registered study. "Plain" reproduces the shipped interval and is asserted equal to it in
`proto.py`. Entries are coverage of the nominal 95% interval, then the root-mean-square SE over the
SD of the estimate. Monte Carlo error of a coverage is about 0.0035 at 4,000 fits.

| law (attempts, returned) | estimate | plain | HC2: (I - M)^-1/2 | HC3: (I - M)^-1 | HC2 with design df |
| --- | --- | --- | --- | --- | --- |
| rare A2=0 at A1=1, run 1 (4,000, 3,999) | first blip | 0.930, 0.909 | 0.947, 0.991 | 0.959, 1.080 | |
| | modifier | 0.930, 0.909 | 0.943, 0.991 | 0.956, 1.080 | |
| same law, run 2, fresh seeds (4,000, 3,997) | first blip | 0.932, 0.912 | 0.948, 0.994 | | 0.960 |
| | modifier | 0.934, 0.916 | 0.947, 0.998 | | 0.957 |
| r04b, the original X165-F10 law (4,000, 3,998) | first blip | 0.934, 0.927 | 0.950, 1.009 | | 0.962 |
| | modifier | 0.933, 0.929 | 0.951, 1.011 | | 0.960 |
| rare A2=1 at A1=1, run 1 (4,000, 1,550) | modifier | 0.932, 0.904 | 0.949, 0.984 | 0.958, 1.072 | |
| | regimen contrast | 0.930, 0.894 | 0.938, 0.973 | 0.954, 1.059 | |
| same law, run 2 | modifier | 0.937, 0.930 | 0.950, 1.012 | | 0.962 |
| | regimen contrast | 0.936, 0.928 | 0.950, 1.010 | | 0.961 |
| dense control (4,000, 4,000) | first blip | 0.955, 1.013 | 0.955, 1.014 | | 0.955 |
| | modifier | 0.949, 0.999 | 0.949, 0.999 | | 0.949 |
| | regimen contrast | 0.947, 0.998 | 0.947, 0.999 | | 0.947 |

- Estimates that do not rest on the thin cell move by less than 0.1% in width and keep their
  coverage: the second intercept in every law, the regimen contrast when A2=0 is rare, the first
  blip when A2=1 is rare.
- Predicted plain ratio at K = 6: sqrt(5/6) = 0.913.
- No fit warned. With A2=1 rare, about 60% of attempts refuse at a nuisance GLM (separation of the
  A1 x A2 product on W); coverage there is conditional on the fits that return.
- `chk.py` checks `sum M_i = I`, the matrix root, and the design df against an n x n brute force.
