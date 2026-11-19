# X106 J2c implementation review

Reviewer: independent implementation review (Opus subagent), 2026-11-18.
Candidate: `claude/x106-part-j2c` at `df9fef1` (worktree `/tmp/claude-0/wt_j2c`), two commits on
main `70ccd44` (`e1f71de` c1 + c2 code and tests; `df9fef1` PEAKS re-record, comment and docs).
Plan: `comparison-plan.md` rev 2, section "J2c", the J2c acceptance rows, "Semantics and
witnesses"; `design-review.md` findings 4 to 8 and 22; `rows/X106/plan.md` 2.1 (R2) and 3.10.

## Verdicts

| component | verdict | reason |
| --- | --- | --- |
| c1 per-horizon states released, stacked basis | READY | bitwise on every route checked; no state kept; tests catch the listed mutations |
| c2 `max_memory_bytes=`, PEAKS re-record | REVISE | code and tests are right; eight PEAKS rows and the percentages derived from them do not describe the committed code (M1, m1) |

Counts: blocker 0, major 1, minor 4, nit 3.

## Findings

### M1. Major (c2). The eight one-fold iterative PEAKS rows were not measured on the committed candidate

`tests/unit/test_hazard_multinode.py:995-1002` records the iterative, one-fold, `iterate="best"`
rows as 341.3, 831.8, 526.8, 347.6, 682.5, 197.2, 263.5, 228.7 MB. They come from
`/tmp/claude-0/j2/c1_iter.log` (copied to `evidence/2026-11-18/peaks/c1_iter.log`). That log:

- carries no sentinel (no `path`, `slot`, `state`, `target` fields; an earlier harness version);
- was written at 16:06:57, before the code commit `e1f71de` (16:40:06), so nothing ties it to the
  committed tree.

Re-run on `df9fef1` with the same harness (`peaks.py`, `TARGETING=iterative ITERATE=best
N_FOLDS=1`, threads at 1, sentinel `target=64e312622b9bb824`, `state=150.0`, path in the worktree;
output `scratchpad/peaks/iter.log`):

| fixture | recorded | HEAD | HEAD / recorded |
| --- | ---: | ---: | ---: |
| 0 (20k, 4, 1, 5, 16) | 341.3 | 331.1 | 0.970 |
| 1 (20k, 5, 1, 6, 32) | 831.8 | 806.2 | 0.969 |
| 2 (20k, 4, 2, 5, 16) | 526.8 | 485.8 | 0.922 |
| 3 (20k, 4, 1, 44, 16) | 347.6 | 337.3 | 0.970 |
| 4 (40k, 4, 1, 5, 16) | 682.5 | 662.0 | 0.970 |
| 5 (2k, 6, 1, 7, 64) | 197.2 | 191.1 | 0.969 |
| 6 (10k, 4, 2, 5, 16) | 263.5 | 243.0 | 0.922 |
| 7 (1k, 7, 1, 8, 128) | 228.7 | 221.5 | 0.969 |

Every committed peak is 3 to 8 per cent below its record. The pre-commit code probably still held
the basis as a list. The ten-fold iterative log (`c2_folds_iter.log`, 16:27, sentinel present)
gives 331.1 and 243.0, equal to the HEAD one-fold values. So the record is conservative and the
guard still covers every fit: no outcome changes and the PEAKS test still passes. But the record
says what it measured ("measured after X106 J2c released each horizon's state"), and that claim
does not hold for these rows. Several conclusions drawn from the rows are also wrong:

- "c1 brings the default iterative peak ... to within 1 per cent of the one-step peak" (plan, c2
  measurements). On HEAD, iterative sits below one-step on all eight fixtures (by 2 to 6 per cent).
- The smallest margin is 18.4 per cent (one-step rows of fixtures 2 and 6), not 15 per cent. The
  15 per cent came from the stale iterative rows of the two J = 2 fixtures.
- The largest margin is 52.9 per cent (44-column fixture, iterative), not 48 per cent, and 31.1
  per cent excluding that fixture (see m1).

