# X346 independent plan review

# Verdict — Do not approve rev 3

**7 blockers · 4 majors · 0 minors**

The basic ownership approach is feasible. The prototype fixes the original pandas defect and preserves the numbers in several demanding ordinary fits. However, I reproduced changes to unchanged fits, subsequent estimates, kept refits and assessments. I also measured a breach of the plan’s explicit 1% stopping threshold.

Some failures are omissions from the prototype that the written plan already anticipates. I distinguish those from defects in the plan itself.

## Blockers

### B1. An additional clone changes an unchanged fit

**Location:** §2a.1, §2a.4, §3B.1, `learners/_settled.py:55–62`.

**Input:** A cloneable `Ridge` subclass whose constructor initializes its penalty from NumPy’s global generator. Reset the generator to seed 31 before constructing the learner in each checkout. Use identical data, a fixed estimator seed and no edits.

| Quantity | Baseline | Prototype |
|---|---|---|
| Estimate, hexadecimal | `0x1.7d02d9eb272f4p+0` | `0x1.7ce07d182b2acp+0` |
| Variance, hexadecimal | `0x1.b397db66cbf87p-7` | `0x1.92baafccabb28p-7` |
| Influence-curve digest prefix | `38cfa751a9f9` | `bee2bdf47349` |

The extra clone runs the constructor an additional time. This learner is unconventional under scikit-learn’s constructor recommendations, but both versions accept it. The plan’s unchanged-fit guarantee includes it.

**Confidence:** High.

**Smallest fix:** Avoid introducing another constructor invocation before the existing fitting clones. Snapshot state without rerunning constructors where possible. Explicitly settle the compatibility contract for stateful constructors and clone hooks, and put this example in the early numerical gate.

### B2. The stated performance stopping condition is already met

**Location:** §2a.4, §3B.1–2.

**Input:** A prepared 600-row, four-covariate ATE fit with `Ridge`, `LogisticRegression`, no cross-fitting and fixed seed. Five batches of 200 settings copies and five batches of 20 refits, with single-threaded BLAS.

| Measurement | Median |
|---|---:|
| `settled(estimator)` | 0.1964 ms |
| Baseline refit | 14.7096 ms |
| Prototype refit | 14.8287 ms |
| Copy / baseline refit | **1.335%** |

An earlier measurement gave 0.1856 ms against 13.5989 ms, or **1.365%**.

The plan ends the row if copying costs more than 1% of the cheapest refutation-loop fit. This ordinary refit already crosses that threshold. The end-to-end timing difference is noisier and should be kept separate from the measured cost of copying.

**Confidence:** High for these measurements, medium for their portability.

**Smallest fix:** Define the exact benchmark, machine-independent comparison procedure, warm-up and aggregation before proceeding. Optimize the copying path and rerun the gate. If the threshold is to change, make that an explicit decision.

### B3. A read-only owning array can still have a writable alias

**Location:** §3B.1, `learners/_settled.py:65–70`.

**Input:** A longitudinal regimen created as follows.

```python
u = np.array([1, 1])
v = u.view()
u.flags.writeable = False
```

Identify a `RegimeMean` with `u` as the always-treated regimen. Estimate, execute `v[1] = 0`, then estimate again from the same identified effect.

| Regimen | First estimate | Second estimate |
|---|---:|---:|
| Always | 0.6756671443 | **0.7965301086** |
| Never | 0.4430670011 | 0.4430670011 |

The caller made an ordinary write through an existing writable view. No write protection was defeated on the study or result.

`OWNDATA` says where the allocation belongs. It does not establish exclusive ownership.

**Confidence:** High.

**Smallest fix:** Always copy externally supplied arrays at the ownership boundary, including owning read-only arrays. Reuse an array only when its provenance establishes that the library already owns it. Add this exact alias arrangement to tests 4 and 6.

### B4. `refit` accepts fold assignments after the copying boundary

