# X334 independent reading of the patch on the d1 repairs

This reading ran without the installed library. The section at the end adds a check with the library.

## Verdict — Do not apply this patch as written

**Blockers 0 · Major 3 · Minor 0**

Both requested commits were verified. The four-file patch applied cleanly to a copy.

## 1. Recursive `smooth_contrast` — two major findings

**Major 1 — The inner call can evaluate a different contrast.**  
`inference/results.py:1331–1343,1465–1472`

It preserves the selected inputs, `n`, cluster codes, confidence level, gradient callable and `own_target`. It omits `scale`, `support_kind`, `reference_of` and `name`.

I reproduced a false loss reason with `scale="level"`. The plain estimate adds nothing, but the recursive call defaults to `"difference"` and finds a supplement. A longitudinal example also acquired a false flag.

**Major 2 — The inner call executes user callbacks again.**  
`inference/results.py:1205–1212,1236,1333–1342`

A supplied gradient called three times before the patch was called again afterward. I reproduced a warning and exception on that fourth call. Stateful callbacks can change shared state or return different derivatives. I found no independent mutation of the input estimates.

| Case | Observed behavior |
|---|---|
| Same mean twice | No dropped-variance reason |
| Constant, distinct means | No dropped-variance reason |
| Sum | No dropped-variance reason |
| Nonlinear function locally matching the difference | Receives the reason |
| Constant zero with coincident means and curves but different policy records | Receives the reason |

The last two follow the existing value-and-curve recognition rule in `inference/influence.py:4933–4944`.

## 2. Loss reasons and labels — major

**Major 3 — Even split counts can change the label without authorization.**  
`inference/results.py:1799–1801`, `inference/influence.py:6219–6223`, `plan.md:437`

I reproduced this with two splits.

| Split factors | Plain median | Transformed median |
|---|---|---|
| 1.4 and 1.2 | supported | experimental |

The plain rule compares the median factor against 1.3 with tolerance. The patch counts flagged splits instead. Exactly half can satisfy the second rule while failing the first.

The false reason on a contrast that loses nothing is separately covered by Major 1.

## 3. `median_derived` — no finding

`inference/results.py:1761–1799`

`total` counts the supplied draws. Both callback forms append one result per successful draw, and `unmapped` retains those results before transformation. Failures abort the operation.

The transformed contrast callers supply untransformed results at `estimators/base.py:1331–1352`, `longitudinal/estimator.py:3015–3036` and `longitudinal/structural.py:5083–5102`. Other callers can supply different functionals. The new test is gated by `transform`.

The counting rule itself remains Major 3.

## 4. `support._ordinary` — no finding

`estimators/base.py:1383–1394`, `_support.py:280–288`, `inference/influence.py:2887–2904`

`Support` defines `_ordinary`. Rebuilding the point qualification from it preserves the ordinary restrictions, and estimate construction reapplies the inherited reason once. The bootstrap branch remains unchanged.

## 5. Regression tests — no finding

Direct execution of the changed test bodies produced these results.

| Test location | Original source | Patched source |
|---|---|---|
| `test_hidden_flag.py:325` | Fail | Pass |
| `test_hidden_flag.py:384–386`, one flag | Pass | Pass |
| Same, two or three flags | Fail | Pass |
| `test_hidden_variance_refits.py:185`, two of three | Fail | Pass |
| Same, remaining cases | Pass | Pass |
| `test_hidden_variance_refits.py:206`, one and three repeats | Fail | Pass |

The controls appropriately pass before the patch. The tests omit even split counts and explicit level-scale contrasts.

## 6. Other changes — no finding

Twelve before-and-after comparisons matched for the estimate, variance, added variance, standard error, confidence interval, p-value and influence curve. `git diff --check` passed.

## Verification limits

The environment lacked pytest, narwhals, standalone cloudpickle and pyarrow. Nothing was installed. I executed test bodies directly using temporary import adapters, pandas-backed frame operations and the bundled cloudpickle implementation. Standard pytest execution and the complete suite remain unverified. The numerical comparisons cover the exercised fixtures only.

## Commands and tools

One persistent Bash session through `exec_command` and `write_stdin`, orchestrated through `functions.exec`. No other tools, network sources, installations or pushes.

