# X138: reading of library dd5d8352 and plans 3c3d2b44

**2 blockers, 2 majors, 2 minors.** Neither commit is ready as written.

| Severity | Repository | Finding |
|---|---|---|
| Blocker | tmle | The preview can execute user code and change both successive fits. |
| Blocker | plans | The prescribed capture inputs omit the survival route. |
| Major | plans | The reader comparison contradicts the actual revisions, and a wrong reader path silently falls back to the pin. |
| Major | plans | An interruption between recording a failed gate and recording its stop can bypass that gate on restart. |
| Minor | tmle | The user guide overstates the callback guarantee. |
| Minor | plans | The brief describes the 20-hour limit more strictly than the implementation enforces it. |

## 1. Library — dd5d835254

Python 3.13, CatBoost 1.2.10, LightGBM 4.7.0, XGBoost 3.5.0.

### What actually runs

`_cost_check.py:312–318` accepts the entire object immediately on its top-level package name. It never examines the booster's stored parameters or attributes.

The subsequent path includes:

- `_cost_check.py:153–170,330–349,429–442` — wrapper inspection and potentially `get_params(deep=True)`, before the protected preview.
- `estimators/tmle.py:3348–3414,9358–9381` — preparation, preflight and learner resolution.
- `learners/library.py:421–451,473–508` — attribute inspection and shallow parameter reads.
- `learners/super_learner.py:943–968` and `learners/_fitting.py:268–296` — deep parameter reads and cloning when seeding requires it.
- `_planned_fits.py:790–851,854–861,970–1006` — pipeline traversal, `_get_param_names()`, conditional `cv` and `n_splits` reads, and meta-estimator attribute checks.

The traced TMLE preview reached parameter reads through arm-column validation, training-support checks and nuisance planning. With an unset seed, it also reached sklearn cloning for LightGBM and XGBoost.

### Package results

I compared two successive public TMLE fits under `{}` and a nonempty synthetic price table, using the repository's `_point_frame`, `_fake_costs` and `fast_library` fixtures. I compared the bytes of every estimate and influence curve, serialized supplied RNG state, and user-event sequences.

| Case | CatBoost | LightGBM | XGBoost |
|---|---|---|---|
| Integer seed, ordinary learner | Equal twice | Equal twice | Equal twice |
| Previously fitted learner | Equal twice | Equal twice | Equal twice |
| Callback exercise | Equal twice¹ | Equal twice¹ | Equal twice |
| Ordinary custom metric/objective | Extra copies | Equal twice | Equal twice |
| `RandomState` / `Generator` | Clone refused under both tables | Equal twice | Equal twice² |
| Stateful objective with hooks | **Different twice** | **Different twice** | **Different twice** |

¹ CatBoost and LightGBM receive these callbacks through `fit`. I exercised them during the preliminary fit. They were not retained as callbacks in the subsequent TMLE fits.

² Direct `_cost_check.check` advanced both kinds of XGBoost RNG. The public TMLE route first settles a private learner copy (`learners/_settled.py:305–340`), which insulated these particular public-fit comparisons.

The package implementations explain the differences.

- CatBoost `core.py:3784–3793` deep-copies initialization parameters. Its tag path also populates `_canonized_params` through a deep copy at `1998–2002,2362–2365`.
- LightGBM `sklearn.py:843–891` calls sklearn parameter inspection and copies the estimator. Its RNG conversion occurs later at `958–960`.
- XGBoost `sklearn.py:1152–1191` draws an integer from an object-valued RNG inside `get_params` itself.
- sklearn `base.py:263–269` calls a parameter's own `get_params` during deep inspection.

A minimal demonstration of the XGBoost side effect is:

```python
import pickle
import numpy as np
from xgboost import XGBRegressor

r = np.random.default_rng(42)
m = XGBRegressor(random_state=r)
before = pickle.dumps(r)
m.get_params()
assert pickle.dumps(r) != before
```

For the numerical counterexamples, I used the following objectives with a shared event list, resetting it before each two-fit comparison.

