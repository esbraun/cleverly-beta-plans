# X46 design re-review 2: `longitudinal-repeated-crossfit` at e1b27e0f

Scope: `git diff ce0c8018 e1b27e0f -- tests/ src/` restricted to what X46 reads (commits 1998d59b
"24,000 calibration replications" and e1b27e0f "RM39b2 property contract", plus the RM39b2 driver
paths they call), `X46-progress.md` (2026-10-15 entry) and `_x46/run/RUNBOOK.md` "Local run".
Read only on `cleverly-tmle`. The tree was clean at e1b27e0f, and `origin/claude/project-thread-hmaaex`
is e1b27e0f.

## Verdict

**Fix then queue.** The fixes are to the RUNBOOK only. Nothing requires a new declaration commit,
so e1b27e0f stays the declaration. Apply MA1 (a 2-minute pre-flight on the Windows machine,
which also writes checkpoints that the declared run reuses) and correct the numbers in m1. Then queue.
The other minor findings and the nits can wait for the artifact commit.

| severity | count |
| --- | --- |
| blocker | 0 |
| major | 1 |
| minor | 3 |
| nit | 6 |

## What was checked and holds

| check | result | evidence |
| --- | --- | --- |
| same cells, gates, controls | holds | `summarize_properties` calls the old `_summarize` sequence unchanged (shared verdicts, calibration, band, stability, increment, diagnostic, ipsi_primary). Row builders, `FIT_SETS`, `sample_seed` and stability seeds are unchanged. The draw moved to `draw(key)` with the same seeds and runs in the worker (`replication._fit`, line 314). Stability adds a reported `one_draw_spread_share` column; the floor gate itself is unchanged. `increment_interval` now pairs through `paired()`, which is a no-op with no loss. |
| `cells_of` matches the rows | holds | `fit_properties` raises `CellsOfMismatch` (not recordable) on any mismatch. One key of every fit set and stability law ran without one (`_x46/redecl/one_key_each.log`). |
| failure accounting counts and reds | holds | I ran the driver's own steps (`stamp`, `exhausted`/`set_aside`, `reconcile(derived=DERIVED_CELLS)`, `summarize_properties`, `property_accounting`, `correct_properties`) at budget 200 on stubbed rows. The script is `scratchpad/acct.py`. Losing 2 keys of `calibration_s` and `rate_8000` stamped 15 cells, including `s_contrast_h2__shrunken_se_control` and `h3__inflated_se_control` (derived), all h1 to h3 increment arms, the `s_ltmle` band cells and both rate cells. Each was read clause by clause (`allowed` = 2). Losing 3 keys turned every one of those cells `bound exceeded`, and also all four `root_n_rate` rows through `property_failures.sources` (the ladder). That matches the old `apply_failure_bound`, including the rung-to-slope propagation. Diagnostic rows (h1/h2, single draw, split share) get no accounting (`property_failures.py:2707`). |
| red-cell policy text | mostly holds | Rule 9 matches the contract (cost per cell, `floor(0.01 R)`, worst case, one more is `bound exceeded`, re-read from checkpoints). See m2 and m3. |
| 24,000 pins computed | holds | `test_every_declared_pass_probability_is_the_computed_one` recomputes every `PASS_PROBABILITIES` key to 0.02. `test_the_joint_predictive_family_is_declared` recomputes the joint bootstrap. The design test passes (92 passed, 13 s). The printed declaration gives a joint predictive of 0.8904, cells from 0.960 (`i_contrast_x0_5`) to 0.999, and a point independent product of 1.0000. Shrunken-SE, band and increment control power stay at 1.00. Law I at n = 80,000 is still justified by the primary bias rule at 40,000 (0.61 < 0.7). The x0.5 witness now pins 6,000 explicitly, which is correct. |
| part and declared run reuse | holds | Both reach `_fit`, which uses the label `properties/<set>_r<R>` and the subject `STUDY.implementation`. `fit_part` opens `recording(STUDY.implementation)`, and the driver opens `recording(record.implementation)` on the same value. The checkpoint path is `root/implementation/label`, with ident `digest(implementation, label, cell, replicate)`. `part.scratch()` equals the driver's scratch (`test_a_part_writes_into_the_declared_run_scratch`). Resume with a recorded failure replays it (`test_a_recorded_failure_costs_its_cells_and_replays_on_resume`, which asserts the checkpoint directory). The study tests pass (8 passed). The driver's checkpoint and label code is unchanged by the merge. |
| clause bindings | holds | The subject uses 16 (family, clause) pairs (`_x46/redecl/judge_time.log`, `none` kind). There are 15 rows in `clause-bindings.csv` plus one reason. `root_n_and_efficiency / coverage resolves / fixed at size` is justified. The rungs are fixed at R = 800, and no row perturbation changes R, so the clause cannot decide a verdict alone. Five other subjects carry the same reason. The differential for this subject passed 81 tests in 11.3 min. |
| Windows correctness | holds | `.gitattributes` has `* text=auto eol=lf`. Every published writer forces LF (`manifest.write_csv` `lineterminator=NEWLINE`, `write_lines`, `run.log` `newline="\n"`, the lock and stamps). `core.autocrlf=false` is therefore redundant but harmless. `runs_root()` reads `LOCALAPPDATA`. `process_alive` has a win32 branch, and `host_lock` removes a dead same-host lock itself. Workers are joblib/loky with module-level callables, so spawn is safe, and `regenerate.py` has a `__main__` guard. The five thread variables match `rm18_shared.THREAD_VARIABLES`. Checkpoint paths are about 150 characters, under MAX_PATH. |

## Findings

### MA1 (major): memory at 14 workers is understated and never checked on the target machine

