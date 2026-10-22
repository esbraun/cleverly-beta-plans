# X21 implementation review 3 (F1: fold-wise reduced regression)

Reviewed: branch `claude/project-thread-alognj` at `9051a9a7` (commits `2292b2ac`, `b0e50c3b`
merge of `origin/main` at `cc213462`, `53d1d42b`, `9051a9a7`). Plan: `X21-plan.md` "Rev4.0".
Diagnosis: `X21-red-cell-diagnosis.md`. The repo was read only. Every probe ran from
`/tmp/claude-0/x21/review3-scratch` with `/home/user/cleverly-tmle/.venv/bin/python`,
`OMP_NUM_THREADS=1`, one process, while a fast suite held the other 3 cores. Mutations ran in a
`git archive 9051a9a7` copy at `/tmp/claude-0/x21/review3-scratch/mut` (`iptw.py` sha256
`ea5129b6...` equal to the repo before; the harness restores and re-hashes each file).

## Verdict

**Fix then declare.** F1 is correct. Every cross-fitted key type is fold-wise, and no path lets
fold k's A, Y, Delta or DeltaA reach Qr_k (replay probe below, 9 scenarios, change exactly 0).
TMLE, DR-TMLE and in-sample AdaptiveIPTW are bit-identical. The theory text claims nothing it does
not have, apart from one imprecision (m2). One defect must be fixed before the declaration: the
`rounds` and `converged` columns that Rev4.0 promises are dropped on the declared path (M1), and a
run without them cannot recover them.

| severity | count |
| --- | --- |
| blocker | 0 |
| major | 2 (M1 pre-declaration; M2 not result-moving) |
| minor | 2 |
| nit | 3 |

Projected cost of the rerun: **about 7.3 core-hours** (1.8 h wall at `--jobs 4`), 1.7 times run 1.
`p_flexible`, a routed reporting cell, is a third of it. See [Cost](#cost).

## Findings

### M1 (major, pre-declaration). The declared property phase drops `rounds` and `converged`

`fit_drawn` adds the two columns (`adaptive_iptw_properties.py:308-318`), but
`generate_property_rows` ends with `rows.reindex(columns=list(REPLICATE_COLUMNS))`
(`adaptive_iptw_properties.py:378`), and `REPLICATE_COLUMNS` (`tests/studies/evidence/properties.py:36-49`)
does not hold them. `tests/canonical/regenerate.py:1171` calls `generate_property_rows`, so the
run's `property-replicates.parquet` and summary carry no convergence data.
`convergence_reading` then returns the summary unchanged, silently (`:503-504`, unchanged when the columns are absent).

```
$ PYTHONPATH=. .venv/bin/python /tmp/claude-0/x21/review3-scratch/probes/cols.py
cpu_s 67.7 rows 122
columns ['property', 'cell', 'role', 'replicate', 'n', 'requested_replicates', 'failed_replicates', 'truth', 'estimate', 'std_error', 'covered', 'rejected']
has rounds/converged: False
fit_drawn row keys: [..., 'converged', ..., 'rounds', ...]
```

The design-test cases (`TestConvergenceAccounting`) call `convergence` and `convergence_reading`
on hand-built frames, so they cannot see the reindex.

Fix: reindex to `REPLICATE_COLUMNS + CONVERGENCE_COLUMNS`. Then check that
`property_failures.stamp`, `set_aside`, `reconcile`, `write_rows` and `test_method_evidence`'s
parquet checks accept the two extra columns. Add a test that runs `generate_property_rows`
(monkeypatched to one scene and one replicate) and asserts both columns reach the summary as
`nonconverged_fits` and `max_rounds`. No verdict reads them, so the fix moves no result.

### M2 (major, not result-moving). An untrainable leave-two-out pair crashes or degrades silently

This answers the coordinator's question. When two folds hold every trainable row of a class,
`fit_fold_mechanisms` fits the pair's model on rows with one class. The preflight
(`_preflight_training_support`, `iptw.py:1065-1081`) checks single training complements only.

Probe `l2o_support.py` and `l2o_tb.py` (n = 90, two treated rows, `n_folds=3`):

```
True ValueError ['_nuisance.py:1112:run_fold', '_nuisance.py:1070:fit', '_nuisance.py:1226:fit_on_rows', '_fitting.py:187:fit_learner', 'base.py:1403:wrapper', '_logistic.py:1501:fit']
False OK {'ey1': 0.1897, 'ey0': 0.4908}
# same script on d8a423e4 (pre-F1):
True OK {'ey1': 0.1897, 'ey0': 0.4908}
```

| learner | what X21 does now |
| --- | --- |
| `LogisticRegression` | raw scikit-learn `ValueError` ("needs samples of at least 2 classes"), no refusal code, after the production mechanism fits. Every `stratify_folds="none"` seed 0-3 fails |
| `DummyClassifier`, `KNeighborsClassifier(5)`, `CellClassifier` (tolerate one class) | fits and returns `ey1` 0.1897 with only `ConvergenceWarning` and `PositivityWarning`. The pair's design for that arm is `g = 0`, clipped to the bound (probe `l2o_silent.py`) |

Pre-F1 code fitted the same data. So F1 adds a crash and a silent degradation, which CLAUDE.md's
"refuse explicitly" rule forbids.

The study cannot reach it. The smallest class count over 5 draws of every scene is 234
(`p_ladder_500`, A = 1); law CL has 200 clusters, so a pair of 10 folds removes about 40
(probe `support.py`). So the fix moves no result, and the declaration need not wait for it. Land
it in the same PR.

X83's `refuse_untrainable_leave_two_out` (`_strata.py:299` at `391414d9`) does not fit X21 as is.
It checks arm x observed outcome x baseline stratum, for X83's leave-two-out outcome regressions.
X21's leave-two-out fits are the mechanisms, fitted without strata:

| factor (when estimated) | rows outside the pair must hold |
| --- | --- |
| treatment | every arm among treatment-recorded rows (`eligible`) |
| outcome observation | both `Delta` values among `eligible` rows |
| treatment observation | both `DeltaA` values |

X83's predicate would refuse X21 fits that work (an arm present outside the pair only with
missing outcomes) and miss the `Delta` and `DeltaA` cases. Reuse it with a parameter for the
target columns and the region, or add an X21 predicate. Run it after the fold draw and before any
learner, with a refusal code and the post-draw remedy, and witness it with the two-treated-row
frame above plus a `Delta` case.

