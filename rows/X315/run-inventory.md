# X315 run inventory

Plans baseline `50dd21e2d840` and library baseline `b8da26d12e79`. X151 regenerated the four records at library `4940e26bc9fc`. The owner map is in `tests/studies/evidence/red_cells.py` line 1287. The ledger table lists 12 keys. Its introduction still says nine.

## Existing red keys and evidence

| Canonical directory | Owned keys | Committed study |
| --- | --- | --- |
| `multi_arm_tmle3` | Truth rows under `cleverly-multi-arm-tmle/multi_arm_binary/` for `ate[medium vs high]`, `or[medium vs high]`, `rr[low vs high]`, `rr[medium vs high]` | Primary 800 draws at n = 1,500. The 99% SE-ratio upper endpoints are 1.2004–1.2031 against 1.20. All paired and property checks pass. |
| `omitted_variable_bound_plugin` | `interval_calibration/binary_unbalanced_atc_lower__correctly_specified` and `interval_calibration/binary_unbalanced_atc_upper__correctly_specified` | Primary and property budgets are 10,000 draws at n = 1,000 per scenario. Both lose 20 draws. The lower bound passes complete-case calibration and fails the worst-case fill. The upper bound fails complete-case calibration. The complete-case 99% SE-ratio upper endpoints are 1.0690 and 1.0707 against 1.07. |
| `case_control_known_prevalence` | `interval_calibration/case_control_design_i_j1_ey0__gated`, `interval_calibration/case_control_design_i_j1_rr__gated`, `interval_calibration/case_control_design_i_j3_ey0__gated` | 2,000 cases with one or three controls per case in design I and two matched controls in design II. Primary 1,200 and property 3,600 draws per design. The three 99% SE-ratio upper endpoints are 1.0975, 1.0760 and 1.0837 against 1.07. The evidence record is reporting. |
| `two_phase_tmle` | `interval_calibration/augmented_booster_case_cohort__gated`, `interval_calibration/augmented_declared_case_cohort__gated`, `interval_calibration/augmented_parametric_case_cohort__gated` | n = 4,000, primary 1,200 and property 3,600 draws per family. The three 99% SE-ratio upper endpoints are 1.0702, 1.0722 and 1.0715 against 1.07. R `txshift` covers only the shift family's declared and parametric routes. |

Multi-arm and two-phase have named exceptions in `tests/unit/test_red_cell_ledger.py` lines 147–188. The OVB side study at n = 4,000 with 5,000 draws passes both ATC bounds (`tests/diagnostics/x26_red_cells/binary_unbalanced-rerun-reading.csv`). The original keys remain red. The two multinomial cross-fitted lower-bound keys in that record belong to `X26-refusal-limited`. The separate 500-case record has no current red. Case-control and clustered comparison probes are in `tests/diagnostics/x315_calibrated_variance/`. Plans-side refits are in [probes](probes/).

## F18 sparse validation

The registered F18 declaration is at plans `861e276f` in `rows/X151/fixes/F18/step6/declaration.md`. The evidence is in `tests/canonical/sparse_arm_support/registered-report.txt` and `provenance.json` at the library baseline. Each of the five gated cells checks ATE and EY1 on 2,000 draws. The 99% Clopper–Pearson lower bound on supported coverage and the 99% bootstrap lower bound on SE/SD must both reach 0.92.

| Cell | Law or fit difference |
| --- | --- |
| `scale_L0.0065_noid` | `_mix(120, 0.9, 0.0065, J=400, M=20)` at n = 8,000 |
| `scale_L0.0065_id` | Same law with clustered inference |
| `scale_rigidQ` | Same law with a restricted outcome regression that omits `v` |
| `scale_noise30` | Same law with 30 null columns in the propensity model |
| `ladder_n4000` | `_mix(60, 0.9, 0.013, J=200, M=20)` at n = 4,000 |

Shipped coverage is 0.953–0.971 and SE/SD is 1.009–1.055 across the ten gated readings. The counted `M1_identity` control pairs 2,000 IID scale draws and requires width ratios at most 0.95 for ATE and EY1. Its recorded ratios are 0.844 and 0.839. Rule 4′ reports whole-cell and band undercoverage, including the boundary band `[F, 2F)`. The F18 calibration gates passed and the overall record carries the clustered concentration exception owned by X313.