The RUNBOOK says "14 workers need about 12 GB". That counts only 14 × 825 MB. The driver also
holds every property row as a dict until `generate_property_rows` builds the frame. The full design
has 1,336,800 rows (`judge_time.log`). I measured unpickled row dicts at about 2.0 GB for that
count. The frame, the derived controls, the `concat` and the accounting add to that. Expect a
peak of about 15 to 16 GB plus the OS. The machine's RAM and physical core count are not recorded.
The run path has also never run on Windows (spawn, ctypes lock check, Defender). The first
failure could come hours in, because the primary phase runs first.

Smallest fix (RUNBOOK only): after step 3, run one wave of law I through the part entry. The part
entry applies the same guards and writes checkpoints that the declared run reuses:

```powershell
C:\x46\venv\Scripts\python.exe -m tests.canonical.longitudinal_repeated_crossfit.part --part calibration_i --first 14 --jobs 14
```

Watch the commit charge in Task Manager. The wave takes about 1 to 2 min. Proceed with `--jobs 14`
only if at least 24 GB of RAM is installed and free is above about 6 GB at the peak. Otherwise use
`--jobs 10`. Record the physical cores with `(Get-CimInstance Win32_Processor).NumberOfCores`.
With 8 physical and 16 logical cores, the wall time roughly doubles. Change the memory row to
"about 12 GB for the workers plus about 3 GB for the driver".

### m1 (minor): the CPU and wall estimates are low by about 7%

The one-key timings (`_x46/redecl/one_key_each.log`) multiplied by the declared counts give:

| part | CPU-h |
| --- | --- |
| calibration_i (24,000 at 43.5 s) | 290 |
| ipsi_primary (1,600 at 42.3 s) | 18.8 |
| calibration_d | 14.0 |
| calibration_c | 10.7 |
| calibration_s | 8.0 |
| stability_i (400 at 55.6 s) | 6.2 |
| calibration_m | 5.3 |
| rate_32000, rate_8000, rate_2000 | 1.9 |
| stability_d | 0.2 |
| primary (n = 8,000) | about 2 |
| **total** | **about 357** |

The RUNBOOK and README say 330 in total and 270 for calibration_i at "41 s". At 14 workers and
the cloud per-core speed, the wall time is about 25.5 h, not "about 24 h". The 24 to 40 h band
still holds. Fix: in the RUNBOOK, write "about 360 CPU-hours (calibration_i about 290)" and
"about 26 h". Correct the README and `part.py` docstring numbers at the artifact commit, which is
a result-neutral text change.

### m2 (minor): the primary-phase failure bound moved from 0 to 0.01 with no X46 text

e1b27e0f adds `failure_bound={"cleverly-repeated-longitudinal": 0.01}`. Before, the default was
`{}`, which means 0 (`evidence/failures.py:14`). Under that default, any lost primary replicate was
red. Now up to 16 of 1,600 are read by the worst case. This follows the project-wide RM39b2
decision (8ed5e1f2, "every registered study declares 0.01"), so it is not a defect. However,
`RED_CELL_POLICY` rule 9, the README and the RUNBOOK name only the property files. The progress
table does not list it as a gate change. Fix: add one line to the RUNBOOK "Recorded fitting
failures" paragraph and to the X46 plan before the run. It reads: "the primary phase writes
`failures.csv` and `failure-accounting.csv` under `STUDY.failure_bound` 0.01 (RM39 a2)". Fold the
same line into rule 9 at the artifact commit.

### m3 (minor): rule 9 and the module docstring cite PROPERTY_RULES for every clause

Rule 9 says "every declared clause (PROPERTY_RULES)", and the module docstring says the same.
`interval_calibration`, `simultaneous_coverage`, `root_n_and_efficiency` and `root_n_rate` are
read by the shared rules. `PROPERTY_RULES` holds only stability, increment and ipsi_primary. The
behaviour is correct. Fix at the artifact commit: write "(PROPERTY_RULES or the shared rule of its
family)".

### Nits

| id | finding | fix |
| --- | --- | --- |
| n1 | Two unwrapped docstring lines: `longitudinal_repeated_crossfit_properties.py:41` (164 characters) and `test_longitudinal_repeated_crossfit_design.py:18` (147 characters). Ruff does not flag them. | Rewrap at the artifact commit. The module hashes are not gated. |
| n2 | Rule 11 says "1.00 at the pilot reading", but only "0.89 predictively" is asserted. The computed value is 1.0000, so the text is right. | Optionally assert it in `test_the_joint_predictive_family_is_declared`. |
| n3 | The RUNBOOK says a stale `_lock` "must be deleted". `host_lock` removes a dead same-host lock itself (`regenerate.py:464-485`). | Write "is removed by the driver; delete it only if the driver refuses". |
| n4 | The `ci.yml` comment says the differential is about 7,600 CPU-seconds. The X46 subject adds about 1,350 (11.3 min at 2 workers). The 105-minute timeout still allows about 2.5 times the new total. | Update the comment when the job is next resized. |
| n5 | The RUNBOOK assumes `git` and `uv` are installed and does not mention Defender. Real-time scanning of about 125,000 `.pkl.gz` writes slows the run. A held handle during `os.replace` stops it, though the run resumes. | Add a prerequisite line and a Defender exclusion for `C:\x46`. |
| n6 | The worst-case accounting at R = 24,000 with up to 240 losses is unmeasured. For the increment, it computes up to 241 bootstrap intervals per clause. It runs only when there are failures, and it re-reads from checkpoints. | None needed. Note it in the RUNBOOK as a possible long tail after the fits. |

The `PROPERTY_WITNESS` value is the same for every stability trial, because all trials hold one
fixed sample per law. It is reported, not gated, so it needs no fix.
