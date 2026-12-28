# X355 independent review, repeat: the fold weights

**Verdict — The fold-weight correction is sound for valid fits. Two gaps remain in boundary handling and regression evidence.**

**0 blockers · 1 major · 1 minor**

Verified HEAD `f8848395875a7e1fcb0f2703288898a7709c9222`. The working tree is clean.

## Findings

### Major — The test can pass with incorrect contrast weights

`tests/unit/test_unseen_history_share.py:723–728`  
`src/cleverly/longitudinal/unseen_history.py:348,526–528`

**Input.** The new weighted fixture, with the fold-average policy `q` and the ordinary policy `same`.

**Evidence.** The test checks the sum of the last-visit masses. The contrast depends on which unit receives each mass. I reversed the fold-average policy’s mass vector in memory, preserving its indices and predictions, and recalculated the shared-history adjustment.

| SDR quantity | Correct | Reversed masses |
|---|---:|---:|
| Share | 0.161907 | 0.161907 |
| Sum of last-visit masses | 0.161907 | 0.161907 |
| Contrast shift | 0.042177 | 0.086938 |

All the new numerical assertions would survive this error. The LTMLE contrast shift similarly changed from 0.046722 to 0.087989.

The implementation currently assigns the correct masses. The evidence does not protect that property. Existing weighted shared-history tests cover ordinary policies.

**Confidence:** High.

**Smallest fix.** Assert the sparse indices and individual masses against the hand calculation, then assert the contrast shift. Parameterize the second policy over an ordinary and a fold-average target.

### Minor — A nonempty fold with zero total weight raises an unhandled numerical exception

`src/cleverly/longitudinal/unseen_history.py:211–214`  
`src/cleverly/longitudinal/sequential.py:5474–5475`  
`src/cleverly/longitudinal/sdr.py:956–957`

**Input.** The new fixture with three folds, using the ordinary seeded splitter and setting every observation weight in fold 1 to zero. Other folds retain positive weight.

**Evidence.** Both estimators raise `ZeroDivisionError: Weights sum to zero, can't be normalized` before reaching the share calculation. The new helper would itself divide zero by zero for those rows.

A fold with observations can have zero mass. `Folds` validates membership, while `check_weights` validates the total over the entire sample.

This is a pre-existing boundary failure. It produces no incorrect reported share, which limits its severity.

**Confidence:** High.

**Smallest fix.** Validate positive held-out weight mass for every fold when resolving a fold-average target. Raise a descriptive `DataError` identifying the fold. Add a regression test for both estimators. Dropping the fold would change the target.

## Checks that passed

### 1. Which estimates average folds equally?

**No finding.**

| Route | Weighting of the reported estimate |
|---|---|
| LTMLE and SDR, fold-average target | Equal average of within-fold weighted means |
| Ordinary pooled and cross-fitted LTMLE and SDR | Observation-weighted mean over all units |
| Population-target tuned policies | Observation-weighted mean, including when fold-specific plans exist |
| Learned regimens | Fold-size-weighted value |
| IPSI | Pooled weighted mean of the stitched contributions |
| Hazard fits and sequential baselines | Pooled weighting |
| Working models | Pooled projection |
| Repeated splits | Aggregation across draws, with each draw using its own target weights |
| Contrasts and restricted means | Functions of their component estimates |

`regimen.py:1685–1694,1920–1930` distinguishes population-target tuning from the stitched fold-average plan. I found no reachable incorrectly set `plan.fold_average`.

Fold-average targets refuse repeated splits, working models and full-refit bootstrap. Hazard fits refuse fitted policies and tuned caps. Sequential baselines require in-sample fitting. IPSI refuses the modified-treatment nodes returned by supported fitted policies.

### 2. Agreement with the estimate

**No finding on the weighting correction.** Exact equality to every refit’s movement is false and is not guaranteed by plan §2.2.

For unit \(i\) in fold \(k\), let \(M_k=\sum_{j\in k}w_j\). The changed helper gives

\[
\frac{1}{n}\sum_i\frac{nw_i}{V M_{k(i)}}u_i
=\frac1V\sum_k\frac{\sum_{i\in k}w_i u_i}{M_k}.
\]

This matches `sequential.py:5465–5484` and `sdr.py:949–964`.

I reproduced both fixtures with a 0.01 prediction perturbation.

| Fixture | Pooled share | Corrected share | SDR movement | LTMLE movement |
|---|---:|---:|---:|---:|
| 600/300/300, late starts 0/.3/.6 | 0.109000 | 0.145333 | 0.145333 | 0.130458 |
| New weighted test | 0.160902 | 0.161907 | 0.161907 | 0.151197 |

