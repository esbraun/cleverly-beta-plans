# Shared infrastructure at 1e6 x 500

Worker report from the 2026-12-03 wide-feature scaling review (cleverly-tmle main `628f4134`).
Scope: `data/`, the `study.py` / `methods.py` entry path, `learners/`, `fluctuation/`,
`inference/`, `utils/memory.py`, serialization. `M` is one float64 copy of X (4.0 GB at
1e6 x 500). "Measured" ran on a shared 4-core box with one BLAS thread (wall times noisy, memory
reliable); "projected" extrapolates fitted exponents; "source" is code arithmetic. Nothing ran at
1e6 x 500 end to end (3.5 GB per-process cap). The X106 guards are present and work; they do not
cover the wide-p problems below.

## Verdicts

| Family | Verdict |
|---|---|
| `CausalData.from_frame` / `check_covariates` | Duplicate detection CLEAN PASS (hash bucket plus byte confirmation, O(np)); construction minor (2.1 M peak over the frame, about 20 s) |
| `CausalStudy` / `methods.py` entry | CLEAN PASS (no re-copy); pins the user frame plus a float64 copy (2 M) |
| Outer cross-fit plumbing with cheap learners | time PASS (about 17 min projected, LinearRegression + LogisticRegression, 10 folds); memory about 5-6 M resident (21-24 GB) |
| Default SuperLearner stack (360 candidate fits) | blocker (time); major (memory, about 6.7 M) |
| `GLM`, `ParametricOutcome` / `logistic_newton` | major |
| `screeners.py` (`screen_treatment=True`) | major to blocker (11.8 M per screen) |
| `_l1_logistic.py` | major |
| `density.py` binned density | blocker at wide p (refused cleanly by the X106 guard) |
| `density_ratio.py` + `DoseSecondOrder` | blocker below about 70 GB |
| `fluctuation/*` | CLEAN PASS (never touches X) |
| `inference/*` (influence, cluster, bootstrap, replicate, sparse) | CLEAN PASS in p |
| Multiplier bands | CLEAN PASS in memory (32 MB buffer); about 85-125 s per 10,000-draw band at 1e6 |
| `data_fingerprint` | minor (2 M transient, twice per fit) |
| `result.save()` / `load()` | major (X written twice, about 8.2 GB file) |
| `n_jobs > 1` | about +4 M per worker |
| `utils/memory.py` coverage | gap: no preflight on the point route |

## Copies of X on the point route (measured, cheap learners)

User frame 1 M (float32 upcast to float64); `from_frame` transient 2.1 M (per-column cast,
`column_stack`, `hstack`, `matrix[:, keep]`); after construction `CausalData.covariates` 1 M
(F-ordered) and `CausalStudy._source` keeps the frame; `treatment_design()` `[A, W]` hstack +1 M
for the whole nuisance fit; `design[rows]` per fold +0.9 M; the learner's own copy +0.8-1.8 M.
End to end with 10 folds: tracemalloc 4.9 M excluding the frame, RSS 5.2-6 M; projected 21-24 GB
at 1e6 x 500.

## Chokepoints

**1 Default SuperLearner stack (blocker, time; major, memory).** `learners/library.py:55-95`,
`learners/super_learner.py:300-408`, `:512-545`, `estimators/tmle.py:1588-1589`. 10 outer folds x
(Q + g) x 3 candidates x (5 inner + 1 final) = 360 candidate fits (`planned_fits()` confirms; 540
with missing outcomes). Per-candidate, one thread:

| Candidate | Measured | Exponents | Projected, one fit at 0.9e6 x 500 |
|---|---|---|---|
| HGB regressor | (50k,100) 4.4 s; (200k,100) 14.5 s; (50k,300) 12.2 s | n^0.86, p^0.94 | 4-5.5 min |
| HGB classifier | (50k,100) 5.1 s; (50k,300) 18.1 s | p^1.15 | about 7 min |
| RF regressor (300 trees, `max_features=1.0`) | (4k,20) 9.2 s; (16k,20) 39.4 s; (16k,80) over 150 s | n^1.05, p^0.74 | 8-19 h |
| RF classifier | (4k,20) 2.1 s; (16k,80) 34.1 s | n^1.3-1.44, p^0.56-0.7 | 6-9 h |
| LassoCV (cv=5) | (50k,300) 1.8 s; (200k,100) 2.3 s | n^1.0, p^1.1 | 1-4 min |
| LogisticRegressionCV saga | (50k,300) 48.2 s; (150k,100) 51.1 s | n^1.0, p^0.9 | about 23 min |

Total about 900-1,700 single-thread CPU-hours, over 95% in the random forests (about 40 CPU-h
without them); RF exponents are the least certain. Memory: outer fold 0.9 M + `x[train]` 0.72 M +
candidate peak up to 2.1 M + shared 3 M, about 6.7 M (27 GB). Fits are candidate-major, so the same
`x[train]` is gathered C times. Fixes (identical analysis): fold-major loop gathering once per
inner fold; one reused gather buffer (`np.take(out=)`); a `planned_fits` cost gate before the first
fit. A smaller stack or fewer folds is a user choice.

**2 Point-route peak memory of 5-6 M (major).** `data/causal_data.py:1452-1483` (`treatment_design`
hstack), `estimators/_nuisance.py:3106`, `:1654-1688` (`fit_on_rows`), `learners/_fitting.py:554`.
Library overhead with Dummy learners is O(np): at n = 100k, 0.25 s (p 5), 1.8 s (p 100), 5.25 s
(p 300), half of it in the 20 fold gathers; projected about 90 s of pure copying at 1e6 x 500.
Fixes (exact): one `[A | W]` backing array with the mechanism design as the view `base[:, 1:]`;
C-ordered covariates (F-order gathers at 1.65 GB/s versus 3.0 GB/s).

