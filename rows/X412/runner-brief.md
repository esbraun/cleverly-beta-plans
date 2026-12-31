# X412 interval screen

Commit `8d5cf77de18c882774963dae1c9b89c24a7c13a5` of cleverly-tmle, detached. [Design review](design-review.md): cleared. Run only this commit, also if the branch moves on. You run and report. You change no file of the repository.

Set up with `pip install -e '.[dev]'` in the checkout. Use the reviewed environment, record the commit and dependency versions, verify the library import, and use a fresh scratch directory OUT per commit and seed root. Keep one numerical thread per process including OpenBLAS, MKL and OpenMP. No nested workers.

## Order and checkpoints

Run from the library root. Each command takes explicit zero-based data set slots. For example, the first job is `python -m tests.studies.interval_screen run OUT A grid 0`. Use `python -m tests.studies.interval_screen read OUT A grid` to read that law. Replace part and law together. The reader requires all slots. Each complete slot writes one JSON file by atomic rename. Keep the JSON files across jobs. Resume an interrupted batch with the same slot list, with only one writer per slot. A partial file has no standing. An exception stops the job. Save the traceback and investigate before resuming.

1. Run A grid, empty and ten, slot 0 each, in order. Read each before continuing. Require identical positions and ordered scenarios, truths within 1e-10, no rate discrepancy and detection of all three controls. Stop at any discrepancy. Preserve the checkpoints. Explain it before any more draws. A fault needs repair and a freshly seeded A.
2. Run B tiny and one, then C small and ten. Use slots 0 through 59 per law. Read each complete law. For a criterion B law only, an `extend` calls for exactly slots 60 through 119 and a new reading over all 120.
3. Finish B empty, high, low, two, cancel and C mean, ate, att, rr, three with the same first 60 slots and the same B extension rule. For description only, run B outside30 and outside40 with 10 each, weak with 60 and opposite with 20, then C dr with 10 and poor, poor_ate and sound with 60 each. Start each at 0. Report replacements and both counts per law. A B or C criterion miss goes back for the one group-rule repair and a complete new screen with fresh seeds. A second miss ends the row. Keep failed results.
4. Run `python -m tests.studies.interval_screen table OUT`. Preserve the log, checkpoints, configuration and timings. Deliver `interval-screen.csv` for `tests/canonical/interval-screen.csv`, one line per data set and scenario. Count replacements, low rows and alarms at the data set level only. For grid the failed, withheld and shown comparisons are exact equality indicators. The coverage comparison is the exact binomial p-value.

## Split between runners

| run | what | starts |
| --- | --- | --- |
| 1 | steps 1 and 2 above, on one machine with 4 cores. About 6 CPU-hours | now |
| 2 | step 3, half one: B empty, high, low, two, cancel, outside30, outside40, opposite, weak | when the row's session has read run 1 |
| 3 | step 3, half two: C mean, ate, att, rr, three, dr, poor, poor_ate, sound | with run 2 |

The row's session runs step 4 on all checkpoints. Copy new checkpoint files to the shared folder that your start message names after each law and at least once an hour. Never overwrite one there. Do not end your turn while a job runs.
When your run ends or stops, write one result file with the `read` line of each law, the replacements, wall and CPU time, versions and any traceback, and tell the row's session once.

## Capacity

Use 4 cores and 14 GB per shard. Allow 45 CPU-hours initially across two runners, plus up to 14 for extensions at the same contingency factor. The two-draw smoke projects 20.93 plus at most 5.22 CPU-hours at local speeds, including setup repeated for each pair and allowing five rows except grid. The prototype took much longer on opposite. These are estimates. Keep every shard under eight hours wall time, stop launching slots at six hours and enforce the eight-hour cutoff. Resume from the last completed slot.

| Shard | Slots per shard | Allocation |
| --- | ---: | --- |
| A | 1 | one process, under 1 CPU-hour projected per law |
| B opposite, C dr | 4 or fewer | one slot per core, about 1.4 to 2 CPU-hours per full shard at prototype speeds |
| All other B and C | 20 or fewer | split consecutive slots evenly over four processes by stride 4, under 1 CPU-hour projected per shard |

Keep the phase barriers even with spare cores. Never change law order in the code, seed roots, slot numbers, replacement rule, learners, bounds, fold settings, counts, group rule, denominators, tests, controls or thresholds. Never substitute smoke output, select favorable seeds, discard a failed draw or extend an unrequested law. A change of seeds for a repair needs a newly reviewed revision.

## Separate part after the screen

Use the reviewed repair revision for this part alone. Record its commit and dependency versions
and verify the library import. Leave the screen at 8d5cf77d and keep its checkpoints separate.
From the library root, use a fresh directory COVERAGE and one process with one numerical thread.

```text
python -m tests.studies.interval_screen coverage COVERAGE
```

Allow about 0.62 CPU-hours at the timed smoke speed. The independent seed is 765348921.
The action fits the 22 sampling laws in B and C, 2,000 times each except 200 for `dr`.
A reuses `empty` and `ten`. Its fixed `grid` has no sampling law for this comparison.
Each fit contributes once. Count an interval only when shown and count it as covered
when its endpoints include the population truth. Never replace a withheld fit.

Deliver `interval-coverage.csv` with columns `law,fits,shown,covered`, the log and actual hours.
Check for 22 distinct laws and 42,200 fits, with covered ≤ shown ≤ fits. Report coverage
as covered divided by shown, undefined if none were shown. On an exception preserve the
partial output and traceback and stop. These counts describe the original intervals and
do not enter any screen decision.
