# X382: independent reading of the test repair

**Verdict — ef26b490 may stand as it is.**

0 blockers · 0 major · 1 minor

### 1. Failure checks — no finding

Both committed tests passed. Each mutation below ran separately in memory.

| Change | Failing line | Result |
|---|---|---|
| Remove the argument and forwarding | `src/cleverly/longitudinal/sequential.py:5903` · `fluctuation = _fluctuate_node(` | Dispatch rejected unexpected `obs_weights`. |
| Remove only forwarding | `tests/studies/deep_ltmle_stack_screen.py:762` · `solve = original(` | The original raised TypeError for missing keyword-only `obs_weights`. |
| Pass ones at `sequential.py:6906` | `tests/unit/test_positive_weight_nodes.py:603` · `assert constant.n_iter == 0 and constant.epsilon == 0.0` | One iteration, with a separation warning. |
| Remove the fold restriction at `sequential.py:6905` | `tests/unit/test_positive_weight_nodes.py:603` · same assertion | One iteration. |

Both TypeErrors occurred during the patched fit at `tests/unit/test_deep_ltmle_stack_screen.py:166`, before equality at line 167. They directly reproduce the interface failures. Both fold mutations reached the intended assertion.

### 2. Forwarding — no finding within the study’s scope

- `tests/studies/deep_ltmle_stack_screen.py:704–739` matches `src/cleverly/longitudinal/sequential.py:4772–4792` in names, order, parameter kinds and defaults. Four positional inputs precede required keyword-only `obs_weights, label, time, floor, max_iter, tol`. Arms, probes, stop context and both bounds default to `None`, stopping to `relative`, search to `True` and iterate to `last`. The screen refuses arms, probes, bounds, other stopping rules and other iterates. Stop context and search have no effect on the supported solve.
- `sequential.py:5056,5903,6825,6901` respectively preserve weights through rescaling, pass data weights for ordinary and pooled fits, and restrict the fitted mask by fold while retaining full weights. `src/cleverly/longitudinal/frequency.py:87,605` uses a separately imported reference and sliced counts. Direct test callers also supply the keyword.
- `deep_ltmle_stack_screen.py:580–611,633–638,756–795` builds edges from fitted rows with positive loss weight, merges empty or inadequate bins, then passes full loss and observation weights with `fitted_on & rows`. The original applies positivity at `sequential.py:4910`. No positive mass leaves one bin. In a three-row all-zero-weight probe, both paths took one step and returned the floor. One bin returns the original solve. Multiple bins stitch observed and arm predictions, concatenate coefficients, scores and names, combine convergence, sum iterations, clear the trace and count solves. The patch restores the original in `finally`.
- The separate linear solve at `deep_ltmle_stack_screen.py:655,745` still checks all fitted rows. With outcomes `[0,0,1]`, zero initial values and weights `[1,1,0]`, it warned and took one step where the original took none. Line 699 specifies unit observation weights, so this difference is outside the study design.
- Other compatible patches are in `tests/studies/long_horizon_mutations.py:44` and, under `tests/unit/`, `test_bootstrap_fast_path.py:560`, `test_longitudinal_mtp_targeting.py:293`, `test_longitudinal_truncation_refit.py:815` and `test_pooled_longitudinal_policy_targeting.py:156`. They accept extra keywords. `test_positive_weight_nodes.py:349` accepts the extra positional argument to `src/cleverly/riesz/longitudinal.py:495`. No other patches of the bounded or ruled helpers surfaced.

### 3. Independent expectations

**Minor** — `tests/unit/test_deep_ltmle_stack_screen.py:163–169` sets all weights to one and compares only the two fits’ ψ values. Ignoring observation weights in both paths at `sequential.py:4910` still passed. This checks interface compatibility and one-bin agreement. To detect incorrect weight values, add a one-bin case with a zero-weight discordant outcome and assert unchanged predictions and zero iterations.

**Fold test — no finding.** At `tests/unit/test_positive_weight_nodes.py:574–606`, the first fold’s positive rows are both zero and already fitted exactly. The other fold has two ones in three equally weighted observations with a common starting prediction. Its intercept solve must move to 2/3. Both expectations follow from the data.

