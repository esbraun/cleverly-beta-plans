# X337 independent review, repeat: the patch on the merge

**Verdict — changes required.** Verified HEAD `e623d3207b0febd20827fc0c360e1ed7cc5f75ea` against base `a40e3fc13ccbe1413b518f5770272612e4a134d0`.

**3 blockers · 3 major · 1 minor**

## Findings

### 1. Blocker — the certificate still accepts separation

`src/cleverly/fluctuation/_score.py:211–212,316–325`

Take 1,000 equally weighted rows, two columns initially all ones, and add `1e-12` to the last entry of column two. Set `y=.5`, `start=.45` except on the last row, where `y=0`, `start=1e-7`.

- `_span` returned dimension 1.
- `certified_root` returned `True`.
- Subtracting column one from column two isolates the last row. Its score requires a fitted probability of exactly zero.

The two rank decisions can agree because both discard the separating direction. The fallback also uses that truncated span. An invertible recoding exposing the difference restores the separation.

**Confidence high.** Preserve small independent directions through a rank-revealing solve on the design and check the certificate against those directions. Treat unresolved numerical rank as uncertified.

### 2. Blocker — the new guard can reject an equation with a finite solution

`src/cleverly/fluctuation/_score.py:211,364,394–397`

Use an intercept and second column `(1, 1+1e-8, 2)`, outcomes `(.5,.5,0)`, weights `(1,1,1e-16)` and starts `(.45,.45,1e-7)`.

The old certificate returned `True`. The new `finite_root` returned `False`, with separation mask `(False,False,True)`. Appending a duplicate intercept produced the same incorrect refusal.

The first two rows have interior outcomes and are linearly independent. No nonzero direction can leave both fixed. More explicitly, a strictly interior solution to the score equations is obtained by choosing \(p_3=.5\), \(p_2=.5-5\times10^{-9}\), and \(p_1=.5+5\times10^{-9}-5\times10^{-17}\).

The fallback computes the null space through a Gram matrix with a relative eigenvalue cutoff of `1e-12`. It discards the distinction between the two interior rows. The new guard makes this fallback consequential.

**Confidence high.** Compute the interior-row null space directly by SVD with a consistent rank rule. Add this example with and without the duplicate column.

### 3. Blocker — the reference level can still change an interval by several SEs

`src/cleverly/estimators/_outcome_floor.py:264–273`

I fitted a saturated arm-by-factor MSM with 21 levels, each containing 200 rows. Using NumPy seed 6, generate standard normal \(W\), treatment with probability \(\operatorname{expit}(.9W)\), and outcomes with conditional mean \(\exp(.5W)\) multiplied by `.0005` on level zero and by one elsewhere, times independent Gamma(4, .25) noise. Supply the true outcome learner, propensity `.5`, bounds `(0,5000)` and no cross-fitting.

| Reference | Lower floor | Estimated control mean at level zero |
|---|---:|---:|
| Level zero | 3.26135e-7 | .000488993 |
| Level one | 1.37374e-9 | .000612179 |

Both fits converged. The difference is **3.55 times** the first fit's plugin SE of `.0000346819`. Its ordinary 95% Wald interval ends around `.0005570`, below the recoded estimate.

With six rows at level zero, the same recoding changed `few_events` from false to true. The first fit reported 52.75 minimum effective events, the second 1.15. An additional binary example missed a cell with two events and reported a minimum of 37.

The 20-cell cutoff is documented, but the resulting gap remains consequential for the plan's per-reported-mean requirement. A 5-by-5 crossing also loses the joint reference cell. Zero-weight rows can push an otherwise eligible design across the cutoff because the cells are counted before filtering weights.

**Confidence high.** Identify actual reported factor and interaction cells independently of the global Cartesian cell cap, using scored positive-weight rows. Where that cannot be established, qualify the inference and support claim.

### 4. Major — the ordinary one-step solver still emits a false warning

`src/cleverly/fluctuation/one_step.py:147–164,213–223`

Use the new `separated_law()` fixture with `free=False`, `warn=True`, `tol=1e-5` and `OutcomeFloor(1e-8,.9995)`.

The solver correctly recorded `separation_suspected` and 24 separated rows. Its warning said:

> one-step targeting stopped after 61 step(s) with a relative score of 7.04e-06 > 1e-05. Try a smaller step_size, or check res.diagnostics.support() for a positivity violation.

The displayed inequality is false. This branch bypasses both modified one-step functions.

**Confidence high.** Give this branch the same separation-first warning dispatch as the ruled and free-basis branches.

### 5. Major — the warning's separated-row count can be wrong

`src/cleverly/fluctuation/_score.py:312,368,382–389,838–844`

Use an intercept, second column `(0,1e-8,1)`, outcomes `(.5,0,0)` and unit weights.

The direction `(0,-1)` drives both endpoint rows toward zero while fixing the interior row. `separated_rows` returned `(False,False,True)`. The warning therefore reports one fitted value when two run to the boundary.