```python
events = []

class Objective:
    def get_params(self, deep=True):
        events.append("get")
        return {}

    def __call__(self, y, p, sample_weight=None):
        events.append("obj")
        return p - y + .015 * len(events) * X[:len(y), 0], np.ones_like(p)

class CatLoss:
    def __deepcopy__(self, memo):
        events.append("copy")
        return self

    def calc_ders_range(self, approxes, targets, weights):
        events.append("obj")
        return [(float(y - p + .001 * len(events)), -1.)
                for p, y in zip(approxes, targets)]
```

`X` was the point frame's three covariates. I used four boosting iterations, one learner thread, seed 42, TMLE seed 0, two inner folds and `q_bounds=(-20.,20.)`. CatBoost also received `eval_metric="RMSE"`.

Cumulative event counts, empty table versus priced:

| Package | First fit | Second fit |
|---|---:|---:|
| CatBoost | 144 / 151 | 288 / 302 |
| LightGBM | 154 / 161 | 308 / 322 |
| XGBoost | 94 / 101 | 188 / 202 |

All six numerical comparisons failed. After the proposed patch all six passed, with identical event counts.

### Subclasses and functions

For each package I tested the learner directly, in `make_pipeline`, in `TransformedTargetRegressor` and in `SuperLearner(library=[("m", learner)])`.

| Subclass `__module__` | Screen in all four placements |
|---|---|
| `mine` | Skipped |
| `lightgbm_custom` | Skipped |
| `xgboost` | Accepted |
| `catboost.core` | Accepted |

The split at the first dot explains that distinction. A user module named `xgboost.py` can therefore pass. A function stored inside an accepted booster is invisible to this screen. An instance-level `get_params` hook ran seven extra times in direct previews of each package.

The existing test at `tests/unit/test_cost_warning.py:365–378` explicitly rewards a fabricated `catboost.core` module name. The page at `docs/user-guide/run-time-and-memory.md:113–118` consequently promises more than the implementation delivers.

The proposed patch conservatively inspects known booster classes and their storage. It can suppress a warning for fitted learners with opaque state. All 77 original cost-warning and callback tests passed against the implementation change, followed by six focused tests against the revised test file.

## 2. Plans — 3c3d2b44c0

### Fresh-shell walk

I used a separate `f0ab4206ab` checkout for `LIB`, `f4205a46` for `READER`, and the locked interpreter. The library path comparison in the opening instructions passed.

| Brief lines | Result |
|---|---|
| 23–37 | Variables need supplying by the operator. The empty-directory guard works. The specified sparse inputs lack the external harness. |
| 38 | Adding the listed harness and IPSI source still fails after approximately 60 seconds. |
| 39–41 | After adding the missing survival source, alternate-stream queue, hull and checksums passed. |
| 42 | Idle command accepted `--help`. No actual idle qualification. |
| 50–53 | Run help passed. Checkpoint shell syntax passed. Status worked on the fresh alternate queue, with zero fits. |
| 55–68 | Inspected restart, archive, snapshot and receipt paths. Archive exercised on an empty disposable directory. |
| 75–81 | Reader selection tested in fresh processes. The stated revision-difference restriction fails. |
| 87 | Final-mode argument parsing passed. Disclosure was not executed. |

The missing file is:

`external-review/library-audit-2026-12-06/evidence/X168/probes/survival_route.py`

`p02d_calibrate.py:2310–2326` derives the rare-survival witness from `witness_data.py:101–104`. `witness_data.py:127` resolves the route through `harness/routes.py:171–180`. The file exists in the public plans commit.

**Real capture after adding that source took 117.670 seconds**, using substituted review stream names throughout a disposable copy of the calibration script.

| Capture | Rows × columns |
|---|---:|
| IPSI first treatment | 8501 × 30 |
| IPSI last treatment | 8001 × 52 |
| IPSI last outcome | 7901 × 53 |
| Rare survival hazard | 3001 × 15 |
| Rare survival censoring | 6501 × 16 |
| Continuous ATE outcome | 3901 × 61 |
| Longitudinal censoring | 8002 × 53 |
| Binary ATE outcome | 17101 × 61 |

