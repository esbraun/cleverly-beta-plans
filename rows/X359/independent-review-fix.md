# X359 review of the commit that bounds the index of Q_r

This review ran without the installed library. What it names as `scratch` was not kept: scripts that it does not print in full are not available.

# Verdict — Accept with minor documentation corrections

**Blockers 0 · Majors 0 · Minors 2**

## 1. Derivation — no finding

`targeting.py:2116–2143,2242` · `influence.py:6525–6531` · `plan.md:104–116`

Write \(b_a=\operatorname{clip}(\hat g_a)\), \(Z_{ja}=\varphi_j(Y-\bar Q_a^1)\), and \(I_a=1\{A=a\}\). The bounded-index regression estimates

\[
q_{ja}(b_a)=E[Z_{ja}\mid A=a,b_a].
\]

The frozen column is \(H_{ja}=q_{ja}(b_a)/b_a\). Equation (9) solves

\[
P_n w H_{ja}(I_a-g_a^*)=0,
\]

which is exactly the corresponding term in \(D_A\), with the appropriate signs for the binary complement. The change is coherent with that one-pass construction.

**What is lost.** Let \(q_r=E[Z\mid A=a,\hat g_a]\) and \(q_b=E[Z\mid A=a,b_a]\). Then \(q_b=E[q_r\mid A=a,b_a]\). The discarded component \(q_r-q_b\) is orthogonal to functions of the bounded index under the arm-specific law. It need not be orthogonal to mechanism error varying within the clipped tail. That part of the remainder can survive.

Pooling also discards potentially useful variation in the variance correction. It can stabilize the regression but sacrifice variance reduction. There is no general ordering of the resulting variances. Persistent clipping can itself prevent mechanism consistency. The existing interval withholding remains justified.

**Raw offset.** Correct. The path is

\[
g_\epsilon=\operatorname{clip}\{\operatorname{expit}
(\operatorname{logit}\hat g+H\epsilon)\}.
\]

At zero it gives \(b\). Starting from the bounded logit changes the path and when extreme rows re-enter the interior. The score uses the bounded response throughout the bounded solve (`mechanism.py:739–750`). This is a bounded estimating equation, with no general guarantee of a finite root.

## 2. Slabs, arms and other readers — no finding

| Check | Result |
|---|---|
| Foldwise training | `targeting.py:1751–1781,2120–2130` constructs each bounded slab separately. `reduced.py:1000–1009,1405–1434` uses that fold’s design, target and eligible training rows, then predicts on held-out rows and its own slab. |
| Leakage | No new leakage. The pooled first targeting coefficient still depends on held-out data. Independence is conditional on fixing that coefficient, subject to the qualification in `plan.md:72–76,105`. |
| Multiple arms | `targeting.py:2020–2063,3916–3922` and `fluctuation/reduced.py:257–281` use separate margins. Their sum need not equal one. Renormalizing would change the specified equations. Binary complements are reconstructed correctly. |
| Carried predictions | `targeting.py:1873–1887,2039–2046` uses each slab’s raw offset and its own bounded-index regression and divisor. |
| Curve and diagnostics | `tmle.py:11894–11895,12799–12808`, `influence.py:6528–6531` and `validation/drtmle.py:695` use the stored initial bounded index. |
| Retargeting and sensitivity | `tmle.py:11483–11494` and `sensitivity/positivity.py:1754–1767` route retargeting through the modified solve. The active bound controls the index. The separate \(g_{r2}\) regression retains its recorded bounds, as specified in `plan.md:116`. |
| Saved state | `targeting.py:2225–2244` records the final reduced set and initial bounded index. `serialize.py:131` saves the result. The original nuisance remains available for replay. |

The standalone `influence.py:6216–6231,6355–6364` helper lacks a separate initial divisor. I found no projection caller using it. Independent evaluation companions are refused by `drtmle.py:494–495`.

## 3. Regression test — no finding

`test_drtmle_projection_once.py:764–799`

Both single reversions should fail independently.