The one-step fixture 7 row (235.5) also has weak provenance. It comes from `c1_one.log`: no
sentinel, killed (`EXIT 143`) after printing, wall 1,921 s, so it started about 16:10, before the
commit. I did not re-run it (about 30 min of CPU). The other one-step rows and all ten-fold rows
carry the sentinel. Fixture 7's are dated after the commit, and the folds logs show the committed
`_target` hash. `_target` does not cover the basis fill in `solve_per_horizon` (see n2), so the
16:27 iterative folds rows are not strictly pinned either. They do equal the HEAD re-run.

Fix: re-run the eight iterative one-fold rows, and one-step fixture 7, on the committed tree with
the sentinel harness. Record those values, then recompute every percentage in the
`PATH_SLOT_BYTES` comment (`hazard.py:2026-2034`), the cap row of
`docs/technical-reference/longitudinal-tmle.md:1646`, and the plan's "c2 measurements" table and
paragraph. The constants stay either way (HEAD margins 18 to 53 per cent, inside the test's 5 per
cent floor and factor 2).

### m1. Minor (c2). "15 to 23 per cent except the 44-column fixture" is wrong even on the recorded rows

`hazard.py:2031-2033` and `longitudinal-tmle.md:1646` say the prediction exceeds every peak by
"15 to 48 per cent (15 to 23 per cent except the 44-column fixture)". On the committed `PEAKS`
values, the non-44-column margins reach 27.0 per cent (fixture 7 iterative, 290.4 / 228.7). Fixture
5 iterative gives 26.3 per cent and the ten-fold rows 25.1 to 25.6 per cent. Checked by evaluating
`path_peak` on all 24 rows. M1's re-record moves these numbers again, so recompute after it.

### m2. Minor (c2, R2). The public `hazard_inputs` lost H17 on multi-node panels

`hazard_inputs` is in `hazard.__all__` (`hazard.py:146`). On a multi-node panel it calls
`_path_inputs`, which now calls `path_slots(data, plans, capped=False)` (`hazard.py:1759`). Before
the change, a direct call refused above 2 GiB. Now it never refuses. Within the estimator this is
safe. I checked every route that reaches `_path_inputs`:

- the fit's targeting: `_run_hazard(prepared, plans, ...)` at `estimator.py:7131`, whose
  `(prepared, plans)` were capped with the override at `estimator.py:7265` in the same draw;
- the MTP subset: `shared` is a subset of `plans`, so it has fewer paths;
- the truncation replay: `_refit_bound` passes `result.data` and `recipe.plans`, the fit's own,
  at `estimator.py:10937`;
- bootstrap replicates (`copy.copy(self)`, `estimator.py:7731`) and refuters (`result.estimator`):
  full fits, so they re-run the preflight with the stored value;
- `SurvivalCTMLE` (`collaborative.py:185`) and the drift module, which refuse a treatment at
  several nodes and so never reach `_path_inputs` multi-node.