Queue verification returned 409 ordinary cells, 12 triples, 25/17/19 primary tests, six threaded tests, 1,444 records and 120 panel cells. The projection was 9.53749 hours. Hull exceptions matched the two prescribed synthetic cells. The three engine exceptions were longitudinal censoring and both rare-survival captures.

### Imports and revision separation

- Capture imported `pin/src/cleverly`. The timed worker imports the learner implementation at `p02d_calibrate.py:764–766`.
- Queue construction, hull checking and fresh status do not require an imported `cleverly` package. I verified that `Run` initialization on the alternate queue completed without importing it.
- `p03d_fit.py:63–71` imports the calibration harness. Its reader at `1484–1500` inserts the requested source directory before importing `cleverly.learners._cost`.
- With a correct reader path, the import resolved to `forms/src/cleverly/learners/_cost.py`. With a nonexistent reader path, it silently resolved to `pin/src/cleverly/learners/_cost.py`. A previously imported package also defeats the path insertion.

The actual comparison is reproducible with:

```sh
git -C tmle diff --name-only f0ab4206ab f4205a46
```

It returns ten paths, including `_cost_check.py`, `_planned_fits.py`, four documentation pages and three test files. The restriction at brief lines 75–77 would reject the prescribed checkout.

The pin has the pooled forest. The forms checkout accepts the four coefficients and `u` emitted at `p03d_fit.py:1036`. The patch checks both revision and imported origin.

### File isolation

**No forbidden file was opened or hashed.** I traced `openat` during capture, queue, hull, CLI checks, status, queue verification and disposable archive. Neither forbidden filename appeared.

The historical data reads in those traces were solely:

- `probes/p02c-records/grid.jsonl`
- `probes/attempt4-development-designs.jsonl`

Both arise from `evidence/plan-a2/replay.py:11–16`. The remaining design reads used the eight new NPZs.

The current attempt's blind file has a different lifecycle:

- `p02d_calibrate.py:1209–1217,2217–2228` hashes `blind-d.jsonl` on completion, stop or archive.
- `p02d_vm_checkpoint.sh:24–34` copies the new records, designs, optional archived attempt and logs, and hashes the archive.
- `p03d_fit.py:1853–1878,2046–2074` reads development inputs and the digest file during fitting.
- `p03d_fit.py:2112–2147` verifies frozen inputs and creates the disclosure marker before reading the current blind bytes.

The checkpoint's optional old attempt directory deserves an empty-path guard, included below.

### Limits and restart

`p02d_calibrate.py:89–90` sets 18 and 20 hours. Projection includes the half-hour reserve at `2119–2123`, and rejects a value strictly above 18 at `2157`. The 20-hour check at `1343–1355` runs between operations. During top-up it cuts remaining work and finalizes, consistent with the inherited top-up rule.

The checkpoint script has an hourly interval and a PID-based exit. It enforces none of the three limits. The 24-hour deletion belongs to the VM launcher (`tools/study_vm.py:148,227`) when supplied `--hours 24`.

The restart defect is at `1432–1438,1704–1711,2130–2161,1961–1988`. The harness persists the gate event before its stop event. If interrupted between them, replay sees a completed gate and skips rechecking it. I tested both failed-event cases against the patched replay. Both now produce a stopped state.

**Not reached:** real timed fits, the 15-minute idle qualification, live checkpoint uploads, machine deletion, completed-record fitting and disclosure. No Google operation was started. The patches were checked for reverse application in their working trees. Their sizes and hashes use UTF-8, LF endings, including the final LF and excluding the marker lines.

## Repairs

- Library: `codex/x138-boosters`, one commit on 45fd03fd, which also gives `test_a_plan_step_refusal_leaves_the_fit_to_raise` its fixture back. 123 cost tests pass; the three tests that need CatBoost, LightGBM or XGBoost were skipped on the checkout that landed the patch and passed in the reading.
- This repository: the brief, `p02d_calibrate.py` and `p03d_fit.py`, in the commit that adds this file.
