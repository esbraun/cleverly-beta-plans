# Fix-10 plan review 2 (plan rev 2.1)

**Verdict: implement.** Sections 1 to 4 and 6 to 8 are ready. As a study design review, section
5.2 is **amend before the smoke and the brief**: its acceptance gate would fail on a correct run,
and nothing shows yet that the checker catches a material change. Counts: blocker 0, major 2,
minor 3, nit 2.

Reviewed 2026-11-13 against cleverly-tmle `0ffb28e5`, the baseline artifact commit `7833316`, and
plan rev 2.1. Scratch evidence is in
`/tmp/claude-0/-home-user/cd0bf858-c3a3-5adb-a132-7f8a81660c9a/scratchpad/review1/`.
`fix10_patch.py` is the plan's step patched into `main`, as in review 1. `x22probe2.py`,
`osp_keys.py` and `osp_cell_delta.py` are new. No cleverly-tmle file was changed.

## 1. Review 1 findings

| finding | status | evidence |
| --- | --- | --- |
| B1 provenance row for a result-determining change | fixed | 5.2 is now a complete declared regeneration. No `provenance-revisions.md` row is written. This meets `method-benchmarking.md` "What makes a study stale" |
| M2 x22 tests pin the floor | fixed, and the numbers hold | `x22probe2.py` at `max_iter=50`, `step_bound=1.0`: `sample_size` stops at 25 (`0.000311`) under old and new. `relative` raises at 50 with `1.21e-06` (old) and `1.25e-06` (new) |
| M3 `walk_loss` split raises `RuntimeWarning` | fixed | `(counted, base)` with `where(counted, base*x, 0)` gives the shipped product and mask, elementwise equal. The slope and `mass()` use the same form, and check 6 adds state C |
| M4 acceptance | resolved by disclosure | 2.6 records the counts, including mine, and step 0 tells Eric. Put the new definition in the PR description so that Eric can object there |
| m5 exit reaches the fixed step | fixed | the new exit runs under `step_search` only, with a fixed-step bit-identity test |
| m6 equivalent `-inf` mask mutant | partly fixed. The replacement mutant is also equivalent | minor 1 below |
| m7 `rtol` control | fixed | it now targets the 0.3 and 1e-9 roots, which matches my measurement |
| m8 descent check at the hazard site | fixed | spy test, plus a `mass=0` control with an honest fallback |
| m9 refit against committed rows | superseded | a complete rerun. The stack check is clause 5 |
| m10 gate margin | fixed | decades per iteration at 10 times margin. Window maxima at 6.5 against a measured 65 |
| nits 1 to 4 | fixed | |

Nothing else in rev 2 broke what review 1 verified. `step_search` is a parameter of
`_solve_fluctuation_bounded`, so the mode split is local. The `test_best_iterate.py:563-581`
mutation anchors stay outside the edited lines.

## 2. Study design review of 5.2

### What holds

- **Law and cells unchanged off the step-bound cell.** Since `7833316`, the only edits to the
  study's own files are docstring, reading and record text (`git diff 7833316 0ffb28e5` on
  `canonical_option_stopping_point.py` and `regenerate.py`). The sources the manifest hashes did
  move (`inference/influence.py` +282 lines, `evidence/properties.py`, `evidence/property_verdicts.py`),
  so I checked that `0ffb28e5` still reproduces the committed bytes:
  - `replay_committed replay --studies option-stopping-point --replicates 5 --jobs 2`: "20 rows,
    max abs diff 0.0".
  - `property_summary_identity.recomputed_bytes("option-stopping-point")` against the committed
    `properties.csv`: identical (31,060 bytes).
  - `osp_keys.py 3` refits replicates 0 to 2 of every stream (binary, continuous, LN, L2) and
    compares `estimate`, `std_error` and `residual` with the committed rows: all `array_equal`,
    max diff 0.0.

  The plan's claim that a same-stack rerun writes identical bytes off the cell is therefore
  supported on a sample. The plan states it without this evidence (minor 2).
- **Flags.** On 200 paired replicates (`osp_cell_delta.py 200`), `covered`, `rejected` and
  `rule_met` flip 0 times. ATE `estimate` moves by at most 1.23e-8 and `std_error` by at most
  9.7e-12. This agrees with the 1,000-key prototype.
