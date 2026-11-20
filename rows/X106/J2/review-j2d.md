# Implementation review: X106 J2d, the longitudinal memory guard

Reviewed: `claude/x106-part-j2d` at `3fba3d1` (worktree `/tmp/claude-0/wt_j2d`, read only;
mutations run on a separate worktree of the same commit at
`/tmp/claude-0/scratch/review-impl/wt`). Spec: comparison plan rev 8 to rev 11b (rev 11
checklist plus rev 11b). Evidence: `rows/X106/J2/evidence/2026-11-19-j2d/rev9/`.

## Verdict

**READY WITH CHANGES.**

| severity | count |
| --- | ---: |
| major | 0 |
| should | 3 |
| minor | 8 |

The guard matches the spec. The literals equal the evidence files byte for byte, the worker term
is coldterm.py's formula, and the predicate follows extbox semantics with `jobs <= 4` and
Markov outside. The guard sits at the end of `_preflight`, replicates skip it, and refit
templates keep the budget. Most mutation controls really fail when their component is wrong. I
confirmed 16 of 20 deliberate mutations below.

The changes needed: two count sources with no witness (`levels`, `msm`), a repeats control that
is 4% from flipping and has no exact-value backing, and the packet items (registered cells,
bitwise harness, cost) that deviation 2 drops for the wrong reason. The rest are doc numbers and
small wording fixes.

## Findings

### 1 (should). `levels` and `msm` reach the counts with no witness

`fit_counts` reads `levels` (`src/cleverly/longitudinal/_memory_guard.py:1398-1400`) and `msm`
(`:1390`) from the panel and the estimator. No test checks either value from a real panel or
estimator. Every predicate test builds `FitCounts` by hand (`levels=3` on IPSI in
`tests/unit/test_longitudinal_memory_guard.py:383-399`; `msm=True` in
`test_the_draw_is_the_written_out_sum_of_its_terms`). I ran two mutations:

- `levels=2` (a constant): all 71 tests pass (M15).
- `msm=False` (a constant): all 71 tests pass (M18).

`levels` decides whether a categorical IPSI or hazard fit gets the extrapolation clause, and
whether an LTMLE fit lands in the `levels 6` box. `msm` switches the `R S` working-model term
(2.11 bytes per unit per count) on or off. On every binary, non-MSM fixture both terms are zero
at the truth, which is the case CLAUDE.md asks a witness for.

Required: add count-source witnesses through `_previewed` or `fit_counts`:
- a three-level panel gives `levels == 3`, and on IPSI the clause names "3 treatment levels";
- an LTMLE with an `MSM` gives `msm is True`, and its draw exceeds the same fit without the
  MSM by exactly `8 n c["RS_msm"] R S`.

Each must fail under M15 and M18.

### 2 (should). The repeats factor has only a thin traced control, and no exact-value backing

Deviation 6 says the repeats and bootstrap traced controls are backed by exact-value tests. That
holds for the bootstrap: `test_the_bootstrap_and_the_fold_fan_out_take_the_larger` asserts
`ceil(1.35 * 2 * draw)` at one worker, and M12 fails three tests. It does not hold for repeats.
Every fixed-count witness uses `repeats=1` (`_fixed`, `test_longitudinal_memory_guard.py:241`).
Mutation M9 (`counts.repeats * draw` replaced by `1 * draw`) fails only
`test_the_repeats_factor_is_witnessed` (`:204-211`). That test's control reads 0.96 after the
mutation (comment at `:205`). A library release that lowers the traced peak by more than 4% makes
`not _bound_holds(...)` fail on correct code. That breaks CLAUDE.md's rule that tests tolerate
library rounding. Rev 11 dropped controls at 0.81 and 0.72 as too weak, and this one is weaker.

Required:
- Add a fixed-count witness with `repeats=2`, at one worker and at `jobs=4, folds=10`, checked
  against `_written_out`. M9 must fail it.