At plans `50dd21e2d840`, [X313's declaration](../X313/sas/declaration.md) raises `scale_L0.0065_id` to 6,000 draws and adds the `uncal_scale` control. It carries the nonclustered scale cells and M1 only after refits establish equality. Its [brief](../X313/sas/brief.md) pins library `23796e78e4b`, with 81,600 fresh fits and 798 carry refits budgeted at roughly five and four core-hours respectively. Changes to the shared calibration can affect the carry. X314 owns `DRTMLE_scale`.

## Drivers and recovery

All four canonical commands enter through `python -m tests.canonical.<directory>.regenerate`. The X151 scripts and selected flags are archived at plans `861e276f` under `rows/X151/fixes/regen/screen/rerun/`. The study outputs are committed under the library's `tests/canonical/<directory>/`.

| Directory | X151 path and capability | Artifact commit |
| --- | --- | --- |
| `multi_arm_tmle3` | Shared driver with `--skip-reference` refits Python and pairs compatible committed R rows. The driver checks declared sample sizes and replicate prefix and guards against missing paired inputs. X151 copied the scratch artifacts into the record. | `7888b059899` |
| `omitted_variable_bound_plugin` | Shared driver with no R reference. X151 used `--keep-cache` for recovery through the subsequent 3,000-draw `x26_crossfit_bias` diagnostic and copied the scratch artifacts into the record. | `96a5f0a2bcf` |
| `case_control_known_prevalence` | Declared driver with no R reference. It verifies the clean pushed checkout and thread settings, writes into scratch and copies the finished record. | `881d7f1f4ce` |
| `two_phase_tmle` | Declared driver with an active R reference. The X151 laptop run used Docker. The shared driver runs primary Python, then R, then properties. The wrapper dispatches `--reference-only` separately. Shared `--skip-reference` refuses studies with extra artifacts and this one declares `harness.csv.gz`. | `662dc876100` |

`tests/canonical/declared_run.py` lines 9–26 and 173–213 document `--output`, `--jobs` and `--fresh`. Restart against the same cache and a new empty declared output directory. The key includes the declaration, commit and tree, sizes, versions and applicable reference environment. `--fresh` discards checkpoints. A failed verdict with a manifest still produces a record. A failure without a manifest leaves no registered record. X151 pushed cloud checkpoints every 40 minutes in verified tar parts of at most 90 MiB. The archived runner brief records foreground polling and checkpoint restore after a restart.

The four entry points have no `--shard` or `--merge` route. The framework's `sharded_run.py` is a separate driver with study-specific partitioning. Shared `--reuse-subject` checks committed primary rows and their sizes against the manifest, carries all primary rows and reruns properties. The flag is available in the shared driver when a comparator is absent or pending. It has no selective carry.

The original two-phase record already used the Python-first route. `a59318f59f7` produced its Python artifacts, `65b25435dca` declared the separate `--reference-only` stage and `2c776213746` registered R. `tests/canonical/regenerate.py` lines 1335–1393 and 2418–2450 cover the `pending_reference` record state, its required `Reference` provenance and later comparator declaration. `tests/studies/two_phase_tmle.py` lines 507–523 carry the committed subject harness in a reference-only run. See also [study guidance](../../guide/studies.md) lines 149–151 and 372–375.

## Recorded compute and transfer

| Directory | Historical wall time or budget | Committed directory size | X151 saved checkpoints and logs |
| --- | --- | --- | --- |
| `multi_arm_tmle3` | 0.8 core-hours budgeted with `--skip-reference` | 0.91 MB | 3.4 KB of logs |
| `omitted_variable_bound_plugin` | 25 core-hours budgeted using an upper measurement of 2.54 core-seconds per property replicate. X151's checkpoint times imply about 2h 04m at four jobs, including the diagnostic, if the first push followed the 40-minute cadence. No explicit wall time was recorded. | 43.67 MB | 1.27 GB |
| `case_control_known_prevalence` | 1,649.6 wall seconds at four jobs in the X151 log. The 500-case study took 69.2 seconds at four jobs. | 4.25 MB | 36.26 MB |
| `two_phase_tmle` | Original Python-only X7 run took 38,563.7 wall seconds at four jobs at library `40dab1b5331f`. X151's combined run took 46,645.2 wall seconds at 16 jobs. | 4.24 MB | 680.24 MB |

Sizes are Git blob totals rounded in decimal units. The declared wall times above had no saved-phase reuse markers. F18's parametric scale smoke measured 0.45 core-seconds per draw. The default-learner scale probe measured 296 wall seconds per fit with threading unrecorded. The full F18 run fit 194,000 replicates and 710,000 estimand rows. The X151 budget and X7 times describe different stacks and driver phases. [Study guidance](../../guide/studies.md) lines 113–140 uses property-trial throughput on the intended machine, budgets roughly an hour for each cloud runner's setup and handoff, and treats a runner share over 24 hours as exposed to restarts.
