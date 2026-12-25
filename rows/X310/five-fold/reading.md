# X310: reading of `five-fold-cvtmle`

2026-12-24. Declared run at `668ac528`, artifacts at `3d4d0e98` on cleverly-tmle `claude/project-thread-nlzuqf`. 19 minutes on four cores, no failed fit, not relaunched.

**Every gated cell passes: 17 of 17 primary rows and 16 of 16 property rows, by `passed` and `property_passed`.** By the declared rule both `T02.binary` and `T02.continuous` go to five folds.

| cells | reading |
| --- | --- |
| primary, binary (10 estimands, risk ratio and odds ratio included) | coverage 0.949 to 0.963, SE ratio 0.996 to 1.043, standardized bias at most 0.027 |
| primary, continuous (7 estimands) | coverage 0.944 to 0.964, SE ratio 0.992 to 1.039, standardized bias at most 0.020 |
| calibration, n = 2,000 | SE ratio 1.002 (0.985 to 1.020), coverage 0.952 (0.946 to 0.957) |
| joint band; pointwise control | 0.948 (0.940 to 0.955); 0.872 (0.861 to 0.883) |
| robustness: both, outcome only, treatment only correct; both wrong | standardized bias -0.002, -0.010, -0.016; -2.22 |
| root-n slopes, spread and reported SE | -0.501, -0.506 |
| null; power | rejection 0.046; 1.000 |
| tree learner, cross-fitted; in sample | SE ratio 0.987; 0.459. Paired coverage gain at least 0.397 |

Checks on the committed files: the summaries recompute with the same verdicts, six primary replicates refit to the stored estimate and SE exactly, and the manifest records a clean tree at the pinned commit.

To state on the page as limits: the SE is 2% to 4% too large for the binary contrasts and ratios at n = 1,000, on the conservative side and within the screen; the tree arm has a
standardized bias of -0.29, as at ten folds (-0.29), and the family gates its SE ratio and coverage gain, not its bias; GLM learners and iid rows only.

What the registration needs is in [declaration.md](declaration.md), last section.
