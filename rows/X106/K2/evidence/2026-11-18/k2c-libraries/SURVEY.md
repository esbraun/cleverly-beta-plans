# Compiled L1-logistic path solvers for Python: survey and benchmark (2026-11-18)

Question: is there a maintained compiled solver, installable on Linux, macOS and Windows on
CPython 3.11 to 3.14, that beats cleverly's NumPy `penalty_path` for weighted L1 logistic
regression on the 101-penalty glmnet grid?

Setup (same as `RESULTS.md`): probe law, n = 66,667, p = 4 and p = 50, default grid, unit weights
unless stated, standardized design from `_Problem`, all `*_NUM_THREADS=1`, 4-core Linux x86-64
container, repo venv (Python 3.13, numpy 2.5.4, scipy 1.18.1, sklearn 1.9.1). Each candidate is
installed with `uv pip install --target /tmp/claude-0/k2c-survey/<pkg>` and appended at the END of
`sys.path`; nothing was installed into the venv and no repository file was touched. KKT residuals
are `_Problem.kkt` (cleverly's contract is at most 1e-10). "+ polish" is `_solve` applied only to
penalties below the null gradient whose KKT exceeds 1e-10. Timings are one run each (cleverly's own
time varies 3.5 to 3.8 s at p = 4 and 18.5 to 19.5 s at p = 50 between runs, so ratios are good to
about 10 percent).

## Result

**Exactly one option is cross-platform, maintained and faster than our solver: `glmstar` 0.7.1**
(Hastie, Taylor, Yang et al.; a pybind11 binding of glmnet's own C++ core `glmnetpp`; imports as
`glmnet`). With the polish it is about 3.7x faster at p = 4 and 3.9x at p = 50, and 1.9x on
3-class multinomial. It is as fast as python-glmnet 2.6.1 (same numerics: identical KKT residuals
to the digit) and, unlike python-glmnet, ships Windows wheels. Caveats are in the glmstar section.

Nothing else qualifies: scikit-learn saga and statsmodels are cross-platform and reach the KKT
tolerance but are 2 to 13 times slower than ours; liblinear needs a polish and is slower; every
faster-looking or richer option lacks cp313 wheels, a Windows build, sample weights or an
unpenalized intercept.

## Benchmarks run

| solver | p = 4 path | p = 4 max / median KKT | p = 4 + polish (total) | p = 50 path | p = 50 max / median KKT | p = 50 + polish (total) | script |
| --- | ---: | --- | ---: | ---: | --- | ---: | --- |
| cleverly `penalty_path` | 3.5 to 3.8 s | 4e-16 | | 18.5 to 19.5 s | 4e-16 | | all |
| **glmstar 0.7.1** `LogNet`, `thresh=1e-14` | **0.41 s** | 5.3e-10 / 7.5e-14 | **0.97 s** (polish 0.55 s on 11 penalties) = 3.7x | **2.41 s** | 6.3e-10 / 1.5e-13 | **4.96 s** (polish 2.55 s on 12) = 3.9x | `bench_glmstar.py` |
| glmstar, `thresh=1e-12` | | | | 2.55 s | 4.9e-9 / 9.5e-12 | 7.11 s (35 polished) | `bench_glmstar.py` |
| glmstar, `thresh=1e-10` | 0.34 s | 4.3e-8 / 1.6e-9 | 2.30 s (68 polished) | | | | `bench_glmstar.py` |
| glmstar, default `thresh=1e-7` | 0.26 s | 1.3e-6 / 1.5e-8 | 2.88 s (98 polished) | | | | `bench_glmstar.py` |
| python-glmnet 2.6.1 (rerun same session) | 0.49 s | 5.3e-10 / 7.5e-14 | 1.25 s = 2.8x | 3.18 s | 6.3e-10 / 1.5e-13 | 5.67 s = 3.3x | `bench_glmnet.py` (existing) |
| scikit-learn 1.9.1 saga, `tol=1e-10`, warm start | 39.0 s | 9e-12 below null (2.7e-8 at the null penalty) / 1.9e-12 | none needed; 10x slower than ours | 237 s | 8e-12 below null / 2.2e-12 | none needed; 12x slower | `bench_sklearn.py` |
| scikit-learn liblinear (newGLMNET), `intercept_scaling=1e5`, `tol=1e-8` | 10.9 s | 4.9e-7 / 2.6e-8 | 12.9 s (99 polished); slower than ours | not run | | | `bench_sklearn.py` |
| liblinear, `tol=1e-12` | 209 s | 4.9e-7 / 2.3e-8 | 211 s | not run | | | `bench_sklearn.py` |
| liblinear, default `intercept_scaling=1` | n = 6,000 only: 163 s, KKT 4e-3 / 7e-4 | | | not run | | | `bench_sklearn.py` |
| statsmodels 0.15.0 `GLM(...).fit_regularized("elastic_net")` | 23.3 s | 5e-16 / 1e-17 | none needed; 6.4x slower | 261 s | 4e-15 / 2e-16 | none needed; 13.6x slower | `bench_statsmodels.py` |
| cvxpy 1.9.3 + Clarabel (interior point, exp cone) | 13.5 s per penalty (about 1,335 s per path) | 3e-2 / 2e-8 (no exact zeros) | not run | not run | | | `bench_cvxpy.py` |
| cvxpy + SCS | 132 s per penalty | 3e-2 / 7e-7 | not run | | | | `bench_cvxpy.py` |
| celer 0.7.4 | not usable (see below) | | | | | | `bench_celer.py` |
| pycasso 2.0.1 (built from sdist) | n = 6,000 only; path stops early (below) | | | | | | `bench_pycasso.py` |
| adelie 1.1.52 | does not install (below) | | | | | | none |

Other checks on glmstar (n = 66,667, p = 4, `bench_glmstar_extra.py`):

| case | ours | glmstar path | glmstar KKT max / median | + polish total |
| --- | ---: | ---: | --- | ---: |
| binary, lognormal(0, 0.7) row weights | 3.77 s | 0.48 s | 1.0e-9 / 2.2e-13 | not run (the max is within 10x of the tolerance) |
| symmetric multinomial K = 3, ungrouped (`MultiClassNet(grouped=False)`) | 28.3 s | 3.65 s | 1.2e-8 / 6.1e-9 | 14.97 s (polish 11.3 s on all 99 penalties) = 1.9x |

## How the objectives were mapped, and how it was checked

A wrong mapping shows up as a KKT residual far from zero; a right one gives a residual at the
solver's convergence floor. All mappings below were checked that way (the cleverly tolerance is
1e-10, so a right mapping that stops early shows 1e-9 to 1e-6, a wrong one 1e-3 to 1e-1).