### m1 (minor, recommended before the declaration). The natural-course fold slab has no witness

No repository test fails when the natural-course key's slab is replaced by the production
`pi` (mutation `nc_production`, `iptw.py:1488`):

```
nc_production | 80 passed, 57 warnings in 30.09s | 0 FAILED lines
```

The replay probe shows that this mutation restores the leak for that key:

```
MUTATION nc_production
natural_course   keys=['ey_obs'] ... max|own fold0 change|=3.30e-01 min|other change|=1.71e+00
```

`test_adaptive_iptw_regimes.py`'s natural-course tests run `cross_fit=False`. This is the key of
run-1 group G3. Add a natural-course case to `test_adaptive_iptw_foldwise.py` (for example the
replay shape of `TestFoldFunctionsUnderAReplayedEpsilon` with `delta=` and flips of `Delta`).
The test moves no result.

### m2 (minor, docs). The open condition is not one-dimensional

`adaptive-iptw.md` S5: "fold k reaches $Q_{r,k}$ only through $\epsilon$, a parameter of fixed
dimension ... condition (S) ... restricted to a one-dimensional path". Verdict part (ak) and plan
Rev4.0 say the same. After r rounds, fold k's design is
$\operatorname{expit}(\operatorname{logit} g + \sum_{j \le r} \epsilon_j H^{(j)}_k)$, so $Q_{r,k}$
depends on the whole step history $(\epsilon_1, \dots, \epsilon_r)$ (one coordinate per step and
block). The round count is data-dependent and at most `max_iter`. The path is finite-dimensional,
not one-dimensional. Part (ak) also says "term [B] of that page does not arise". The remaining
$\epsilon$ dependence is the part of [B] that survives, indexed by the step history.

Fix: "through the steps $\epsilon_1, \dots, \epsilon_r$, at most `max_iter` of them" and
"condition (S) restricted to that finite-dimensional path"; in (ak), "term [B] reduces to its
dependence on the steps". Optionally add, as the DR-TMLE page does, that the condition holds for
a fixed-basis smoother such as a GLM in `logit g` with a nonsingular design.

### Nits

| id | where | finding | fix |
| --- | --- | --- | --- |
| n1 | `FoldMechanisms` docstring (`_nuisance.py:508-513`), `fit_fold_mechanisms` | "at fold k's own rows the production model". It is a refit. With an unseeded stochastic learner it differs from the production model: own-fold max difference 0.18 (RF, probe `ownfold.py`; LogisticRegression 0.0). `_solve_key` overwrites those rows with the production array, so nothing reads them | say "a refit of the production model; `_solve_key` uses the production array there" |
| n2 | `_reduced_column` docstring ("`design` must equal each row's own fold entry"); `_foldwise_column` | `_foldwise_column` ignores `design` and predicts at the slab. Equal today by the reset in `_tilt_fold_slab`. The `no_own_reset` mutation is equivalent (bit-identical estimates, `psi_noreset.out`) | assert the equality in `_foldwise_column`, or drop the sentence |
| n3 | `docs/user-guide/methods-learners.md` | the K(K-1) mechanism refits appear only on the technical page. With the default learner library (30 to 120 s per fit) a default `n_folds=10` fit adds 90 fits per estimated factor | one sentence on the cost in the user guide |