Complete command inventory below, grouping repeated invocations and omitting machine-specific paths.

```bash
bash --noprofile --norc
mkdir -p "$REVIEW"
cd "$REVIEW"
git clone -q --filter=blob:none --no-checkout https://github.com/esbraun/cleverly-tmle tmle
git -C tmle sparse-checkout set --no-cone '/*' '!/tests/canonical/'
git -C tmle checkout -q d88a7dde654df05f66244f529d03d03d99fb5956
git clone -q --filter=blob:none --no-checkout https://github.com/esbraun/cleverly-beta-plans plans
git -C plans sparse-checkout set --no-cone '/rows/X334/'
git -C plans checkout -q b107ae798125db210f650454f84b510ecc0e442c
pwd
ls
git -C tmle rev-parse HEAD
git -C plans rev-parse HEAD
df -h .
du -sh tmle plans
cp -a tmle copy
cd copy
git apply "$PATCH"
git diff --stat
cat "$PATCH"
ls "$P"
ls "$P/evidence-review"
which python pytest rg
q
export GIT_PAGER=cat PYTHONDONTWRITEBYTECODE=1 TMPDIR=$PWD
git diff
git diff --check
git status --short -uno
PYTHONPATH=src python -m pytest -q $T
PYTHONPATH=src python -c 'import cleverly'
python -c 'import numpy,scipy,pandas,sklearn'
python3 -m pytest --version
find "$OPT" "$USR" -type d \( -name pytest -o -name narwhals \)
export OPENBLAS_NUM_THREADS=1
PYTHONPATH=src python -c 'import sys,types;sys.modules["narwhals"]=types.ModuleType("narwhals");import cleverly'
echo ready
rg -n
rg -n -C 6
rg -n -A16
rg -n -A18
rg -A23
rg -n -A24
rg -n -A25
rg -n -A26
rg -o --no-filename
rg
nl -ba
sed -n
head
tail
grep -i
cut -c1-290
cut -c1-300
sort -u
cat > probe.py
cat >> probe.py
export PYTHONPYCACHEPREFIX=$PWD/cache
unset PYTHONDONTWRITEBYTECODE
for source in "$ORIGINAL" src; do python probe.py "$source"; done
sed -i
runprobe
cat > fit.py
cat >> fit.py
fitcheck(){ PYTHONPATH=$1 python fit.py; }
fitcheck src
fitcheck src 2>&1 | tail -16
fitcheck src 2>&1 | tail -14
fitcheck "$ORIGINAL"
fitcheck "$ORIGINAL" > old
fitcheck src > new
grep -v '^num' old new
diff <(grep '^num' old) <(grep '^num' new) | cut -c1-140
```

The source searches and line-range reads covered the patched files, support construction, influence and delta calculations, longitudinal callers, hidden-variance implementation, frame dependencies, test fixtures and X334 plan. The two temporary Python scripts exercised callback behavior, contrast recognition, split thresholds, changed test assertions and numerical equality.

## Added afterwards: points 1, 2 and 5 with the installed library

The reading above had no installed library. These runs used `d88a7dde` with the patch applied, Python 3.13 and numpy 2.5.5, once with the patched sources and once with the two source files as they were.

| `pytest` on `test_hidden_flag.py` and `test_hidden_variance_refits.py` | Result |
|---|---|
| Patched sources | 32 passed |
| Original sources, patched tests | 6 failed, 26 passed |

The six are `test_flag_unrepeated_contrast[True]`, `test_flag_of_the_plain_difference_reaches_a_transformed_median` with 2 and 3 flags, `test_dropped_supplement[3-2]` and `test_transformed_difference_of_means_states_the_lost_supplement` with 1 and 3 repeats. This agrees with point 5.

[probe.py](evidence-review/patch-reading/probe.py) reproduces the three major findings:

| Finding | Original | Patched |
|---|---|---|
| 1. `scale="level"`: the plain estimate adds nothing, the transform gives the loss reason | no | **yes** |
| 2. Calls of the user's gradient in one transformed contrast | 3 | **6** |
| 3. Two splits with factors 1.4 and 1.2: label of the plain and of the transformed median | supported, supported | supported, **experimental** |