**Location:** §2a.2, §3B.2, `estimators/tmle.py:4155–4159,4232–4240`, `learners/crossfit.py:400–459`.

**Input:** Direct `TMLE.refit` with two fixed folds made from `a = np.arange(600) % 2`. Keep the returned result, then shuffle `a` with `default_rng(4)`.

```text
result.estimator._frozen_folds[0].assignment is a    True
Kept result refit before shuffle                    1.4571644668747474
Kept result refit after shuffle                     1.4920999704268300
```

The decorator copies `self`. `_refit_estimator` subsequently installs `tuple(frozen_folds)`, retaining the caller’s `Folds` objects and assignment arrays. Refutations also supply frozen folds through this interface.

**Confidence:** High.

**Smallest fix:** Own the incoming fold records and their assignments before installing them. Audit arguments installed after the decorator runs, including frozen survival plans, fold records and replay settings. Test direct `refit` followed by another refit.

### B5. The `FrozenEstimator` exception permits a changing result

**Location:** §2a.3, §4 test 1, `learners/_settled.py:55–62`.

**Input:** A deliberately prefitted `LinearRegression` inside scikit-learn’s `FrozenEstimator`. After fitting, zero the original fitted regression’s `coef_` array.

```text
Kept result refit before edit    1.815474069939924
Kept result refit after edit     1.7538139454865576
```

This occurs on both checkouts. The plan recognizes the sharing and allows it in the sweep. Its justification that the frozen estimator cannot be refitted misses the problem. The underlying fitted parameters remain mutable and are read when predicting during a refit.

**Confidence:** High.

**Smallest fix:** Snapshot the fitted state of supported frozen learners, preserving their fitted status. Where that state cannot be isolated, explicitly refuse the ownership guarantee for that input or refuse the operation. Remove the unconditional sweep exemption.

### B6. Polars and Arrow external scores remain live

**Location:** §1, §3A, `study.py:7191,7498–7534,7697,7875,9821–9841`.

**Input:** Construct a Polars frame or Arrow table from NumPy arrays, including an unused score column `sc = 0.5 * W1`. Build a study and identify a conditional contrast. Call `assess_score`, multiply the original score array by three, and repeat.

| Backend | First risk difference | Second risk difference | Status |
|---|---:|---:|---|
| Polars | 2.426 | **4.380** | supported |
| Arrow | 2.426 | **4.380** | supported |

The prepared outcome remained unchanged. In a separate probe, replacing the source score array’s values with nine changed the study’s score sum from −0.0588669 to 5,400 on both backends.

`_unused_columns` copies pandas selections and retains native Polars and Arrow selections. Their buffers can originate in writable NumPy arrays. Both `assess_score` and `targeting_curve` subsequently read those columns.

**Confidence:** High.

**Smallest fix:** Include retained external-score columns in the study’s ownership boundary on every backend. Test zero-copy frame construction and mutations of the original NumPy buffers, including public assessment calls.

### B7. Two-phase data contains writable analysis arrays

**Location:** §2a.1–2, §3A.5, `estimators/two_phase.py:419–465,905–917`.

**Input:** The 600-row two-phase cohort with `phase_two="C"` and `phase_one=["W1", "Y"]`, fitted with explicit nuisance learners.

The prototype returned the following writable arrays inside `result.data.two_phase`.

```text
phase_two
phase_one
certain
user_weights
```

`freeze_arrays` processes arrays and tuples directly on a container. `TwoPhaseRecord` is a separate nested record without the corresponding protection.

This contradicts the container-write rule and the blanket assertion that two-phase data is covered. The evidence probe only walks every other capability kind and skips unsuccessful fits.

**Confidence:** High.

**Smallest fix:** Freeze the arrays of `TwoPhaseRecord` at construction, including subset and replacement routes. Require a two-phase example in the container test and make the traversal report missing records and skipped fits.

## Majors

### M1. The prototype leaves replacement arrays and longitudinal censoring probabilities shared

