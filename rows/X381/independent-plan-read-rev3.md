# X381 closing read of plan rev 3

Scripts and outputs: [evidence-review/rev3](evidence-review/rev3/). The report calls that folder `scratch`.

**Not closed.** The original sign example is caught. A different near-copy pair still gets a `supported` interval with about a ninth of the correct SE.

**1 blocker · 0 major · 0 minor**

## 1. Original failure — no finding on the reported case

`common.py`, `probe.py` → `today.txt`, `trial.txt`. S = .15 + .25W with the sign split at |W| = .5. Seeds 841–880, 1,200 rows, three folds, gap ±1e-11. Each row below has 40 draws. Misses count all of today's plug-in intervals. I computed the reference SE from the true influence variance on 40,000 midpoints. With wrong regressions it is a benchmark, not the sampling SD of the biased estimator.

| Scale | Regression | Today supported | Today missed | Mean SE/reference | Trial refused |
|---|---|---:|---:|---:|---:|
| Difference | Right | 25 | 30 | .120 | 40 |
| Log ratio | Right | 28 | 29 | .146 | 40 |
| Difference | Wrong | 26 | 40 | .072 | 40 |
| Log ratio | Wrong | 31 | 40 | .118 | 40 |

Mean δ was .996–.999. No interval survived.

## 2. Full rank — no finding

On positive-weight rows each score is its centre plus its spread times its standardized column. The difference loading is therefore in the constant and two score columns, with opposite signs across arms. On the log ratio each raw risk vector is its spread times its centred risk column plus two arm constants. Subtract these representations. Calibration coefficients do not enter that identity. Full column rank retains the combination in exact arithmetic.

`probe.py` → `trial.txt`. Of 420 five-fold attempts, 210 difference and 113 log-ratio fits had full rank. Maximum δ was 5.10e-7 and maximum equation/threshold 3.30e-6 across those 323. The other 97 comprised 96 returned lower ranks and one refusal. I used gaps 1e-9 through 1e-6, scale factors up to 1e12 against 1e-12, weights of 1e-14, one row weighted 100, one cluster weighted 10 and three arms comparing 1 with 0. This is a numerical check, not a uniform floating-point bound.

## 3. Bounds — blocker, high confidence

§2, `plan.md:65–69`, §3 item 11, `plan.md:191`. In the patched `src/cleverly/effect_curves.py:2712–2717,2923–2946,2981–2994`, the check measures the loading before multiplication by the outcome residual.

`bounded.py` with `common.py` → `bound.txt`. Seed 3880, 4,000 rows, three folds, binary randomized treatment, bounded continuous outcome, correct outcome regression. The paired row was `supported` at rank 2/3, δ .009108 and equation/threshold .258. The absolute error was .374 reference SE and the reported SE was .111 reference SE. The 95% interval missed.

Write D for the linear map from the loading to weighted outcome contributions, including the residuals and any unit sums. With U = DPL and V = D(I−P)L, the missing variance fraction is

\[
\frac{\operatorname{Var}(V)+2\operatorname{Cov}(U,V)}
{\operatorname{Var}(U+V)}.
\]

It reduces to δ² for orthogonal parts under matching variance weights, for example in expectation with equal randomization, independent rows, constant weights and common residual variance. The prototype projects in stacked arm space. Its δ omits residual variance and cluster covariance. Neither the cross term nor the variance ratio is controlled in general.

In the witness, (X,B) is uniform over (±1,0) and (0,±1), S = .001X, Z = S + ε(X + .009B), Y = AS + noise. Noise SD is .001 on X and 1 on B. The fit drops B. Its share of outcome variance is .009²/(.001² + .009²) = 98.78%, although δ² is about .0081%. The reference SE is 4 RMS[(Z−S)σ]/√n for conditional SD σ. The variance of the conditional loss difference is negligible here.

The equation bounds the observed one-step increment by the SD of unit residual contributions divided by [√m min(log m, 10)] for m units (`fluctuation/_score.py:730–751`). It does not bound population bias or the error in units of the reported SE. An accurate regression can nearly solve that equation even when the interval drops most of the sampling variation.

Seeds 3880–3939 at ε = 1e-12 produced 59 supported returns, **52 misses** and one refusal. Mean SE/reference was .139 against empirical standardized SD .967. At ε = 1e-8 the trial kept rank three, mean SE/reference 1.007 and 57/60 covered. Today (`base.txt`) 53 supplied SEs, mean ratio 1.298, 50 covered and seven withheld the SE. Seed 3880 covered today at 1.038 times reference.

**Smallest fix tried.** Also check the norm ratio after multiplying by the fitted residual, keeping the .01 limit. `bounded.py` in fix mode → `guard.txt` refused all 60 near copies and preserved the 57/60 wider-gap coverage. This is a safeguard for the witness, not a general variance proof. The joint conditions of a nearly affine copy and very unequal noise look rare. No field frequency can be inferred from these simulations.

