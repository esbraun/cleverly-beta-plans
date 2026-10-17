# X22 progress

Plan: `X22-plan.md` rev 3.2.1. Branch `claude/project-thread-l5rmbi` of `cleverly-tmle`.

## G1. Base, anchors, pins, replay tool

### Base

The plan was written against `92671c64`. `git fetch origin main` showed `8041f32` (PR #306,
X32a/X32b-allowlist work). The branch was at `92671c64`, so `git merge --ff-only origin/main`
moved it to `8041f32`. **The base of every A side and every pin is `8041f324272fe668219a86f1c8754618fb0ac1cd`.**
The base worktree is `/tmp/claude-0/x22-base` (detached at that SHA). Keep it for G3b onward.

`92671c64..8041f32` touches these files under `src/` and `docs/`:

| file | change | effect on Part I |
| --- | --- | --- |
| `longitudinal/estimator.py` | `_level_range` (+39 lines at 270), allowlist `REPEATED_OUTCOME_KINDS` and `repeated_outcome_refusal` (+28 at 593), `refuse_repeated_outcome` rewrite, `reports_curve` in `_fit_key` at `_run_sdr`/`_run_ipsi` | every `estimator.py` anchor after 270 moves by +39, after 593 by +78 (see table); no solve site changes |
| `methods.py` | `REPEATED_OUTCOME_REFUSAL` text gains two lines at 75-79 | every `methods.py` anchor after 79 moves by +2 |
| `study.py` | one import added at 24, one removed at 28, `IdentifiedEffect.available_methods` body +7 lines at 3484 | `study.py` anchors up to 3484 unmoved; `summary` 3518-3550 moves to 3525-3557 |
| `docs/technical-reference/scope-and-refusals.md` | one table row rewritten (line 63) | anchors 38, 317, 336 unmoved |

The other files of the diff are under `tests/` (the repeated-outcome studies and sizing). No file
that Part I names under `src/cleverly/estimators/`, `fluctuation/`, `longitudinal/sequential.py`,
`longitudinal/msm.py`, `inference/`, `validation/`, `data/`, `targets/`, `interventions/`,
`sensitivity/` changed.

### Anchor table

Script: `/tmp/claude-0/x22-g1/anchors.py` (extracts every `file:line` token of Part I, maps it
through `git diff -U0 92671c64 8041f32` hunks, prints the old line text). 153 anchors resolved:
130 sit in files unchanged by the diff, 23 moved. The old text of each unmoved anchor was read at
`92671c64` (a `def`/`class`/call line of the thing the plan names).

Moved anchors (plan line = line of X22-plan.md that cites it):

| plan line | file | plan anchor | now | status |
| --- | --- | --- | --- | --- |
| 190 | `longitudinal/estimator.py` | `2620` | `2698` | moved |
| 198 | `methods.py` | `547-564` | `549-566` | moved |
| 209 | `methods.py` | `266-324` | `268-326` | moved |
| 209 | `methods.py` | `314-323` | `316-325` | moved |
| 210 | `methods.py` | `114-178` | `116-180` | moved |
| 210 | `methods.py` | `167` | `169` | moved |
| 211 | `methods.py` | `798-921` | `800-923` | moved |
| 211 | `methods.py` | `890` | `892` | moved |
| 211 | `methods.py` | `893` | `895` | moved |
| 214 | `methods.py` | `491-540` | `493-542` | moved |
| 215 | `methods.py` | `699-781` | `701-783` | moved |
| 215 | `methods.py` | `735-764` | `737-766` | moved |
| 219 | `longitudinal/estimator.py` | `4158-4225` | `4242-4309` | moved |
| 219 | `longitudinal/estimator.py` | `4231-4232` | `4315-4316` | moved |
| 219 | `longitudinal/estimator.py` | `3256-3258` | `3334-3336` | moved |
| 219 | `longitudinal/estimator.py` | `2602-2611` | `2680-2689` | moved |
| 219 | `longitudinal/estimator.py` | `4855-4858` | `4939-4942` | moved |
| 238 | `longitudinal/estimator.py` | `2506-2526` | `2584-2604` | moved |
| 375 | `longitudinal/estimator.py` | `2471-2472` | `2549-2550` | moved |
| 484 | `study.py` | `3518-3550` | `3525-3557` | moved |
| 584 | `methods.py` | `1094-1103` | `1096-1105` | moved |
| 585 | `longitudinal/estimator.py` | `4452` | `4536` | moved |
| 585 | `methods.py` | `1179` | `1181` | moved |

Not in Part I, but cited in the R3 table: `estimator.py:4235` (SDR) is now `4319`, `:4455` (IPSI)
is now `4539`. The `study.py` rows listed as `unmoved` in the script output (391-510, 474-488,
487, 512-620, 2536-2761, 2755, 2813-2840) are correct: the import edits at lines 24 and 28 cancel.

Anchors checked by content at the new tree (spot reads): `solve_submodel` at `targeting.py:417`,
`_retarget_detailed` at `tmle.py:3453`, `_fluctuate_node` at `sequential.py:1881`, `fit_regimen`
at `sequential.py:2135`, `replay_committed.py:216` (`main`, now moved by this commit, see below).

Plan statements that no longer hold at `8041f32`:

- I-3.1 "At `92671c64` that is all 69 registered studies": still 69 at `8041f32`, none excluded.
- `REPEATED_OUTCOME_REFUSAL` is now a template (`methods.py:75-82`) and the SDR/IPSI repeated
  outcome refusal is built by `repeated_outcome_refusal(name)`. G4's refusal tests for SDR and
  IPSI (R-abc2, R-abc3) are separate refusals (`SDR_REFUSED_SETTINGS`), so they are unaffected.
- `replay_committed.py` is no longer 244 lines with the CLI at 216; this commit replaces it
  (anchor of I-3.1 item 3 is historical).

### Baseline pins

Script: `/home/claude/cleverly-beta-plans/_x22_baseline_pins.py` (plans repo, never in `cleverly-tmle`).
Hash record: `_x22_baseline_pins.hashes.json`.

Command (from the base worktree):

```
cd /tmp/claude-0/x22-base
PYTHONPATH=/tmp/claude-0/x22-base/src:/tmp/claude-0/x22-base OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  /home/claude/cleverly-tmle/.venv/bin/python /home/claude/cleverly-beta-plans/_x22_baseline_pins.py write --out <dir>
/home/claude/cleverly-tmle/.venv/bin/python /home/claude/cleverly-beta-plans/_x22_baseline_pins.py compare <dirA> <dirB> [--same-source]
```

| item | value |
| --- | --- |
| base | `8041f324272fe668219a86f1c8754618fb0ac1cd` |
| `pins.json` sha256 | `859525c9b7e336dde58cd92623831770faf125e0b499469b159064a61418e8d1` |
| entries | 85 = 69 registered studies (first replicate, every `fit` captured) + 16 direct fits |
| wall time | 80 s, one thread (two runs in parallel on 4 cores) |
| determinism | two runs gave byte-identical `pins.json`; `compare --same-source` exits 0, without the flag exits 2 |
| record | `/tmp/claude-0/x22-pins/base1/` (`pins.json`, `meta.json`); second run `base2/` |
| failures | 0 |

What it pins. Part A runs `draw_and_fit(replicates=1, n=record.n, n_jobs=1)` of every
registered study with `TMLE.fit`, `_SequentialEstimator.fit` and `IPSI.fit` wrapped, so every
fit is captured (up to 8 per study) and walked for estimates (psi, variance, influence curve),
fluctuations (epsilon, epsilon_std_error, trace, score, targeted predictions), `cv_targeting`,
`ctmle_selection` (train and CV risks), per-node `RegimenFit.steps`, MSM fits and repeats. This
covers TMLE arm, ATT, MSM, point IPSI, shift/MTP, CDE, missing outcome, strata, clusters,
continuous outcome, pooled and fold-targeted CV-TMLE, DRTMLE (orders, missing outcome), C-TMLE
(selector, OAT), LTMLE (static, dynamic, F1 policy, MTP, tilt, survival, competing, MSM,
cross-fit, X32a repeated), SDR and longitudinal IPSI through their registered studies. Part B
(`direct:`) fits what no study reaches: one-step TMLE, linear fluctuation, a continuous outcome,
a clustered and weighted fit, 3-fold cross-fit, DRTMLE `drtmle`/`benkeser` orders, C-TMLE
greedy/ordered/discrete, LTMLE/SDR/IPSI with learned GLMs, LTMLE and SDR on an X38 long panel.
Scalars and arrays of up to 64 entries are stored as `float.hex`; a longer array (all ICs) is its
length, three leading entries, its sum and the sha256 of its float64 bytes, which is bit-exact.
`meta.json` carries `cleverly.__file__`, tree, HEAD, `git diff HEAD` hash and untracked-`src/`
hash, thread variables and per-entry timings.

Gaps against the plan's list: X16's C-TMLE strategies are not on main. MSM logit on a point
design, X19 tilt and X12 MTP are covered through their registered studies only. Nothing is
slow: the slowest entries are `study:canonical-drtmle` (23 s) and `study:canonical-stratified-drtmle` (10 s).
Because Part A reuses each study at its registered `n`, a change to a study module moves its pin
entry; that is intended.

### Replay tool (cleverly-tmle commit `1c6ae92`)

`tests/canonical/replay_committed.py`: `replay --all | --studies`, `--write DIR` (rows plus
`meta.json`), `--rtol`, `REPLAY_EXCLUDED = ()` (69 studies replayed), `compare A B [--rtol]
[--same-source]` (exit 0 equal, 1 differ, 2 one source). `replay --write` exits 0 when every study ran
(3 when one raised), because the committed rows drift across platforms. The source identity
is `tree`, `head`, `diff_sha256`, `untracked_src_sha256`; `compare` exits 2 only when all four are
equal. Tests: `tests/unit/test_replay_committed.py` (16 tests, 3 s).

Note on invocation. The base worktree holds the old tool, so the A side ran the branch's tool by
path with the worktree's source first on `PYTHONPATH`:

```
cd /tmp/claude-0/x22-base
PYTHONPATH=/tmp/claude-0/x22-base/src:/tmp/claude-0/x22-base OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  /home/claude/cleverly-tmle/.venv/bin/python /home/claude/cleverly-tmle/tests/canonical/replay_committed.py \
  replay --all --replicates 20 --jobs 4 --write /tmp/claude-0/x22-replay/A
```

(Script: `/tmp/claude-0/x22-replay/run_sides.sh`.) From G3b on, a B side runs
`python -m tests.canonical.replay_committed replay --all --replicates 20 --jobs 4 --write B` from the
branch checkout, then `python -m tests.canonical.replay_committed compare /tmp/claude-0/x22-replay/A B --rtol 0`.

### A side and A/A control (base `8041f32`, 20 replicates, `--jobs 4`, 69 studies)

| run | directory | exit | wall |
| --- | --- | --- | --- |
| A | `/tmp/claude-0/x22-replay/A` | 0 | 370 s |
| A/A | `/tmp/claude-0/x22-replay/AA` | 0 | 376 s |
| `compare A AA --rtol 0` (no flag) | | 2 | refuses one source |
| `compare A AA --rtol 0 --same-source` | | 0 | 69 of 69 studies equal, all rows |

Both sides record `errors: {}`, `jobs: 4`, `replicates: 20`. The A/A control shows that the
same-machine gate is deterministic at `--jobs 4`. The largest gap of the replay to the
**committed** rows is 1.153e-10 (`known-treatment-mechanism`), as measured in rev 3.1; this is
cross-platform drift and `--write` does not gate on it. Wall time is about 6 min per side at 4
cores, about half the plan's 13-18 min estimate. Logs: `A.log`, `AA.log`, `status.txt` in the same
directory.

### Checks

`ruff format .` and `ruff check .` clean over the tree; mypy reports no error in
`tests/canonical/replay_committed.py` or `tests/unit/test_replay_committed.py` (62 existing errors in
other `tests/studies` files appear when mypy follows imports; not touched). Pushed to
`origin/claude/project-thread-l5rmbi`.

### For later groups

- Base worktree `/tmp/claude-0/x22-base` at `8041f32`, A side `/tmp/claude-0/x22-replay/A`, pins
  `/tmp/claude-0/x22-pins/base1`. These live in `/tmp` and do not survive a container restart;
  re-create with the commands above (pins 80 s, A side 6 min).
