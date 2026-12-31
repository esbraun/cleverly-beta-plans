# Runner brief

Development only until the plan records the reviewed commits. The working tree has no authority to run the final schedule. Do not use a development directory for a later run.

Use the workspace layout in which `plans`, `base`, `tmle`, `env` and `scratch` are siblings. Run from their parent with the environment's Python 3.13, bytecode disabled. For a rehearsal use `python plans/rows/X408/evidence/harness/run.py dev scratch/rehearsal` with a fresh output name. Both modes import `base` from a checkout of the table commit. The builder's rehearsal used `../build/overlay.py` instead, which is kept as its record.

After review, commit this directory with the truth table and dependency list together, keeping `../common.py`, `../pilot.py` and `../final_library.py` in that revision. Record the full harness, table and build commits in the subsequent plan commit as §4 requires. Set HARNESS_COMMIT, TABLE_COMMIT and BUILD_COMMIT to those three hashes. Use clean worktrees with base at the table commit and tmle at its reviewed descendant. The launch command after those checks is `python plans/rows/X408/evidence/harness/run.py final scratch/single`. Assertions must be enabled. Run once. Stop on any error. Keep the whole directory including incomplete files and logs.

The supervisor creates a new directory exclusively, detects the host kernel in a separate interpreter, pins all three thread counts, sets the hash seed and starts fresh interpreters. Each B triple runs main1, main2, build in sequence. Each output has a run identifier and exit record. Only the comparator reads the rows, after the machine check. An infrastructure mismatch needs a fresh complete triple on one verified machine with unchanged inputs. A numerical or statistical miss ends the row. Never pool partial runs. Archive the inputs, per-shard counts, rows, manifests, logs, exits and summary outside the repository.

## Counts and decisions

`schedule.py` gives every seed and index. The development B schedule uses 408999 plus part and a short fixed list including mixed tables. The regression at 770401 index 26 belongs only to `break_worker.py`. A uses development seed 408993 and four accepted paths in each cell. The final sizes are exactly the sizes in §4. No command to test the final mode belongs in the rehearsal.

In each A cell, counts give attempts, survivors passed over, empty sets passed over, and accepted draws. Missing-set counts can overlap. Codes 0, 3 and 2 mean absent WA 00, 11 and 10. Codes 4 and 5 mean empty terminal rule and control sets. Every coverage numerator uses accepted draws as denominator. Loss pairs are [missed, covered] for the new decision, the previous direction check and an oracle that drops misses. Only the first six functions are primary. All ten are checked against the integer oracle. In `supports.csv` each mask is a bit set, least significant bit first, in P1, Q1, P2, Q2, survival order. A one in a decision column means withhold.

B uses the exact draw definition extracted from the historical source. `expected.py` constructs the ordered level, difference, function, table and probe keys and their arguments. Levels carry +1, differences carry +1 and −1. Each first event moves every later incidence of that cause. Positive-weight terminal followers decide fullness. A static hazard with every terminal follower in an all-event treatment cell and at least two observed causes has no gap or width. The comparator checks its loadings separately. Only seen with fewer than two observed causes and last visit at K=1 are omitted. The any-event checks use the reported level and difference directly.

Exact byte arrays include shape and dtype. Infinite Satterthwaite degrees of freedom are captured as the documented infinite reference. An undefined withheld range endpoint is encoded as the string NaN. A plug-in SE of exactly 0 has no test, so its p-value is encoded as NaN, and the comparator accepts that only beside an SE of 0 and limits equal to the point. None of these stands for a missing field. Required points, variances, curves, public limits, every other public p-value and plug-in spreads must be finite. The table's diagnostic-only layout is checked separately from a mixed layout.

## Development controls

With the same thread and kernel settings, PYTHONHASHSEED=88001 and the build src and root first on PYTHONPATH, run `break_closed.py`, `break_comparator.py scratch/rehearsal` and `break_worker.py` from this directory by path. These scripts use development data only. `break_comparator.py` reads the rehearsal and mutates copies. The unmodified run must pass first.

## Environment

`dependencies.txt` is the builder's list without its two Windows-only packages, colorama and pywin32-ctypes, for a Linux run. Install it with `--no-deps` into a fresh Python 3.13 environment and do not install cleverly: the supervisor sets the import path.