- Keep the traced repeats bound. Either drop its post-mutation assertion, or state that the
  exact-value test is the control. Do the same for the bootstrap's 0.90 control.

### 3 (should). Deviation 2 drops required packet evidence for the wrong reason

The implementer says there are no registered cells "because the repo has no cells.py
mechanism". But `cells.py` was never a repo mechanism. Rev 8 ("Registered cells (plan 2.1)")
defines it as a script that hooks the guard and runs every registered study whose fits reach
`LTMLE`, `SDR` or `IPSI`. Any study above its per-worker share stops the PR for a decision. Rev 9
and rev 10's checklist keep it, together with the J2e bitwise harness on admitted fits and the
1 ms preflight-cost limit. None of the three is in the diff, and none needs to be. All three are
packet evidence. But "not applicable" is the wrong status for them.

Required: run `cells.py`, the bitwise harness (rev 5 and J2f cells, main against candidate) and
the 1,000-call cost median in the acceptance packet. If the lead drops any of them, record that
as a decision. Until then, the claim "an admitted fit runs as it did before the guard"
(`docs/technical-reference/longitudinal-tmle.md:3236`) rests only on the facade's psi equality
test.

### 4 (minor). The default-library range in the reference is stale

`docs/technical-reference/longitudinal-tmle.md:3365` says the default learner library "read
0.94 to 1.38 times the traced peak on eight small cells (5,000 units, two nodes and two
regimens)". That is rev 10's table. Under the installed constants, `fit.out:63` reads 1.40 for
hazard paths, because rev 11's refit moved only `hazard_paths`. And the hazard one-node cell is
T 4 (`fit.out:40`), not two nodes.

Required: write "0.94 to 1.40", and "two nodes (four for the one-node hazard fit)".

### 5 (minor). Some accuracy numbers in the reference have no source

The reference says "Other corners rest on probed cells, which read 1.35 to 2.42" (`:3428`).
These numbers come from the design reviewers' probes (`design-review-j2d-rev11.md:62`, and the
third review's six), which the page does not name. Other figures are also stated without a
pointer to an artifact: the 68 cold runs (1.29 to 1.87), the RSS ratio of 1.32, and the
fitted-cell range of 1.35 to 3.30. Only `constants.json`, `worker-share.json` and `extbox.out`
are copied beside the generator.

Required: name the source of each figure: the plans repository's `coldterm.out`, `fit.out`,
`packet10.out` and the review probes. Or copy `coldterm.out` and `fit.out` into
`tests/diagnostics/x106_j2d_memory/`, as the other three records were.

### 6 (minor). Two of the three generated tables are not tested

The reference says `generate.py` "writes this table and the guard's literals ... and
`test_longitudinal_memory_guard.py` checks that both match" (`:3311`). The generator also writes
`ranges_table()` and `extensions_table()`, and the page carries both. Only `constants_table()`
is asserted (`test_longitudinal_memory_guard.py:87-88`). Today all three match: I checked
`ranges_table() in text` and `extensions_table() in text`, and both are True. But the predicate
tables can drift from the code with no test failing.

Required: assert `generate.ranges_table()` and `generate.extensions_table()` are in the
reference text too.

### 7 (minor). The order of the two guards is stated but not witnessed

The reference says a policy path fit meets the path cap first, and that "a budget set at the
path cap's prediction is refused by the memory guard" (`:3443-3445`). Both H17 tests switch the
J2d guard off for the whole test (`tests/unit/test_hazard_multinode.py:1194`, `:1236`),
including the branches where H17 refuses. No test anywhere pins the interplay. Deviation 3 is
acceptable on its own: the admit branch cannot pass with J2d on, by design. But it leaves the
documented order and interaction unwitnessed.

Required: add one witness on a coin path fit:
- `max_memory_bytes=ceil(path_peak) - 1` raises the H17 `CapabilityError`, with J2d on;
- `max_memory_bytes=ceil(path_peak)` raises `LongitudinalMemoryError`.