### 4. Fragility and tiers — no finding

`test_positive_weight_nodes.py:41–63,603–606` uses seeded data, fixed parametric fits and a separate deterministic fold example. Exact zero identifies the shortcut. The moving fold requires only a positive iteration count and uses `atol=1e-8` with default relative tolerance for 2/3. Exact one-bin equality compares identical operations in the same environment. The new test bypasses the Torch fixture at `test_deep_ltmle_stack_screen.py:29`.

The screen module checks study controls in `once`. Positive-weight behavior runs in `every` by default. Both fit `tests/tiers.py:79,149,628–636` and `docs/development/testing-strategy.md:140–154,183–199`.

### Limits

Verified the checkout import, Python 3.13.7 and NumPy 2.5.5. Other versions, Torch replay and absent study artifacts were unverified. The worktree was clean at the end. Git warned that it could not read the global ignore file.

### Commands and tools

PowerShell via `functions.exec`, `exec_command`, `write_stdin` and `functions.wait`. Repeated setup is shown once. Commands are grouped by purpose. Inline input is summarized below.

```powershell
git -C tmle status --short
git -C tmle show ef26b490 --format="%H %P"
git -C tmle show 78b12e52 --format= --stat
Get-ChildItem scratch -Name
$env:PYTHONDONTWRITEBYTECODE='1'
$env:PYTHONPATH="$(Resolve-Path tmle/src);$(Resolve-Path tmle)"
$env:OMP_NUM_THREADS=$env:MKL_NUM_THREADS=$env:OPENBLAS_NUM_THREADS=$env:NUMEXPR_NUM_THREADS=$env:BLIS_NUM_THREADS='1'
$env:TMP=$env:TEMP=(Resolve-Path tmp).Path
Set-Location tmle
../env/Scripts/python.exe -c "import cleverly,pathlib; print(cleverly.__file__); assert pathlib.Path(cleverly.__file__).resolve()==pathlib.Path('src/cleverly/__init__.py').resolve()"
../env/Scripts/python.exe -m pytest -q -p no:cacheprovider --basetemp=../tmp/rev382base tests/unit/test_deep_ltmle_stack_screen.py::test_one_bin_is_the_shipped_fluctuation tests/unit/test_positive_weight_nodes.py::test_each_fold_solve_reads_its_own_positive_rows
git diff 78b12e52^ 78b12e52 -U1 -- src
rg -n "_fluctuate_node|_fold_fluctuations" tests src
Get-Content tests/studies/deep_ltmle_stack_screen.py | Select-Object -Skip 675 -First 146
rg -n -A17 "^def _fluctuate_node\(| = _fluctuate_node\(" src/cleverly/longitudinal/sequential.py src/cleverly/longitudinal/frequency.py
rg -n -A60 "^def node_basis" tests/studies/deep_ltmle_stack_screen.py
Get-Content tests/unit/test_deep_ltmle_stack_screen.py -TotalCount 32
rg -n -A22 "^def _sample|^def _est" tests/unit/test_positive_weight_nodes.py
rg -n "addopts|pytest|sessionstart|autouse" pyproject.toml tests/conftest.py
rg -n "^#|unit/|studies/" docs/development/testing-strategy.md
rg -n -A45 "^def bin_edges" tests/studies/deep_ltmle_stack_screen.py
rg -n "rows = fitted_on|weights = data.weights|def constant_target" src/cleverly/longitudinal/sequential.py
Get-Process python* | Select-Object Id,CPU,WS,StartTime
git grep -n -E '_constant_node\b|_fluctuate_node(_ruled|_bounded)?\b' ef26b490 -- tests src | Select-String -NotMatch 'sequential.py|_fluctuate_node\('
Get-Content docs/development/testing-strategy.md | Select-Object -Skip 139 -First 65
rg -n 'deep_ltmle_stack_screen|test_positive_weight_nodes' tests -g '*tier*'
rg -n -A6 'def (unbounded|one_fold|unweighted|reused|patched)\(' tests/unit/test_bootstrap_fast_path.py tests/unit/test_pooled_longitudinal_policy_targeting.py tests/unit/test_longitudinal_mtp_targeting.py tests/unit/test_longitudinal_truncation_refit.py tests/studies/long_horizon_mutations.py
rg -n "^ONCE|^EVERY|^STATIC|def tier_of|return .every" tests/tiers.py
Get-Content tests/studies/long_horizon_mutations.py | Select-Object -Skip 49 -First 32
Get-Content tests/unit/test_positive_weight_nodes.py | Select-Object -Skip 346 -First 9
rg -n "obs_weights|def node\(|def crafted_node" tests/unit/test_best_iterate.py tests/unit/test_step_bound.py tests/unit/test_stopping_rule_longitudinal.py
rg -n "def solve_fluctuation|positive weight|positive mass" src/cleverly -g '*fluctuat*.py'
rg -n "strata_fluctuation\(|unit observation|weights=" tests/studies/deep_ltmle_stack_screen.py
rg -n -C4 'crafted_node|_fluctuate_node\(' tests/unit/test_best_iterate.py tests/unit/test_step_bound.py
rg -n 'def solve_fluctuation' src
rg -n -A12 '^def constant_target|^def node_x|^def tier_of' src/cleverly/longitudinal/sequential.py tests/studies/deep_ltmle_stack_screen.py tests/tiers.py
rg -n 'obs_weights|_fluctuate_node\(' tests/unit/test_positive_weight_nodes.py tests/unit/test_mtp_tuned_caps.py tests/unit/test_pooled_longitudinal_targeting.py tests/unit/test_cross_fitted_longitudinal_msm.py
rg -n 'positive|zero weight|no rows|empty|fitted_on' src/cleverly/fluctuation/iterative.py
rg -n -A6 'step_search: bool = True,|if bound is not None:' src/cleverly/longitudinal/sequential.py | Select-String '^4789|^479|^485|^486'
rg -n -A9 'stop=node_stop_context|iterate=iterate,' src/cleverly/longitudinal/sequential.py | Select-String '^592|^684|^691|^692'
rg -n '^(import|from) |torch|pytestmark' tests/studies/deep_ltmle_stack_screen.py tests/unit/test_deep_ltmle_stack_screen.py | Select-Object -First 55
git status --short
Get-Content tests/tiers.py | Select-Object -Skip 71 -First 15
Get-Content tests/tiers.py | Select-Object -Skip 461 -First 12
Get-Content src/cleverly/longitudinal/sequential.py | Select-Object -Skip 4875 -First 30
rg -n "def test_|def test_one_bin|assert \[e.psi|allclose\(solved" tests/unit/test_deep_ltmle_stack_screen.py tests/unit/test_positive_weight_nodes.py | Select-Object -Last 36
rg -n "def _kish|KISH_MIN =|def _root_exists" tests/studies/deep_ltmle_stack_screen.py src/cleverly/longitudinal/sequential.py
@' … '@ | ../env/Scripts/python.exe -u -
Set-Location ..
[IO.File]::WriteAllText((Join-Path $PWD 'scratch/report.md'), $report, [Text.UTF8Encoding]::new($false))
[IO.File]::ReadAllText((Join-Path $PWD 'scratch/report.md')).Contains("`r")
git -C tmle status --short
```

The three Python stdin runs used these inputs.

1. An initial mutation loop had undefined test selectors and collected nothing.
2. The corrected loop used `inspect.getsourcelines`, `inspect.unwrap`, `compile` and `exec` to replace each function in memory and restore it in `finally`. It ran `pytest.main(['-q','--tb=short','-p','no:cacheprovider','--basetemp=../tmp/rev382fix'+name,test])` for `signature`, `forward`, `allobs`, `allfolds` and `shared`, using the corresponding baseline test above. The first attempt used prefix `rev382`.
3. A direct probe compared `inspect.signature` and restoration for the original, one bin, three requested bins and linear mode. It used the two three-row examples above, all rows fitted, floor limits 0.001 and 0.999, 100 iterations and tolerance 1e-9.