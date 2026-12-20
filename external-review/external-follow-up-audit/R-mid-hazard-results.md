# R mid hazard · X168-F5, F6 and F7

**All ten cold tasks reached their declared outcomes.** The historical pooling-blind guard did not recur on the eight-interval pair. The 20-interval pooling comparison and drift pilots leave the larger memory questions open. No new confirmed regression, full-ladder clearance or statistical result follows.

I reviewed [the hazard assignment](briefs/R-res-mid.md#fixed-inputs-and-gates) through deposit `2b123f82d4e1dd62d18ce03c1469c6bd5d6a994d` using existing records only. The coordinator verified 12 packets. The [environment](runs/wave-rmid-hazard-a.txt) records plans `251857bbd2d5599d0267abddac1e5afbc23a1aac`, library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`, Debian 12, Python 3.13.18, eight CPUs, 31 GiB reported, no swap and six native settings of one. [Preflight](runs/R-res-mid/check-rmid-hazard-a.jsonl) identifies the four harness blobs and survival route at historical parent `1ca15c3b195c08bf4dbd2c10f4dee542cc291330`. Both OpenBLAS pools and OpenMP reported one thread. Nine planted designs registered 9.00098 units and three Newton entries registered three. These controls exercise the meters.

All 11 status files and timer exits were zero, stderr files empty and final markers present. No recorded warning in any phase, including fit. Memory guidance appeared in plan notes and explicit refusals. A caller skipping the preview did not receive the plan notes as fit warnings. The [archived route](../library-audit-2026-12-06/evidence/X168/probes/survival_route.py) and [selected inputs](probes/R/res_mid_routes.py) used discrete survival, coded columns, p = 100, seed zero, L0, one job, ten folds and two static arms. The 100,000 auxiliary truth rows are separate from fit size. The reports contain one risk contrast at horizon 5 for eight intervals and four at 5, 10, 15 and 20 otherwise. The abbreviated report text cannot establish numerical equality.

## Admission, prices and clocks

[One-byte pooled](runs/R-res-mid/tiny8.jsonl) and [one-byte node-wise](runs/R-res-mid/node8.jsonl) each produced a named LongitudinalMemoryError at both plan and fit, identifying LTMLE, max_memory_bytes, the one-byte budget, predicted bytes and zero fitted learners. Each guard pair recorded zero learner entries. Their predictions exactly match the corresponding automatic-budget rows below. Neither control hit a learner sentinel. Sampled fit RSS / PSS were 444,882,944 / 441,681,920 and 444,297,216 / 441,178,112 bytes. Whole-process peaks occurred during build. GNU time recorded 513,716 and 513,052 KiB in 6.36 and 6.42 s respectively, under 90 s each. Preflight took 5.96 s and 402,508 KiB.

The eight admitted calls had one instrumented learner process each. The fit count column shows planned / completed training calls. An asterisk marks a non-exact plan. Timed calls include predictions. Wall and learner interval union are seconds for the cold fit. Process time includes setup, generation, preview and report. The memory predictions are in the notes even where the structured peak field is null.

| Raw record | Predicted bytes | Fits | Timed calls | Fit wall / union | Process s / cap | GNU peak KiB |
|---|---:|---:|---:|---:|---:|---:|
| [pool8](runs/R-res-mid/pool8.jsonl) | 2,218,130,427 | 30 / 30 | 240 | 36.343 / 3.806 | 43.21 / 330 | 1,517,684 |
| [nodefit8](runs/R-res-mid/nodefit8.jsonl) | 1,582,736,160 | 160 / 160 | 720 | 33.783 / 3.478 | 40.74 / 330 | 678,564 |
| [hazard](runs/R-res-mid/hazard.jsonl) | 373,604,923 | 400 / 400 | 1,800 | 11.775 / 1.307 | 18.14 / 150 | 379,528 |
| [pooled](runs/R-res-mid/pooled.jsonl) | 461,155,500 | 30 / 30 | 160 | 13.514 / .674 | 19.87 / 150 | 521,448 |
| [iter](runs/R-res-mid/iter.jsonl) | 196,835,086 | 1,200* / 1,200 | 2,800 | 5.105 / 1.839 | 11.50 / 150 | 402,124 |
| [iterpool](runs/R-res-mid/iterpool.jsonl) | 411,496,472 | 1,020* / 1,020 | 2,080 | 4.929 / 1.581 | 11.39 / 150 | 500,800 |
| [dr20](runs/R-res-mid/dr20.jsonl) | 318,308,923 | 400 / 400 | 1,800 | 20.142 / 1.346 | 26.56 / 180 | 407,568 |
| [dr25](runs/R-res-mid/dr25.jsonl) | 388,220,852 | 500 / 500 | 2,250 | 20.196 / 1.538 | 26.66 / 210 | 423,900 |

No count miss. The 20-node hazard previews explicitly mark extrapolation for node count and both iterated-mean previews add censoring. The 25-node drift preview flags 101 design columns. Drift at 20 and both eight-node previews carry no extrapolation note. These labels concern guard calibration. The clocks cannot judge warm performance, training concurrency or uninstrumented work.

## Memory comparisons

All readings below are bytes. Each rise subtracts the indicated entry RSS from sampled fit peak RSS. Build entry follows frame generation, plan entry follows study construction, and fit entry follows planning. The [historical harness](../library-audit-2026-12-06/harness/cell.py#L266-L283) used the last sample through the end of planning. Fit entry is the closest available comparison here. The roughly 50 ms sampler can miss spikes. Fit samples showed three OS threads and no children. Whole-process GNU peaks include other phases.

| Task | Fit peak RSS / PSS | Rise from build | Rise from plan | Rise from fit | Fit rise / node design | Fit rise / full pooled stack |
|---|---:|---:|---:|---:|---:|---:|
| pool8 | 1,540,878,336 / 1,537,525,760 | 1,213,722,624 | 1,102,323,712 | 1,102,692,352 | 13.65 | 1.69 |
| nodefit8 | 682,127,360 / 678,799,360 | 354,381,824 | 242,274,304 | 235,057,152 | 2.91 | — |
| hazard | 356,474,880 / 353,261,568 | 83,927,040 | 68,603,904 | 63,639,552 | 7.88 | — |
| pooled | 516,812,800 / 501,257,216 | 233,472,000 | 224,419,840 | 226,775,040 | 28.07 | 1.39 |
| iter | 377,573,376 / 374,313,984 | 94,191,616 | 83,677,184 | 83,345,408 | 10.32 | — |
| iterpool | 492,863,488 / 473,814,016 | 219,996,160 | 205,398,016 | 190,746,624 | 23.61 | 1.17 |
| dr20 | 385,011,712 / 381,836,288 | 101,584,896 | 91,541,504 | 91,541,504 | 11.33 | — |
| dr25 | 399,167,488 / 396,098,560 | 116,072,448 | 107,626,496 | 104,288,256 | 12.91 | — |

For comparison with the fixed group, subtracting data entry before generation gives rises of 1,279,889,408 and 421,027,840 bytes for pool8 and nodefit8, 95,436,800 and 255,717,376 for hazard and pooled, 116,535,296 and 231,686,144 for iter and iterpool, and 123,723,776 and 138,436,608 for dr20 and dr25. These include creation of the input.

The historical float64 node design is n × 101, or 80,800,000 bytes at 100k and 8,080,000 at 10k. The full pooled reference n × T × 102 takes 652,800,000 and 163,200,000 bytes at the respective tested sizes. Actual largest training matrices differ. The logger retains the maximum cell count but only the first 30 sorted distinct shapes. The pooled hazard rows explicitly show 601,478 × 102 and 109,609 × 102. Iterpool has the same 11,180,118-cell maximum as pooled at 10k. Its shape is consistent with 109,609 × 102. Node-wise maxima are consistent with 90,000 × 101 for nodefit8, 9,000 × 101 for hazard and both drift fits, and 9,000 × 100 for iter. These latter factorizations use fold and width information where the list truncates. An RSS multiple cannot count simultaneous copies.

## Historical disposition

- **[X168-F6](../library-audit-2026-12-06/findings/X168-F6.md).** At 100k × 100 and eight intervals the old pooled and node-wise predictions were identical at 1,582,736,160 bytes. Old pooled warm rise was 4.15 GB. The new pooled prediction includes a [separate stack term](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/longitudinal-tmle.md#L4197-L4258). Both automatic fits stayed below their predictions and the 3 GB above-input line. The node-wise prediction is about 6.7 times sampled fit rise. Keep this as a conservatism question. The refusal's 3.5 factor concerns [traced calibration peaks](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/longitudinal-tmle.md#L4118-L4126), a different measure from incremental resident memory. No intermediate explicit budget tested false refusal.
- **[X168-F5](../library-audit-2026-12-06/findings/X168-F5.md).** The four 20-interval calls here are 10k pilots. The old 100k pooled rises of 9.86 GB hazard and 7.11 GB iterated mean cannot be compared as matched sizes. Both new pooled rises are below two full stacks. The node-wise hazard rise moves from 8.49 designs at plan entry to 7.88 at fit entry. Iterated mean stays above eight. The [amendments](../library-audit-2026-12-06/README.md#L379-L392) allow returned node records on node-wise fits and four n × T × L × J walk arrays on hazard. These probes do not inventory retained records. The largest training stack allowance applies to the pooled million-row extrapolation only. The 20-interval R0 and R1 comparisons, single-fold case, n and p ladders and million-row line remain open.
- **[X168-F7](../library-audit-2026-12-06/findings/X168-F7.md).** The old 10k warm maximum was 24.1 designs at 20 intervals. Current cold rises still exceed eight ordinary designs. The [drift guard](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/longitudinal-tmle.md#L4261-L4313) now prices both calls and covers their observed increments. Above 20 nodes its calibration requires width five. The 25-node variant changes the generated interval grid while holding maximum requested horizon at 20, so it cannot test quadratic growth with horizon. The [separate 30k phase replay](R-mid-fixed-results.md) found smaller targeting increments with packed triangles. Together the records leave whole-fit retention unresolved. They establish neither a new duplicate allocation nor a guard refusal test for drift.
