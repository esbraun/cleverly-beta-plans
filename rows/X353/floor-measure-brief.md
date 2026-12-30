# X353 runner brief: the static floors on the shipped code

PRIORITY: fix study. Do not start it before the review of [section 5a](plan.md) is cleared and the commit below is filled in.

Read only this brief. The run decides nothing. Read no verdict and report none.

| item | value |
| --- | --- |
| code | cleverly-tmle, commit `COMMIT`, with the rows of `few_cluster_longitudinal_designs`. Change no file there |
| script | `rows/X353/probes/floors/measure.py` of cleverly-beta-plans, commit `PLANS_COMMIT` |
| work | 1,001 keys, about 840 CPU-hours: 1,548 by the timing of the committed run, times .54 for the share of the static plans |
| memory | under 1 GB a process |
| place | Google Compute Engine (Spot), at most three machines at a time: with 64 cores each about 5 hours with the setup. Cloud runners with 4 cores would need 18 shards of 12 hours. The coordinator chooses |
| Scratch | `/tmp/x353-floors`, `/tmp/x353-floors.log` |

## Steps

1. Get the code: a lean clone, `git sparse-checkout add 'tests/canonical/few_cluster_longitudinal_designs/**'`, then `git checkout COMMIT`. `git status --short` must print nothing, because every key records the commit.
2. Install with Python 3.13: `python3.13 -m venv .venv && .venv/bin/pip install -e '.[dev]'`.
3. Smoke test, about 3 minutes. It must end with `1 of 1`:

   ```bash
   PYTHONPATH=. .venv/bin/python PLANS/rows/X353/probes/floors/measure.py --output /tmp/smoke --jobs 1 --only k1_lc_none_end,equal40,39
   ```

4. Run shard I of K, one job for each core:

   ```bash
   PYTHONPATH=. nohup .venv/bin/python PLANS/rows/X353/probes/floors/measure.py --output /tmp/x353-floors --shard I/K --jobs $(nproc --all) > /tmp/x353-floors.log 2>&1 &
   ```

5. The same command resumes after a stop. A finished key has a file `done` under `keys/`, and the looks of an open key lie under `scratch/`. Save both folders at least once an hour (without the `chunks-*` folders).
6. At the end pack `keys/` without the audit rows and push it to the branch that the row's thread names: `tar czf floors-I.tar.gz --exclude='*audit-rows*' -C /tmp/x353-floors keys`. `.gitignore` drops `*.gz`, so stage it with `git add -f`.
7. Report the number of finished keys, the CPU-hours and the commit of the results. Then delete everything on the `Scratch` line.

## If something goes wrong

Change no code, seed, look or list of keys. When a key raises an error, let the others finish, report its name and the error, and stop there.
