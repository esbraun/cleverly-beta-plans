# X314 pilot results

Development diagnostics only. The [approved pilot](pilot-brief.md) ran on `codex/x314-sparse` @ b8036ff0f3dcae1eda6dcb397bad479e3e80191f with plans b3648179b6e4bd2c5955a9e7d633cd975571a298.

## Run and checks

- All 19 design and driver tests passed. Smoke used 20 paired draws. All 4,000 new pilot draws produced numerical results. No exit was excluded.
- Verified snapshots smoke-finished-20261224T134013227295833, pilot-running-20261224T140059930187346 and pilot-finished-20261224T140517191099075. Checkpoints cdf106bfe2de, 41c80619df43 and `codex/x314-pilot-ckpt` @ 11b74042d4ff8ff071ec7dd1577ca52632db090d. The final tree has 22 smoke files and 4,002 pilot files. Read rows/X314/pilot-data/pilot/summary.json at that commit.
- Smoke took 21 seconds, pilot 1,467 seconds including 1,452.6 for fitting (165.2 draws per minute on eight workers). Spot lifetime 1,896 seconds. Estimated USD 0.0685 at USD 0.13 per VM-hour before storage and transfer. VM and boot disk deleted. A second live inventory found zero matching instances or disks.

## Findings

All 400 draws per setting. The ratio is median SE over empirical SD on the inference scale. Labels count the actual sparse status.

| Setting | EY1 labels | ATE labels | EY1 coverage | ATE coverage | EY1 ratio | ATE ratio | Stalls | Caps |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| D | 0 | 0 | 0.9475 | 0.96 | 1.0161 | 1.0261 | 0 | 1 |
| DA | 0 | 0 | 0.95 | 0.96 | 1.0281 | 1.0535 | 0 | 1 |
| Dnegative | 0 | 0 | 0.9575 | 0.9525 | 1.013 | 1.0146 | 0 | 2 |
| Dprimary | 0 | 0 | 0.9425 | 0.95 | 1.0092 | 1.0002 | 0 | 1 |
| L | 1 | 1 | 0.8925 | 0.8 | 0.959 | 0.9743 | 107 | 9 |
| S | 400 | 400 | 0.93 | 0.93 | 0.8127 | 0.8409 | 204 | 4 |
| S16000 | 400 | 400 | 0.9525 | 0.95 | 0.9697 | 0.9722 | 4 | 2 |
| S4000 | 400 | 400 | 0.835 | 0.91 | 0.7573 | 1.3507 | 354 | 2 |
| SW | 400 | 400 | 0.95 | 0.94 | 1.0544 | 1.0093 | 1 | 61 |
| W | 0 | 0 | 0.95 | 0.965 | 1.0195 | 1.031 | 1 | 386 |

At n = 8,000 the sparse ATE ratio is .841 by the median, 1.448 by the mean and 1.880 by RMS. The warning reaches this shortfall without changing the SE. S and SW have no unlabelled fits to assess. At 16,000, S remains flagged throughout despite the improvement in the ratios.

At target the first budget step is 4,400, with a .974714 joint pass bound under the planning assumptions. The plug-in calculation flags D ATE and both W targets, on all draws and on the identical unlabelled sets. Diagnose the iteration exits and extend the pilot before freezing registration.