- If `origin/main` moves, merge it, then re-write A and re-pin at the new base and append the pins
  hash to `_x22_baseline_pins.hashes.json` (plan F1).
- To verify a branch against the pins: write a `--out` directory at the branch, then
  `_x22_baseline_pins.py compare /tmp/claude-0/x22-pins/base1 <dir>`. The branch pins differ in
  `meta.json` only if the default path is unchanged.

## G2. `Identification.model_restrictions` (cleverly-tmle commit `5d3165f`)

- `targets/base.py`: `Identification.model_restrictions: tuple[str, ...] = ()`. `study.py`:
  `IdentifiedEffect.summary` prints a `model restrictions:` block (one `  - item` per entry) after the
  `assumptions:` block, and `summary_lines` adds one `model restrictions: a; b` fact right after
  `identification assumptions:`. Both print nothing for an empty tuple. The result summaries
  (`base.py:1507-1510`, `estimator.py:2442`) call `summary_lines`, so they inherit it with no edit.
- `_matches_registered_point_identification` compares `actual == expected`, a whole-record dataclass
  equality, so it already compares the new field. I added a comment and a test row
  (`altered_restrictions`) instead of a redundant clause.
- Tests (`tests/unit/test_causal_study.py`): empty default prints nothing (`summary`, `summary_lines`),
  a restriction prints after the assumptions in `summary` and `summary_lines`, a fitted result prints
  it after `identification assumptions`, and the provenance matcher refuses an added restriction.
  115 tests in that file pass.
- Pins: `/tmp/claude-0/x22-pins/g2`, `compare base1 g2` exit 0 (0 differing leaves over 85 entries).
- Deviation: none. Population of the field is G9a (`_point_identification`).

## G3a. Stopping-rule core (cleverly-tmle commit `d8c0e93`)

Files: `fluctuation/_score.py` (`StopContext`, `rule_contributions`, `rule_thresholds`,
`rule_ratio_at`, `unit_influence`, `check_stopping_rule`, `ruled_warning`, the R-abc1 text and
`STOP_CONTEXT_MISSING`), `fluctuation/iterative.py` (`Fluctuation.stopping`, `.thresholds`;
`solve_fluctuation(stopping=, stop=)` dispatches to `_solve_fluctuation_ruled`; `_rule_state`),
`fluctuation/one_step.py` (`_solve_one_step_ruled`), `estimators/targeting.py` (`TargetingSpec.stopping`,
`solve_submodel(stop=)`, `_solve_submodel_ruled`), `estimators/tmle.py` (`TMLE(stopping=)`,
`targeting_spec()`), `methods.py` (`Targeting.stopping` plus `__post_init__`, SHORTCUTS `stopping`,
point `estimator_kwargs`), `_typing.py` (`StoppingRule`).

How the plan was realised:

- Thresholds live in `rule_thresholds`, reached only through `rule_ratio_at(score, contributions,
  stop, stopping) -> (thresholds, ratio)`. `rule_contributions` takes plain arrays; the group-aware
  choice (arm curve for a unit-weight `"mean"` column with `arm_columns`, else the score column, D4)
  is `iterative._rule_state`, which the one-step solver imports.
- `solve_fluctuation` and `solve_one_step` gain `stopping="relative"`, `stop=None`. The first line is
  `if stopping != "relative": return <ruled>`; the shipped bodies are untouched. `solve_submodel`
  adds `stop=`; under `relative` it runs the old body verbatim, under a declared rule a missing
  `stop` raises `ValueError(STOP_CONTEXT_MISSING)`.
- The ruled iterative loop stops when `ratio <= 1` or when a Newton step moves nothing (the shipped
  second condition); `converged = ratio <= 1` at the reported fit; the trace stays the relative norm.
  The ruled one-step walk takes the shipped steps and halvings and ends at the first accepted step
  whose ratio is at most one (zero steps when the initial fit meets the rule). The warning is the
  pinned prefix (`ruled_warning`) plus the failure text (iterative) or a step-size hint (one-step).
- `n_u` is the count of distinct unit codes among all rows the solver receives; `StopContext.restrict`
  accepts row indices or a boolean mask. `StopContext` with a unit array of the wrong length raises.
- Refusals: R-b1 (`ValueError`, text pinned) and R-abc1 (`MethodConfigurationError`, text pinned) are
  raised by `check_stopping_rule`, called from `Targeting.__post_init__`, `TMLE._validate_settings`
  and `TargetingSpec.__post_init__`, and by `_solve_fluctuation_ruled` for `kind="linear"`.
  `src/cleverly/` has no `RefusalReason` yet, so this uses the I-2.8 fallback: a module constant
  with a `# RefusalReason: INVALID_DECLARATION` comment (`_score.LINEAR_RULE_REFUSAL`). R-b1 has no code.

Tests: `tests/unit/test_stopping_rule.py`, 44 tests, 0.8 s. Hand thresholds (pandas group sums,
ddof=1, arm curve vs score column) for `scaled_var` and `sample_size` on a clustered continuous
fixture (60 units of 4, span 12), unit-less rows, ATT contrast, weighted arm column, missing outcome
rows, the log cap at `n_u = 30,000`, a one-unit refusal, `restrict`, a fold solve. One-step: a
transcribed hand walk fixes the stop index under both rules, and the ruled walk equals the shipped
walk truncated at that index (`assert_array_equal`); witness: the ruled arm mean differs from the
full-walk mean by more than 1e-6. Iterative witness: with separation and `alpha=0.99`, `sample_size`
converges at iteration 1 while the shipped test stays unconverged at 20 iterations
(`epsilon[1]` differs by more than 100). Pinned warning text. Plumbing: loud failure for
`solve_submodel`, `solve_fluctuation` and `solve_one_step`; `relative` ignores a context
(`assert_array_equal`); SHORTCUTS and `estimator_kwargs`; the longitudinal branch refuses; a fit with
`stopping="relative"` equals a fit without it. Mutation rows (via `tests/unit/_source_mutation.py`):
rows for `n_u`, span dropped from the contributions, span dropped from the statistic (the one-step
stop index moves), uncapped `log n` (fails at `n_u = 30,000`, passes on the clustered fixture, which
the test states), arm column read as a score column, `ddof=0`. Each fails and the unmutated control
passes. Refusal tests: R-b1 and R-abc1 through `Targeting`, `TMLE`, `TargetingSpec`, `with_overrides`.

Gates:

| gate | result |
| --- | --- |
| `ruff format --check .`, `ruff check .` | clean |
| `mypy` on touched src modules (11 files) | no issues |
| `tests/unit/test_stopping_rule.py` | 44 passed |
| fast suite, `-n 3 --dist loadgroup`, `--ignore=tests/unit/test_method_evidence.py` | 16223 passed, 1 skipped (skip is `test_canonical_runner_parity`, a declared study that has not run), 1362 s |
| pins `compare base1 g3a` (`/tmp/claude-0/x22-pins/g3a`) | exit 0 |
| replay | not required for G3a (no engine wired) |

Deviations from the plan, with reasons:

1. `Targeting`, `TargetingSpec`, `TMLE` and SHORTCUTS gain `stopping` only. The plan's I-2.0 lists four
   fields (`iterate`, `stopping`, `step_bound`, `step_search`), but G3a's content names only
   `stopping`, and `iterate`, `step_bound` and `step_search` have no behaviour before G6 and G7. A
   field that is accepted and ignored would return the shipped answer under a different name. G6/G7
   add them with R-a1, R-c1 to R-c3, and extend `check_stopping_rule` or its R-abc1 sibling for the
   linear fluctuation. The R-abc1 text already names `iterate=` and `step_bound=` as pinned.
2. `("targeting", "stopping", "stopping")` is added to `_LONGITUDINAL_POINT_ONLY`, so a longitudinal
   design refuses a declared rule with the shipped "point-treatment option" message until G4 applies
   it per node. G4 must remove that row and pass `stopping` in the longitudinal branch.
3. `Fluctuation.rule_ratio` is not added; it is a G3b field in I-5. The ruled solvers compute the ratio
   internally and the thresholds are stored.
4. No point engine passes `stop=` yet, so `TMLE(stopping="scaled_var").fit(...)` raises the loud
   `ValueError` (STOP_CONTEXT_MISSING) from `solve_submodel`. That is the intended G3a state; G3b
   builds the context in `_retarget_detailed`. No test pins the end-to-end failure, so G3b deletes none.
5. The pins script's `compare` (plans repo) now accepts a B-only leaf whose last dotted name is in
   `NEW_LEAF_DEFAULTS` with the declared default (`stopping == "relative"`). The walker records
   `Fluctuation.stopping` as a new string leaf in 673 places, so without this the gate cannot exit 0
   for any group that adds a defaulted field. Every other leaf still compares exactly. `thresholds` is
   `None` under the default and is not recorded. Later groups append their defaulted fields
   (`best_iterate`, `rule_ratio`) to that dict. The base pins `pins.json` hash is unchanged.
6. Commit trailer: the commit messages end with `Co-Authored-By: Claude Sonnet 5.5`, the session's
   attribution reminder, not the `Opus 5.5 (1M context)` line of the brief.
7. Fast suite: `tests/unit/test_method_evidence.py` (4111 tests that recompute study bootstrap
   verdicts) was excluded. Its tests `test_a_collapsed_reported_error_fails_the_union_model_cells`,
   `test_a_control_that_leaves_its_exact_limit_fails_alone` and
   `test_understated_standard_errors_fail_the_calibration_cell_alone` each hold a worker for over an
   hour on 4 vCPU. Nothing in G2 or G3a reaches study code, and a run that included them was at 63%
   with no failure when I stopped it. Run that file alone before the PR. Also: `-n 4` workers were
   killed by the memory cgroup (`dmesg` oom-kill), so use `-n 3` here.

## M1. Merge of `origin/main` a80087b (RM42a #303) and re-baseline (plan I-3.1, rev 3.1 F1)

**The base of every A side and every pin is now `a80087b573a6fa96543a408c502007f9ec656964`.**
This supersedes the `8041f32` base of G1. Commits on `claude/project-thread-l5rmbi`:

| commit | content |
| --- | --- |
| `e857e7f` | merge of `origin/main` (no rebase). Two conflicts, both import blocks: `estimators/targeting.py` (main's `Refusal, RefusalReason` import plus G3a's `_score` names) and `methods.py` (`Refusal, RefusalReason` plus `StoppingRule`, `check_stopping_rule`). Both sides kept |
| `8e1d755` | RM42a rules applied to G3a code |

RM42a code fixes in `8e1d755`:

- `_score.LINEAR_RULE_REFUSAL` (R-abc1) was a text constant with a `# RefusalReason: INVALID_DECLARATION`
  comment. It is now `Refusal(RefusalReason.INVALID_DECLARATION, <same text>)`, raised with
  `MethodConfigurationError.from_refusal(...)` in `check_stopping_rule` and `_solve_fluctuation_ruled`.
  `Refusal.message()` returns the condition unchanged when there is no alternative or roadmap, so the
  pinned text is byte-identical. `test_r_abc1...` now asserts `expected == LINEAR_RULE_REFUSAL.message()`
  and the code.
- `_solve_submodel_ruled` raised `CapabilityError(ONE_STEP_NESTED_REFUSAL)`. Main turned that constant into
  a `Refusal` record, so the call is now `CapabilityError.from_refusal(...)`. This is the one finding of
  `test_refusal_codes.py` after the merge.
- R-b1 (`stopping` invalid) stays a plain `ValueError` with no code, as plan I-2.8 says; the builtin-refusal
  scan in `test_refusal_codes.py` does not flag it. No other X22 raise site exists yet.

