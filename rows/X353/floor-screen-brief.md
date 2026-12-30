# X353 runner brief: step A of the floor replay

Read only this brief. The plan behind it is section 5a of [plan.md](plan.md). The run reads fits and decides nothing.

| item | value |
| --- | --- |
| code | cleverly-tmle, commit `4a5d5f5d` of branch `claude/project-thread-qe7h19`. Change no file there |
| script | `rows/X353/probes/floors/screen.py` and `collect.py` of cleverly-beta-plans main |
| machine | 4 cores, 16 GB, one shard each. 4 shards in all |
| cost | about 37 CPU-hours in all, so about 2.5 hours a shard. Memory under 400 MB a process |
| result | `rows/X353/probes/floors/screen-I.csv.gz`, one for each shard I, a few hundred kB |

## Steps

1. Get the code. Work from a lean clone, add the study's rows, and check out the commit:
   `git sparse-checkout add 'tests/canonical/few_cluster_longitudinal_designs/**'`, then `git checkout 4a5d5f5d`.
2. Install with Python 3.13: `python3.13 -m venv .venv && .venv/bin/pip install -e '.[dev]'`.
3. Smoke test, about a minute. It must end with `status moved 0`:

   ```bash
   PYTHONPATH=. .venv/bin/python PLANS/rows/X353/probes/floors/screen.py --output /tmp/smoke --shard 200/400 --jobs 4
   .venv/bin/python PLANS/rows/X353/probes/floors/collect.py --input /tmp/smoke --output /tmp/smoke.csv.gz
   ```

4. Run your shard I of 4 in the background, with the log in a file:

   ```bash
   PYTHONPATH=. nohup .venv/bin/python PLANS/rows/X353/probes/floors/screen.py --output /tmp/screen --shard I/4 --jobs 4 > /tmp/screen.log 2>&1 &
   ```

   Look at the log every 20 to 30 minutes and do not end your turn before it is done. The same command resumes after a stop, because each configuration is a file of its own.
5. Every hour, and at the end, write the summary and push it to your own plans branch:

   ```bash
   .venv/bin/python PLANS/rows/X353/probes/floors/collect.py --input /tmp/screen --output PLANS/rows/X353/probes/floors/screen-I.csv.gz
   ```

6. At the end open a plans pull request with this one file, merge it with `python tools/merge_pr.py NUMBER`, and report the line that `collect.py` prints.

## If something goes wrong

Do not change the code, the seeds, the number of draws or the list of configurations. If a configuration raises, stop and report the error with its name. A status that moved is a finding: report it and go on.