Optionally, limit the H17 monkeypatch to the admit branch.

### 8 (minor). "Nothing was fitted" is not true for a data-tuned cap

The refusal ends "Nothing was fitted." (`_memory_guard.py:1232`), and scope-and-refusals quotes
it. But with a tuned policy cap, `_preflight` fits each tuner before the guard
(`resolve_tuned_plans`, `estimator.py:6312`). The codebase itself words this as "before any
learner".

Required: "No learner was fitted." in the message and the quoted row.

### 9 (minor). The reference's definition of R on a path fit misreads the code

`longitudinal-tmle.md:3255` defines R on a path fit as "the regimens plus each policy". The code
counts plans (`len(checked) + len(separable)`, `estimator.py` in the `check_fit` call), where a
policy regimen is one plan and its slots are U. The calibration rows agree: R 2 static plus a coin
records `plans 3, paths 4` (`g5.jsonl`, `hz_policy`).

Required: "the declared regimens, a policy regimen counted once (its treatment paths are U)".

### 10 (minor). "Including the prepared panel" does not hold for two families

The refusal and the preview say the prediction counts "the whole call including the prepared
panel". The `hazard_one_node` and `hazard_separable` constants were fitted on calls that
received an already built container (`cases.py` `_point`, then `engine.fit(data)`). So when a
user passes a frame, the panel that the fit builds is not in those constants. The gap is small
(about `8 n (3T + 2)` bytes, about 20 MiB at 100k, T 8) and inside `MARGIN`. It is still a claim
the calibration does not make.

Required: one clause in the reference's Memory section: for the one-node and separable hazard
families, the constants count the call from the prepared container, and the margin absorbs the
panel. Or weaken the message to "the arrays of the call".

### 11 (minor). The user guide drops the macOS condition

`docs/user-guide/longitudinal.md:265-266` says the estimator "stops with an error if that is
more than the memory the machine has free". Where the platform reports no available memory, as
on macOS, nothing is checked unless `max_memory_bytes=` is set. CLAUDE.md keeps a condition a
claim needs.

Required: add "(on Linux and Windows; on macOS only when you pass `max_memory_bytes=`)" or an
equivalent plain clause.

## Deviations, judged

| # | deviation | judgement |
| --- | --- | --- |
| 1 | `hazard_one_node` and `hazard_separable` fitted `censored` widened to (0, 1) | **Accepted.** `make_point_survival` panels read through `from_time_to_event` have `has_censoring == True` (checked at J 1 and 2), and `extbox.py:22` read the case flag instead. tfix survival panels without `censor` have no censoring names, so no other family needs the correction. It is applied in `generate.py`, documented in its docstring and in the reference, and pinned by `test_the_predicate_reads_extbox_out_with_one_documented_correction`. That test fails when the correction is removed (M20). The plans-side `extbox.out` should note the correction in the packet. |
| 2 | no registered cells | **Not accepted as stated** (finding 3). It is packet evidence, not repo code. |
| 3 | H17 tests switch the J2d guard off | **Accepted.** The admit branch cannot pass with one shared budget, by design. The interplay needs its own witness (finding 7). |
| 4 | the refusal always states k as "up to 3.5 at one worker, more with n_jobs > 1" | **Accepted.** It is rev 10 and rev 11's wording verbatim. |
| 5 | `min(j, F)` has no monkeypatch control; a j > F witness covers it | **Accepted.** M1 (`min(j, F)` replaced by `j`) fails three tests, including the j > F witness, and M7 (`j` workers replaced by `min(j, F)`) fails four. |
| 6 | the repeats and bootstrap traced controls are thin, backed by exact-value tests | **Bootstrap accepted** (M12 fails three tests, one an exact value). **Repeats not accepted** (finding 2). |
| 7 | the facade control is a text assertion | **Accepted.** Removing `max_memory_bytes=...` from the spelled call (M11), or removing the wrap around `estimate` (M14), each fails the facade test. The direct call reproduces the facade's psi and SE exactly. |
| 8 | a refused bootstrap replicate is dropped by `run_bootstrap`, so the control asserts the all-failed `RuntimeError` | **Accepted.** Removing `replicate._check_memory = False` (M10) fails the test, and the control also counts two refusals. |