**Location:** §3A.3–4, `data/causal_data.py:2417–2477`, `longitudinal/data.py:1577–1660,2917–2996`, `data/known_mechanism.py:1224,1291–1301`.

**Input and output:**

| Input edited after construction | Before | After |
|---|---:|---:|
| Original array passed to `CausalData.with_treatment`, then complemented | 1.4807391802 | **−1.4807391802** |
| Original `C1` array passed through `with_known_mechanisms`, first 250 probabilities changed from .95 to .45 | 0.6761963056 | **0.7157411235** |

Both numbers are kept-result refits. The longitudinal censoring mapping also directly demonstrated `.8 → .2` in the stored record after editing the caller’s array.

A read-only view of the caller’s allocation leaves the allocation shared. The same issue is visible statically in longitudinal `with_treatment`.

I classify this as major against the **plan** because §3A already calls for copying these inputs. It is a release-blocking failure of the prototype and invalidates the corresponding feasibility evidence.

**Confidence:** High.

**Smallest fix:** Implement the already specified copies for every replacement and mapping form. Test caller mutation after construction separately from write refusal through the container. Include the mapping form of censoring probabilities explicitly.

### M2. The settings copier does not preserve the whole object graph

**Location:** §3B.1, `learners/_settled.py:45–104`, `survival/cox.py:1141–1165`.

**Input:** Two forest learners sharing one `RandomState`, a generator or splitter supplied directly to the copier, and a set containing a learner.

```text
Shared RandomState between forest templates, baseline      True
Shared RandomState between forest templates, prototype     False

own_copy(generator, {}) is generator                       True
own_copy(random_state, {}) is random_state                 True
own_copy(KFold(2), {}) is original splitter                True
Copied set contains original learner                      True
```

For the ordinary forest fit I tested, the shared-random-state change caused **no numerical difference**. Existing learner cloning makes that case work. It does not establish the broader graph-preservation claim.

The top-level memo does not extend through independent scikit-learn clones. Sets are shallow-copied, mapping keys are retained, and the hazard-specific clone reconstructs its arguments by reference. Ordinary functions and user-defined callback state also remain shared under the plan’s exclusions.

**Confidence:** High for the observed ownership behavior, medium for additional numerical consequences.

**Smallest fix:** Specify whether sharing must be preserved across nested parameters. Add explicit handling for supported random-state objects and mutable splitter state. Traverse set elements and supported hazard parameters. Document the precise callback and function-state exclusions. Test both identity and actual numerical behavior.

### M3. The memo can cross thread and process boundaries

**Location:** §3B, “How the context stays narrow”, `learners/_settled.py:105–142`.

**Input:** Start a fit inside `already_settled(memo)` using a learner already present in that memo. Check whether the worker’s fitted estimator receives the memo’s copy.

| Execution context | Reused memo copy |
|---|---|
| Ordinary thread-pool submission | False |
| Thread with `copy_context().run` | **True** |
| Forked process | **True** |

The categorical statement that another thread or process never sees the context is false. A fork has separate physical memory, so this observation does not establish cross-process write-through. A copied thread context can retain the same mutable memo.

**Confidence:** High.

**Smallest fix:** Associate the memo with its intended execution owner and invocation, or pass it explicitly through the intended fit boundary. Add tests for copied contexts, fork, ordinary threads and nested fits. Avoid relying on `ContextVar` alone for worker isolation.

### M4. The evidence and proposed gates cannot establish all the claims

**Location:** §2a, §4 tests 1–8, §8, `evidence/same_numbers.py`, `cmp.py`, `alias_probe.py`, `writable_arrays.py`, `operations_after_fit.py`.

**Inputs that escape the checks:**

- A result exposing estimates through a representation other than an `estimates` mapping. `same_numbers.py` can record only the summary.
- A missing variance, a real zero variance or a false-valued variance. The evidence collapses these through `or 0`.
- The same exception on both branches. Comparison can report equality even when neither fit produced the required quantity.
- A summary that throws. The recorded value can be just its exception class.
- A writable array in an omitted capability kind. The writable-array probe takes `[::2]`, skips exceptions and has a time limit.
- A change smaller than the rounding used in the post-fit operations evidence.
- A data-backend alias, nested record or incoming method argument missed by constructor instrumentation.