**3 `from_frame` construction (minor).** `utils/frames.py:187-197`, `data/causal_data.py:2905-2915`,
`data/validate.py:640-709`. Peak 2.1-2.2 M; `matrix[:, keep]` always copies even when nothing is
dropped; finiteness check builds two n x p bool arrays. Fixes: one preallocated buffer, skip the
selection when `keep.all()`, blocked finiteness check.

**4 `GLM` and `ParametricOutcome` / `logistic_newton` (major).** `learners/glm.py:139-232`,
`:580-615`, `learners/parametric.py:104-215`, `:340-388`. `_active_columns` runs a Python
Gram-Schmidt of about P^2/2 length-n BLAS-1 operations and retains the basis (another M);
`_alias_relation` runs a full `lstsq` even when nothing is aliased; at 200k x 60 the checks cost
2.6x the Newton step. Peak 4.1 M above the input; p^1.6 trend; projected about 1,250 s and 16 GB at
1e6 x 500. `ParametricOutcome("arm_interactions")` (q = 2p+2) peaks at 6.1 M. `GLM(interactions=2)`
forms C(p,2) = 124,750 columns in a Python loop. Fixes (exact): pivoted `qr(mode='r')` or a
row-streamed weighted Cholesky; skip `_alias_relation` when all columns are active; blocked Newton
information.

**5 Outcome screen `screen_treatment=True` (major to blocker).** `learners/screeners.py:169-180`,
`:321-329`, `:357-401`. `[W, W*A]` (2p columns), `design*root`, `_residualise`, `x_std`, then
`LassoCV(cv=5)` and a second `lasso_path`, per outer fold. Peak 11.8 M at every size; p 100 to 800
at n 20k: 0.89 to 14.8 s. Projected about 440 s and 42 GB per screen. Fix: blocked residualisation
and blocked X'X, X'y so the lasso needs p x p memory.

**6 L1 logistic path (major).** `learners/_l1_logistic.py:365-380`, `:407-440`, `:480-510`,
`:826-1000`. O(np) matvecs and KKT checks per Newton step, working-set Gram O(n m^2), 101
penalties ending at the unpenalised MLE, `cv_penalty` runs V+1 paths. Measured (5k,160) 3.99 s,
peak 3.2-3.9 M; projected about 1,800 s per path and 14 GB. Used by the CTMLE lasso strategy,
`_support.py:862`, `sensitivity/omitted_variable.py:1282`. Fix (exact under the full KKT stopping
rule): active-set gradients with periodic full sweeps; `z` in row chunks.

**7 Binned density at wide p (blocker; guarded).** `learners/density.py:184-300`, `:1440-1481`,
`:1544-1585`. Records n(K+1)/2, columns p + K (or p + 1 index-only). At 0.9e6 x 500: default
K = 194 dense 453 GiB, index-only 327 GiB, K = 20 36.5 GiB, K = 10 index-only 18.5 GiB. The guard
refuses before allocating, but no bin count fits at p = 500 by default. Fix direction: a
matrix-free exact Newton for linear hazard candidates (per-bin at-risk Gram), else the classifier
route (a different nuisance, user choice).

**8 Classifier density ratio and `DoseSecondOrder` (blocker below about 70 GB).**
`learners/density_ratio.py:196-212`, `learners/library.py:108-198`, `:361-380`; default for
continuous or vector policy doses (`tmle.py:3546`). Each outer fold stacks 2 x 0.9n rows (7.2 GB);
peak 3.3x the input with plain LogisticRegression; `DoseSecondOrder` (3p features) peaks at 9.1x
the stacked design, about 65 GB. Fixes (exact): build the stacked design into one buffer; blocked
features and streamed Gram.

**9 Serialization writes X twice (major).** `estimators/serialize.py:90-110`,
`estimators/base.py:520-560`, `study.py:6943-6948`. Artifact 2.05 M (`result.data` plus
`identified_effect._study._source`); save transient 2.9 M; load peak 4.2 M. Projected 8.2 GB file,
12 GB save, 17 GB load. Fixes: protocol-5 out-of-band buffers; stop pickling `_source` unless needed
(only consumer found: `assess_score`; changes saved contents, needs a decision).

**10 Data fingerprint transient (minor).** `provenance.py:51-65`, called from `provenance.py:321`
and `tmle.py:6613` (twice per fit): 2.0 M transient for F-ordered covariates, about 8 s per hash.
Fix (digest-identical): hash C-contiguous row blocks.

**11 `n_jobs`.** `learners/_threads.py:127` sets one thread per learner by default. With
`n_jobs > 1` (loky) RSS is 6.2 / 12.9 / 21.0 M for 1 / 2 / 4 workers at 100k x 300, about +4 M per
worker.

**12 No memory preflight on the point route.** `utils/memory.py` is used only by density,
survival, targeting curves and longitudinal code.

**13 `CausalData.to_frame` in tuned policies (minor).** `data/causal_data.py:2376-2429`, called per
tuned-policy fit at `estimators/_tuned_policies.py:989`: about 2 M transient.

## Checked and fine

Duplicate and constant-column detection; per-row loops in strata and vector-treatment coding
(about 1 s at 1e6); study entry and `planned_fits` (0.03-0.16 s); `Folds`; `RowDesign` per-fold
slabs; `fluctuation/*` and `inference/*` (n-vectors and n x k IC blocks only); cluster sums
(`bincount`); bootstrap draws stored as seeds (cost B x the fit); replicate weights share X (cost
R refits); `keep_learners=False` default retains no learner; a cheap two-candidate SuperLearner
costs 6-9x one fit.

Not measured: real 1e6 x 500 end to end; `learners/torch/`; `ParametricMechanism`.