## Mutation runs (scratch worktree, `tests/unit/test_longitudinal_memory_guard.py`)

| id | mutation | result |
| --- | --- | --- |
| M1 | `min(jobs, F) * w * draw` becomes `jobs * w * draw` | 3 failed (j > F witness, sdr F 3, ltmle F 3) |
| M4 | `jobs > MAX_JOBS` check removed | 1 failed (`n_jobs 8` clause) |
| M7 | `j * WORKER` becomes `min(j, F) * WORKER` | 4 failed |
| M9 | the repeats factor dropped | 1 failed (traced control only; finding 2) |
| M10 | replicate check left on | 1 failed |
| M11 | facade spelled call without `max_memory_bytes=...` | 1 failed |
| M12 | one-worker bootstrap term set to 0 | 3 failed |
| M13 | refit template with the check off | 1 failed |
| M14 | facade wrap removed from `_estimate_longitudinal` | 1 failed |
| M15 | `levels` set to the constant 2 | **0 failed** (finding 1) |
| M16 | `censored` set to the constant False | 1 failed |
| M17 | `markov` set to the constant False | 1 failed |
| M18 | `msm` set to the constant False | **0 failed** (finding 1) |
| M19 | preview note dropped | 1 failed |
| M20 | the `POINT_SURVIVAL` correction removed | 1 failed |

The author's controls also pass as designed: `m := 1`, `w` frozen at F 3, `WORKER` dropped and
`HELPER` dropped. They are in the file and passed in the clean run.

## Checked, not findings

- **Literals.**
  - `tests/diagnostics/x106_j2d_memory/{constants.json, worker-share.json, extbox.out}` are
    byte-identical (`cmp`) to the plans evidence files.
  - `CONSTANTS`, `WORKER_BYTES` (240 MiB), `HELPER_BYTES` (64 MiB), `WORKER_SHARE`, `FITTED` and
    `EXTENSIONS` equal the generator's reading (test passes). `MARGIN` is 1.35, `FACTOR` 3.5 and
    `MAX_JOBS` 4.
  - The excluded R 8 path group has no box.
- **Worker term.** `predict` is `MARGIN * (repeats * draw + max(workers, bootstrap))`, with:
  - `workers = (m - 1) draw + min(j, F) w draw + j WORKER + HELPER` at j > 1 and F > 1;
  - `bootstrap = draw` at j = 1, and `min(j, B)(draw + panel) + j WORKER + HELPER` at j > 1.

  At repeats 1 this equals coldterm.py's `MARGIN (m d + k w d + j WORKER + HELPER)`, and its
  bootstrap term (the guard adds the panel, which is conservative).
- **Interpolation and extension.** `share()` equals coldterm.py's `wm()`: `np.interp`, flat below
  the first point, and the last segment's slope above F 20 floored at the largest measured value.
  IPSI's falling `w` above F 20 therefore stays at 1.39. Single-point families are flat.
- **Predicate.**
  - Fitted bounds are per-field min/max.
  - Each extension box runs from the fitted minimum to the box's top on every field.
  - `jobs <= 4` holds globally, and Markov is always outside.
  - The "with" phrase names what keeps the fit out of the nearest box that reaches every
    out-of-bounds field.
  - Rev 11b finding 4's witnesses are present: T 12 at plans 2, folds 3 is in; plans 3 is out.
- **Two consequences that follow the spec as written.** Neither is a defect, and the docs state
  both.
  - `n_jobs > 4` gets the clause even at F 1 with no bootstrap, where no worker starts.
  - Values below a fitted minimum (n < 5k, width < 5, T 1) also get the clause.