Several supplied evidence scripts also depend on absent scratch files named `b1.py` or `leak.py`. This includes the clone-error, additional caller-edit, series/records and `fit_data` evidence.

The proposed structural engine test verifies decorator coverage. B4 demonstrates that a correctly decorated engine can still retain a caller’s input. The shallow-copy control in test 1 also needs adapters with compatible signatures and a check that its failure is an ownership assertion rather than a `TypeError`.

**Confidence:** High.

**Smallest fix:** Make the evidence self-contained. Require an expected manifest of kinds, result classes, estimate keys and measured fields. Fail on missing observations and unexpected errors. Compare raw numerical representations. Add an early executable timing gate and individual mutation controls for the failure routes above. Run the numerical and performance gates after each part and after relevant merges, independently of decorator coverage.

## What I checked and found sound

| Check | Result |
|---|---|
| Basic feasibility of copying data and settings | **No finding.** The architecture works for common inputs. |
| Original pandas `.loc` defect | **No finding on the prototype.** Baseline moved from 1.4807391802 to −1.9414247754. Prototype second estimate and kept refit both remained 1.4807391802. |
| Ordinary unchanged point fits | **No finding.** Ridge, forest pair, pipeline with grid search and randomized K-fold, and Super Learner matched in estimate, variance, influence-curve digest and support label. |
| Shared `RandomState`, ordinary forest pair | **No numerical finding.** The object-sharing difference is recorded in M2. |
| Strided, reversed and noncontiguous covariate views | **No finding** in the numerical comparisons performed. |
| Categorical pandas covariate, weights and clusters | **No finding.** Stored covariates, outcome, treatment, weights and cluster were read-only and did not share memory with the source columns in my probe. |
| Point `with_outcome` and `with_weights` | **No finding** for the arrays tested. |
| Learner holding an open file | **No finding.** Both versions refused the used learner with a named `MethodConfigurationError`. |
| In-place centring learner | **No finding.** The study’s covariates remained unchanged and the fit matched across versions. |
| Exact-time survival, direct estimator use | **No finding.** The kept treatment did not share source memory. The tested refit remained 0.3016717309 after editing the source treatment. |
| Pickled ordinary point results | **No finding.** All four ordinary learner configurations repeated their estimates after a pickle round trip. |
| Tuned policy and `SupportBoundary` simulated confounding | **No finding.** All eight compared cell estimates matched in hexadecimal representation. |
| Large-frame unchanged fit | **No numerical finding.** The 100,000 × 20 fit matched in estimate, variance and influence-curve digest. |

For the large-frame probe, traced peak allocations were 58,920,065 bytes on baseline and 58,923,308 bytes on the prototype. Both forecasts were 54,000,000 bytes. The memory guard’s calibration excludes learners’ own allocations. This experiment used ordinary regression learners, so it establishes neither a new forecast regression nor full compliance with the guard. The plan’s proposed largest-cell calibration remains necessary.

## What I could not establish

- I did not run the capability sweep, test suites, studies or the full memory-guard calibration.
- I did not independently reproduce the claimed 253 kinds, 850 estimates, 251 walkable results or approximately 7,500 test outcomes.
- I inspected the entry and copying routes for mediation, Riesz, external-trial/transport-related estimation, missingness, structural and longitudinal engines. I did not execute every family or every assessment, refutation and sensitivity operation.
- I did not establish complete cache-key stability, arbitrary policy closure isolation, native extensions that disregard NumPy write protection, all custom splitters, or every worker backend.
- I did not verify the full public save/load format across all result families. My serialization probe used Python pickle.
- The installed pandas version was 2.2.3. I did not repeat the experiments against pandas 3.

