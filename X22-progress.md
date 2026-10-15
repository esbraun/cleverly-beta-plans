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