- **glmstar / python-glmnet.** glmnet's objective is ours exactly: mean weighted NLL + lambda
  ||b||_1, weights normalized internally, intercept unpenalized. Pass the standardized columns
  `_Problem.z`, `standardize=False`, `lambda_values=grid[:-1]`, `sample_weight=prob.w` (weights
  normalized to mean 1). Median KKT 7.5e-14 on 99 penalties, and 3.5e-13 / 2.2e-13 with non-uniform
  weights, so the mapping is right. The first penalty equals the null gradient and is returned
  all-zero, as ours.
- **scikit-learn.** Minimizes `C * sum_i s_i loss_i + ||b||_1`. With `sample_weight = prob.w`
  (sums to n), `C = 1 / (n * lambda)`. Saga (unpenalized intercept) gives KKT 1e-12 at the middle
  of the path, so the mapping is right. Liblinear penalizes the intercept as `|b0| / intercept_scaling`;
  at `intercept_scaling=1` the KKT is 4e-3 (the wrong estimand), at 1e5 it is 5e-7 (intercept
  penalty lambda/1e5), and the path never reaches 1e-10 without the polish. Larger scalings make
  liblinear's inner solver much slower (209 s at `tol=1e-12`).
- **statsmodels.** `GLM(Binomial(), freq_weights=prob.w).fit_regularized("elastic_net", L1_wt=1,
  alpha=[0, lam, ..., lam])`: the per-parameter alpha vector leaves the constant column unpenalized;
  statsmodels divides the loss by the sum of the frequency weights. KKT 5e-16 confirms it.