The stopping rule is understandable in principle. **The present evidence does not detect it early enough.** B1 and B2 are reasons to stop under the rule as written, before treating the two-PR order as settled.

## Commits and environment

| Material | Revision |
|---|---|
| Library baseline | `45645f681277d86eeb02caeaabf3206d14cba452` |
| Plan, scope and evidence | `de20ba055b0cab623b7b11cf2af87567a6fd6ca6` |
| Prototype | Separate copy of that library baseline with `rows/X346/evidence/tried-fix.patch` applied |

I read rev 3. I did not open the prior review or a progress file.

The numerical environment included NumPy 2.3.5, pandas 2.2.3, scikit-learn 1.8.0, Narwhals 2.31.0, Polars 2.2.0 and PyArrow 27.0.0.

## Commands and tools

**Shell only.** One persistent Bash session, entered through the execution tool and maintained through its terminal-input tool. No app, connector, browser, `gh`, agent, external posting or push.

I saved the **full chronological command transcript**, including inline Python source, file creation, failed attempts, corrections, searches and timing commands, in `/dev/shm/commands.txt` (221 lines). Repository-owner details are redacted. The probe scripts are retained alongside it in `/dev/shm`.

The commands and tools used were:

```bash
cd /dev/shm
HISTFILE=/dev/null bash --norc
export TMPDIR=/dev/shm PYTHONDONTWRITEBYTECODE=1 GIT_TERMINAL_PROMPT=0

git clone -q --filter=blob:none --no-checkout <public-library-url> tmle
cd tmle
git sparse-checkout init --no-cone
printf '/*\n!/tests/canonical/*/\n' > .git/info/sparse-checkout
git checkout -q 45645f681277d86eeb02caeaabf3206d14cba452

cd /dev/shm
git clone -q --filter=blob:none --no-checkout <public-plan-url> plans
cd plans
git checkout -q de20ba055 -- rows/X346/plan.md rows/X346/scope.md rows/X346/evidence
git rev-parse de20ba055

cd /dev/shm
cp -a tmle proto
cd proto
git apply /dev/shm/plans/rows/X346/evidence/tried-fix.patch
git diff -U0
git rev-parse HEAD

export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export PYTHONPATH=/dev/shm/proto/src:/dev/shm/deps

python -m pip install --no-cache-dir --disable-pip-version-check -q \
  -t /dev/shm/deps narwhals cloudpickle
python -m pip install -q --no-cache-dir --disable-pip-version-check \
  -t /dev/shm/deps polars pyarrow
```

The comparison commands used this shell function.

```bash
both() {
  for tree in tmle proto; do
    PYTHONPATH=$d/$tree/src:$d/deps python -u $d/$1
  done
}
```

| Probe command | Purpose |
|---|---|
| `both q.py` | Ordinary learner comparisons, shared RNG, frozen estimator, pickle, frame and replacement edits |
| `python -u $d/b.py` | Copy timing, replacement treatment, backend score buffers |
| `PYTHONPATH=$PYTHONPATH:$d/proto python -u $d/c.py` | Frozen folds, known mechanisms, two-phase records, read-only regimen alias |
| `both n.py` | Repeated timing, array layouts, open resource, constructor randomness, writing learner |
| `both m.py` | Large-frame numerical comparison and memory forecast |
| `python -u $d/z.py` | Exact-time survival and public external-score assessments |
| `python -u $d/x.py` | Memo inheritance, RNG/splitter copying, categorical data, weights and clusters |
| `python -u $d/l.py` | Longitudinal censoring-probability refit |
| `both o.py` | Simulated-confounding cells compared without rounding |

Additional shell commands used for inspection, script preparation and session management were `export`, `printf`, `ls`, `df`, `cat`, `grep`, `rg`, `sed`, `head`, `tail`, `tr`, `fold`, `which`, `python -c`, `history`, `jobs`, `wc` and `exit`. The transcript contains their individual arguments and pipelines. The final commands wrote the transcript, counted its lines, checked background jobs and exited the shell.