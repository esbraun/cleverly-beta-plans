# R historical fixed-input checks

Audit library pin `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. This is a set of short
regression probes against that pin. No coverage study, bias alarm, tolerance fitting,
registered study, timing ladder or library writes. The historical Git revisions supply
probe sources only. See [provenance and expected observations](../R-recovered.md).

## Execution

Use the lead's clean GCP audit worker with private plans origin access and partial clone
support. Use a fresh worker per command. In the audit directory of the detached plans
checkout, set `REV` to the full approved plans SHA supplied by the lead containing this
brief, drivers and `short.sh` dispatch. Check that `git rev-parse HEAD` equals it.

```bash
bash briefs/short.sh recovered-data "$REV" slots,labels,nan,reach,levels,atoms,shift,roles,att,ids,bands
bash briefs/short.sh recovered-effects "$REV" trial,point,keys,regime
```

One worker may instead run both lists joined by a comma under job `recovered-all`.
Run each ID once only. If the first data batch was already assigned without the optional
negative control `reach`, only `bash briefs/short.sh recovered-reach "$REV" reach` remains
for that control. Never schedule `primary_data.py` as part of this packet.

The acquisition and dispatch commands are in [recovered.sh](../probes/R/recovered.sh).
For example, the X149 input is acquired from the **plans** remote with

```bash
sha=0a412a3dced8ba48658e626f62f644ae997dea26
timeout -k 5 90 git fetch -q --depth 1 --filter=blob:none origin "$sha"
timeout -k 5 60 git show "$sha:rows/X149/probes/p03_bands.py" > "$archive/bands.py"
```

The script sets `archive=$HOME/recovered` in empty scratch and applies the same commands
with the exact revision, directory and stem per ID. X147 inputs come from the assigned
plans SHA via `git show`, including `_common.py`. The driver checks the full Git blob ID
of each input before executing any of its source lines. Retrieval failure or checksum
mismatch blocks the affected case. Never substitute a current probe or run whole archive
directories. In particular X149 p03 contains large unrelated cells.

`short.sh` supplies Python 3.13, the editable locked dev environment (NumPy, pandas,
scikit-learn, SciPy and cleverly), git, uv, GNU timeout/time, setsid, Linux /proc and
the worker's authenticated artifact store. The selected learner cases omit unused
CatBoost/LightGBM imports. No extra installs or R runtime. Thread variables are one.
Every probe uses `"$py" -u -B -I probes/R/recovered.py "$task" "$archive" "$sha"`.
The environment file records the process settings. Isolated Python ignores Python-specific
environment variables, so `-B` and `-u` are explicit.

## Boundaries and evidence

| case | timeout seconds | maximum input rows |
| --- | ---: | ---: |
| slots / labels / nan / reach | 180 / 120 / 120 / 180 | 1,500 / 600 / 2,000 / 1,500 |
| levels / atoms / shift | 180 / 240 / 540 | 4,000 each |
| roles / att / ids | 120 / 240 / 120 | 600 each |
| bands | 240 | 2,400 |
| trial | 360 | 400 |
| point / keys / regime | 360 / 540 / 720 | 1,200 / 1,200 / 1,500 |

These are safety ceilings. Each cell is expected to take seconds to a few minutes, with
no pilot timing evidence yet. Do not extend a timeout. The dedicated worker needs at
least 3 GiB available before each cell and during it. The common supervisor checks at
0.25 s intervals and kills the process group if that floor is breached. The dispatcher
leaves a 180 s margin beyond the cap before the 6,750 s reservation boundary. Treat
status 77 (memory), 124/137 (timeout or kill), 75 (existing output or reservation
boundary) or incomplete records as inconclusive. Inspect standard error and all expected
lines even when status is zero. Original scripts catch exceptions, including the expected
named refusals that they can print as FAIL or ERR.

Each cell backs up stdout, stderr, time and status for `runs/R-recovered/<id>.*` as
`rec-<id>` through `one`. Stdout in the wrapper's `.jsonl` file is historical **text**.
Keep the session active with foreground checks every few minutes. After a restart,
inventory verified uploads with the lead. Resume only IDs that never started on a new
worker and new job suffix. Preserve partial results, flag interruptions, and leave
interpretation and repository writes to the lead. Never change parameters or rerun a
finished case to alter the result.