The TMLE fluctuation and earlier regressions affect propagation. The share estimates sensitivity under the rule’s assumptions. The new test appropriately limits its exact movement assertion to SDR.

For the weighted SDR contrasts, I independently checked the individual masses against the hand calculation. Maximum absolute error was below \(6\times10^{-19}\).

| Second policy | Expected common-error movement, second minus `q` | Observed |
|---|---:|---:|
| Ordinary | −0.013552 | −0.013552 |
| Fold-average | −0.013702 | −0.013702 |

The gate’s contrast shift allows different errors across units and accounts for prediction differences. It need not equal the signed movement under a common perturbation.

Clusters change the split and variance calculation. They introduce no additional averaging factor. Restricted means use the component risks and time spacings in `estimator.py:3466–3552`.

The treatment-path route uses the same helper. Its fold-average branch is unreachable through the supported hazard API (`hazard.py:247–273,5918–5920`).

### 3. Observation weights and double counting

**No finding.**

The ordinary fit constructors retain the prepared observation weights. `check_weights` normalizes them to mean one, including subset and replicate preparation (`data.py:2812–2825,2839–2866`).

The new ordinary branch divides by their mean again. Results agree to floating-point rounding. Bit-for-bit identity is not guaranteed.

- `reach` receives unweighted unit terms and applies observation weights once.
- `signed` retains unweighted terms. `_cell_means` applies the weights once.
- Working-model loadings multiply the unit terms before averaging. Fold-average working models are refused.
- `levels` now includes the weights. `_last_visit` divides by \(n\), and the contrast applies its gradient once.
- Censoring enters through the risk and follower masks and cumulative mechanism weights.
- Zero-weight rows cannot establish a holder or contribute positive mass.
- The path calculation retains its former ordinary normalization.

I found no missing or duplicated weight.

### 4. Remaining boundaries

**No finding**, apart from the zero-mass fold above.

- Empty folds are rejected by `crossfit.py:459–470`.
- One fold is refused for the fold-average target at `regimen.py:1583–1587`.
- Unequal folds work, including the reproduced example.
- A fold contributing zero empty-history mass still occupies its proper \(1/V\) share. The original unweighted example exercises this.
- `fold_average=True` with `folds=None` violates the plan construction invariant. The helper asserts it, and both estimate constructors require the same invariant. I found no public route producing that state.

### 5. Changed-line test coverage

| `unseen_history.py` | Assessment |
|---|---|
| 176–177 | Comment only |
| 208–210 | Ordinary normalization exercised indirectly and by existing weighted tests. Removing redundant normalization can be numerically indistinguishable. |
| 211 | Missing-fold assertion failure untested |
| 212–214 | Unequal fold sizes, unequal masses and within-fold weights distinguish the intended formula |
| 348 | The new test catches an extra observation-weight multiplication. Incorrect assignment preserving the total escapes it. |
| 465 | Reverting to `fit.obs_weights` fails the new share assertion |
| 526–528 | Omitting weights fails the mass-total assertion. Per-unit misassignment escapes it. |
| 614 | Ordinary path covered by existing hazard tests. No supported fit exercises fold-average path weighting. |

The new test also leaves the LTMLE movement and both contrast shifts unasserted. The existing shared-history test at `tests/unit/test_unseen_history_shared.py:144–150` does not use a fold-average policy.

### 6. Documentation

**No finding on the changed row.**

`docs/technical-reference/longitudinal-tmle.md:980` correctly states ownership by held-out fold and equal weighting of fold means. The surrounding formula defines observation weights, and lines 1158–1163 and 1196–1206 explain the target and fitted-policy construction. Lines 1006–1024 qualify the interpretation of the share.

The positive-mass condition is implicit in the definition of a weighted mean. It should be made explicit alongside the boundary fix.

## What I could not check

I did not run a test suite, simulation study or the excluded canonical tests. I checked clusters, replicate refits, censoring, restricted means, working models, hazard paths and repeated-split composition by source inspection and hand calculation. The executable checks covered the two prediction-perturbation fixtures, both types of SDR contrast, individual masses, the zero-mass fold and the mass-permutation counterexample.

I did not independently review X362.

## Commands and tools used

One persistent Bash shell through `exec_command` and `write_stdin`. The full command-by-command transcript, including the Python scripts and exact search expressions, is preserved inside the clone at `/dev/shm/tmle/.git/review-commands.txt`.