- **cvxpy.** The objective is written out directly, so no mapping is needed; interior-point
  solutions have no exact zeros, hence the 3e-2 max KKT (a tiny nonzero coefficient whose gradient
  is not at `lambda * sign`).
- **celer.** Not mapped: `LogisticRegression(fit_intercept=True)` raises
  `NotImplementedError: Fitting an intercept is not implement yet`, `celer_path` has no
  sample weights, and `weights=` (per-feature penalty weights) rejects 0, so an unpenalized
  all-ones column is impossible. With weight 1e-10 as a stand-in, Prox-Newton at `tol=1e-6`
  returned KKT 4e-3 / 7e-4, identical to liblinear with a fully penalized intercept (the workaround
  evidently does not leave the intercept free), and coordinate descent did not finish n = 6,000 in
  200 s. Discarded.

## glmstar 0.7.1 in detail

- PyPI: released 2026-10-28; 13 releases from 0.1.0 (2025-06-27) to 0.7.1, 11 of them between
  2026-10-08 and 2026-10-28. It is very young and its API is moving. Authors: Naras
  Balasubramanian, Trevor Hastie, Jonathan Taylor, James Yang (Stanford; Hastie and Taylor are
  glmnet authors, Yang wrote adelie). Source: github.com/jonathan-taylor/glmstar. The C++ core
  `glmnetpp` is the one shipped in R glmnet 4.x.
- Wheels, 0.7.1: cp311, cp312, cp313, cp314, cp314t, each for Linux x86-64 (manylinux_2_28 and
  musllinux_1_2), macOS arm64 (11.0), Windows amd64. **No macOS Intel (x86_64) and no Linux aarch64
  or Windows arm64 wheels**; those platforms build from the sdist (needs a C++17 compiler; the sdist
  bundles Eigen and glmnetpp). `requires-python >= 3.11`. Wheel size 1.1 to 1.9 MB.
- License: GPL-2.0-only. cleverly is MIT. python-glmnet is also GPL-2. The owner should decide
  whether an optional GPL dependency is acceptable.
- Dependencies (heavy): numpy, scipy, pandas, scikit-learn, joblib, statsmodels, coxdev,
  scatter-smooth, tqdm, matplotlib, narwhals, modelmatrix. All are pure Python or ship wheels for
  all three OSes (coxdev and scatter-smooth have compiled wheels). The side install is 388 MB and
  `import glmnet` takes 1.3 s because it imports pandas, statsmodels and matplotlib.
- It installs the top-level module `glmnet`, the same name as python-glmnet; the two cannot coexist.
- numpy 2: works (imported and fit under numpy 2.5.4; numpy is unpinned).
- API used: `LogNet(lambda_values=..., standardize=False, fit_intercept=True,
  control=FastNetControl(thresh=1e-14, maxit=10**8, fdev=0.0, devmax=1.0)).fit(z, y,
  sample_weight=w)`; results in `coefs_` (n_lambda, p) and `intercepts_`. `MultiClassNet` returns
  `coefs_` as (n_lambda, p, K) although its docstring says (n_lambda, K, p).
- Convergence: `thresh` is glmnet's CD threshold relative to the null deviance. Only `1e-14` gets
  within about 10x of our tolerance (max KKT 5e-10 to 6e-10, so 11 to 12 of 99 penalties still
  need our `_solve`, always 1 to 2 Newton rounds). Looser thresholds make the polish cost more than
  the path itself. glmnet does not reach 1e-10 unaided: the max KKT with `thresh=1e-14` is 5e-10.