## Checks

### 1. Correctness of F1: no finding (M2 and m1 aside)

Replay probe `probes/leak_replay.py`: fit once and record each epsilon step and each fitted
reduced function (a recording `LinearRegression`). Flip fold 0's A, Y, Delta, DeltaA. Refit with
the epsilon history replayed (`max_iter=3`, `tol=1e-300`, `n_folds=3`, logistic mechanisms on
continuous W and V). Fit 0 of each fold group must not move; the others must.

```
$ PYTHONPATH=/home/user/cleverly-tmle .venv/bin/python probes/leak_replay.py
arm                 keys=['0', '1']  fits=24 steps=6 max|own fold0 change|=0.00e+00 min|other change|=1.08e+00
arm+missingY        keys=['0', '1']  fits=24 steps=6 max|own fold0 change|=0.00e+00 min|other change|=1.07e+00
composite           keys=['0', '1']  fits=24 steps=6 max|own fold0 change|=0.00e+00 min|other change|=2.18e+00
natural_course      keys=['ey_obs']  fits=12 steps=3 max|own fold0 change|=0.00e+00 min|other change|=1.62e+00
weights             keys=['0', '1']  fits=24 steps=6 max|own fold0 change|=0.00e+00 min|other change|=1.45e+00
clusters            keys=['0', '1']  fits=24 steps=6 max|own fold0 change|=0.00e+00 min|other change|=3.92e-01
regimes             keys=['always', 'never'] fits=24 steps=6 max|own fold0 change|=0.00e+00 min|other change|=1.08e+00
strata              keys=['0', '1']  fits=48 steps=6 max|own fold0 change|=0.00e+00 min|other change|=5.56e-01
strata+missingY     keys=['0', '1']  fits=48 steps=6 max|own fold0 change|=0.00e+00 min|other change|=1.99e-01
nc+composite        CapabilityError (ey_obs with a missing treatment is refused by design)
```

The probe is sensitive: each of five mutations makes the own-fold change nonzero
(`mut_probe.out`): production-covariate tilt 2.0e-3 to 4.6e-3, leave-k-out mask dropped from the
treatment slab 0.73 and 1.60, from the response slab 0.33 and 0.56, from the treatment-observation
slab 0.34, natural-course slab replaced by production 0.33.

Code reading, against the checklist:

| item | result |
| --- | --- |
| score | `solve_bounded_mechanism(indicator, g, h, ...)` with `g` and `h` the own-fold arrays (`iptw.py:1331`), one pooled epsilon |
| tilt | `_tilt_fold_slab` moves entry k along `covariate(slab_regression[k], slab[k])`, from the round-0 fit (`iptw.py:1334-1348`), then resets own-fold entries to the solver's array |
| composite | per fold, `composite_state(data, nuisance.at_fold(k))` (`iptw.py:1444-1453`); W17 and the probe agree |
| natural course | `missingness_at_realised_arm` on each `at_fold(k)` (`iptw.py:1483-1488`) |
| strata | `_stratified_column` passes the full slab, with `fit_mask & inside` per stratum (`reduced.py:943-971`) |
| clusters | the leave-two-out fits reuse the outer folds as `fit_mask`, with `groups=data.cluster`. Probe `clusters.py`: 300 clusters, 0 split across folds |
| production match | `fit_fold_mechanisms` uses the production masks: treatment `eligible` (production `recorded`), response `eligible`, treatment observation none. Own-fold entries equal production for `LogisticRegression` (0.0, `ownfold.py`) |
| reported curve (H2) | probe `ic_known.py`, known mechanism, `n_folds=5`: hand curve `I Y/g* - psi - (Qr/g*)(I - g*)` from the returned own-fold arrays equals the shipped curve within 8.9e-16; SE 0.020111 against 0.020118 (ddof) |
| single path | `_solve_key` is the only targeting path (`grep -n "_solve_key(\|simultaneous" iptw.py`) |

### 2. Theory: m2; otherwise no finding

The docs claim the right things. S5 says the leave-two-out design removes [B] at round 0, names
the remaining condition, keeps it open, and ships intervals only under H2. The CV-TMLE citation
(fold-specific initial fits, one pooled fluctuation) matches the shape. Unlike CV-TMLE, the
fold-k nuisance is refitted on epsilon-dependent designs; the S5 text says so through the open
condition. I did not check the page range "pages 2 to 6" against the paper.