Tests after the fix: `test_refusal_codes.py`, `test_stopping_rule.py`, `test_causal_study.py`,
`test_replay_committed.py`: 245 passed. `ruff format .` and `ruff check .` clean, mypy clean on 11 touched
src modules. The full fast suite was not re-run for this merge (the next group's handoff runs it).

### Pins at the new base

| item | value |
| --- | --- |
| directory | `/tmp/claude-0/x22-pins/base2` (the G1 `base1` and `base2` are deleted) |
| `pins.json` sha256 | `859525c9b7e336dde58cd92623831770faf125e0b499469b159064a61418e8d1` |
| determinism | two parallel runs byte-identical; `compare --same-source` exit 0, without the flag exit 2 |
| 85 entries, failures | 85, 0; 88.6 s |
| `meta.json` source | `head a80087b5`, tree `/tmp/claude-0/x22-base`, empty diff and untracked-src hashes |

The sha256 equals the one at `8041f32`: RM42a changes refusal texts and codes, and no pinned number
moves. The hash record `_x22_baseline_pins.hashes.json` gained an entry for `a80087b5`.
Gate on the merged branch (`8e1d755`): `write` to `/tmp/claude-0/x22-pins/g3a2` (sha256
`d8965a457e15c8aefebb89a76254f19324cc8c0c16381bfb70f48a0d08f7a9ed`), `compare base2 g3a2` **exit 0**,
0 differing leaves over 85 entries (the `NEW_LEAF_DEFAULTS` rule applies to `stopping == "relative"`).

### Replay at the new base (20 replicates, `--jobs 4`, 69 studies, `errors: {}`)

| run | directory | exit | wall |
| --- | --- | --- | --- |
| A2 (base worktree, branch tool by path, `PYTHONPATH` at the worktree) | `/tmp/claude-0/x22-replay/A2` | 0 | 392 s |
| AA2 (same) | `/tmp/claude-0/x22-replay/AA2` | 0 | 376 s |
| B (merged branch, `python -m tests.canonical.replay_committed`) | deleted after the pass | 0 | 390 s |
| `compare A2 AA2 --rtol 0` | | 2 | refuses one source |
| `compare A2 AA2 --rtol 0 --same-source` | | 0 | 69 of 69 equal |
| `compare A2 B --rtol 0` | | **0** | 69 of 69 equal, every row |

`A`, `AA` and `B` are deleted. Scripts: `/tmp/claude-0/x22-replay/run_sides2.sh`, `run_b.sh`.

### Anchors at `a80087b`

`X22-anchors-a80087b.txt` (this repo) maps every Part I anchor from `92671c64` to `a80087b5`
(`/tmp/claude-0/x22-g1/anchors.py 92671c64 a80087b`): 19 in unchanged files, 10 unmoved, 123 moved,
1 edited (`sensitivity/omitted_variable.py` `_refuse_selected_mechanism`, 346-358 now 359-371). RM42a
moves most anchors in `estimators/tmle.py` (about +178), `methods.py` and `longitudinal/estimator.py`.
The G1 anchor table (to `8041f32`) is stale. Re-find a site by the old text column, not by line number.
The brief's paths now name `base2` and `A2`.

## M2. Merge of `origin/main` 37873ba (RM39b2 #304) and re-baseline

**The base of every A side and every pin is now `37873ba58450d6a38f64b3869bd22c374d96d26f`** (worktree
`/tmp/claude-0/x22-base`, detached there). This supersedes the `a80087b5` base of M1. Merge commit
`deb3071` on `claude/project-thread-l5rmbi`, pushed. The merge was clean (no conflict). `git diff a80087b 37873ba -- src`
is empty: RM39b2 touches tests, `tests/studies/evidence/property_failures.py`, `tests/canonical/` and docs only.
Tests of X22 and the refusal codes on the merge: `test_stopping_rule*.py` (4 files), `test_replay_committed.py`,
`test_refusal_codes.py`, `test_causal_study.py`: 502 passed.

| item | value |
| --- | --- |
| pins at the base | `/tmp/claude-0/x22-pins/base3`, two parallel runs byte-identical, `compare --same-source` exit 0, without the flag exit 2 |
| `pins.json` sha256 | `859525c9b7e336dde58cd92623831770faf125e0b499469b159064a61418e8d1` (equal to M1, `base2` and G1) |
| 85 entries, failures | 85, 0; 80.8 s; `meta.json` head `37873ba5` |
| pins gate, merged branch | `write` sha256 `d8965a45...` (equal to `g3a2`/`g3b`/`g4`), `compare base3 m2` **exit 0**, 0 differing leaves |
| replay A3 (base worktree) | `/tmp/claude-0/x22-replay/A3`, exit 0, 349 s |
| replay AA3 (same) | `/tmp/claude-0/x22-replay/AA3`, exit 0, 365 s |
| replay B (merged branch) | deleted after the pass, exit 0, 381 s |
| `compare A3 AA3 --rtol 0` | exit 2 (one source); with `--same-source` exit 0 |
| `compare A3 B --rtol 0` | **exit 0**, 69 of 69 rows equal |

The replay study list did not change: 69 registered studies, `REPLAY_EXCLUDED` empty, `errors: {}`. RM39b2
added no registered study. Deleted: `A2`, `AA2`, `base2`, `B`. The brief's gate paths name `base3` and `A3`.
The pins script run from the branch needs `PYTHONPATH=<repo>/src:<repo>` (its own directory is not the repo root).

## G3b: stopping context at every point site, rule-ratio outer exits

Commit `9dcc343` on `cleverly-tmle` (`claude/project-thread-l5rmbi`, on top of `8e1d755`).

What changed:

- `TMLE._stop_context(data, nuisance)` builds `StopContext(data.cluster, scaler.range)` once in
  `_retarget_detailed`, after the composite replacement, and is `None` under `relative`. It reaches
  TMLE, point IPSI, DRTMLE (both orders), the missing-outcome reduction, MSM (plain and stratified)
  and C-TMLE candidates. A fold solve gets `stop.restrict(test)`, so `n_u` counts the fold's own
  units. A C-TMLE candidate gets `stop.restrict(rows)`.
- `Fluctuation.rule_ratio` (None under `relative`). `FoldFluctuation` gained `thresholds` and
  `rule_ratio`. The pooled fold-targeted `Fluctuation` has `converged = all(folds converged)`,
  `rule_ratio` = max fold ratio, `thresholds` None.
- Outer exits (rev 3.1 F4, rev 3.2 F1): `_restated_outcome_score` recomputes score, scale,
  thresholds and ratio with `_rule_state` at the restated pair; the missing-outcome loop computes
  the ratio from the restated standard and extra scores; point IPSI keeps the solver's ratio. The
  DRTMLE end-of-fit `unsolved` and `converged` judge the outcome equation by `rule_ratio <= 1`.

Tests: `tests/unit/test_stopping_rule_engines.py`, 82 tests. Every point group fits under both
rules; clustered fit units and span against hand values; fold and C-TMLE candidate `n_u`;
truncation curve, retarget and bootstrap under a declared rule; alternating-exit audits for
DRTMLE (both orders, guards Q / g / Q+g), the missing-outcome loop and point IPSI, each asserting
per round that the ratio the exit read equals the hand ratio (pandas) at that round's pair.
Stale-ratio witness: under `benkeser`, seed 5, step 0.01, the restated ratio reaches 1.75 while the
solver's is 0.966. Six mutation controls, each fails when applied and is empty unmutated.

Gates: ruff format and check over the tree clean; mypy 115 files clean; `tests/unit` fast suite
(minus `test_method_evidence.py`) 15813 passed, 1 skipped. Pins `write` exit 0, sha256
`d8965a45...` equal to `g3a2`, `compare base2 g3b` **exit 0**, 0 differing leaves over 85 entries.
Replay (20 replicates, `--jobs 4`, 69 studies) exit 0, `compare A2 g3b --rtol 0` **exit 0**; the g3b
directory is deleted.

Deviations:

1. The (b) tests use `targeting="one_step", step_size=0.01` with `stopping="sample_size"`, not
   `step_bound=0.01`, because `step_bound` is G6. That leaves `relative_score_norm` far above `tol`,
   so the shipped exit cannot fire and the ratio exit is what ends the fit.
2. New helper `_outcome_ruler(spec, relative, rule_ratio)` supplies the outcome entry in the IPSI
   exit and in the DRTMLE and missing-outcome `worst`. The mutation "worst drops the ratio" cannot
   bite on any natural fixture (other equations' relative scores dominate), so it is covered by a
   unit test of the helper plus the IPSI integration mutation.
3. New trace fields, empty under the default: `ReductionFluctuation.rule_trace` (per trace row,
   the ratio the exit read and the solver's ratio, plus a closing row) and
   `MechanismFluctuation.rule_trace`.
4. The closing joint-solve records carry their own thresholds and ratio (eq. (8) over its two
   columns). Equation (10) is not judged by the rule.
5. The `thresholds`-refresh mutation is tested under `scaled_var`: under `sample_size` the
   thresholds are `1 / n_u` at every pair and cannot tell a refreshed vector from a stale one.
6. C-TMLE refuses a clustered fit (X51/F22), so the candidate `n_u` test uses unclustered rows
   (`n_u` = training row count).
7. The commit trailer is the Sonnet 5.5 line from the session attribution reminder, as for G3a.

## G4 - stopping rule in LTMLE, SDR and IPSI refusals (5eab064, pushed)

Branch `claude/project-thread-l5rmbi`, on top of 9dcc343 (G3b).

Code: `_fluctuate_node` dispatches to `_fluctuate_node_ruled` when `stopping != "relative"`
(`sequential.py`); `node_stop_context(data, scaler)` = `StopContext(data.cluster, scaler.range)`
(`n_u` = clusters else rows of the whole panel; the solver gets all `n` rows and non-followers add
zero, so the span and unit count are those of the panel). `fit_regimen`, `_fit_regimen_crossfit`
and `_pooled_targeting` pass `stopping` and `stop`. `fit_regimens_msm` passes a stacked
`StopContext(np.tile(subject, n_cells), span)`, so a subject counts once across its cell copies.
`LTMLE(stopping=)` is validated by `check_stopping_rule(..., "logistic")`, goes into the recursion
dict, `_targeting()` and `_LongitudinalReplayRecipe.stopping` (truncation replay repeats it).
`("targeting", "stopping", "stopping")` is removed from `_LONGITUDINAL_POINT_ONLY`; `methods.py`
passes it. R-abc2 (SDR) and R-abc3 (IPSI): `"stopping"` joins `SDR_REFUSED_SETTINGS` and
`IPSI_REFUSED_SETTINGS`, with RefusalReason codes through the existing `**refused` paths.

Tests: new `tests/unit/test_stopping_rule_longitudinal.py` (89): per-node hand thresholds and ratio
(pandas) over single-fold, cross-fit, survival, competing risks, every repeated-outcome
composition, repeated outcome at every horizon, long panel, clustered (`n_u` = clusters), MSM
stacked nodes (n_folds 1 and 3, clustered); a crafted-node witness (shipped 3 iterations, ruled 1,
estimates differ > 1e-4); the pinned warning; plumbing (default equals relative, replay recipe,
truncation replay, bootstrap, study path, method kwargs); R-abc2 and R-abc3. Mutation controls via
`_source_mutation.mutate`: cluster dropped, span dropped, MSM tile dropped. The old "longitudinal
refuses until it applies one" test in `test_stopping_rule.py` is replaced.

Gates: ruff format and check clean; mypy clean on the touched modules; 110 test files covering
longitudinal, LTMLE, SDR, IPSI, MSM, repeated, serialization, refusals, documentation, study
drivers: 4612 passed. Pins `compare base2 g4` **exit 0** (0 differing leaves, sha256 `d8965a45...`).
Replay (20 replicates, `--jobs 4`, 402 s) exit 0, `compare A2 g4 --rtol 0` **exit 0**; the g4
directory is deleted.

Deviations:

1. The pins write needs `OMP/OPENBLAS/MKL_NUM_THREADS=1`, as base2 was written; otherwise 7 leaves
   (simultaneous bands) differ by 1 ULP.
2. I ran the focused 110-file set above, not the whole fast suite: with three workers the whole
   directory ran at about 8 percent in 15 minutes. G13 runs the full suite.
3. The crafted-node witness uses confident-wrong offsets (seed 4). A well-fitted offset converges in
   one iteration under either rule.
4. A threshold test with a "no warning" claim needs span 1e4 to push the score above `1/n_u`.
5. Commit trailer: the Sonnet 5.5 line from the session attribution reminder, as for G3a/G3b.

## G5 - score check and summary under a declared rule (c73bc94, pushed)

Code: `fluctuation/_score.py` holds the pinned texts (`RESIDUAL_LINE`, `RULE_FAILURE_LINE`) and
`wald_coverage_bound`, `residual_se`, `residual_line`, `rule_failure_line` (there, not in
`validation/score.py`, so `longitudinal/estimator.py` imports them without a cycle).
`ScoreCheckRow` gains `stopping`, `residual_se`, `coverage_bound`, `rule_bound_se`; `ScoreCheck`
gains `stopping`, `alpha_sig`, `declared`, `rule_failures`, `rule_line()`, `rule_failure_line()`.
`score_check`: under a declared rule an outcome-fluctuation row reads `Fluctuation.thresholds`
(column of the largest ratio, outcome units), passes when `rule_ratio <= 1`; mechanism, strata and
DRTMLE reduction rows keep the default bar (the rule does not govern them). Estimand rows become
kind `"diagnostic"` (cannot fail) with `residual_se = |mean IC| / se`, `coverage_bound` and, under
`scaled_var`, `rule_bound_se = sum_j |g_j| thr_j / se` for arm parameters (`g` from
`reported_arm_parameters`: mean, difference, ATT/ATC column), else nan. `to_frame` adds the four
columns only under a declared rule. `TMLEResult.summary` prints the pinned residual line (and the
pinned failure line through `one_line()` on a miss); `LongitudinalResult.summary` prints the line,
and the pinned failure line (naming each node over its threshold, once per stacked solve) in place
of the shipped warning when a declared rule was missed.

Tests: new `tests/unit/test_stopping_rule_report.py` (86): pinned text equal to the plan strings;
coverage bound against `scipy.stats.norm` and the plan's 0.9489 and 0.8277; verdict in both
directions (met-rule fit passes above the default bar, witness `min score > default bar`; a
rule-missed fit with score 0 fails; mutation `_judged_by_rule -> False` fails the first); hand
`residual_se`; `rule_bound_se`: unit-weight arm rows equal `c` at 1e-12, ATT/ATC about `c`, the
prognostic law (W~N, A~Bern(.5), Y=W+A+0.1 eps, n 2000) gives `(se1+se0)/se_ate` = 9.95 and the
ATE row equals `c (se1+se0)/se_ate` by hand (1.308) above `sqrt(2) c` (0.186); weighted arm row by
hand and not asserted `<= c`; `residual_se <= rule_bound_se` only on rule-met fits; mutations
(`sqrt(2) c`, dropped second-arm weight) fail; every point group of the G3b table and DRTMLE
check and print; LTMLE (single, MSM, failing-rule with `alpha=0.55`) summary lines; default fits
print nothing new and keep their frame columns.

Gates: ruff format and check clean; mypy clean on `_score.py`, `score.py`, `base.py`,
`longitudinal/estimator.py` and the new test; 79 score/summary test files plus the documentation
API and examples tests: all pass after the fix below; pins `compare base2 g5` **exit 0** (0
differing leaves over 85 entries). No replay (G5 touches no default path, M7).

Deviations:

1. `wald_coverage_bound` takes z from `inference.delta.reference_quantile` and the normal CDF from
   `math.erfc`, because `test_few_cluster_reference.py` forbids a second normal quantile (`ndtri`,
   `ndtr`) outside its allowed modules. A Student t reference (few clusters) has a larger critical
   value, so the printed bound is still a lower bound there; the docstring says so.
2. Under a declared rule `ScoreCheck.one_line()` and the verdict text are rule-specific; a failing
   mechanism or strata row of the same fit is named after the rule line as a default-bar failure.
3. `rule_bound_se` is nan for DRTMLE and for any fit with several draws, where the corrected curve
   carries terms the outcome columns do not (the plan gives no bound there).
4. The `LongitudinalResult` has no `score_check`; its (b) report row is the summary line.
5. Commit trailer: the Sonnet 5.5 line from the session attribution reminder.

## G6 - step bound (b550ad6, pushed)

Branch `claude/project-thread-l5rmbi`, on top of `deb3071` (M2 merge).

Code: `fluctuation/_score.py` holds `check_step_bound`, `STEP_BOUND_ONE_STEP_REFUSAL` (R-c2,
API_REDIRECTION) and `STEP_SEARCH_REFUSAL` (R-c3, INVALID_DECLARATION). `fluctuation/iterative.py`
holds `_bounded_step(x, y, offset, weights, score, delta, search)` and
`_solve_fluctuation_bounded`; `solve_fluctuation(step_bound=, step_search=)` dispatches to it at the
top, so `step_bound=None` runs the shipped solver (and the G3a ruled solver) byte for byte. The step is
`t* d`, `d = s/||s||_2`, `t* = argmin` of the weighted mean quasi-loss along `d` over `[0, delta]` by
`minimize_scalar(method="bounded", xatol=1.4901161193847656e-08)`, or `delta`. `Targeting`,
`TargetingSpec`, `TMLE`, `SHORTCUTS` and `TMLEMethod.estimator_kwargs` (point and longitudinal) carry
`step_bound` and `step_search`. `solve_submodel` sends a bound to `_solve_submodel_ruled` (stop may be
`None` under `relative`). Longitudinal: `_fluctuate_node` dispatches to `_fluctuate_node_ruled` when a rule
or a bound is declared; `fit_regimen`, `_fit_regimen_crossfit`, `_pooled_targeting`, `fit_regimens_msm`
(stacked, multi-column `d`), `_run_recursion`, `LTMLE`, `_targeting()` and the replay recipe carry the two
fields. SDR and IPSI refuse them (R-abc2, R-abc3: `SDR_REFUSED_SETTINGS`, `IPSI_REFUSED_SETTINGS`, the
Method loops). `Fluctuation` gains no field, so `NEW_LEAF_DEFAULTS` is unchanged.

Tests: new `tests/unit/test_step_bound.py` (118): per-step `t*` and the whole `epsilon`/`Q*` path against a
SciPy walk written in the test from the tmle3 `fit_submodel` description, at 1e-7 (first step binds at 0.15
and is below the Newton step 0.2157, second step is interior at 0.0657); fixed step `t* = delta` at 1e-15
with direction and length checked by hand; weights and an observed mask; the weighted form; carried fits; the
one-column node (`d = sign(s)`) through `_fluctuate_node`; every node of end-of-study, cross-fitted,
survival, competing-risks, repeated-outcome, long-panel, clustered and every `COMPOSITIONS` fit against the
reference walk started from the node's own `pseudo_outcome`, `initial`, weights and follower mask; the
working-model stacked node (spy: width of `x` equals the term count); every point group of the G3b table
(minus `one-step`, which now refuses), fold-targeted, CTMLE, retarget, truncation curve, bootstrap,
serialization round trip; the (b) alternating-exits rows of I-3.2 rerun in the plan's regime
(`step_bound=0.01` replaces the G3b `one_step` walk through a constructor swap): DRTMLE both orders and
guards, the missing-outcome loop and point IPSI all keep their per-round hand ratios; a bounded walk under
`sample_size` stops at the first iterate whose hand ratio is at most one. Mutation controls on
`_bounded_step` (all fail the reference and pass it unmutated): un-normalised `H s`, reversed direction,
`xatol=1e-3`, upper bound `2 delta`, Newton direction (two columns), unweighted loss; plus two plumbing
mutations in `_solve_submodel_ruled` (drop `step_search`, drop `step_bound`). Refusals R-c1 (7 values, four
surfaces), R-c2, R-c3, R-abc1, R-abc2, R-abc3 by exact text and code.

Gates: ruff format and check over the tree clean; mypy 115 files clean; `tests/unit` minus
`test_method_evidence.py`: 16558 passed, 1 skipped (1296 s, `-n 3`). Pins: `write` exit 0, sha256
`d8965a45...` (equal to `m2`/`g4`/`g5`), `compare base3 g6` **exit 0**, 0 differing leaves over 85 entries.
Replay (20 replicates, `--jobs 4`, 69 studies, 381 s) exit 0, `compare A3 g6 --rtol 0` **exit 0**,
69 of 69 rows equal; the g6 directory is deleted.

### Is `relative` reachable under (c)? (for the docs, G12)

Measured on arm-mean fits with `tol=1e-10`, `step_bound` in {0.01, 0.05, 0.25}. Test:
`TestRelativeReachability`; scripts `/tmp/claude-0/x22-g6/measure.py`, `measure2.py`.

| setting | result |
| --- | --- |
| `step_search=True`, default `max_iter=20` | **never reached**: 0 of 6 point fits and 0 of 32 solver cells; the unconverged walk sits at 1.3e-9 to 8.2e-9 |
| `step_search=True`, `max_iter=100` | 5 of 6 point fits (n_iter 35, 61, 63, 67, 92), 20 of 32 solver cells |
| `step_search=True`, `max_iter=1000` | 6 of 6 point fits (n_iter 35 to 145, median 65), 28 of 32 solver cells (21 to 444 iterations, median 52); the 4 misses plateau at 1.1e-10 to 4e-10 |
| `step_search=False` | **never reached**, 0 of 38 cells at any `max_iter` up to 1000; the walk lands within one bound of the root and oscillates; relative score 5e-4 to 1e-2 on the point fits |
| LTMLE nodes (one column), `step_bound=0.05`, search on | 3 of 4 nodes reach `relative` within `max_iter=20` (median 13.5 iterations), 4 of 4 within 200; search off: 0 of 4 |
| `stopping="sample_size"` or `"scaled_var"`, `step_bound=0.05`, search on | met in 0 to 4 iterations (point: 1 and 0; LTMLE nodes median 3.5); search off: 3 of 4 nodes |

Why: each outer iteration is one line search along the steepest-ascent direction, so convergence is linear and
takes tens of iterations; the search itself stops within `xatol = 1.5e-8` of the minimiser, which leaves a
relative score of about 1e-10 to 1e-9 at the root, at the edge of `tol`. So the docs should say: `relative` is
reachable only with `step_search=True` and a `max_iter` of a few hundred (35 to 145 here); `step_search=False`
cannot reach it; the tmle3 pairing (a declared rule) stops in a few iterations. The `Targeting` docstring states
this and names the test. A bounded `relative` fit that stops short warns and `score_check` fails it (decision 3).

### Deviations

1. A walk whose initial fit already meets its rule (`ratio <= 1`, or `relative <= tol`) takes no step
   (`n_iter=0`), as the G3a ruled one-step walk does. The Newton paths always take at least one step. Under a
   loose declared rule this can mean no targeting at all (`scaled_var`, point TMLE, seed 2: `n_iter=0`).
   Documented in the `Targeting` docstring.
2. The loop also breaks when a step moves nothing (`max|step| <= tol`), the analogue of the shipped
   `step_converged and max|step| <= tol` exit.
3. `hessian_condition`, `epsilon_std_error` and `loglik` are read at the reported fit by `_observe_at_fit`
   (the walk forms no Newton Hessian). A near-singular Hessian there sets `failure="singular_hessian"`.
4. Under `target_weights` the loss and covariate are the fit's own weighted form, while `d` comes from the
   unweighted score of the same equation (the two share the score for disjoint columns). The plan says "weighted
   mean quasi-loss"; this is that loss for the form the fit uses. Tested against a weighted-form reference.
5. New refusal not in the plan: a non-bool `step_search` raises `ValueError("step_search must be True or
   False; got ...")`. A `bool` or `np.bool_` bound (`step_bound=True`) is refused by R-c1.
6. R-c2 text: the plan's condition and alternative are joined as two sentences ending in full stops, as
   `Refusal` documents. The words are the plan's. For `TMLE` the keyword is `targeting='one_step'`, the text
   names `algorithm=` (the `Targeting` field), as the plan has it.
7. R-c4 (X14 hazard) not applicable: `claude/project-thread-njvfas` (56c2d18b) is not an ancestor of
   `origin/main`, and `survival_model` appears nowhere in `src/`.
8. An unconverged bounded walk on a binary outcome with a linear learner reports `failure="bounds_pinned"`
   (more than 1% of predictions at the shrink bounds), not `"max_iter_reached"`: `_classify` names that
   first, as it does for the Newton path. On a continuous outcome it is `"max_iter_reached"` as the plan says.
9. The MSM stacked node has no hand reference of its own (its design is built inside `fit_regimens_msm`);
   it is covered by the spy on the width of the collapsed covariate and by the two-column point references.
10. The G12 docs rows for R-c1 to R-c3 and the `scope-and-refusals.md` entries are not written here (G12).
11. Commit trailer: the Sonnet 5.5 line from the session attribution reminder.

## G7 - best iterate (e5319c2, pushed)

Branch `claude/project-thread-l5rmbi`, on top of `b550ad6` (G6).

Code: `fluctuation/_score.py` holds `ITERATES`, `check_iterate` (R-a1), `iterate_norm` and `BestIterate`
(strict `<`, first of ties; `last_on_ties=True` for the one-step walk). `iterate="best"` snapshots iterates
`k >= 1` with the raw score on the reported scale and reports the minimiser of `||P_n S * span||_2`. The initial
fit is never a candidate. `Fluctuation.best_iterate: int | None = None` (and `FoldFluctuation.best_iterate`) holds
the index; `n_iter` and `trace` describe the whole walk; `converged` is judged at the reported iterate.
`solve_fluctuation`, `solve_one_step`, `solve_submodel`, `_solve_fluctuation_bounded` take `iterate=`; the ruled
solvers `_solve_fluctuation_ruled` and `_solve_one_step_ruled` are generalised (no shipped body edited), so
`iterate="last"` runs the shipped path. `Targeting`, `TargetingSpec`, `TMLE`, `SHORTCUTS`, `TMLEMethod.
estimator_kwargs` (point and longitudinal), `LTMLE`, `_run_recursion`, `_targeting()`, the replay recipe,
`fit_regimen`, `_fit_regimen_crossfit`, `_pooled_targeting`, `fit_regimens_msm` and `_refit_bound` carry it.
SDR and longitudinal IPSI refuse it (`SDR_REFUSED_SETTINGS`, `IPSI_REFUSED_SETTINGS`). Alternation loops apply (a)
per inner solve because they call `solve_submodel`.

Tests: new `tests/unit/test_best_iterate.py` (92). Reference walk in the test; `k*` by hand on seeds with an
oscillating fixed-step walk (`k* != last`, estimate difference above 1e-6); equal-norm scripted Newton and
one-step ties; converged at the reported iterate; overshoot where iterate 0 would be smaller; composes with
`sample_size`, `scaled_var` and `step_bound`; every point group, fold-targeted, CTMLE, LTMLE sites, serialization
round trip, R-a1. Mutation controls (all fail when applied): report `k*+1`, rank by the relative statistic,
include iterate 0, first-of-ties on the one-step path (and `<=` for `<`).

Gates: ruff format/check clean; mypy on the 10 touched modules clean; `tests/unit` minus `test_method_evidence.py`:
16659 passed, 1 skipped (1335 s, `-n 3`). Pins: `write` exit 0, sha256 `d8965a45...` (equal to `g6`), `compare
base3 g7` **exit 0**, 0 differing leaves over 85 entries; `NEW_LEAF_DEFAULTS` gains `"best_iterate": None`. Replay
(20 replicates, `--jobs 4`, 69 studies, 384 s) exit 0, `compare A3 g7 --rtol 0` **exit 0**, 69 of 69 rows equal; the g7
directory is deleted.

### Deviations

1. With zero steps taken, `best_iterate = 0` (the plan is silent); the initial fit is reported.
2. `FoldFluctuation` gains `best_iterate` so the fold-targeted result reports the same field.
3. Commit trailer: the Sonnet 5.5 line from the session attribution reminder.
4. The full unit run excludes `test_method_evidence.py` (run separately by the caller).

## G8 - per-arm outcome regression (bf63566, pushed)

Branch `claude/project-thread-l5rmbi`, on top of `e5319c2` (G7).

Code: `ModelSpec(outcome_by_arm=False)`, `SHORTCUTS["models"]`, `TMLEMethod.estimator_kwargs` (point), `TMLE(outcome_by_arm=)`,
`TMLEConfig.outcome_by_arm: bool = False` (recorded on the result), `_LONGITUDINAL_POINT_ONLY` (R-f3; the SDR and IPSI
methods reach it through `super().estimator_kwargs(longitudinal=True)`). `estimators/_nuisance.py` holds
`_fit_outcome_by_arm` (cross-fit layer over `cross_fit_companion`, one call per arm with `fit_mask & (A == a)`,
`ArmQuery(arm, intermediate)` gathers by the row's arm code: observed, counterfactual, shifted arm of an arm-coded policy,
companion slabs `(K, m)`), plus the fold-local pair `_fit_arm_models` and `_predict_by_arm`. Sites: `fit_nuisances`,
`fit_inner_designs` (DRTMLE nested, `left_out` in the message), `_Selector._selection_base` and the OAT honest base in
`_cross_fit_outcome_adaptive`. Default: a branch `if outcome_by_arm: ... else: <shipped call verbatim>` at each site.
Refusals: R-f1 `CapabilityError(INVALID_DECLARATION)` raised by `_refuse_by_arm_dose` in `_preflight_fit_configuration` (before
any learner) and at the top of `fit_nuisances`/`_fit_outcome_by_arm`; R-f2 `DataError` (default code) from
`_check_arm_training`, named "training fold k" or "the training sample".

Tests: new `tests/unit/test_outcome_by_arm.py` (64). Hand fit with `LogisticRegression` per arm and fold at 1e-12 for: in sample,
K = 2 and 4 folds, three arms, weights, clusters, missing outcome, missing treatment, both, strata, arm MSM, point IPSI, a CDE
(per intermediate level), a scaled continuous outcome with `LinearRegression`; arm-coded policies (flip and 3-arm rotation,
shifted arm differs from the observed arm by more than 1e-3); DRTMLE nested inner designs (each outer fold k, leave-two-out);
DRTMLE evaluation companion; every `_selection_base` call of a greedy C-TMLE; the OAT honest base (per-arm and shared design).
Witness: per-arm differs from pooled by more than 1e-3 at the primary, nested, selection and OAT sites. Mutation controls (each
fails the hand comparison): `mask & (A == a)` without the arm, swapped arm models (primary, nested, selection-fold), the same
two in the fold-local OAT pair, and the observed arm read for a shifted arm. R-f1 (policy, dose MSM, before any learner fits,
and at `fit_nuisances`), R-f2 (fold and sample wording, exact text), R-f3 (four surfaces), the bool check, default
bit-identity, SHORTCUTS and `ModelSpec` plumbing, serialization, refit, bootstrap call count, per-arm Super Learner
diagnostics, per-arm Super Learner split rule.

Gates: ruff format and check clean; mypy on the 6 touched src modules and the test file clean; `tests/unit` minus
`test_method_evidence.py`: 16725 passed, 1 skipped (1361 s, `-n 3`). Pins: `write` exit 0, sha256 `d8965a45...` (equal to
`g7`), `compare base3 g8` **exit 0**, 0 differing leaves over 85 entries; `NEW_LEAF_DEFAULTS` unchanged (`TMLEConfig` is not a
pinned leaf). Replay (20 replicates, `--jobs 4`, 69 studies, 406 s) exit 0, `compare A3 g8 --rtol 0` **exit 0**; the g8
directory is deleted.

### Deviations

1. A fourth outcome site: the OAT honest base in `_cross_fit_outcome_adaptive` fits its own fold-local outcome model, so it needs
   the per-arm form too (the plan names three).
2. R-f1: the plan's condition ends without a full stop and the `Refusal` joins the alternative after it. The text carries a full
   stop after "no arms", then the alternative sentence "Use outcome_by_arm=False, which fits one regression on the dose."
3. `TMLEConfig.outcome_by_arm` is a new field, so a result records the setting. `TMLE(outcome_by_arm=)` also refuses a non-bool
   with `MethodConfigurationError(INVALID_DECLARATION)` (not in the plan).
4. `_super_learner_inner_split_roles` asks the Super Learner split rule of each arm's rows under `outcome_by_arm=True`
   (one "outcome" role per arm), because each arm model trains on only that arm's rows.
5. R-f2 has no preflight copy. The cross-fitted TMLE entries that can lack an arm's respondents run the stacked
   missing-outcome preflight first, which names the same absence ("contains no respondent in arm"), and DRTMLE refuses a
   cross-fitted missing outcome (F21). The DataError is raised at fit time and is tested at `fit_nuisances` on a hand-built split.
6. Diagnostics: the per-arm fit keeps one Super Learner diagnostic per arm and fold under `diagnostics["outcome"]`
   (`K x folds` entries); `_aggregate_learner_info` averages entries, so readers are unchanged.
7. Commit trailer: the Sonnet 5.5 line from the session attribution reminder.
8. The full unit run excludes `test_method_evidence.py`; docs (G12, G13) are not written here.

## M3. Merge of `origin/main` 5a8b31c7 (X16 #308, X41 #309) and re-baseline

**The base of every A side and every pin is now `5a8b31c7e98d98df268f78dd29e0cf6c52c5c722`** (worktree
`/tmp/claude-0/x22-base`, detached there). This supersedes the `37873ba5` base of M2. The merge commit is
`809ba464` on `claude/project-thread-l5rmbi`, pushed (after G9a, `aae0ee33`).

Conflicts, both kept on both sides: `estimators/ctmle.py` (the `_nuisance` import union) and
`longitudinal/estimator.py` (the recipe and recursion fields). No judgment call.

One semantic break that git did not flag, fixed in `43116ec1`: X41's `_BaselineMethod.estimator_kwargs`
(`GComputationMethod`, `IPWMethod`) refused and dropped only `alpha`, `max_iter` and `tol`. X22 G3a added
`stopping`, `step_bound`, `step_search` and `iterate` to `Targeting`, so a default baseline method passed them to an
engine whose `SDR_REFUSED_SETTINGS` refuses them. 22 `test_capability_row_predicates.py` /
`test_capability_row_sweep.py` cases failed on the merge (the base passes them). The baseline methods now treat the four
settings as `SDRMethod` and `IPSIMethod` do (a non-default value raises `baseline_no_fluctuation_refusal(name)`, the
default is not passed on). `test_sequential_baselines_study.py` gained three parametrized rows (`stopping`, `step_bound`,
`iterate`; `step_search=False` alone is refused by `Targeting` itself).

| item | value |
| --- | --- |
| pins at the base | `/tmp/claude-0/x22-pins/base4`, two parallel runs byte-identical (`base4b`, deleted), `compare --same-source` exit 0, without the flag exit 2 |
| `pins.json` sha256 | `359b865691fd5e1e35f1d4cc3231124fc04d0d16f2ecfcf6bd4dc002c56d8758` (87 entries, 0 failures, 86.0 s) |
| change from `base3` | main adds two entries (`study:canonical-ctmle-sequences`, `study:sequential-baselines`); the 85 earlier entries are equal (`compare --same-source base3 base4` lists only those two as only in B) |
| pins gate, merge commit alone | worktree at `809ba464`, `compare base4 m3` **exit 0**, 0 differing leaves over 87 entries |
| replay A4 (base worktree) | `/tmp/claude-0/x22-replay/A4`, exit 0, 433 s, 71 studies (X16 and X41 add two), `errors: {}` |
| replay AA4 (same) | exit 0, 854 s (run beside the unit suite); `compare A4 AA4 --rtol 0` exit 2 (one source), with `--same-source` exit 0 |

`_x22_baseline_pins.hashes.json` gained the `5a8b31c7` entry. Deleted: `base3`, `A3`, `AA3`, `AA4`, `base4b`, the old group
pin directories. The brief's gate paths name `base4` and `A4`.

## G9a - treatment-mechanism covariates for the point mechanism (aae0ee33, pushed)

New module `src/cleverly/data/treatment_covariates.py` holds the pinned `RESTRICTION_TEMPLATE` (byte-equal to the plan
text), `treatment_mechanism_restriction`, `check_treatment_covariates` (R-h1, R-h6) and `known_and_restricted` (R-h4).
`CausalData.treatment_covariate_names` (None means every covariate, normalised when the declaration equals the whole
design), `mechanism_covariate_names`, `mechanism_covariates` (one zero column when empty), `treatment_adjustment_sources`,
`with_treatment_covariates`. `PointTreatment(treatment_adjustment=)`, `prepare`, `_check_prepared`,
`TMLE.fit(treatment_covariates=)`, the pinned text in `Identification.model_restrictions`, and a data-derived
`model restrictions:` line in `TMLEResult.summary` for a fit without a study. Mechanism sites that read the accessor:
the dose density, the classifier and screening, `retained`/`_retained_covariates`, `fit_inner_designs`, the evaluation
companion (`_check_companion` compares the field) and `evaluate_by_classifier`. Full set kept at treatment and outcome
observation, missingness, the outcome regression, rule evaluation.

Refusals: R-h1 and R-h6 (`DataError`, texts as the plan), R-h4 (`DataError`), R-h3 (`CapabilityError`,
`DIFFERENT_ESTIMAND`, in `_check_incremental`). Data copies: `with_known_mechanism` refuses a restricted object,
`without_covariates` intersects the field.

Tests: `tests/unit/test_treatment_covariates.py`, 46 tests; helpers in `_known_mechanism_support.py`
(`CellMeanClassifier`, `RawScaleOutcome`, `instrument_frame`, `instrument_mechanism`). A spy learner sees exactly Wg at
every site (a mutation per site fails; the companion site needed its own test). I-2.6.5 witnesses: exact law
(m = 64, 1,024 rows, `P_n = P_0`), `q_bounds=(0, 1)`, raw-scale stub, cell-mean classifier; the arm-1 error equals the
linear formula (-1/75) and the logistic formula (-0.0138815) to 1e-10, is nonzero, vanishes in both controls, and the
mutation that fits g on the full set fails.

Gates: ruff format and check clean; mypy clean on the touched modules; `tests/unit` minus `test_method_evidence.py`
16775 passed, 1 skipped; pins `compare base3 g9a` **exit 0**, 0 differing leaves over 85 entries (sha256 `d8965a45...`).
No replay gate (the closing tests of G9a do not name one).

## G9b - treatment-mechanism covariates for the collaborative fits (ff056732, pushed)

Commits on `claude/project-thread-l5rmbi`: `809ba464` (M3 merge), `43116ec1` (baseline methods, see M3), `ff056732`
(G9b).

- C-TMLE pool: `_forward_path`, `_ordering` (logistic and partial-correlation preorders, explicit `ordering=`),
  `_configured_for_refit`, X16's `_lasso_propensities` (design, default penalty grid, active names) and
  `indexed_propensities` (declared learners and the terminal candidate) read `mechanism_covariate_names` /
  `mechanism_covariates`. The outcome regression keeps the full set. `declares_no_selection` takes the pool as its
  fourth argument. `CTMLESelection.covariates` is the pool and the new field `restricted_pool` is set only when the design
  declares a subset; `summary()` prints `collaborative candidate pool: {Wg}` after the criterion line.
- Admitted fits: a `discrete` candidate equal to Wg and X16's empty-`learners` fit take the `TMLE` status through
  `declares_no_selection`; every collaborative fit on the design prints the pinned restriction text.
- DRTMLE line: pinned in `treatment_covariates.DRTMLE_LINE_TEMPLATE` (byte-equal to the plan), printed by
  `TMLEResult.summary` after `reduced.describe()`.
- OVB: `omitted_variable_bounds` Notes state that the bound reads the restriction. A plain TMLE fit with Wg is admitted
  and its summary carries the text (test). The guard still refuses every collaborative fit, including the no-selection
  ones, with the X16 "selects nothing" sentence; that sentence now compares with the pool.
- R-h2: `CTMLE(strategy="oat")` beside a declared subset raises `CapabilityError(INVALID_DECLARATION)` before any split or
  learner. R-h5: `candidates=` or `ordering=` naming a covariate outside the subset raises `ValueError`
  ("candidates names [...] outside treatment_adjustment="), before any learner for `candidates=`/`ordering=` at fit.
- `CausalData.with_extra_covariate` adds the new column to Wg, so the common-cause refutation refits with the
  restriction on the old covariates plus the new column (plan I-6 Q7).

Tests: `tests/unit/test_treatment_covariates_collaborative.py`, 44 tests. A spy learner sees Wg only at greedy, ordered
(logistic, partial-correlation, explicit order) and discrete. For X16's `lasso` and `learners` (the lasso solver and
the declared learners): equality, to 1e-12, of the propensity of the Wg fit with the fit that omits the other covariates
(the outcome learner ignores the covariates, so only g can differ), plus a control showing the full set moves g. Mutation
controls (each fails when applied, passes unmutated): the greedy pool, the preorder, the lasso design, the learners names.
Empty-learners fit: TMLE status, equal estimate to the TMLE fit on Wg, pinned text in the summary.

Gates: ruff format and check clean over the tree; mypy clean on the 6 touched src modules; `tests/unit` minus
`test_method_evidence.py` 17399 passed, 5 skipped (1401 s, `-n 3`; the 5 skips are X16 and X41 skips that also skip on
main). Pins `write` exit 0 (sha256 `baea5932...` = the merge commit's), `compare base4 g9b` **exit 0**, 0 differing
leaves over 87 entries. Replay (20 replicates, `--jobs 4`, 71 studies, 464 s) exit 0, `compare A4 g9b --rtol 0`
**exit 0**; the B directory is deleted.

### Deviations (G9a, G9b, M3)

1. G9a added the module `data/treatment_covariates.py`, and the data field and accessor live in `data/causal_data.py`; the
   plan's anchors for the C-TMLE sites moved with X16, so each was re-found by its text.
2. `declares_no_selection` has the pool as its fourth argument; its docstring and the plan's name for it
   (`declares_full_adjustment_only`) are superseded by X16's rename.
3. The merge fix `43116ec1` (above) is outside the G9 scope; the plan did not foresee X41's baseline methods.
4. For an empty Wg, a `learners` fit with a declared learner entry and `treatment_candidates=[]` fits the intercept-only
   mechanism (the selector's existing empty-covariates branch), not a learner on one zero column as plain `TMLE` does.
   Both read no covariate. Not tested for equality; the empty-Wg test asserts the pool only.
5. Docs (G12, G13) are not written here, as in earlier groups.

## M4. Merge of `origin/main` 241a851e (X14 #310, X30 #311 and #312) and re-baseline (01f7724e, 923fde5f, e623a25e)

Merge commit `01f7724e`. Conflicts in `_typing.py`, `longitudinal/sequential.py`, `longitudinal/estimator.py` and
`methods.py` were resolved by union. `LTMLE._refit_bound` keeps the hazard replay branch and the `_run_recursion` branch
with X22's kwargs, then `_project_fits` when `isotonic`. Re-baseline: pins `base5` (sha256 `66d027e4...`, 91 entries) and
replay `A5` and `AA5` (both at 241a851e); `base4` and `A4` are deleted. The brief's paths now name base5 and A5.

Fix `923fde5f` (X30 C-TMLE0, `strategy="derivative"`, passes X22 settings where it refused them, as X41 did):
- `derivative_update` and `fitted_update` take `stop=` and hand it to `solve_submodel`. The `ctmle.py` call sites pass
  `self._stop_context(data, nuisance)`. A declared `stopping=` before raised the solver backstop `ValueError` on every
  derivative fit.
- `_derivative_nuisances` reads `data.mechanism_covariates` and the update gets `treatment_covariates=
  data.mechanism_covariate_names`, so `treatment_adjustment=` (Wg) reaches the derivative strategy.
- `outcome_by_arm`, `iterate` and `step_bound` already reach the strategy through the shared initial fit and the solver; a
  step bound that stops short of the derivative equation raises (tested).
Tests: `tests/unit/test_x22_derivative_strategy.py`, 14 tests, with mutation controls for the stop context and the Wg design.
Fix `e623a25e`: `test_ltmle_still_refuses_a_point_option_other_than_the_rule` used `step_size`, which X14 moved out of the
point-only list. It now uses `Targeting(target_weights=True)`.

Gates: pins `compare base5 m5` exit 0 (0 differing leaves); replay `compare A5 m5 --rtol 0` exit 0.

## R-abc4 - hazard walk refuses iterate, stopping and step_bound (2d2927b5, pushed)

`refuse_hazard_settings` in `longitudinal/hazard.py` raises `CapabilityError(refusal=hazard_rules_refusal(names))` for
`iterate=`, `stopping=` and `step_bound=` (in that order, joined "a, b and c") when `survival_model="hazard"`. `LTMLE`
calls it from `_validate_settings`, after the validity checks, so a malformed value keeps its own error (R-a1, R-b1, R-c1).
Text: "survival_model='hazard' walks its own path in steps of step_size, so <names> do not apply to it. X33 in
docs/roadmap.md tracks this. <NO_ALTERNATIVE>".
Tests: `tests/unit/test_hazard_x22_refusal.py`, 25 tests (`pytest.raises(match=re.escape(...))`; refusal before data and
learners; both targetings; method route; iterated-mean control; error class). Solver check: the hazard walk imports only
`relative_score` and `TargetingFailure` from X22's modules; a tripwire test replaces `solve_fluctuation`,
`_solve_fluctuation_ruled`, `_solve_fluctuation_bounded`, `solve_submodel` and the sequential solver and a default hazard fit
still runs. Written-out defaults are bit-identical to omitted ones. X14's registered studies are in the A5 replay list.
Gates: pins and replay in M4 cover the defaults (R-abc4 touches no default path).

### Deviations (M4, R-abc4)

1. The brief said "RefusalReason NO_ALTERNATIVE". `NO_ALTERNATIVE` is a string constant, not a `RefusalReason`. The refusal is
   `IMPLEMENTATION_GAP` with `alternative=NO_ALTERNATIVE` and `roadmap="X33"`. The plan had `API_REDIRECTION` for
   `step_bound=`; one code for all three settings fits the one tracking item.
2. `docs/roadmap.md` needed an `### X33.` heading for `test_refusal_codes.py`. A minimal X33 section ("Longitudinal fitting
   options") is added with parts (d), (e), (h) and (j) moved from X22, plus a milestone-table row. G13 should extend it.
   `point-treatment-survival.md` links to X33 part (h).
3. No pinned claim text or inference status changed.

## G10 - patience for the cross-validated C-TMLE path (f080b74c, pushed)

Code (`estimators/ctmle.py`, `methods.py`): `_PatienceCounter` (the R `ctmle` counter: reset on a strict decrease of the
fold risk, `>=` patience steps without one ends the walk), `iter_path`, a lazy full-sample path, `_indexed_fluctuator`,
`_indexed_candidates_iter` beside the list-returning `_indexed_candidates_path`, `_fold_selector`,
`_cross_validate_patient` (lockstep over folds, so the stop is a function of the summed fold risk at each position), the
`_nuisances` dispatch, `CTMLESelection.patience` and `stopped_at` (summary line and describe clause), `CTMLE(patience=None)`
and `CollaborativeTMLEMethod(patience=None)` (field, docstring, `estimator_kwargs`, example). R-g1: `patience` must be a
positive integer or None. R-g2: `patience=` with a strategy that scores no path (`oat`, X30 `derivative`) is refused with
`ValueError`. Covers every strategy that selects a path position by CV risk: greedy, ordered, discrete, X16 lasso and
learners. Every stored array is truncated at the stop. `patience=None` runs the old eager path.
Tests: `tests/unit/test_patience.py`, 93 tests: the I-3.2 (g) rows (stub risk sequence vs a transcription of the ctmle
counter; lazy path equals eager path when p exceeds the path; a law whose global minimum lies past the stop changes
`selected`), mutation controls `>=` for `>` and no-reset-on-ties, each failing when applied.
Gates: ruff format and check clean over the tree; mypy clean on the touched src modules; `tests/unit` minus
`test_method_evidence.py` run with `-n 3`: 18025 passed, 11 skipped, 1 failed before the fix `e623a25e` (the failing test
passes after the fix; 89 tests in its file). Pins `write` exit 0, `compare base5 g10` **exit 0**. Replay (864 s) exit 0,
`compare A5 g10 --rtol 0` **exit 0**.
Status stays `working_mechanism_plugin`.

### Deviations (G10)

1. The plan's selector change is lockstep across folds (`_cross_validate_patient`) rather than a per-fold early exit, so the
   stop is judged on the pooled held-out risk and one stop position applies to the full-sample path too.
2. Declared differences from R: D7 (ctmle takes the last tied minimum) and D7b (ctmle scores the rest of its batch after
   the counter fires; cleverly stops at the counter). Both are recorded in `tests/unit/test_patience.py`.
3. Docs (G12, G13) are not written here, as in earlier groups.

## G11 - R comparator fixtures, pending (808dc17f, pushed)

Added `tests/canonical/option_fixtures/`: four R scripts (`tmle3_updater.R`, `drtmle_stratify.R`, `ctmle_patience.R`,
`ctmle_wg.R`, LF bytes, `options(digits = 17)`, base-R JSON writer, provenance block with script sha256, image id, R and
package versions), `registry.py` (script hashes, state, `PENDING_LABEL`, the build and run command builders), `parity.py`
(the comparisons at the I-3.3 tolerances), `stand_ins.py` (the R payload schema written from Python for the self-test),
`README.md`. Tests: `tests/unit/test_option_fixtures.py`, 91 passed, 4 xfailed.
State: all four entries are **pending**: no JSON, reason text, script hash equal to the registry. The parity test of a
pending entry calls `pytest.xfail(reason)`, so it shows under `-ra` and is neither a pass nor a silent skip. The self-test
writes a stand-in payload in the R schema, round-trips it through JSON and requires the comparison to pass, then requires
each mutated copy (epsilon, step count, best step, threshold, ED, psi, bound flag, replay, Qn, gn, TMLE estimate, best_k,
CV scores, estimate, stop flag, pool, terms, initial Q) to fail, and a below-tolerance nudge to pass. The label test ties
the rows that name `<fixture>.json` to the registry: they carry "exact tests, with comparator runs pending" exactly when
pending; a control flips one entry to present in a copy.

### Queue request text for the local Study queue (request X22-R-fixtures)

Run from the repository root of `cleverly-tmle` at 808dc17f or later. Docker only; R is not needed on the host.
Build once (the images are the pinned ones of the registered studies; base `rocker/r-ver:4.5.2@sha256:fd4ccdd3a4a6f7ef805e2daeee2a0fe3bf126bc231f36351223baecf5a595a4c`):

    docker build -t cleverly-tmle3-reference:ed72f8a tests/canonical/tmle3
    docker build -t cleverly-drtmle-reference:538a3a2 tests/canonical/drtmle
    docker build -t cleverly-ctmle-reference:18de559 tests/canonical/ctmle_selector

Then one command per fixture (`<F>` = fixture, `<S>` = script, `<I>` = image):

    docker run --rm --entrypoint Rscript -e CLEVERLY_IMAGE_ID="$(docker image inspect --format '{{.Id}}' <I>)" -e CLEVERLY_SCRIPT_SHA256="$(sha256sum $PWD/tests/canonical/option_fixtures/<S>.R | cut -d" " -f1)" -v "$PWD/tests/canonical/option_fixtures:/fixture" <I> /fixture/<S>.R /fixture/<F>.json

| fixture | script | image |
| --- | --- | --- |
| tmle3_updater | tmle3_updater.R | cleverly-tmle3-reference:ed72f8a |
| drtmle_stratify | drtmle_stratify.R | cleverly-drtmle-reference:538a3a2 |
| ctmle_patience | ctmle_patience.R | cleverly-ctmle-reference:18de559 |
| ctmle_wg | ctmle_wg.R | cleverly-ctmle-reference:18de559 |

The exact command strings are in `tests/canonical/option_fixtures/README.md` and `registry.run_command(name)`.
Expected outputs: `tests/canonical/option_fixtures/{tmle3_updater,drtmle_stratify,ctmle_patience,ctmle_wg}.json`, LF
bytes, each with `provenance.script_sha256` equal to the registry hash. Script hashes at 808dc17f:
tmle3_updater 479960e4..., drtmle_stratify 784c8893..., ctmle_patience a66fb369..., ctmle_wg b24782f3... (full values in
`registry.py`; `python -m tests.canonical.option_fixtures.registry` prints them).
After the run: set `status="present"`, `reason=""` on each entry; run `pytest tests/unit/test_option_fixtures.py` (the
parity test now compares the file); fix every finding in cleverly or in the script (a script change changes its hash, so
reprint and update the registry); remove the pending label from the rows that cite the file. A first-run failure of a
script is expected to be possible (see unchecked calls); fix the script and rerun that one command.

### Unchecked R calls (sources read, scripts not run)

Read against `_x16_ctmle_src/`, `_x21_src/drtmle-*/R/` and the tmle3 sources at ed72f8a per plan section 0, with argument
names matched to the definitions: `ctmleDiscrete(Y, A, W, Wg, Q, preOrder, order, patience, family, gbound, like_type,
PEN, V, folds, detailed)`, `drtmle(stratify, guard, glm_Q, glm_g, ...)`, `tmle3_Update`. Not verified by running:
`tools::sha256sum` (believed new in R 4.5.0; the fallback is `CLEVERLY_SCRIPT_SHA256`), the shape of `fit$cv.res`
(`penlikelihood`, `best_k`) and `fit$candidates$terms` under `detailed = TRUE`, the 1-based `best_k` convention, `Wg`
passed as a data frame subset, and the tmle3 task/learner construction in `tmle3_updater.R` (read, not executed).
Nothing was parsed by R; the four files were syntax-checked with a tree-sitter R grammar.

### Deviations (G11)

1. `tmle3_Update$update` takes a step before it first tests the rule; `solve_fluctuation` tests first. The comparison covers a
   fit whose initial score meets the rule with one forced step. Recorded in the README.
2. The unconstrained tmle3 updater takes one maximum-likelihood step; the comparison uses the Newton solution of
   `solve_fluctuation`, not a walk.
3. `drtmle(stratify = FALSE)` runs with `glm_Q = "A + W1 + W2"`; the formula `"W1 + W2"` would drop treatment from the pooled fit.
4. For ctmle the scripts export `q_covariates` and the initial Q arms; the comparison checks cleverly's GLM against R's `glm`
   at 1e-8 before comparing the path, so a difference in the start is not read as a difference in the rule.
5. D7 and D7b (G10) do not show with `preOrder = TRUE`, where a batch is one covariate.
6. Docs rows that name the `.json` files are not written here. G12 must add them with the pending label
   "exact tests, with comparator runs pending"; the label test then requires every fixture to be named on that page.
7. Gates: ruff format and check clean over the tree; pins `compare base5 g11` exit 0 (0 differing leaves over 91 entries).
   Replay and the B side were not run (not needed for G11). Full fast suite did not finish in the 10 min foreground limit;
   the canonical, study-provenance, registry, documentation-prose and links test files plus the new file pass (3728 passed,
   1 skipped, 4 xfailed).

## G12 (docs of plan I-4, roadmap edit excluded): f6d189df

- Docs: point-treatment-tmle (stopping rules, step bound, G6 reachability table, best iterate, per-arm, treatment covariates with pinned (h) text), longitudinal-tmle, collaborative-tmle (patience, D7/D7b), dr-tmle targeting/theorem, scope-and-refusals (all R-rows, R-abc4/H13 with X33), evidence/index (four fixtures labelled "exact tests, with comparator runs pending"), architecture-invariants (3 sections), validation-methods, inference, sequential-baselines, methods-learners.
- Docstring fixes (numpydoc): Fluctuation `best_iterate` (PR01), `ScoreCheck.rule_failure_line` Returns (RT01), ModelSpec `outcome_by_arm` example.
- Gates: prose tool 0 undecided (5 pre-existing accepted, `--update` no change); doc/refusal/fixture tests 2851 passed, 4 xfailed; broader docs batch 3004 passed, 4 xfailed; ruff format/check clean; mypy clean on iterative.py, score.py, methods.py.
- `nox -s docs` exits 1 only through 168 intersphinx warnings: docs.python.org, numpy.org, docs.scipy.org and scikit-learn.org return proxy 403 here. The same build with `-D suppress_warnings=ref.ref,ref.term` exits 0, so no other warning remains. CI (with network) should exit 0.
- Deviations: plan's reviewer-only log (reviews/x22/bound.log, ratio 10.09) not cited; the doc cites the repo test (ratio 9.95, coverage 0.8277). R-abc4 documented as IMPLEMENTATION_GAP with NO_ALTERNATIVE, roadmap X33. Stale claim (TypeError for alpha=/max_iter=/tol= on sequential baselines) corrected to MethodConfigurationError. No pinned code text changed. `Identification` keeps its loose Attributes style (pre-existing, no build warning).

## G13 (roadmap edit, merges of origin/main, full gates): head 2fc05ec0

Commits on the branch: `3ac82690` roadmap edit (X22 row and section deleted; X33 row and section complete); merges
`8d279256` (#313), `0a5439c9` (#314, #315, #316), `2fa0f695` (#317-#319), `10615d7a` (633e6571, 141 commits), `5497f5db`
(b4fe88e9), `2fc05ec0` (bcc0ef02); fixes `7422e503` (numpydoc form of `treatment_covariates`). Main moved six times during
the group; `git merge-tree HEAD origin/main` exits 0 (no conflict) at `2fc05ec0` against bcc0ef02. Pushed.

Roadmap: the X22 row and section are gone. X33 holds (d) ratio trim (per-node ratio, one pooled quantile, zeros included:
section 0 correction 2), (e) Markov order, (i) node bounds (was lettered (h); G10's minimal heading did not list the
letters), (j) pooled hazards (the X14 row text), the hazard-walk refusal paragraph, and Part II acceptance. Section 0
correction 1 (the "variance-scaled" rule of part (b)) leaves with the X22 section. X33 now depends on none. The X26 table
gains a paragraph that its first inherited condition means the `treatment_adjustment=` restriction plus a correct model on
`Wg`. No new roadmap id. `X22` is gone from `docs/`, `src/` and `tests/` except the R scripts (their SHA-256 is pinned in the
registry, so their comment lines keep it), the request id `X22-R-fixtures` of the Study queue, and the file names
`test_hazard_x22_refusal.py` and `test_x22_derivative_strategy.py`.

Merge work for main's new code (as M3/M4):
- X58a (#315) added `PER_ARM_PARAMETRIC_OPTIONS` (an allow-list that `tests/unit/test_oat_per_arm_support.py` checks against
  every constructor option). Entries: `stopping="relative"`, `step_bound=None`, `iterate="last"`, `outcome_by_arm=False`,
  `patience=None`, `step_search` any. Reason: the stacked equations assume the solved fluctuation and one outcome model; a
  relaxed value takes the `generated_design_plugin` status. Documented in `collaborative-tmle.md`.
- X31 (vector treatments, 633e6571): `outcome_by_arm=True` beside a vector with a continuous component now meets R-f1
  (`_refuse_by_arm_dose` reads `treatment_kind`; new test). The classifier-ratio and joint-density routes of a vector read
  `data.mechanism_covariates`, as the scalar classifier route does (default identical).
- Conflicts resolved by union: `causal_data.py`, `tmle.py`, `study.py` (signatures `treatment_covariates` and
  `continuous_treatment`), `methods.py` SHORTCUTS, `inference.md`, `roadmap.md`.

Gates, each on the final source (the last merges bcc0ef02, b4fe88e9 changed notebooks, tests and one `np.intp` index in
`joint_density.py` only):
- Pins: `write` exit 0; `compare base8 g13d` exit 0 (0 differing leaves over 93 entries). Earlier bases base5 to base7 gave
  exit 0 too.
- Replay `--all` 20 replicates, `--jobs 4`: A8 (base b4fe88e9, tool of the tip with `PYTHONPATH` on the base) exit 0, g13d exit 0,
  `compare A8 g13d --rtol 0` **exit 0**. Earlier pairs (A5/g13, A6/g13b, A7/g13c) exit 0.
- Fast suite `pytest -q -n 3 --dist loadgroup` (nothing excluded): 24497 passed, 470 skipped, 4 xfailed, one failure
  (`test_an_unrendered_entry_point_documents_each_parameter_as_name_and_type[TMLE.fit]`, the loose `treatment_covariates:`
  docstring line that the vector merge exposed). Fixed in `7422e503`; the documentation, prose, link, example, outcome_by_arm
  and provenance tests then pass (2862), as do the 221 vector and joint tests after the last merge. The full suite was not
  repeated after that fix (a docstring edit) or the last two merges.
- `nox -s docs` exit 1 only through intersphinx warnings (proxy 403: `ref.ref`, `ref.term`); with `-D suppress_warnings=ref.ref,ref.term`
  exit 0 (re-run after the docstring fix: exit 0).
- ruff format `--check` and ruff check exit 0; mypy exit 0 (125 source files).
- Prose: `python -m tests.prose` 0 undecided; `--update` run.

Deviations: (1) the first merge base A5 was reused for the #313 merge (it changed one unit test only); later merges got new
bases. (2) The fast suite failed twice on main's own defects before the fix landed on main (`test_outcome_adaptive_status`
and `test_ctmle` per-arm describe at db00dea1, fixed by main in 030ad34f and 9e4096de). (3) R scripts keep "X22" in comment
lines because their hash is pinned.

## Review remediation (X22-impl-review.md, review of f6d189df): head 8644f7ff

Commits: `1f045e58` remediation, `af65b2b6` merge of origin/main cc34e6b7 (X19 #339, #342; no
`src/` change; one conflict, `docs/examples/longitudinal-survival.ipynb`, resolved to main's text
plus this change, then re-executed), `8644f7ff` prose ledger refresh (main removed a paragraph).
Pushed.

| finding | disposition |
| --- | --- |
| F1 blocker | fixed. `ReductionFluctuation` gains `thresholds` and `rule_ratio` (None under `relative`): complete data from the closing joint solve's equation-(10) columns, missing outcome from the drift block's part of the stacked thresholds. Under a declared rule `score_check` judges `(reduced)` by that ratio and `(strata)` by the nested fluctuation's own ratio; `D*_Q`/`D*_Y` become `"diagnostic"` (their identity rows stay checked); `(mechanism)`, `D*_g`, `D*_A`, `D*_M` keep the default bar. The closing record's verdict (`failure`, `converged`) now judges equation (10) by the same ratio (`_extra_met`), so record and row agree; the loop's per-round exit is unchanged. Tests: `TestEveryPointGroupReports` asserts `check.passed` on every kind and both rules and `(strata)` reading the rule; `TestRuleGovernedRows` (one-step DRTMLE both orders, missing-outcome DRTMLE, stratified MSM with `step_bound`): passes with a default-bar witness, mutation restoring the default bar on `(reduced)`/`(strata)` fails, mutation holding corrections to the default bar fails, ratio 1.5 fails. All reviewer probes 4, 5, 6 now pass (probe 5 records converge too). Reading: the reviewer's "(9) and (10) keep the default bar" was taken as the mechanism equations, because `D*_Q` restates `reduction.score`, the ruled column |
| F2 major | fixed, computed where correct. `_column_weights` maps by column name (`h{a}`, `h_att`, `h_att[a]`). Stratified fits: marginal arm mean/difference weights `P_n(S=s)` per stratum block, `att`/`atc` weights `P_n(S=s) P_n(A=a|S=s)/P_n(A=a)` (a = arm for att, reference for atc), stratum rows their own block. Verified exactly: `sum_j g_j P_n S_j` equals each reported curve mean to 1e-10 on a one-step walk (all 15 rows). `nan` documented with reasons: DRTMLE, several draws, IPSI (mechanism equation not ruled), MSM coefficient (inverse normalising matrix not on the result), shift/policy/regime/ratio (no estimate-to-column map). Tests in `TestTheRuleBound` (hand values, positional-reading mutation, exactness, nan kinds); docs table and docstrings updated |
| F3 minor | fixed. The missing-outcome outcome fluctuation stores the stacked ratio and the standard part of the stacked thresholds; the engine audit pins it against a hand stacked ratio, pins the drift ratio on the record, and checks "failure None implies ratio <= 1"; report test checks the row reads that ratio |
| F4 minor | docs option, deviation from the reviewer's preference. Making the bounded walk step first moved the DRTMLE closing pass off equation (10) at an already-met pair (benkeser, guard Q+g, seed 5: relative 4.6e-5 to 1.8e-4, record failure `max_iter_reached`) and broke the IPSI exit witness; the reviewer rates zero steps statistically valid. So the bounded and one-step walks test first, the Newton path steps first, stated in `point-treatment-tmle.md` (paragraph and D-table row) and the fixtures README; new test pins both (seed 2, `scaled_var`: bounded n_iter 0, Newton 1). The parity harness keeps its forced branch |
| F5 minor | fixed. Summary line says "fitted but not scored" for lasso/learners, "not fitted or scored" otherwise; `collaborative-tmle.md` paragraph; test over all five strategies |
| F6 minor | fixed. R-abc4 keeps IMPLEMENTATION_GAP + X33; alternative "survival_model='iterated_mean' with targeting='iterative' applies {listed} at each node." (names only the declared settings; `targeting='iterative'` added because `one_step` is hazard-only). Test pins the text and fits the alternative with each refused setting; `scope-and-refusals.md` R-abc4, H13 rows and the prose paragraph updated |
| N1 | fixed: cites the pinned `wald_coverage_bound(1.009, 0.05)=0.8277` and b=0.995 -> about 0.831 at ratio 9.95 |
| N2 | fixed (`_stacked` docstring) |
| N3 | fixed (panel wording in `point-treatment-tmle.md`) |
| N4 | recorded: G10 rewrote the C-TMLE path bodies into generators against I-2.0; pins and replay at rtol 0 pass, so no defect |
| N5 | recorded: `with_covariates` keeps `treatment_covariate_names` (safer than the plan's reset to None). `_point_identification` prints the restriction when the declaration differs from `adjustment` only by a degenerate dropped column: accepted, because the identification record is built from the design without data; the data check treats it as no restriction |
| coordinator: competing-risk summary | fixed. `LongitudinalResult.summary` held one deepest fit per cause per regimen and printed each follower line per cause. Lines are now grouped by regimen and printed once; a cause is named only if its line differs. Tests in `test_summary_and_message_accuracy.py` (witness of two causes per regimen; mutation giving one cause another weight names both). The survival notebook (PR #327 content, on the branch) lost "The follower lines repeat once per cause.", was re-executed, and its semantic test counts each line once |
| incidental | `test_treatment_covariates.py::test_the_screen_reports_only_covariates_of_wg` failed once under xdist from leftover `Spy` class state; it now resets the spy first |

Gates (sources equal at 1f045e58 and 8644f7ff: main changed no `src/`):
- origin/main moved to cc34e6b7 (X19) after G13; no `src/` change, so base8/A8 remain the bases.
- Pins `write` exit 0 (sha256 ec47dc6d...); `compare base8 rem` **exit 0**, 0 differing leaves over 93 entries.
- Replay `--all` 20 replicates `--jobs 4`: exit 0; `compare A8 rem --rtol 0` **exit 0** (rem deleted).
- ruff format `--check` exit 0, ruff check exit 0; mypy exit 0 (125 files).
- Targeted run (108 files: X22 tests, every file touching score_check, DRTMLE, stopping rules, patience, refusals, documentation, competing summaries): 7744 passed, 1 skipped, 1 failed (the spy-state test above, fixed; passes alone and in file).
- Prose: 0 undecided; `--update` run.

### Merge of RM42b and the support mapping: head ec1a2996

`ec1a2996` merges origin/main 3ab83f10 (RM42b #344, support labels) and maps the X22 options to
support. Pushed.

Decision (coordinator request: map each X22 option to support on statistical merit, and check the
refusals):

| option | label | reason |
| --- | --- | --- |
| `stopping='scaled_var'` / `'sample_size'` (point and LTMLE) | experimental, X72 | the rule ends at a score residual by design; no registered study measures the interval there |
| `outcome_by_arm=True` | experimental, X72 | another outcome regression than the studied fits |
| `patience=` (not None) | experimental, X72 | can stop the CV path before its best candidate; another selection |
| `treatment_adjustment=` / `treatment_covariates=` | experimental, X72 | another treatment mechanism (restricted set) |
| `iterate='best'`, `step_bound=` under `relative` | label of the fit unchanged | the walk stops only at the score root to `tol`; the loss is concave in epsilon, so that is the Newton fit to `tol`; a short walk fails `score_check()` like a short Newton solve |

- Mechanism: `cleverly/estimators/_option_support.py` returns `INFERENCE_GAP` `Refusal`
  conditions for a `Preflight`; `TMLE._resolve_estimands_for_data` appends them;
  `classify_longitudinal_fit(..., conditions=stopping_conditions(...))` for LTMLE. The fit runs;
  the summary prints `experimental: <reason>`; evidence carries `X72`.
- Roadmap: new item X72 "Studies of the targeting and fitting options" (a)-(d) in `docs/roadmap.md`;
  `scope-and-refusals.md` gains the options table under "Experimental compositions".
- No X22 refusal is an implemented-but-unstudied case: R-abc4 (hazard model with the X22
  options, X33) and the other X22 refusals each lack an implementation, so all stay refusals.
- No pinned claim text and no inference status changes: labels only; pins compare equal. So the
  coordinator's stop condition did not apply, and implementation proceeded.
- Tests: `tests/unit/test_option_support.py` (12): default witness supported, each option
  experimental with X72 evidence and summary line, `iterate`/`step_bound` keep `supported`,
  mutation removing the preflight hook restores `supported`, LTMLE `relative` vs `scaled_var`.
  `tests/studies/support_cases.py` LTMLE stub accepts `conditions`.

Gates at ec1a2996 (main changed `src/`, so re-baselined):
- base9 pins written from origin/main 3ab83f10: exit 0 (sha256 fd7ba21c..., 0 failures);
  tip pins write exit 0; `compare base9 rem2` **exit 0**, 0 differing leaves over 95 entries.
- Replay A9 (tip tool, base sources) exit 0; tip replay exit 0; `compare A9 rem2 --rtol 0`
  **exit 0** ("compare: equal"); rem2 deleted.
- ruff format `--check` exit 0, ruff check exit 0; mypy exit 0 (128 files).
- Targeted run: only 4 failures, all main's own (they fail identically on pure origin/main
  3ab83f10, checked in a separate worktree): `test_support_rows::...every_registered_study`,
  `test_support_dispositions` (committed table), and two in `test_support_label`.
- Prose: 0 undecided; `--update` run.

## Final sync: head c4fc6d27

Two merges of `origin/main`, both pushed to `claude/project-thread-l5rmbi`:

- `e9052355` merges 925e2997 (#345-#350: vector-mtp and IPSI support rows, the retired DR-TMLE tutorial).
  One conflict, `docs/examples/longitudinal-survival.ipynb`: main's text plus the single follower lines,
  re-executed with `scripts/execute_notebook.py`. The same commit renames the X22 roadmap item from X72 to
  X76 (coordinator request: roadmap id X72 was taken): `docs/roadmap.md` heading, row and anchor,
  `scope-and-refusals.md`, `_option_support.py` (`OPTION_STUDIES_ROADMAP`), `test_option_support.py`.
  Main had no X72 or X76 heading of its own.
- `c4fc6d27` merges 63bfc40b (#351, #352: X45 `ParametricGFormula`, 0.1.4). Two conflicts, no judgment
  call: `docs/roadmap.md` (both rows and both sections, X76 then X73) and
  `longitudinal/estimator.py` `LongitudinalResult.summary` (main's "followed it throughout in the data,
  which the simulation does not need" wording kept inside X22's grouped follower lines).

Composition checks (new method class and options on main):
- `ParametricGFormula` is a `_Baseline`, so `stopping`, `step_bound`, `step_search`, `iterate`, `alpha`,
  `max_iter` and `tol` are refused through `SDR_REFUSED_SETTINGS`; `ParametricGFormulaMethod` inherits
  `_BaselineMethod.estimator_kwargs`, which already drops the defaults. The option preflight reads
  `getattr(self, "stopping", "relative")`, so a baseline adds no condition. `run_gformula` does not take
  the targeting dict.
- Vector point treatment (X31, support key `("vector",)`): `outcome_by_arm=True` is still refused by R-f1;
  `stopping='scaled_var'` fits and carries the X76 experimental line; `treatment_covariates=` fits.
- RM42b rows added by main (T33, T34, G33, G34, G29) are keyed on options X22 does not touch; X22's
  conditions are appended by the preflight, and no row mapping needed a change.

Gates at c4fc6d27 (main changed `src/` twice, so re-baselined at 63bfc40b):
- base11 pins (worktree `/tmp/claude-0/x22-base` at 63bfc40b): two runs byte-identical, sha256
  519c6146..., 96 entries, exit 0 each. Tip pins write exit 0; `compare base11 tip11` **exit 0**, 0
  differing leaves over 96 entries. (Earlier base10 at 925e2997: sha256 3116126a..., 95 entries; tip10
  compare exit 0; replay A10/B10 `--rtol 0` exit 0.) `_x22_baseline_pins.hashes.json` gained both entries.
- Replay A11 (base sources) exit 0; B11 (tip) exit 0; `compare A11 B11 --rtol 0` **exit 0** ("compare:
  equal"). B11 deleted.
- ruff format `--check` exit 0 (1301 files), ruff check exit 0, mypy exit 0 (129 files).
- Prose: 0 undecided, `--update` exit 0, ledger unchanged. `nox -s docs -- -D
  suppress_warnings=ref.ref,ref.term` exit 0.
- Full fast suite on c4fc6d27, `-n 3 --dist loadgroup`, nothing excluded: 25638 passed, 502 skipped, 5
  xfailed, **1 failed** (exit 1): `tests/unit/test_package_metadata.py::test_runtime_version_matches_distribution_metadata`.
  Main's own: it fails identically on a pure origin/main 63bfc40b worktree, because the venv's editable
  install metadata said 0.1.3 while main's `_version.py` is 0.1.4. After `uv pip install -e . --no-deps`
  the file passes (7 passed); no code change. The earlier run on e9052355 (925e2997 merge) passed
  entirely: 25358 passed, 491 skipped, 4 xfailed, exit 0, 4284 s.
