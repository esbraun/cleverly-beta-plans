# X353 runner brief: the six floors with a supported label

The result decides whether six floors stay before the merge of X353 ([section 5a](plan.md)). Read only this brief. The run decides nothing. Read no verdict and report none.

| item | value |
| --- | --- |
| code | cleverly-tmle, commit `71d6b412`, with the rows of `few_cluster_longitudinal_designs`. Change no file there |
| script | `rows/X353/probes/floors/measure_six.py` of cleverly-beta-plans, commit `5555df3d` |
| work | 72 keys of the pilot and about 38 of its step part (400 draws each), then about 88 keys of up to 8,000 draws. About 30 CPU-hours: 4 for the pilots and 26 for the keys, by the timings of the check and of the committed run |
| place | one machine with 4 cores and 16 GB, about 8 hours. No shards |
| results branch | `claude/x353-six-floors` in cleverly-beta-plans |
| Scratch | `/tmp/x353-six`, `/tmp/x353-six.log` |

## Steps

1. Get the code: a lean clone, `git sparse-checkout add 'tests/canonical/few_cluster_longitudinal_designs/**'`, then `git checkout 71d6b412`. `git status --short` must print nothing.
2. Install with Python 3.13: `python3.13 -m venv .venv && .venv/bin/pip install -e '.[dev]'`.
3. Start the run from the root of the cleverly-tmle clone. `PLANS` is the path of the plans clone:

   ```bash
   PYTHONPATH=src:. nohup .venv/bin/python PLANS/rows/X353/probes/floors/measure_six.py run --output /tmp/x353-six --jobs 4 > /tmp/x353-six.log 2>&1 &
   ```

   The log names each finished pilot and each finished key with its minutes. Start from an empty folder. The tool refuses a folder of another commit or other library versions, so change neither during the run.
4. The same command resumes after a stop: finished pilots and finished keys are kept, and an open key starts over (about 20 minutes each on one core). Edit no file in the folder: each finished key is sealed with the digests of its files. At least once an hour, save the folder and push it to the results branch. Leave out the working files of open keys:

   ```bash
   tar czf six-floors.tar.gz --exclude='*audit-rows*' --exclude='*scratch*' -C /tmp/x353-six .
   ```

   Put it at `rows/X353/run/six-floors.tar.gz`. `.gitignore` drops `*.gz`, so stage it with `git add -f`. Below 30 MB is expected. If it is larger, say so and do not push it.
5. The run is complete when the log shows the last key, `key N of N`, and ends with `finished`. Save and push once more.
6. Report the number of finished keys, the wall time, the CPU-hours and the commit of the results. Then delete everything on the `Scratch` line.

## If something goes wrong

Change no code, seed, look or list of keys. When a key raises an error, let the others finish, report its name and the error, and stop there. The same holds when the tool refuses its own folder.