- `bash --noprofile --norc -i`
- `git clone --filter=blob:none --no-checkout https://github.com/esbraun/cleverly-tmle.git /dev/shm/tmle`
- `cd /dev/shm/tmle`
- `git sparse-checkout set --no-cone '/*' '!/tests/canonical/*'`
- `git checkout --detach f8848395875a7e1fcb0f2703288898a7709c9222`
- `git clone --filter=blob:none https://github.com/esbraun/cleverly-beta-plans.git /dev/shm/plans`
- `git rev-parse HEAD`
- `git diff acdc47f2e625561489a2fb46cae3d5ccefc49d6c HEAD -- src/cleverly/longitudinal/unseen_history.py tests/unit/test_unseen_history_share.py`
- `export`, shell variable assignments, `cd`, `which`, `df -h`
- `grep`, `rg`, `sed`, `head`, `tail`, `nl`, `cut`, `cat` for source inspection and temporary scripts
- `python -V`, `python -c` for dependency and import checks
- `timeout 40 python -m pip install --no-cache-dir --disable-pip-version-check --only-binary=:all: --target .deps narwhals pytest cloudpickle -q`
- `timeout 35 python .probe.py`
- `timeout 35 python .more.py`
- `timeout 30 python .edge.py` twice, correcting the zero-probability randomizer between runs
- `sed -i` on the temporary probe only
- `rm -r .deps .probe.py .more.py .edge.py`
- `git status --short`
- `history`, `history -w`, `tail -1` for the command transcript

Nothing was pushed. All temporary dependencies and scripts were removed from the working tree.

# Part 2: the plan passage

# Verdict — Correct weighting rule, incomplete specification and numerical evidence

**0 blockers · 1 major · 2 minor**

Commits reviewed

- `cleverly-tmle` — `f8848395875a7e1fcb0f2703288898a7709c9222`
- `cleverly-beta-plans` — `81103bc4669fdf47d5984288260fce2730c045d9`, X355 revision 11

## Findings

### Major — Section 18 omits the inputs needed to reproduce its numbers

The fold sizes and late-start probabilities alone do not determine either number. They also require the weighted proportion untreated at the first visit in each fold, and the fold weight totals for the old calculation.

With equal observation weights and untreated counts of 307, 150 and 143, I obtain

\[
U_{\mathrm{new}}
=\frac{0+.3(150/300)+.6(143/300)}3
=.145333,
\]

\[
U_{\mathrm{old}}
=\frac{.3(150)+.6(143)}{1200}
=.109.
\]

These reproduce the passage. With exactly half untreated in each fold, the answers would instead be .150 and .1125.

There is also a discrepancy with the pinned implementation's test, `tests/unit/test_unseen_history_share.py:676–723`. It uses late-start probabilities **.1, .3, .6** and unequal observation weights. Reconstructing its inputs gives .161907 and .160902. The test asserts agreement with the refitted move for SDR only.

**Confidence:** High.  
**Smallest fix:** Give the untreated counts and equal-weight assumption for the original example. Distinguish that example from the current test and specify which estimator produced the reported move.

### Minor — Section 2.2 omits the positive-fold-mass condition

The formula requires \(M_v=\sum_{i\in v}\omega_i>0\) for every fold.

For two folds with weights \((1,1)\) and \((0,0)\), the second fold's weights are \(0/0\). The fold estimate itself is undefined. Globally positive weight does not suffice.

`unseen_history.py:202–214` divides by the fold masses directly. The estimate constructors likewise require a defined weighted mean in each fold.

**Confidence:** High.  
**Smallest fix:** State that every evaluation fold must have positive total observation weight.

### Minor — Section 2.2 overstates the scope of “every sum below”

The working-model coefficient formulas are outside the supported fold-average target.

`_coefficient_shifts` uses `fit.obs_weights` for both ordinary and signed loading sums. For equal observation weights and folds of 600, 300 and 300, these weights are 1 throughout, whereas the fold-average weights would be \(2/3,4/3,4/3\).

This creates no incorrect supported result. `estimator.py:12273–12295` explicitly refuses `msm=` with the fold-average target.

**Confidence:** High.  
**Smallest fix:** Say “in every applicable unit-level sum for that target” and exclude working-model fits explicitly.

## What I found sound

### 1. Derivation and normalization — no finding

Write \(z_i\) for the unit contribution to the estimate. Then

\[
\hat\psi
=\frac1V\sum_v\frac{\sum_{i\in v}\omega_i z_i}{M_v}
=\frac1n\sum_i
\underbrace{\frac{n\omega_i}{VM_{v(i)}}}_{w_i}z_i.
\]

Consequently, if an empty-history prediction error of size \(\Delta\) changes the unit contribution by \(u_i\Delta\), its aggregate effect is \(U\Delta\).