- **The bootstrap box.** It does not encode "at j 1". Rev 11b gives jobs only as the global
  bound, and the two-replicate parallel cold rows read 1.51 to 1.53.
- **Wording.** The refusal and preview follow rev 10 and rev 11:
  - counts at 1 or 0 are omitted;
  - `n_jobs=1` is offered exactly when `Prediction.parallel`;
  - `density_bins=` is named when bins are counted;
  - "and the parallel workers" appears only when they are counted;
  - the learner sentence and the range clause are shared;
  - the budget source is named;
  - the preview says the figure depends on the resolved worker count and prints no available
    memory.
- **Placement and gating.**
  - The guard is the last step of `_preflight`, after every per-draw preflight and H17's
    `path_slots`. A data-tuned cap's tuner runs before it, which is existing behaviour (only the
    message wording is affected, finding 8).
  - `_retention_guard` is True only on `LTMLE`, `SDR` and `IPSI`, and explicitly False on
    `SurvivalCTMLE` and `SurvivalDRTMLE`. No other subclass exists.
  - `_replicate_estimator` sets `_check_memory = False`. `_refit_template` keeps both the check
    and `max_memory_bytes`.
- **Parallel paths.** Every longitudinal `map_parallel` call runs over the outer folds (and
  serially at one task), so F > 1 is the right gate. The fast-path `run_index_bootstrap` is
  over-counted by the full-refit bootstrap term, which is conservative.
- **Keyword.** `SDR` and `IPSI` take `max_memory_bytes`, validated by `check_max_memory_bytes`;
  their docstrings follow numpydoc.
- **Facade.** `planned_fits` and `_estimate_longitudinal` both wrap the engine call. The spelled
  call matches `_longitudinal_engine`'s construction, with C1's seed sentence. The facade itself
  refuses `max_memory_bytes`, so the spelled call cannot repeat it.
- **Numbers in the reference.** These check out against the evidence:
  - 1.35 to 3.30 fitted (`fit.out`);
  - 1.33 to 3.31 checked in range;
  - 1.32 RSS;
  - 68 cold runs at 1.29 to 1.87, lowest SDR and IPSI at 5k, F 7 to 10 (`coldterm.out`);
  - fixtures 1.35 to 2.12 (`witness11.jsonl`);
  - 213 to 238 and 14 / 39 MiB;
  - `1.35 (240 j + 64)` MiB, which is 1.4 GiB at j 4.

  "About j times 324 MiB" in the docstring and the reference is an approximation of that
  expression, which is acceptable with "about".
- **Traced witnesses and their controls.** The fixture ratios and post-mutation ratios in
  `TRACED` equal `witness11.jsonl`. The rev 11 controls dropped there (`sdr_width`, `sep2_RSJ`)
  are absent.
- **No backward-compatibility code; numpydoc.** No compatibility code or aliases. `Prediction`
  documents its property as name and type only, as CLAUDE.md asks. `LongitudinalMemoryError`
  stays in a private module like C1's `ContinuousSurvivalMemoryError`.
- **Runs.** Run with OMP_NUM_THREADS=1 and `-n 2`:
  - `test_longitudinal_memory_guard.py`: 71 passed (33 s);
  - `test_planned_fits_longitudinal.py`, `test_planned_fits_refit.py`,
    `test_planned_fits_parity.py` and `test_longitudinal_mixed_node.py`: 265 passed;
  - `test_documentation_api.py` and `test_study_provenance.py`: 462 passed.

  `ruff check`, `ruff format --check` and `mypy` on `_memory_guard.py` are clean.
  `python -m tests.prose` gives no new finding in the touched pages: the only finding in
  `longitudinal-tmle.md`, line 540, predates this change.
- **Not run.** `nox -s docs`, the full fast suite, the bitwise harness and the cost probe. The last
  two are finding 3.