**Is the covariate shift second order?** Fold k trains $Q_{r,k}$ on
$t = g^{(-k,-m)}(W)$ at fold-m rows and predicts at $t = g^{(-k)}(W)$. Write
$f_g(t) = E_0(Y \mid A = 1, g(W) = t)$. The fold-k regression estimates a mixture of
$f_{g^{(-k,-m)}}$ over m, and the target at prediction is $f_{g^{(-k)}}$. The gap
$d_k = f_{g^{(-k,-m)}} - f_{g^{(-k)}}$ enters only through $H_n - H_0$. The Theorem 1 remainder
pairs that error with the mechanism error: $P_0[(Q_{r,n} - Q_{r,0,g})(g_0 - g^*)/g^*]$. With a
regression on a generated covariate that is Lipschitz in the generator,
$\lVert d_k \rVert = O(\lVert g^{(-k,-m)} - g^{(-k)} \rVert) = O_P(\lVert g_n - g_0 \rVert)$,
because both models estimate $g_0$ from samples of size $(K-2)n/K$ and $(K-1)n/K$. The product is
then $O_P(\lVert g_n - g_0 \rVert^2)$, second order and $o_P(n^{-1/2})$ under the usual
$o_P(n^{-1/4})$ rate. That rate is an assumption the page already makes for point consistency.
Two limits:

| case | shift |
| --- | --- |
| known mechanism (H2, the only shipped interval) | none at round 0: every slab entry is $g_0$, so training and prediction read the same function of W. After each step, entry k is $g_0$ tilted along $H_k$ at every row, still one function of W. The interval is not affected by the shift |
| finite law, estimated mechanism | the fold trains on $(K-1)m$ clustered values and predicts at an m-th set not among them. A smooth basis interpolates inside each cluster. The leak is gone, because the positions inside a cluster no longer depend on fold k. The remaining smoothing bias is of the order of the cluster width, $O_P(n^{-1/2})$ per cell, times the basis slope. The implementer's MC (WT estimated 0.012/0.068/0.051 SD) is consistent with that |

