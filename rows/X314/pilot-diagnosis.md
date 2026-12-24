# X314 pilot diagnosis

Hold declaration. The 400 draws per setting in plans `11b74042d4ff`, `rows/X314/pilot-data/pilot/summary.json`, support an extension of D and W. Keep all exits, controls, thresholds and streams as reviewed. These are development observations only.

## Solving and coverage

In library `b8036ff0f3dc`, `src/cleverly/estimators/targeting.py` lines 2420–2575, the outer loop can stall when neither objective nor score improves sufficiently, or exhaust 50 rounds. Every exit goes through `_close_at_frozen_reductions`. With W's g guard, that pass jointly solves the two outcome equations at the reductions used for inference. The convergence field tests the returned scores. W had 386 caps, one stall and 13 tolerance exits. All 400 converged with zero warnings, crossings or fallbacks. For example, capped W-00000 has maximum absolute returned score below 1.3e-16.

W's two distinct outcome means identify v in each arm. Thus the inverse-probability discrepancy is a function of the limiting outcome index and H1 holds. The two outcome directions can be nearly aligned since the low-probability cell dominates both inverse weighting and its correction. That makes slow alternating updates plausible. The joint solve handles that geometry. Neither the cap nor the final score establishes nuisance rates or convergence of the outer iteration. With only 14 non-cap draws, the aggregate coverage gives little basis for attributing a coverage change to capping.

S at 8,000 has 204 stalls, four caps and 192 tolerance exits, with 292 final convergences, 207 draws with warnings and zero missing numerical results. At least 96 stalls ended in convergence by simple counting. The summary cannot locate the 108 misses by exit. Report exit by final convergence, warning type, returned score magnitudes relative to sampling error, interval widths and coverage on the original draws before attributing the shortfall to any mechanism. Check extreme SEs and failed closing equations for implementation defects. Keep unresolved solves visible even when a sparse warning fires. The ladder has 224/400 and 400/400 final convergences at 4,000 and 16,000. SW has 399/400, with 84 recorded crossings and zero fallbacks. Its limiting H1 argument cannot guarantee correct finite-sample bins.

S coverage was .930 for each target. ATE and EY1 median SE/SD were .841 and .813 with 99% intervals [.770,.924] and [.745,.902], despite means 1.448 and 1.213. This reproduces the typical SE deficit with a substantial upper tail. At 4,000 EY1 coverage was .835 [.782,.880]. The small-rung coverage is a preliminary signal pending independent confirmation in the planned ladder. The observed median deficit at 8,000 remains a diagnostic of this development block. All S and SW draws carried the sparse label for both targets. S's calibrated floor alone caught zero, both floors caught nine ATE and three EY1, and median treated calibrated count and sensitivity were 34.05 and .170. The older variance-changing procedure is a different comparison. No unlabelled calibration estimate exists here. Even 400/400 gives a .9868 lower bound. L's ATE bias was −1.087 SD with .800 coverage and only one sparse flag, consistent with the non-H1 limitation.

## Overlap and next decision

All D and W draws were unlabelled. Ratios below use the inference scale. Last columns are plug-in pass lower bounds at R = 4,400, allowing the minimum admitted denominator for unlabelled fits.

| Cell | Coverage | Mean ratio | Median ratio (99% interval) | All | Unlabelled |
|---|---:|---:|---:|---:|---:|
| D EY1 | .9475 | 1.016 | 1.016 [.936,1.112] | .914 | .912 |
| D ATE | .9600 | 1.026 | 1.026 [.952,1.115] | .627 | .621 |
| W EY1 | .9500 | 1.019 | 1.020 [.944,1.115] | .852 | .849 |
| W ATE | .9650 | 1.032 | 1.031 [.955,1.120] | .360 | .353 |

All mean and median intervals include one and all coverage intervals include .95. The bound loses power on the two correlated ratio legs near the upper margin. The all-fit coverage miss estimates are below .0003. D ATE shows the same direction with just one cap. W's main-only median ratios (.600 EY1 and .646 ATE) show the expected large loss under the deliberate perturbation. No overlap defect or conservative exemption is established.

Use the [independent extension](extension.md) of 6,400 draws per setting for a planning SD of .010 at dispersion .80. Preserve the original 400. Use the fresh block for confirmation and report the pool descriptively. Investigate persistent departures against the two-cell oracle variance, solve diagnostics and delivered SEs before freezing any budget. X314 owns unresolved issues. No threshold changes, exclusions or registered draws for diagnosis.