- **Budget.** `run.log`: 1,168.3 s wall at `--jobs 4`. That is 1.3 CPU-hours on Python 3.13.14,
  numpy 2.5.4, scipy 1.18.1, pandas 3.1.1, scikit-learn 1.9.1 and joblib 1.6.0. `uv.lock` is
  unchanged (sha256 `97129a1a…`, equal to the manifest's `dependency_lock_sha256`). The exact step
  is cheaper per step, so expect about 20 minutes at 4 cores. The brief should state that figure
  (nit 1).
- **Driver.** `declared_run.py:151-205` takes `--output`, `--jobs` and `--fresh` only. It refuses
  a non-empty `--output`, a dirty tree, HEAD different from upstream, and thread variables other
  than 1. It keeps its checkpoints, and a rerun with a new empty `--output` resumes. The brief's
  setup and relaunch steps match this.

### Major 1: clauses 3 and 4 fail on a correct run

Evidence. `residual` is `score / std_error` (`_option_stopping_cells.py:164`). It moves about 50
times as much as the estimate, because the exact step changes the score left after the stop. From
`osp_cell_delta.py 200` (old step against new, binary step-bound cell):

```text
estimate  max|d| 1.23e-08  mean d 2.34e-10  sd d 3.57e-09
std_error max|d| 9.66e-12
residual  max|d| 5.91e-07  mean d -1.09e-08 sd d 1.69e-07
```

Clause 3 caps `max |delta residual|` at 1e-6. On 200 rows the maximum is already 5.9e-7, so on
16,400 rows a breach is likely. The plan's reading, "a delta above 1e-6 means a changed stop
iteration", holds for `estimate` but not for `residual`.

Clause 4 caps every numeric column of the step-bound `properties.csv` row at 1e-6 relative. That
breaks wherever a statistic sits near zero or is a quantile of `residual`. I resampled the 200
measured deltas onto all 16,400 committed rows of the cell and re-summarised with
`summarize_properties`. Four columns breach, and every other row stays equal:

```text
clause-4 columns over 1e-6 relative: bias_ci_upper 3.65e-06, median_abs_residual 6.63e-06,
q90_abs_residual 9.46e-06, max_abs_residual 5.48e-06        other rows equal: True
```

A gate that fails closed on a correct run wastes the run. It also pushes the reader toward a rerun
or a hand-loosened threshold, which guide/studies.md forbids after the fact.

Remediation, fixed before the brief:

- Set the clause 3 limits per column, at about 10 times the measured paired maxima: `estimate`
  1e-6 absolute, `std_error` 1e-9 absolute, `residual` 1e-5 absolute (in SE units). Document that
  `residual` amplifies the step change.
- In clause 4, keep `passed`, `property_passed`, `failed_replicates`, `replicates`, `n`, `truth`,
  and the count-derived shares and rates (`coverage`, `rejection_rate`, `rule_met_share`) exactly
  equal. Compare the moment and quantile columns at absolute limits derived the same way: about
  1e-6 for the estimate family (`mean_estimate`, `bias*`, `root_n_bias`, `standardized_bias`) and
  1e-5 for the `*_abs_residual` family.
- Better still, compute clause 4 exactly. Re-summarise the baseline rows with the cell replaced by
  the regenerated cell's rows, and require byte identity with the regenerated `properties.csv`.
  That checks the summary path exactly. The tolerance then sits only on the per-row deltas of
  clause 3.

### Major 2: no evidence that the checker fails when something material moved, and the smoke cannot exercise it

Evidence. `declared_run.py:23-26` and `run()` at `:208-230`: a `--replicates 2` smoke "skips the
property study". The smoke output has no `property-replicates.parquet` and no `properties.csv`.
The plan's "runs it on the smoke output's shape" therefore exercises only clause 1 and part of
clause 5. Nothing shows that clauses 2 to 4 can fail.

Remediation. Before the brief, give `check_osp_regeneration.py` its own controls, run on copies of
the committed artifacts:

- (a) Committed against itself must pass.
- (b) Each of these must fail, each in the clause it targets:
  - one bit flipped in a float outside the cell (clause 2);
  - one `covered` flipped in the cell (clause 3);
  - 2e-6 added to one cell `estimate` (clause 3);
  - one verdict flipped in `properties.csv` (clause 4);
  - a changed `numpy` version in the manifest (clause 5);
  - one changed byte of `summary.csv` (clause 1).
- (c) The baseline rows with the cell replaced by a paired refit of the first 200 replicates and
  re-summarised must pass. This is the converse control, the one that would have caught major 1.

Record the outputs in `rows/Fix-10/`.

### Brief for a Sonnet runner

The brief covers the branch and commit, `nproc --all`, the five thread variables, the HEAD and
upstream guard, a new empty output, foreground polling, checkpoints and relaunch, what to commit,
the push fallback, and the stop-and-report path. Gaps (minor 3):

- "Run it in the background" sits beside a foreground command whose `echo "exit $?"` cannot report
  a background exit. Give the exact form:
  `( .venv/bin/python …regenerate.py --output $OUT --jobs $JOBS > $OUT.console 2>&1; echo $? > $OUT.exit ) &`.
  Then poll in the foreground: `sleep 240; tail -n 3 $OUT.console; cat $OUT.exit 2>/dev/null`.
  Stop when `$OUT.exit` exists.
- The acceptance script lives in the plans repo. The brief must say to pull
  `/home/user/cleverly-beta-plans` at a named commit that contains it, or the runner cannot run it.
- Relaunch: if a copy into `tests/canonical/option_stopping_point/` happened before a failure,
  those files are modified tracked files, not untracked ones. Add
  `git checkout -- tests/canonical/option_stopping_point` before the `git status -s` check.

## 3. Other findings

### Minor 1: the m6 replacement mutant is equivalent too

"`moved` forgets the `-inf` hold" changes `moved`. Check 1 compares `line.slope(t)` with
differences of `walk_loss(state.moved(t·m))`, and both sides read the same mutated `moved`. The
empty cause then sits at `low` for every `t`, because `clip(-inf + t m) = low`. So its own `tau`
is 0 on both sides. The other causes' `G` takes the changed denominator on both sides. The slope
still equals the derivative of the mutated loss, and check 1 passes.

Remediation. Drop it. The test docstring already says the empty-cell term is identically zero.
`tests/unit/test_hazard_empty_cells.py` owns the hold itself. If a control is still wanted,
compare `line.loss` with a loss computed from an independently built state, where the mutant
does differ.

### Minor 2: the byte-identity premise of 5.2 needs its evidence recorded

The plan infers byte identity from "same stack", but `influence.py` and two evidence modules
changed after `51c8758`. Record the three base checks of section 2 (replay 0.0, `properties.csv`
recompute identical, sampled property refit identical) in `progress.md` before the brief.

### Nit 1

State the expected wall time in the brief (about 20 minutes at 4 cores) and a stop rule, for
example: report if the run is not done after 2 hours.

### Nit 2

Clause 5 should compare `dependency_lock_sha256` as well as the six versions. pyarrow, which
writes the parquet bytes of clause 1, is covered only through the lock.
