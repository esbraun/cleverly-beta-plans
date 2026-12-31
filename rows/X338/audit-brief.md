# X338: runner brief for the registered audit (run only)

You run fits and push their ledger. You change no code, seed or limit, and you draw no conclusion from the numbers.

**Question.** Does the new rule change any result of the studies that are already registered? The script fits only the treatment model of each registered draw. It refits a draw in full, before and after the change, only when the bound clips something.

## Machine

One cloud machine, 4 cores, 16 GB. About 33 CPU-hours, 10 to 12 hours of wall time. The cap is 100 CPU-hours in all.

## Setup

1. Two worktrees of cleverly-tmle, both without `tests/canonical` data (`docs/development/contributing.md`, "Keep checkouts small"):
   - `CHANGE` at `d897047f9064b7bdec73b36e6ebba5ccb385a5bb` (branch `claude/project-thread-v9m2dt`),
   - `BASE` at `efd57bf035812820707bffbd26d167c199f5ce4f` (main). The two differ by this row alone.
2. One environment for both: `uv sync --locked --extra dev` in `CHANGE`. Use its `python` everywhere.
3. A new plans branch `claude/x338-audit`, cut from plans main. The scripts are in `rows/X338/evidence/build/`. Copy `registered_audit.py` once for each side and use that copy to the end of the side, because the ledger refuses a changed source within a side. **The base side needs the script from plans main of 2026-12-30 22:30Z or later:** the first version could not match some requests of `lmtp_ltmle_msm`. A change side that began with the first version keeps it.

## Run

Four processes, one for each group, each with its own output folder:

| group | families | `X338_CAP_HOURS` |
| --- | --- | ---: |
| A | `blip_projection` | 30 |
| B | `projection_thin_cells` | 30 |
| C | `working_model_few_events`, `longitudinal_repeated_crossfit`, `three` | 25 |
| D | `blip_projection_ladder`, `replicate_thin_projections`, `hazard_msm`, `hazard_multinode`, `ltmle_msm`, `lmtp_ltmle_msm`, `longitudinal_sdr`, `longitudinal_mtp`, `stochastic_categorical_ltmle`, `long_horizon_ltmle`, `in_sample_design_width_longitudinal`, `default_bands` | 15 |

For each group, first from the root of `CHANGE`:

```bash
export PYTHONDONTWRITEBYTECODE=1
PYTHONPATH="$PWD/src:$PWD" X338_CAP_HOURS=<cap> python <copy>/registered_audit.py <out>/<group> --side change --family <f1> --family <f2>
```

When that has ended, the same from the root of `BASE` with `--side base` and the same folder. It refits only the draws that clip.

- The same command resumes. Never delete a ledger.
- `X338_CAP_HOURS` has no default in the new script.
- A process that ends with "families left open" has unresolved requests. Report it, and let the other groups go on.
- Each family prints its projected CPU-hours after 200 draws. That line covers one family only. For the whole audit, both sides included, run this at every checkpoint:

  ```bash
  python rows/X338/evidence/build/audit_status.py <out>
  ```

  The figure is a forecast, and the caps of the groups are the hard limit. It ends with 0 when every request is screened and paired, 1 while work is open, and 2 when the whole audit is projected over 100 CPU-hours. **On 2, or when a process stops with "projected cost exceeds cap", stop and report.** Don't raise a cap.
- A line with "unresolved" or "fallback" is a result. Keep it and go on.

## Checkpoints

At least hourly, for each group:

```bash
python rows/X338/evidence/build/audit_checkpoint.py save <out>/<group> rows/X338/evidence/audit/<group>
```

Then commit and push with `git add -f`. A lost machine starts again from an empty output folder with

```bash
python rows/X338/evidence/build/audit_checkpoint.py restore <out>/<group> rows/X338/evidence/audit/<group> --lost <hours>
```

`--lost` is the CPU time that the group used after its last checkpoint. Estimate it high: the hours since that checkpoint, for one process. It counts against the cap. Report every restore.

Never end your turn while a run is going. Wait in the foreground with commands under 10 minutes.

## At the end

`audit_status.py` must end with 0. If it does not, report what it prints as open. Push into `rows/X338/evidence/audit/`, with its output:

- each group's `delta.json`, the `change-*-requested.json` files and the printed logs,
- `run.md`: commands, start and end in UTC, CPU-hours for each group and side, peak memory, versions, draws screened, clipped, paired and unresolved for each family, and the hash of the script. No verdict.

Report clipped draws of any family other than `three` and the design `loss_confounded` by name, because none is expected. Open no pull request.