Each fold contributes \(n/V\) to the sum of weights. Thus

\[
\frac1n\sum_iw_i
=\frac1V\sum_v\frac{M_v}{M_v}=1.
\]

This holds for every positive integer \(V\) and every admissible weighting with positive fold masses.

Both `sequential.py:5443–5496` and `sdr.py:934–978` implement that fold-average estimate.

The aggregation identity is exact. Agreement between \(U\) and the actual movement of a refitted estimator remains subject to the regression and weighting qualifications already stated in section 2.2.

### 2. Audit of the subsequent sums

| Form | Mathematical and implementation assessment |
|---|---|
| Ordinary \(U\) | **No finding.** `_weight_visits` obtains `_mean_weights` and `_cell_means` applies them before dividing by \(n\). |
| Hazard paths | **No finding.** `_path_visits` uses `_mean_weights` for the overall and individual-history contributions. The hazard estimator separately refuses fitted policies and tuned caps. |
| Tilt, raw and bounded | **No finding.** Both signed endpoints receive the same outer unit weights before absolute values and the maximum. The inner treatment-level sums defining \(D_i,q_{ia},r_i\) stay unchanged. Fitted-treatment tilts are outside the supported fitted-policy combination. |
| Working model, ordinary | Scope finding above. The code uses ordinary observation weights. |
| Working model, signed | Same scope finding. The two loading signs use ordinary observation weights. |
| Contrast, ratio and restricted mean | **No finding.** Each component carries its own weighted \(U_c\). The outer sum \(\sum_c|\lambda_c|b_c\) needs no additional fold weighting. |
| Shared last visit | **No finding.** `_weight_visits` stores weighted level contributions. `_last_visit` divides them by \(n\). The inference code multiplies each component's mass by its own gradient and computes the shared-error saving. |
| Outcome SD and cutoff | **No finding.** The continuous-outcome SD retains its observation-weight definition. Neither the cutoff nor its standard-error comparison gets another fold-weight multiplier. |

In particular, a contrast can compare a fold-average target with an ordinary target. Its two components must retain their respective weights, as the implementation does.

### 3. Other targets — no finding

`_mean_weights` branches on `plan.fold_average`. Otherwise it returns `weights / weights.mean()`.

The distinction is by target, including fold-average tuned policies. A population-target tuned policy retains ordinary weights even when it has fold-specific nuisance fits.

### 4. Equal folds and unchanged rule — no finding

The two weight formulas coincide whenever every fold has the same total observation weight. Equal sizes and equal observation weights are sufficient.

The cutoff, definition of empty histories, accumulation over visits, tilt treatment and shared-error calculation remain unchanged. Changing the weights can, of course, change whether a particular interval crosses the cutoff.

### 5. Remaining boundary cases

| Case | Assessment |
|---|---|
| One fold | **No finding.** Algebraically the formula reduces to ordinary weights. The fitted-policy target refuses one fold in `regimen.py:1525–1529,1583–1587`. |
| Clusters | **No finding.** Clusters stay together in folds. The averaging remains over observation-weighted units within folds, with clustering handled in inference. Cluster imbalance can make fold masses substantially unequal. |
| Repeated splits | **No finding.** `estimator.py:9348–9363` refuses `repeats > 1` for this split-dependent target. |
| Individual zero weights | **No finding** provided each fold retains positive mass. Such rows contribute zero and do not establish history support. |

## What I could not check

I did not run the estimator or independently reproduce the actual refitted movement of .145. The arithmetic establishes the missing mass for the reconstructed example. The pinned test uses different inputs. I did not inspect any other file under `rows/X355`.

## Commands and tools used

One persistent Bash shell, Git, `grep`, `sed`, `head`, `tail`, Python and NumPy. No pushes.

```bash
git clone --filter=blob:none --no-checkout \
  https://github.com/esbraun/cleverly-tmle.git /dev/shm/tmle2
cd /dev/shm/tmle2
git sparse-checkout set --no-cone '/*' '!/tests/canonical/*'
git checkout --detach f8848395875a7e1fcb0f2703288898a7709c9222

git clone --filter=blob:none \
  https://github.com/esbraun/cleverly-beta-plans.git /dev/shm/plans2
cd /dev/shm/plans2
git checkout --detach 81103bc4669fdf47d5984288260fce2730c045d9
git rev-parse HEAD

sed -n '70,237p;576,$p' rows/X355/plan.md
```

Used `grep`, `git grep` and `sed` to trace the estimate constructors, weighting functions, inference calculations, target restrictions and the implementation's unit-test inputs. Short Python calculations checked the normalization, alternative untreated proportions and both numerical examples.