- Windows and macOS: the wheels exist but I could not run them; the Linux numbers above are the
  only timings. CI status of glmstar on Windows was not checked.
- `lambda = 0` (unpenalized MLE) was not benchmarked; cleverly's own `_mle` Newton handles it and
  would stay in place.

## Package survey

Wheel columns give the CPython versions with a wheel for the OS (x86-64 unless noted). "cp313 on
all three" is the owner's requirement. Facts come from the PyPI JSON API on 2026-11-18, features from
the package's docs or source where I checked, marked "(source)", otherwise "not checked".

| package | version, released | cp313 wheels L / M / W | CPython range | numpy 2 | license | weights | unpenalized intercept | path / warm start | binary / multinomial | verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **glmstar** | 0.7.1, 2026-10-28 | yes / arm64 only / yes | 3.11 to 3.14 | yes (tested) | GPL-2.0-only | yes | yes | explicit `lambda_values` | yes / yes (ungrouped) | **viable, 3.7 to 3.9x faster** |
| python-glmnet | 2.6.1, 2025-02-27 | yes / yes / **no** | 3.10 to 3.13 | yes | GPL-2 | yes | yes | explicit `lambda_path` | yes / yes | fast, no Windows wheels |
| scikit-learn (saga) | 1.9.1, 2026-09-10 | yes / yes / yes | 3.11 to 3.15 | yes | BSD-3 | yes | yes (saga) | loop with `warm_start` | yes / yes (softmax) | cross-platform, 10 to 12x slower |
| scikit-learn (liblinear) | same | same | same | yes | BSD-3 | yes | **no** (penalized; `intercept_scaling` trick) | loop, no warm start path | yes / one-vs-rest only | slower; intercept penalized |
| statsmodels | 0.15.0, 2026-08-30 | yes / yes / yes | 3.10 to 3.15 | yes | BSD-3 | `freq_weights` | yes (alpha vector) | per-penalty loop with `start_params` | binary (GLM) / not checked | cross-platform, 6 to 14x slower |
| glum | 3.5.0, 2026-11-16 | yes / yes / yes | 3.11 to 3.15 | yes | BSD | yes | yes | `alphas=` | yes / no | measured earlier (RESULTS.md): slower than ours |
| skglm | 0.5, 2025-07-29 | pure Python over numba | any | yes | BSD-3 | not used | yes | per-penalty loop | binary | measured earlier: 8x slower at p = 4, did not finish p = 50 |
| celer | 0.7.4, 2025-04-04 | yes / yes / yes | 3.10 to 3.13 | yes | BSD-3 | **no** (source) | **no** (`NotImplementedError`) | `celer_path(alphas=)` | binary / no | unusable for our objective |
| cyanure | 1.2.2, 2026-06-03 | **no** (cp39 to cp312 only) | 3.9 to 3.12 | not checked | BSD-3 | not checked | not checked | not checked | not checked | no cp313/cp314 wheels |
| adelie | 1.1.52, 2025-02-22 | **no** (cp39 to cp312 only) | 3.9 to 3.12 | **no** (`numpy<2`) | MIT | yes | yes | yes | yes / yes | does not install: pins numpy<2 and the sdist build fails (`fatal error: Eigen/Core: No such file or directory`); no newer release; its authors now ship glmstar |
| pycasso (picasso) | 2.0.1, 2026-07-25 | **no wheels, sdist only** (built here with g++) | any with compiler | built fine | GPL-3.0 | **no** (only `offset`) | yes | explicit `lambdas=` | binary / multinomial | on n = 6,000, p = 4 it fit 50 of 100 penalties at `prec=1e-7` (RuntimeWarning `subproblem_failed`), 4 at `prec=1e-9`, and raised at 1e-12; unusable |
| snapml | 1.17.2, 2026-04-22 | **no** (cp39 to cp312; Linux and macOS Intel only) | 3.9 to 3.12 | not checked | Proprietary | not checked | not checked | not checked | not checked | no Windows, no cp313 |
| sklearn-contrib-lightning | 0.6.2.post0, 2022-01-30 | **no** (cp37 to cp310) | 3.7 to 3.10 | no | BSD | not checked | not checked | not checked | not checked | abandoned |
| liblinear-official | 2.50.0, 2025-12-29 | **no Linux wheels** (macOS, Windows only) | 3.8 to 3.14 | n/a | BSD-3 | yes (its `-W`) | no (bias is a penalized feature) | no | yes / OvR | no Linux wheel; same penalized-intercept limitation |
| abess | 0.4.11, 2026-03-04 | yes / yes / yes | 3.8 to 3.14 | yes | GPL-3 | yes | yes | support-size path | yes | **L0 best-subset, not L1**; wrong estimand |
| l0learn | 0.4.3, 2024-01-22 | no (cp37 to cp310, no Windows) | 3.7 to 3.10 | not checked | MIT | | | | | L0, not L1 |
| cvxpy / clarabel / osqp / SCS | 1.9.3 / 0.11.1 / 1.1.3 / 3.3.2 | yes / yes / yes | 3.11 to 3.14 (cvxpy) | yes | Apache-2.0 | n/a | n/a | no warm start for interior point | n/a | generic conic solvers: 13.5 s (Clarabel) or 132 s (SCS) per penalty at n = 66,667; osqp is QP only (no exp cone) |
| glmnetpp (PyPI) | 0.1.0, 2026-08-23 | yes / yes / yes | 3.9 to 3.13 | yes | GPL-2.0+ | not checked | | | **Gaussian only** | not usable for logistic |
| glmnet (PyPI, old) / glmnet-py / glmnet_python / glmnetforpython / pyglmnet | 2.2.1 (2020) / 0.1.0b2 (2017) / 0.2.0 (no files) / 0.3.3 (2024, pure-Python wheel) / 1.1 (2019) | no | cp36 to cp38 or pure Python | not checked | GPL-2 / MIT | | | | | abandoned, or no compiled core on current Python |
| blitzl1 | 0.0.2, 2018-05-21 | sdist only | | | | | | | | abandoned |
| picos, h2o, lassonet, group-lasso, asgl, hdmpy | | | | | | | | | | not L1 logistic path solvers in compiled code (picos/asgl wrap cvxpy-type solvers, h2o is Java, lassonet needs torch, group-lasso is pure Python) |
| xgboost / lightgbm (gblinear / linear trees) | 3.4.1 / 4.7.0 | yes / yes / yes | | | Apache-2.0 / MIT | yes | yes | not a path solver | | not benchmarked; boosted coordinate steps, no KKT-level convergence to 1e-10 |
| scikit-learn-intelex (oneDAL) | 2026.2.0 | Linux, Windows only | 3.10 to 3.14 | yes | Apache-2.0 | | | | | not benchmarked; I did not find L1 logistic regression in its accelerated estimators, not verified |

## Reproduction

All scripts are in this directory and import `survey_common.py` (data, `_Problem`, KKT, polish,
reporting). Each takes `n p ...`, e.g. `python bench_glmstar.py 66667 4 1e-14`. Side installs live
in `/tmp/claude-0/k2c-survey/{glmstar,celer,pycasso,cvxpy}`; the PyPI facts are produced by
`/tmp/claude-0/k2c-survey/pypi_survey.py`. Logs: `saga_p50.log`, `statsmodels_p50.log`.

Not done: no run on Windows or macOS (no such machine), no `lambda = 0` end, no p = 50 liblinear
or cvxpy runs (the p = 4 times already rule them out), no multinomial run for saga or python-glmnet.
