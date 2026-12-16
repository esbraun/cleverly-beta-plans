# X158 A1 driver

The driver for the declared study `../A1-plan.md` (Rev 9). It runs against cleverly-tmle at
commit `192fddd6` (branch `claude/x158-f2`) and refuses any other commit or a modified `src/`.

| file | what |
| --- | --- |
| `law.py` | the laws, the oracle `Q` and near-oracle hazards, the declared cells and smoke seeds |
| `truths.py` | exact truths, population Kish, the closed-form `g` of each law (independent of the oracle hazards) |
| `test_design.py` | the design test: truths and Kish against adaptive quadrature, the declared Kish numbers, the oracle hazards against the closed form, the cells and seed streams |
| `driver.py` | one fit per seed, every declared record, the validity check, checkpoints, the smoke step |
| `read.py` | every gate, control and reading, and the verdict table |
| `runtime.md` | measured seconds per fit and the core-hour total |

## Cells

| cell | law | arm | n | R | seeds |
| --- | --- | --- | --- | --- | --- |
| `alarm-a-2000` | alarm | (a) | 2,000 | 4,000 | 20,000-23,999 |
| `alarm-a-4000` | alarm | (a) | 4,000 | 4,000 | 40,000-43,999 |
| `alarm-a-1000` | alarm | (a) | 1,000 | 1,600 | 10,000-11,599 |
| `alarm-b` | alarm | (b) `hazard_learner(2)` | 2,000 | 1,600 | 20,000-21,599 |
| `alarm-a-lin` | alarm | (a), linear fluctuation | 2,000 | 1,600 | 20,000-21,599 |
| `twin` | alarm, support `[0.5, 5.5]` | (a) | 2,000 | 1,600 | 20,000-21,599 |
| `contrast` | `dose_response_law` | (a) | 2,000 | 4,000 | 60,000-63,999 |
| `dial` | alarm, `b = 0.45` | (a) | 900 | 4,000 | 70,000-73,999 |
| `contrast-pilot` | `dose_response_law` | (a) | 2,000 | 1,000 | 91,000-91,999 |

`--start` is the replicate index within a cell (0-based): replicate `r` uses seed
`first_seed + r`.

## Commands

All commands run from `/home/user/cleverly-tmle` with its virtual environment, one thread per
process. `A1` is this folder and `O` the results root.

```bash
cd /home/user/cleverly-tmle
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
A1=/home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06/evidence/X158/studies/a1
O=$A1/results
LOGS=$HOME/x158-a1-logs; mkdir -p $LOGS        # logs stay outside $O and outside the repo
PY=.venv/bin/python
J=$(nproc --all)

# 0. Design test (about 15 s) and smoke (about 1 minute). The smoke must print
#    "smoke PASSED" and exit 0; it writes $O/smoke/smoke_passed.json, without which no cell starts.
$PY -m pytest -q -p no:cacheprovider $A1/test_design.py
$PY $A1/driver.py --smoke --out $O > $LOGS/smoke.log 2>&1; echo "smoke exit $?"

run_chunks() {   # args: the cells; runs every 200-replicate chunk, $J processes at a time
  $PY $A1/driver.py --list-chunks 200 --cells "$@" | xargs -P $J -L 1 bash -c \
    "$PY $A1/driver.py --cell \$0 --start \$1 --count \$2 --out $O >> $LOGS/\$0_\$1.log 2>&1 || echo \"FAILED \$0 \$1 exit \$?\" >> $LOGS/failures.log"
}

# 1. The contrast pilot (1,000 fits, 5 chunks), then its reading for the row thread.
run_chunks contrast-pilot
$PY $A1/read.py --results $O --pilot > $O/pilot-reading.txt     # post this to the row thread

# 2. The cells (132 chunks of 200 replicates; the order puts the gated cells first).
run_chunks alarm-a-2000 alarm-a-4000 dial contrast alarm-a-1000 alarm-b alarm-a-lin twin

# 3. The reading.
$PY $A1/read.py --results $O > $O/reading.txt
```

`python driver.py --list-chunks 200` with no `--cells` lists every cell's chunks in that order.

## Outputs, checkpoints and resume

- Each chunk writes `$O/<cell>/chunk_<start>_<count>.jsonl` (one line per fit), `.ckpt` (one seed
  per line, appended and fsynced after the fit's line) and `.meta.json` (one line per launch:
  the cleverly-tmle commit, library versions and the driver code's hash).
- A restart with the same arguments keeps exactly the checkpointed lines (a torn last line is
  dropped and recomputed), skips their seeds and continues. Fits are deterministic per seed, so a
  recomputed fit equals the lost one. To resume a whole run, rerun `run_chunks` with the same
  cells: finished chunks print `0 to go` and exit at once.
- A refused fit (`DataError`) writes a line with `refused` and counts as done; `read.py` counts
  refusals and leaves them out of every denominator.
- **Stops.** A fit whose re-target differs from the library by more than 1e-10 at any pair stops
  its process (exit 3, `STOP:` on stderr) before its line is written. In an oracle cell the
  density check (median of the per-fit statistic over every fit of the cell so far below 10%) is
  read every 20 fits and at chunk end; a failing reading stops the process the same way. Any
  `FAILED` line in `$LOGS/failures.log` or exit 3 ends the run: do not relaunch, report it to
  the row thread.
- Commit and push `$O` (the `.jsonl`, `.ckpt` and `.meta.json` files, the smoke folder, and the
  readings) at least hourly and after each finished cell, from a second worktree if the brief
  names a checkpoint branch. A successor restores `$O` from the last push and relaunches step 2.

## What a line holds

Per fit: `cell`, `seed`, `n`, `sec`, `lib_sec`, `n_nodes`, `used_nodes`, `dens` (the oracle
density statistic `stat`, its observed-dose and node parts, and `max`, the largest
`|g_hat / g - 1|`). Per pair (`rows`): truth `T`; library `psi`, `se`, interval `lo`/`hi`, `label`,
`inference`, sample Kish `kish`; `node_kish`; `pop_kish`; one-step `os` and `os_se` (`ddof=1`);
mutated one-steps `noR` (no residual) and `flip` (residual sign flipped); true-`g` one-step
`os_g0`, `os_g0_se` and re-target `rt_g0`, `rt_g0_se`; `validity_diff`; and in the smoke step
`mutation_diff` (the validity control).

## Choices the declaration leaves to the driver

- Smoke seeds: every cell's two replicates use 92,000 and 92,001 (the same draws across the
  paired arms); the `b = 0.6` oracle density control uses 92,010-92,019.
- The density statistic merges the pairs at each (row, dose) atom by summing their weights,
  which leaves the weighted median unchanged (checked equal to review 7's `dens2.py`).
- The validity mutation passes when the re-target leaves 1e-10 at some pair on every smoke fit.
- G2's combining rule reads the pairs where G1 finds coverage below 0.92 ("gated pairs").