The existing guard on the exported entry point is still gone, which R2 ("keep the existing
guard") does not cover. Two fixes would close it. One is to give `hazard_inputs` a keyword
(`capped=True` default, the estimator passing `False`). The other is to state in its docstring
that it does not check H17 and that callers must call `path_slots` first.

### m3. Minor (c2). The `LTMLE` docstring widens the scope of `max_memory_bytes`

`estimator.py:8879-8888` says the limit applies to "a `survival_model="hazard"` fit with a
treatment decision at several nodes", and that "every other fit ignores it". A multi-node hazard
fit with covariates after baseline (X70 (b2)) also has a treatment at several nodes, but it builds
no paths and ignores the value (`estimator.py:6336-6338`). A fit with only static arms or rules is
enumerated but can never be capped. The plan (J2c, "The override"; design review 5(d)) asks the
docstring to name the exact reach: "no covariate after baseline and a known-policy regimen".
Add those two conditions.

### m4. Minor (c2). No test of the facade statement

The plan says "The `CausalStudy` facade guards at the default, and its refusal names
`LTMLE(max_memory_bytes=...)`" (design review 5(e)). By construction the facade builds `LTMLE`
from `method.estimator_kwargs`, which has no `max_memory_bytes` (`study.py:7074-7099`), so it uses
the default. The refusal text is built in `hazard_path_cap_refusal`. I did not check whether the
facade rewraps the `CapabilityError` and no test pins this. Add one small facade test, or remove
the claim from the plan.

### n1. Nit (tests). The m1-style mutation of the preflight call site is caught only by the raised case

Mutation run (scratch copies; the conftest guard needs a non-`src` path, so each copy was imported
from `<copy>/lib`): with the override dropped at `estimator.py:6345`,
`test_h17_max_memory_bytes_replaces_the_limit_in_both_directions[False]` still passes. The
`_fit_draw` call site (`:7265`) refuses with the override before any learner, so the one-byte-below
refusal still occurs. The mutation is caught by `[True]` and by
`test_h17_a_fit_admitted_by_max_memory_bytes_runs_to_the_end`, so the plan's control holds. This
is informational only.

### n2. Nit (evidence). The sentinel hashes `_target` only

`peaks.py` hashes `hazard._target.__code__`. The c1 basis change is in `solve_per_horizon`, so a
run on a tree without it carries the same sentinel. M1's stale rows had no sentinel at all, but
the 16:27 folds run would not have been caught either. Hash `solve_per_horizon` too, or record
`git rev-parse HEAD` plus a dirty-tree flag, as the plan's harness section asks for the timed
arms.

### n3. Nit (c2). The refusal with an override prints the budget to one decimal in GiB

`hazard.py:2121-2125`: `max_memory_bytes=1073741823 (1.0 GiB)` beside a predicted peak printed to
0.1 GiB can read as "1.0 above 1.0" near the boundary. The exact byte count is printed, so nothing
is lost. Optional: print the peak in bytes too when an override is set.

## What was checked, and how

**c1, bitwise.** I read every caller of `_target`, `_cell_fits` and `_bounded_records`:
`target_regimens` (`hazard.py:4020-4038`), `target_mtp` (`:4196-4223`) and `target_hazard_msm`
(`:4369-4386`, builds its own `_Report` from the `walk_curve` state). `hazard_backward.py`,
`collaborative.py`, `separable.py` and `drift.py` call `walk_curve`, `solve_per_horizon` or
`influence` directly and never `_target` or `_cell_fits`. Their only change is the basis fill
inside `solve_per_horizon`. `influence` returns fresh arrays (fancy-indexed levels,
`curves * weights`), so computing it in `_target` straight after each solve, rather than in
`_cell_fits` after all solves, reads the same state and inputs (`inputs` is not mutated by later
solves). The basis is `np.empty((size, *leading.shape))` with `float64`. `direction` returns
`float64` from `np.zeros_like(state.logits)`. Its rows are assigned by copy, and `np.asarray(list)`
gives the same C-contiguous `float64` stack. `enumerate(basis)` in `_secant_step` yields views
with identical values.

End-to-end check (`scratchpad/bw/bw.py`, n = 3,000, logistic learners, both arms in fresh
processes with `PYTHONPATH` set to each worktree's `src` and `cleverly.__file__` recorded): every
`RegimenFit` `psi_scaled`, a SHA-256 of `influence_curve_scaled`, the hazard record (`n_iter`,
`trace` repr, score hash, `best_iterate`, `share_clipped`), and every estimate's psi and se. They
were equal on main and the candidate for:

- held design per-horizon at `iterate="last"` and `"best"`;
- two competing causes;
- one-step;
- `step_bound=0.05` (the `_bounded_hazard_step` path);
- three folds;
- multi-node coin plus "always", in both targeting modes.

`result.diagnostics.truncation_curve(bounds=[0.005, 0.02, 0.05])` was also CSV-identical on the
held per-horizon and multi-node iterative fits. MTP, MSM and node-bounded fits were not part of
this script. They were covered by the passing suites below, which pin values against exact laws
but not bitwise.

**c1, retention.** The per-horizon branch keeps `levels[:, :, h:h+1].copy()` and
`curves[:, :, h:h+1].copy()` and deletes the state and the full arrays. The `HazardFit` record
holds no array of the state (fields read at `hazard.py:1097-1180`: scores, traces, levels at the
initial fit). `best.state` lives inside `solve_per_horizon` and goes out of scope on return. The
one-step branch keeps the full `(R, J, H, n)` arrays, as the baseline did, because they serve
every horizon.

**c1, tests.** `test_e5_each_horizon_state_is_released_before_the_next_horizon` failed under two
mutations: states held in a local list (`held.append(state)`), and views kept instead of copies.
It passes on the candidate.

**c2, threading.** The three estimator call sites (`estimator.py:6345` preflight, `:6706` preview
`_plan_draw`, `:7265` `_fit_draw`) pass `self.max_memory_bytes`. The attribute defaults to `None`
on `_SequentialEstimator` (`:5048`), so `SDR` and `IPSI` read `None`. `_planned_fits` reaches the
preflight and `_plan_draw`. `_unpreviewed_checks` lists `path_slots`, unchanged. Each of the four
mutations (one call site to default, or `_path_inputs` to `capped=True`) failed at least one new
test:

- `:6345`: 2 tests;
- `:6706`: `runs_to_the_end`;
- `:7265`: 2 tests;
- `_path_inputs` to `capped=True`: `runs_to_the_end`.

Dropping the `PATH_STATE_BYTES` term from `path_peak` failed the PEAKS test on every row.

**R2.** `PATH_PEAK_LIMIT`, `API_REDIRECTION` and the reason text are kept at the default. The
remedy gains "or pass LTMLE(max_memory_bytes=...) a limit the machine can hold", and an explicit
value replaces "the limit of 2 GiB" by "max_memory_bytes=N (x GiB)". This matches the plan and
`scope-and-refusals.md:628`. Constants are unchanged. Validation is `check_max_memory_bytes` at
construction, tested with 0, -1, 1.5, True and "2GiB".

**Shared-test edits.** `captured_targets` in `test_hazard_mtp.py` records the returns of
`walk_curve` and `solve_per_horizon`. With a pytest plugin that counts `_final_states`, the four
held-cell tests saw 1, 2 (iterative, two horizons), 1, 1 and 1 states, so none passes vacuously.
In `test_hazard_multinode.py`, `doubled` and `leaking` forward `*args, **kwargs` to the real
`path_slots`. `_path_inputs` resolves the module global, so the mutation still reaches the
targeting slots, and `_from_plan_values` still replaces `_enumerate_paths`. All of these tests
pass with their mutations active.

**Suites.** `test_hazard_multinode.py`, `test_hazard_survival_law.py`, `test_hazard_mtp.py` and
`test_hazard_msm.py` gave 211 passed in 91 s (`-n 2`). `test_documentation_prose.py` gave 25
passed. `python -m tests.prose --path` on the three edited pages listed no unjudged finding.
`ruff check` and `ruff format --check` on the touched files are clean, and no line exceeds 100.

**numpydoc and prose.** The new `max_memory_bytes : int or None` entries in `LTMLE`, `path_slots`
and `hazard_path_cap_refusal` and `capped : bool` follow `name : type`, in signature order.
`_Report` and `_enumerate_paths` are private and carry no Parameters section, as before. `nox -s
docs` was not run (4 shared cores). The `survival.md` sentence is plain and accurate for a
data-scientist reader ("predicted memory use", "higher or lower").

**Not checked.** The J2c-M1/M2/M3 timed and traced acceptance cells and J2c-N1 (not yet run, per
the plan's evidence packet). The studies listing of design review finding 8 (a plan item, not
code). A re-run of one-step fixture 7.
