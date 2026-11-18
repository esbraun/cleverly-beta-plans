# L1 path library survey (2026-11-18)

One L1-penalized logistic path: probe law, n = 66,667 (a selection-fold training size at 100k),
default 101-penalty grid, weights 1, standardized design from `_Problem`, threads 1, cloud
container. KKT residual measured with `_Problem.kkt` (cleverly's contract: at most 1e-10).

| library (version) | p = 4 | p = 50 | max KKT | script |
| --- | ---: | ---: | --- | --- |
| cleverly `penalty_path` | 3.62 to 3.96 s | 19.5 to 20.8 s | 4e-16 | all |
| glum 3.5.0 (`gradient_tol=1e-12`) | 8.16 s | 25.18 s | 5.1e-13 | bench.py |
| glum + our `_solve` on every penalty | 10.42 s | 38.39 s | 1e-15 | bench.py |
| skglm 0.5 (AndersonCD, tol 1e-12, warm JIT) | 28.88 s | stopped after 10 min | 4e-12 | bench_skglm.py |
| python-glmnet 2.6.1 (`tol=1e-14`) | 0.57 to 0.61 s | 3.71 to 3.98 s | 6.3e-10 | bench_glmnet.py |
| python-glmnet + our `_solve` only where KKT > 1e-10 (11 / 12 penalties) | 1.24 s | 6.72 s | 3e-17 | bench_glmnet.py |

p = 20: ours 8.64 s, glum 14.39 s. python-glmnet 2.6.1 ships cp313 wheels for Linux and macOS,
none for Windows.