The fixed `1e-6` movement threshold misses the second row. Separately, an unsuccessful linear program marks every boundary row as separated, although the search established no such count.

**Confidence high.** Verify individual candidate rows with appropriately scaled feasibility checks. Distinguish unresolved searches from established separation in the warning.

### 6. Major — changing reference can change the floor even below 20 cells

`src/cleverly/estimators/_outcome_floor.py:266–273`; `docs/technical-reference/point-treatment-tmle.md:1454`

Take three groups of 100 rows each, unit weights, outcomes `.0001`, `.0001`, `.5` respectively, and initial predictions zero. Use ordinary omitted-level indicators.

| Omitted level | Lower floor |
|---|---:|
| First low level | 1.33458744e-6 |
| High level | 2.17147241e-6 |

All three joint cells are present in both codings. The marginal masks also include complements of indicators. Only the first coding constructs the union of the two low levels, whose rate is smaller than either individual rate.

The documentation's statement that the combinations survive recoding is true. Its account of the remaining ways the limit can change is incomplete. The changed group test, with only one low level, does not exercise this case.

**Confidence high.** For a recognized indicator block, use its actual levels without arbitrary indicator complements. Otherwise document this additional source of coding dependence and test it.

### 7. Minor — the warning tests accept incorrect messages

`tests/unit/test_projection_basis.py:188–205`; `tests/unit/test_outcome_floor.py:260–268`; `tests/unit/test_outcome_floor_groups.py:142–189`

The solver test checks a warning category and the absence of `"relative score"`. It checks the separated-row count on the returned object, not in the warning. A message claiming the wrong count, omitting separation, or retaining the ruled solver's old stopping-rule explanation can pass.

The new tests also leave these changed paths or conditions unprotected:

- `one_step.py:353–357` — ruled non-free one-step.
- `_score.py:211,322–325` — numerical distinctions between repeated and nearly repeated columns.
- `_outcome_floor.py:260–273` — the 20/21 boundary, noisy columns, multiple factors and redundant marginal masks.

**Confidence high.** Assert the affirmative warning text and count separately for each dispatch path. Add the counterexamples above.

## Checked and sound

- **Rare and late levels — no finding.** A singleton omitted reference appearing after 1,002 rows was recovered. The prefix check only rejects columns already exceeding the threshold. Adding a continuous column preserved the group. A discrete interaction within the cap was recovered.
- **Rounding — no additional finding.** Exact equality governs the masks. Adding distinct `1e-14` increments to both dummy columns erased the discrete groups, consistent with the implemented distinct-value rule. This is a practical limitation of that rule.
- **Small-cell stability — no finding of lost inference in the examples tried.** In an additive two-factor MSM with cell sizes `(200,200,200,1)` per arm, an exactly predicted singleton lowered the floor from `.0005` to `1e-12`. Both fits converged. The intercept changed by less than `4e-15`; its plugin SE changed from `.00897413` to `.00898520`, about **0.12%**. The added cells can change a sound fit's reported uncertainty.
- **Intended three-level repair — no finding.** With the continuous-outcome example above reduced to three equal levels, the old masks gave `.0004600743` and the new masks `.0005750580`. The two new reference codings agreed within `8e-15`.
- **Ordinary repeated columns — no finding.** The fast path retains redundant designs. The `lstsq` and `_span` cutoffs intentionally operate on different matrices and do not imply equivalent numerical ranks.
- **Extraction of `_span` — no finding.** The normalization, SVD and cutoff in `separated_rows` are unchanged. Zero rows and nonpositive-weight rows are removed before the search, and zero columns before the general SVD. The disjoint-column shortcut remains intact.
- **Mutation checks — no finding for complete removal of a or b.** Removing joint masks loses the omitted level. Disabling `whole` in memory made all four tested solvers incorrectly converge at shifts 10 and 1,000. The new tests catch those regressions. Removing all warning changes would also fail the relative-score cases.
- **Warning consumers — no finding in the searched paths.** The iterative branches retain `Inspect res.fluctuations[group].failure`. The old pinned warning in `tests/unit/test_stopping_rule.py:355–387` uses a fixed floor, which bypasses the new check. I found no production status or failure-code decision parsing the replaced text.
- **Documentation — no additional finding.** The stated cell cap and possibility of a change exceeding one SE are supported. The intercept interpretation requires the applicable reference-cell coding.

## Limits

I did not establish an actual false public `supported` label. The MSM examples were independently classified `experimental` because of their configurations. I demonstrated the missed few-events gate and the interval displacement separately.

I did not estimate repeated-sample bias or coverage, run a study or test suite, or exhaustively check every downstream caller. All numerical checks were short, individual scripts. Dependencies needed for those scripts were installed only inside the TMLE clone. Nothing was pushed.

## Commands and tools used

One interactive `bash --norc` shell, opened through `exec_command` and reused through `write_stdin`. No app, connector or `gh`.

Setup and verification:

```bash
unset HISTFILE
export GIT_PAGER=cat PYTHONDONTWRITEBYTECODE=1
git clone --filter=blob:none --no-checkout https://github.com/esbraun/cleverly-tmle.git /dev/shm/tmle
cd /dev/shm/tmle && git sparse-checkout set --no-cone '/*' '!/tests/canonical/*' && git checkout --detach e623d3207b0febd20827fc0c360e1ed7cc5f75ea
git clone --filter=blob:none https://github.com/esbraun/cleverly-beta-plans.git /dev/shm/plans
pwd
git rev-parse HEAD
git diff --stat a40e3fc13ccbe1413b518f5770272612e4a134d0 HEAD
grep -n '^#' /dev/shm/plans/rows/X337/plan.md
git rev-parse HEAD
git diff a40e3fc13ccbe1413b518f5770272612e4a134d0 HEAD
sed -n '29,81p' /dev/shm/plans/rows/X337/plan.md
sed -n '82,114p' /dev/shm/plans/rows/X337/plan.md | cut -c1-120
```

Environment and dependencies:

```bash
export PYTHONPATH=src OPENBLAS_NUM_THREADS=1
python -c 'import cleverly,numpy,scipy'
python -c 'import numpy,scipy,pandas'
grep -A20 '^dependencies' pyproject.toml
python -c 'import numpy,scipy,pandas'
python -c 'import sklearn,cloudpickle'
mkdir .tmp
export TMPDIR=$PWD/.tmp PYTHONPATH=src:$PWD/.tmp
python -m pip install -q --disable-pip-version-check --no-cache-dir --no-deps -t .tmp narwhals
python -c 'import cleverly'
python -m pip install -q --disable-pip-version-check --no-cache-dir --no-deps -t .tmp cloudpickle
python -c 'import cleverly'
python -m pip install -q --disable-pip-version-check --no-cache-dir -t .tmp pytest
```

Source and test inspection:

```bash
f=src/cleverly/fluctuation
o=src/cleverly/estimators/_outcome_floor.py
nl -ba $f/_score.py | sed -n '190,302p;344,420p'
grep -nE 'separation|Inspect|rooted|failure=' $f/{one_step,iterative}.py
grep -nE 'level|constant|weight' $o
sed -n '143,173p;213,230p' $f/one_step.py
sed -n '1585,1605p' $f/iterative.py
sed -n '184,204p' $o
grep -nE 'few|event|group' src/cleverly/utils/bounds.py
git grep -nE 'did not drive the relative|epsilon ran away|Inspect res.fluctuations|Try a smaller step_size' -- src tests/unit | head -40
sed -n '230,241p;285,324p' src/cleverly/utils/bounds.py
sed -n '115,141p' $f/one_step.py
grep -nE 'separ|root' $f/_stacked.py
sed -n '12,65p' tests/unit/test_outcome_floor_groups.py
sed -n '25,85p' tests/unit/test_outcome_floor_fits.py
sed -n '65,140p' tests/unit/test_projection_basis.py
sed -n '850,890p' $f/_score.py
git grep -n 'few_events' -- src/cleverly/estimators | head -15
git grep -n 'few_events' -- src/cleverly | grep -E 'status|support|diagnos|result' | head -20
sed -n '350,382p;482,505p' $f/one_step.py
sed -n '5150,5195p' src/cleverly/_support.py
git grep -n 'def .*support' -- src/cleverly/estimators/result*.py | head
sed -n '1168,1187p' tests/unit/test_step_bound.py
sed -n '375,393p' tests/unit/test_stopping_rule.py
sed -n '350,376p' tests/unit/test_stopping_rule.py
git grep -n 'def .*support' -- src/cleverly | grep -E 'diagnost|result|point' | head -15
git grep -n 'floor_reason(' -- src/cleverly | head -20
sed -n '1527,1548p' src/cleverly/estimators/tmle.py
grep -n 'def _effective_residuals' -A20 src/cleverly/utils/bounds.py
```

Inline `python - <<'PY'` commands, listed by their script bodies' purpose, in execution order:

1. Three-row rank, separation and one-step warning checks. Initial import failed because `pytest` was absent.
2. Repeated the same script after installing the dependency.
3. Seed-6 continuous MSM fits for `(levels, reference rows)` equal to `(3,200)`, `(21,200)`, `(21,6)` and `(3,6)`, each with two reference codings.
4. Old marginal masks versus new groups on the three-level fits, and public support inspection on the six-row and 21-level examples.
5. Binary 21-level MSM with 1,000 reference rows and two reference codings.
6. Thousand-row near-duplicate certificate, separated-row counts, four warning paths, non-free one-step, late singleton, continuous and noisy columns, interaction masks and reference-dependent floor calculations.
7. In-memory removal of `and whole` using `inspect.getsource` and `exec`, the four solvers at three shifts, duplicate-column refusal, 20/25-cell crossings and exactly predicted singleton.
8. Additive two-factor MSM with a singleton, comparing marginal-only masks against joint cells.

The scripts used Python, NumPy, pandas, SciPy, the checked-out library and its fixture helpers. No test runner was invoked.
