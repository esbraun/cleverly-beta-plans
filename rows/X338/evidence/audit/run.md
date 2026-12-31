# X338 registered audit: run record

Numbers only. This file draws no verdict.

## Inputs

- Change side: cleverly-tmle `d897047f9064b7bdec73b36e6ebba5ccb385a5bb`. Base side: `efd57bf035812820707bffbd26d167c199f5ce4f`. Both lean worktrees.
- Environment: `uv sync --locked --extra dev` in the change worktree. Python 3.13.14, numpy 2.5.4, scipy 1.18.1, pandas 3.1.1, scikit-learn 1.9.1, kernel 6.18.44. One 4-core machine.
- `registered_audit.py`, sha256: change side `4acca8e30b1e44fa98f51c3a0c60734ba4ab30f0d79404e47b7261aa842d2749` (first version), base side `7fa3598d4cbe66cd498f84572734c9af63b6f4ccf0426f4fe7c9112cf4ba010b` (plans main after 13e0e659).
- Ledger source digests, the same in all four groups: change `3d43a4a373ee81bf63b09062baf75f731556fecac350d14dac7b21d9e78c309f`, base `8f616a0be079dcacfff7bdfe9e3ed6ef0af6f442d3e17464c88473ec2188c436`.
- `audit_checkpoint.py` and `audit_status.py`: plans main of the time, updated after 95cc6cf0 from checkpoint `0005` on.

## Commands

As in `audit-brief.md`, one process a group, `X338_CAP_HOURS` 30, 30, 25, 15 for A, B, C, D:

```
PYTHONPATH="$PWD/src:$PWD" PYTHONDONTWRITEBYTECODE=1 X338_CAP_HOURS=<cap> python <copy>/registered_audit.py <out>/<group> --side change|base --family ...
```

## Times (UTC, 2026-12-30 and 31) and CPU time

CPU hours are the ledger's `costs` rows.

| group | change start | change end | change CPU h | base start | base end | base CPU h | peak bytes |
| --- | --- | --- | ---: | --- | --- | ---: | ---: |
| A | 30th 21:10 | 31st 06:57 | 9.74 | 06:57 | 06:58 | 0.01 | 895463424 |
| B | 30th 21:10 | 31st 05:15 | 8.04 | 05:16 | 05:17 | 0.02 | 896004096 |
| C | 30th 21:10 | 31st 04:02 | 6.83 | 04:02 | 04:15 | 0.22 | 896200704 |
| D | 30th 21:10 | 31st 02:08 | 4.92 | | | | 894828544 |
| D resume | 31st 02:09 | 31st 02:17 | 0.13 | 02:18 | 02:19 | 0.02 | 896356352 |

Total recorded: 29.9 CPU hours. Not recorded (see below): at most about 3 CPU-minutes for B and under 1 for the D resume, from wall time less recorded time.

## Draws

`audit_status.py` ends with 0 (`audit_status.txt`). No ledger row holds an error or a screen error.

| group | family | screened | clipped | paired | unresolved |
| --- | --- | ---: | ---: | ---: | ---: |
| A | blip_projection | 66600 | 0 | 0 | 0 |
| B | projection_thin_cells | 62000 | 0 | 0 | 0 |
| C | working_model_few_events | 18500 | 1923 | 1923 | 0 |
| C | longitudinal_repeated_crossfit | 28000 | 0 | 0 | 0 |
| C | three | 410 | 410 | 410 | 0 |
| D | blip_projection_ladder | 2000 | 1 | 1 | 0 |
| D | replicate_thin_projections | 0 | 0 | 0 | 0 |
| D | hazard_msm | 31600 | 0 | 0 | 0 |
| D | hazard_multinode | 8800 | 0 | 0 | 0 |
| D | ltmle_msm | 14500 | 0 | 0 | 0 |
| D | lmtp_ltmle_msm | 30500 | 0 | 0 | 0 |
| D | longitudinal_sdr | 8000 | 0 | 0 | 0 |
| D | longitudinal_mtp | 2000 | 0 | 0 | 0 |
| D | stochastic_categorical_ltmle | 4000 | 0 | 0 | 0 |
| D | long_horizon_ltmle | 0 | 0 | 0 | 0 |
| D | in_sample_design_width_longitudinal | 20000 | 0 | 0 | 0 |
| D | default_bands | 4000 | 0 | 0 | 0 |

All 1923 clipped draws of `working_model_few_events` are of the design `loss_confounded`.

**Clipped outside `three` and `loss_confounded` (none was expected):** one draw, `blip_projection_ladder`, design `l_2000`, replicate 24, property stage (ledger number 49 in group D). It is paired.

## Departures and incidents

- The launcher shells that would have gone from change to base were stopped about 22:31 on the 30th (coordinator: hold the base side). The Python processes ran on. Each base side started after its change side ended.
- **D, about 01:50 on the 31st.** My checkpoint ran `audit_status.py` on the live ledger. D's meter thread ended with `database is locked`, and the script abandoned `longitudinal_mtp` (1826 of 2000 saved by then) and `stochastic_categorical_ltmle` with the same message. From then, checkpoints and status read a SQLite backup copy of each ledger. D's cap was watched with `ps` until the process ended at 4.91 CPU hours, and the ledger held that time (17695 s).
- The same change command on the same copy was then run again for D. After it, both families hold every requested draw once, and no ledger row mentions `database is locked`.
- **At the end of the D resume (02:17) and of B (05:15)** the meter thread and the final `costs` update failed with `database is locked`. The likely cause is the script's own long read in `delta()`; this is an inference from the traceback. All draws were committed and `delta.json` was written. These two processes printed no total line.
- The worker process of the session restarted more than once; the run processes were not affected.