**Wrong regressions.** `extra.py` → `extra.txt`. With binary outcomes and δ near .002 the kept intervals covered in 77/80 and 76/80 draws at 4,000 rows and 20/20 on both scales at 20,000. For continuous outcomes the result depends on the omitted term. At 20,000 rows `bounded.py` in wrong mode and `omit.py` kept only 1/15 and 7/30, all covering (`misspec.txt`, `omit.txt`).

In `cubic.py` → `cubic.txt`, `cubicold.txt`, adding .001AB² to Y puts the truth outside the quadratic regression. At 20,000 rows, seeds 3880–3909, **all 30 trial intervals were supported and only 8 covered**. Maximum δ was .009112 or less and maximum equation ratio .492 or less. Mean SE/reference was .112. Today 21 of 29 available intervals covered, mean ratio .605. Replacing the second score column by the normalized raw gap restored rank three, mean ratio 1.000 and 30/30 coverage. This checks that repair on the witness only.

## 4. Practical comparisons — no finding beyond the stated tradeoff

`probe.py` with `common.py` → `trial.txt`. Zero refusals in 1,200 fits, including 603 with reduced rank. Seeds 2500–2619, 600 rows, three folds, both scales, 240 fits each of two logistic prediction functions, rounding to two decimals, distinct binary splits, affine recalibration and one split recoded.

There is a conservative refusal. `extra.py` → `extra.txt`, seeds 1501–1560. For expit(.8W) recalibrated by adding 1e-10 to its logit, the trial refused 60/60 on each scale. With the guard disabled 59/60 covered on each scale, mean SE/reference 1.007 and 1.009. Mean δ was .0458 and .0445. This tiny intercept change is plausible between numerical refits. The evidence supports the plan's warning about near copies.

## 5. Refusal and single scores — no finding

Refusal is defensible when a missing direction can bias the point. With wrong regressions today's sign-pair points averaged about 3.3 reference SEs below truth on both scales. Failing δ alone does not prove point bias. The seed 3880 example shows why interval validity is a separate issue.

`witness.py` → `solo.npy`, `witness.txt`. Across 40 separate assessments (120 rows), points and plug-in SEs were bitwise unchanged before and after refusal. Against today the maximum shifts were 3.97e-14 and 3.95e-15 in single-score SE units. Against the trial's joint fit with the guard disabled they were 1.86e-10 and 3.18e-12. The message says “assess each without compare=”.

## 6. T15 — no finding

`witness.py` → `witness.txt`, using `probes/fourth/test_score_units.py:198–220` as fixtures. Removing the δ test let both sign calls through (δ .99964 and .99650, equation ratios .0357 and .3810). With the δ limit lifted as in T15, removing the equation test let the level call through (δ .08111, ratio 10.845). Each mutation therefore breaks the expected refusal. Native arithmetic and ten perturbations of up to four spacings per targeting SVD input entry agreed. Maximum relative discrepancies in the 1e-8 versus 1e-6 control were .000109 for points and .000375 for SEs, below .001.

## Scope and commands

The original failure, full-rank identities, single-score fallback and T15 mutations checked out. I tested rounding locally with NumPy 2.5.5, without changing versions. No registered study or suite ran. The sparse checkout lacks, among other files, `tests/canonical/score_assessment_compositions/replicates.parquet` and `tests/canonical/asymmetric-refit/score-assessment/settle.csv`. I did not verify study-level frequencies. Neither worktree was edited.

Reproduction commands below use repository-relative names. Python ran with bytecode disabled, one BLAS/OpenMP thread and resolved `tmle/src` and `tmle` first on PYTHONPATH. `common.py` prepends the patched source for trial runs.

```powershell
git -C plans rev-parse HEAD
git -C tmle rev-parse HEAD
git -C plans diff 6959732b 19f9da4b -- rows/X381/plan.md
git -C tmle archive -o ../scratch/lib.tar HEAD src tests/unit
New-Item -ItemType Directory scratch/lib
tar -xf scratch/lib.tar -C scratch/lib
git -C scratch/lib apply ../../plans/rows/X381/probes/fourth/prototype.patch
git -C tmle ls-files -t -- "*score_assessment*" "*score-assessment*"
$env:PYTHONDONTWRITEBYTECODE = "1"
$env:OPENBLAS_NUM_THREADS = "1"
$env:OMP_NUM_THREADS = "1"
$env:PYTHONPATH = "$(Resolve-Path tmle/src);$(Resolve-Path tmle)"
$py = "env/Scripts/python.exe"
& $py scratch/probe.py
& $py scratch/probe.py today
& $py scratch/bounded.py 60 4000
& $py scratch/bounded.py 60 4000 today
& $py scratch/bounded.py 60 4000 fix
& $py scratch/bounded.py 15 20000 wrong
& $py scratch/witness.py today
& $py scratch/witness.py
& $py scratch/omit.py 30 20000
& $py scratch/omit.py 30 20000 gap
& $py scratch/extra.py
& $py scratch/cubic.py
& $py scratch/cubic.py today
git -C tmle status --short --untracked-files=no
git -C plans status --short --untracked-files=no
```