- **Revert production clipping only.** With `folds=0`, the six final fits record raw inputs, violating line 793. The equal-prediction assertion at line 799 supplies another check.
- **Revert slab clipping only.** With `folds=3`, the eighteen final fits record raw slab training inputs, violating line 793. The in-sample case remains unchanged.

The first polynomial feature is the original index, so the recorder measures the intended quantity. The final mechanism-regression refit does not append further `Recording` fits.

I independently reproduced the treatment fits using the fixture and split generator.

| Training case | Observed-arm inputs outside bounds |
|---|---:|
| In sample | 10 |
| Fold 1 | 5 |
| Fold 2 | 5 |
| Fold 3 | 14 |

The automatically calculated lower bound was approximately 0.0228893.

**Execution limitation.** The actual test could not run. Python 3.12 was available, but `pytest` and `narwhals` were missing. The counts above are an independent numerical check, not executed mutation-test results.

## 4. Documentation — two minors

**Minor 1 — Overstated rank claim.** `conditional-effects.md:964–965` and `targeting.py:2117–2119`.

“A regression on the raw \(\hat g\) would add a direction” is too categorical.

For binary cubic regressions, the bounded columns lie in the span

\[
\{1,b,b^2,1/b,1/(1-b)\}.
\]

Six fitted columns therefore have rank at most five. Raw-index columns can break that dependence exclusively outside the bounds. A resulting direction \(h\) has no bounded root if all nonzero contributions \(h_i(A_i-g_i^*)\) retain the same sign.

Neither the extra direction nor that sign condition is automatic. A constant learner is an immediate counterexample.

Suggested replacement:

> Regressing on the raw probability can introduce a direction supported only on rows outside the bounds. The bounded score along such a direction may have no root.

**Minor 2 — Stale description of the design.** `estimators/reduced.py:624–634`.

The docstring says the regression design is untruncated and describes the extra equations as flat under a truncation sweep. The estimated one-pass projection now explicitly changes the \(Q_r\) design with the active bounds. Qualify both statements for this route.

The surrounding implementation description and curve formula at `conditional-effects.md:962–974` otherwise agree with the change. No other newly false sentence found on that page.

## 5. Other checks — no finding

The declared-probability form remains separate (`tmle.py:10344–10360`). The replacement nuisance is temporary. Passing `raw` to `_reduction_inputs` does not undo the change because that argument is explicitly discarded (`targeting.py:3995–4004`).

## Verification limits

No full estimator run, mutation-test execution, serialization round-trip or live sensitivity replay was possible with the available dependencies. Those paths were reviewed statically. I read the specified revision of section 2 and did not open other review files.

## Commands and tools used

One persistent Bash session through the shell execution and standard-input tools. No browser, connector, installation, push or source edit.

The command inventory below groups repeated source inspections by file and search purpose. Repository-relative names are used throughout.

<details>
<summary>Command inventory</summary>

```bash
bash --noprofile --norc
mkdir -p "$REVIEW"
cd "$REVIEW"
git clone -q --filter=blob:none --no-checkout https://github.com/esbraun/cleverly-tmle tmle
git -C tmle sparse-checkout set --no-cone '/*' '!/tests/canonical/'
git -C tmle checkout -q f35641e08f69a94022e2164aae6db7a69c2d55a8
git clone -q --depth 1 --filter=blob:none --no-checkout https://github.com/esbraun/cleverly-beta-plans plans
git -C plans sparse-checkout set --no-cone '/rows/X359/'
git -C plans checkout -q
cd tmle
git --no-pager diff a901e351...f35641e0
grep -n '^#' ../plans/rows/X359/plan.md
python -V
which rg
which -a python3 pytest
```

Source inspection used `nl -ba`, `sed -n`, `rg -n`, `grep`, `head`, `tail` and `awk`. The complete inspected ranges and search subjects were:

| File | Ranges or searches |
|---|---|
| `plan.md` | 1–5, 57–123, headings |
| `targeting.py` | 1751–1785, 1873–1892, 2007–2072, 2080–2210, 2221–2247, 3910–4010. Tilt, reduction inputs, retargeted mechanism, slab and carry definitions, raw mechanism |
| `test_drtmle_projection_once.py` | First 90 and last 28 lines, bounds and new test |
| `conditional-effects.md` | 895–990, raw, bounded, reduced regression and guard references |
| `estimators/reduced.py` | 614–642, 747–820, 850–906, 995–1015, 1230–1296, 1304–1348, 1402–1437. Propensity, foldwise, training, nearest, raw and index references |
| `inference/influence.py` | 6216–6246, 6348–6372, 6500–6545, correction definitions |
| `fluctuation/mechanism.py` | 720–810, bounded mechanism, offset and clipping |
| `fluctuation/reduced.py` | 257–282, raw and untruncated references |
| `estimators/_nuisance.py` | Simplex, bounding and split references |
| `estimators/tmle.py` | 8660–8696, 8756–8778, 10337–10365, 10876–10908, 11456–11510, 11879–11918, 12780–12810. Bounds, folds, retargeting, projections and corrections |
| `estimators/drtmle.py` | 485–506, 1510–1546, 1769–1799. Projection refusals, evaluation, foldwise training, replay, raw and bound references |
| `utils/bounds.py` | 499–560 |
| `learners/crossfit.py` | 1282–1309, 1382–1410, 1649–1668, partition and seed definitions |
| `sensitivity/positivity.py` | 1560–1579, retargeting, reduction and projection references |
| `validation/drtmle.py` | Correction and reduced-set references |
| `estimators/serialize.py` | Serialization and fluctuation references |
| `inference/__init__.py` | Reduced correction exports |

Repository-wide `rg -n` searches covered `qr`, `mechanism_index`, `solve_projection_once`, `projection_once`, `reduced_mechanism_covariate`, `reduced_designs`, `ReducedSet`, `ReductionRecord`, `ReductionFit`, `ReductionFluctuation`, `reduced_corrections`, `reduced_correction_parts`, `reduction.reduced`, mechanism definitions, bound definitions, folds, seeds, replay, save and load definitions. Sensitivity searches covered `DRTMLE`, reduced sets and `retarget`.

```bash
PYTHONPATH=src python -m pytest -q "$u" -k outside_the_bounds
python -c 'import numpy,pandas,scipy,sklearn,pytest'
python -c 'import cleverly' 2>/dev/null ||
    PYTHONPATH=src python -c 'import cleverly'
python3 -m pytest --version
```

The last command used the system Python interpreter. `$u` was the specified unit-test file.

Two inline Python checks used NumPy, SciPy and scikit-learn. The first reproduced the in-sample mechanism and tail assignments.

```python
import numpy as np, sklearn
from scipy.special import expit
from sklearn.linear_model import LogisticRegression

rng = np.random.default_rng([1, 1000, 7])
v, w = rng.normal(size=(2, 1000))
a = (rng.random(1000) < expit(1.2*v - .8*w)).astype(int)
X = np.c_[v, w]
g = LogisticRegression(C=np.inf).fit(X, a).predict_proba(X)[:, 1]
l = 5/(np.sqrt(1000)*np.log(1000))
print(sklearn.__version__, l, 1-(1-l), g.min(), g.max(),
      a[g < l], a[g > 1-l])
```

The second used `python -W ignore -`, regenerated the same fixture and bound, and ran:

```python
for k in (1, 3):
    for te in np.array_split(
        np.random.RandomState(0).permutation(1000), k
    ):
        tr = np.setdiff1d(np.arange(1000), te) if k > 1 else te
        g = LogisticRegression(C=np.inf).fit(
            X[tr], a[tr]
        ).predict_proba(X)[:, 1]
        z = np.where(a, g, 1-g)[tr]
        print(k, z.min(), z.max(), (z > 1-l).sum(),
              (z < l).sum(), ((g[te] < l) | (g[te] > 1-l)).sum())
        if k == 1:
            b = g.clip(l, 1-l)
            for x in (g, b):
                H = np.column_stack([
                    q**j/d for q, d in ((x, b), (1-x, 1-b))
                    for j in range(4)
                ])
                print(np.linalg.matrix_rank(H),
                      np.linalg.matrix_rank(H[b == g]),
                      ((x-b)*(a-b)).sum())
```

```bash
history | wc -l
history
```

</details>