## Second pass (f4ed023c2 and ac50f857e)

**Verdict: READY.** Every finding I raised is resolved, except finding 3, which the coordinator
is running as packet evidence. The fixes introduce no new problem. One optional wording nit is
noted below and does not block.

Run at the tip `ac50f857e`, on the scratch worktree:
- `tests/unit/test_longitudinal_memory_guard.py`: 75 passed;
- the H17 tests in `test_hazard_multinode.py` (`-k h17`): 36 passed;
- ruff check and ruff format: clean;
- `python -m tests.prose`: no finding in the touched lines;
- no "Nothing was fitted" remains in the code, the docs or the tests.

As the coordinator noted, `f4ed023c2` alone fails one wording assertion. The branch merges as a
whole.

| finding | fix | check |
| --- | --- | --- |
| 1 `levels`, `msm` | `test_a_three_level_node_counts_three_levels` reads a real three-level panel through the preview, for LTMLE and IPSI, and expects the IPSI clause. `test_a_working_model_adds_exactly_its_term` expects `msm` True or False from the estimator, and the draw difference to be exactly `8 n c[RS_msm] R S`. | **Resolved.** M15 (`levels=2`) now fails the three-level test. M18 (`msm=False`) now fails the working-model test. |
| 2 repeats | `test_two_draws_count_twice_at_one_worker_and_at_four` checks `repeats=2` against the written-out formula, and checks that the second draw adds exactly `1.35 draw`, at `jobs` 1 and at `jobs 4, F 10`. The thin post-mutation assertions are removed from the traced repeats and bootstrap tests, and their comments name the exact-value control. | **Resolved.** M9 fails the new exact witness. The traced repeats test also fails under M9, through its bound at 0.96 < 1, but it no longer asserts anything that a library release could flip on correct code. |
| 3 packet items | Run by the coordinator as packet evidence. | Out of scope for this pass. |
| 4 default library | "0.94 to 1.40 ... two nodes, four for the one-node hazard fit". | **Resolved** (`fit.out` gap rows). |
| 5 sources | `fit.out`, `packet10.out`, `coldterm.out`, `witness11.jsonl` and the rev 10 and rev 11 design reviews are named, with the plans-repository path. | **Resolved.** Citing the plans repository has precedent in `method-evidence/*.md` and the roadmap. |
| 6 tables | `test_the_reference_carries_the_generated_tables` asserts all three generated tables. | **Resolved.** |
| 7 guard order | `test_the_path_cap_refuses_first_and_the_memory_guard_at_its_prediction`: at `ceil(path_peak) - 1` H17's `CapabilityError` is raised and no count is read (`seen == []`). At `ceil(path_peak)` a `LongitudinalMemoryError` is raised with predicted ≥ 1.35 · peak and 64 paths counted. | **Resolved.** M21 (the J2d budget comparison loosened by a factor of 2) fails it. |
| 8 wording | "No learner was fitted." in the code, the scope-and-refusals row and the test. | **Resolved.** |
| 9 R on a path fit | "a regimen that draws from a policy counts once, and its treatment paths are U". | **Resolved.** It matches the code and the calibration rows. |
| 10 panel | A new paragraph says the two point-survival families' constants exclude a panel built from a frame, about `8n(3T+2)` bytes, about 20 MiB at 100k and T 8, which the margin absorbs. | **Resolved.** The arithmetic gives 19.8 MiB. |
| 11 macOS | The user guide states that nothing is checked where free memory is not reported, unless `max_memory_bytes=` is passed. | **Resolved.** |

Optional nit, not blocking: in `docs/user-guide/longitudinal.md:266-268` the clause "which sets
the limit yourself, higher or lower" reads awkwardly. It also now sits only in the macOS
sentence, so a Linux reader learns that they can raise the limit only by inference.
Suggestion: "...unless you pass `max_memory_bytes=`. That setting also lets you set the limit
yourself anywhere, higher or lower."