The term $H_0$ consistency needs both $g$ models consistent, which the page's (E)/C-conditions
already require. The rejected alternative (fold k's own model at its own training rows) would
train on in-sample and predict on out-of-sample designs; the docstring of
`fit_fold_mechanisms` says so correctly. No finding.

### 3. Witnesses kill the right mutations: m1; otherwise no finding

`probes/mutate.py`, witness set `test_adaptive_iptw_{foldwise,composite,exact,regimes}.py`
(80 tests; baseline 80 passed). Output `mutations.out`, `mut_pooled_slab.out`:

| mutation | change | result |
| --- | --- | --- |
| `pooled_slab` | every fold trains at the production `g` (the pooled design) | 9 failed (matches the plan's 9) |
| `production_covariate_tilt` | slab entries tilt along the production covariate | 5 failed (matches the plan's 5) |
| `slab_production_designs` | treatment slab without the leave-k-out mask | 12 failed |
| `no_slab_tilt` | slab never tilted | 5 failed |
| `composite_production` | composite slab from production factors | 4 failed |
| `missingness_production` | response slab without the leave-k-out mask | 4 failed |
| `observation_production` | treatment-observation slab without the mask | 4 failed |
| `nc_production` | natural-course slab = production `pi` | **0 failed** (m1) |
| `no_own_reset` | own-fold entries not reset after a tilt | 0 failed; equivalent mutant, estimates bit-identical (`psi_noreset.out`) |
| `pooled_design` (`fold_designs=None`) | internal `assert` fires | 4 failed, 12 errors; not a semantic mutation, replaced by `pooled_slab` |

### 4. Bit-identity: no finding

Probe `probes/ab.py`, 3 draws x {plain, `delta=`, `id=` + `weights=`}, logistic learners, hex of
every estimate and SE. Default `TMLE`, `DRTMLE` (`cross_fit` default and `cross_fit=False`):
`cc213462` (= `origin/main`) against `9051a9a7`. In-sample `AdaptiveIPTW` (with the epsilon
history): `bc68e3e5` against `9051a9a7`.

```
== ab_main_cc: 28 lines, 3 ERR        (cross-fitted DR-TMLE with delta= is refused on both sides)
== ab_main_head: 28 lines, 3 ERR
== ab_ai_bc: 10 lines, 0 ERR
== ab_ai_head: 10 lines, 0 ERR
TMLE/DRTMLE IDENTICAL
AIPTW in-sample IDENTICAL
```

### 5. Study: M1; otherwise no finding

`git diff d8a423e4 9051a9a7 -- tests/studies/adaptive_iptw_laws.py tests/studies/canonical_adaptive_iptw.py tests/studies/adaptive_iptw_properties.py`:
the laws and runner modules change docstrings and comments only. The properties module adds the
convergence columns and `convergence_reading`. No seed stream, R, n, margin, law, learner or
degree changed. `tests/canonical/adaptive_iptw/regenerate.py` is unchanged since `d8a423e4`.

```
$ .venv/bin/python -m pytest -q -p no:cacheprovider tests/unit/test_adaptive_iptw_study_design.py tests/unit/test_adaptive_iptw_refusals.py tests/unit/test_adaptive_iptw_status.py
116 passed in 92.06s
```

Note: `tests/canonical/adaptive_iptw/` holds run 1's artifacts (`run.log`, manifest, parquet) at
HEAD. The rerun overwrites them.

### 6. Review-2 fixes and R21: no finding

| item | check |
| --- | --- |
| M1 (one-step remainder) | contract row and part (ah) say "second order under H1, identically 0 under H2", `A = 1` written |
| m1 (range margin) | `margins[owner] += tol * sum(scale)` (`iptw.py:1566-1569`); all-event witness in `test_adaptive_iptw_exact.py` with a control |
| m2 (variable importance) | the preflight reads a copy with `estimands = estimand`; test for `["ey_obs"]` and `["ate"]` templates with `NeverFit` |
| m3, m4, m5, n1-n6 | user-guide wording, locators (TestW3CurveSign, planning simulation named), fitted `AdaptiveIPTWMethod` example, Williamson wording, X36 contract row: present in the diff |
| R21 | justified: with K = 2 the pair {k, m} is the whole sample, so no leave-two-out model has rows. `_check_iptw` raises it before any learner (`iptw.py:1014-1015`); `TestFoldCountRefusal` asserts the refusal, the code and `_no_fits()`, and that `cross_fit=False` and K = 3 still fit. Passed in the run above |

## Cost

Probe `probes/cost.py 4`: four smoke draws of every scene, CPU time per `(scene, fit)` from a
wrapper on `study.FITS`, projected to the declared replicate counts. I ran the same script on
the run-1 tree (`git archive bc68e3e5`) under the same load (3 fast-suite workers on the 4 vCPUs),
so the ratio is fair even though absolute times are inflated.

```
9051a9a7:  smoke cpu_s 269.3 fits 132   projected property-phase CPU-h 11.32
bc68e3e5:  smoke cpu_s 109.7 fits 132   projected property-phase CPU-h 6.59
TOTAL property CPU-h new 11.32 run1-code same conditions 6.59 ratio 1.72
```

| scene / fit | run 1 s/fit | F1 s/fit | ratio | F1 projected h (loaded) |
| --- | --- | --- | --- | --- |
| `p_flexible` (boosted mechanism, routed reporting cell) | 3.54 | 34.46 | 9.7 | 3.83 |
| `ma_crossfit` (n = 7,000, three factors) | 0.91 | 4.34 | 4.8 | 0.48 |
| `p_correct`, `p_wrong`, `p_rate`, ladder | 0.40-0.79 | 0.85-1.55 | 1.7-2.4 | 1.61 together |
| `wt_known` | 1.61 | 0.59 | 0.36 | 0.33 (fewer rounds) |
| `c_l1`, `c_l3` | 1.01, 2.11 | 0.61, 1.00 | 0.6, 0.5 | 0.18 together |
| known and in-sample fits | | | 0.95-1.2 | |

Projection: run 1 took 3,910 wall s at `--jobs 4` = 4.34 core-hours (`tests/canonical/adaptive_iptw/run.log`).
The primary phase (`pd_arms`, ratio 1.11) is about 0.38 loaded hours. Scaled from the loaded A/B,
4.34 x (11.32 + 0.38) / (6.59 + 0.35) = **about 7.3 core-hours, 1.8 h wall at `--jobs 4`**. Under
the same load as this probe it would read about 11.7 CPU-h. `p_flexible` alone is about 2.4
core-hours on the run-1 scale. It is a routed reporting row (G9), and changing its R would change
the declaration. I make no recommendation to change it. Keep `~/.cache` for resume.

## Before the declaration

1. M1: keep the convergence columns through `generate_property_rows`, with a test on that path.
2. m1 (recommended, tests only): a natural-course fold-wise witness.
3. M2 can land before or after the run. It does not move results.
4. m2 and the nits are text. They can land with M2.
