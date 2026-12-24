Queue as is for the independent development extension only.

Implementation verdict — merge after fixes, none required for this diff. Blocker 0, major 0, minor 0, nit 0. Design review — blocker 0, should-fix 0, nit 0.

Reviewed `codex/x314-harness` at `42e467df5ab..e8935ffeb59` against extension rev 1 and plan rev 2 §5. The pinned GCP brief remains a dispatch prerequisite. No approval of registration, publication or a binding budget.

## Design and precision

No stochastic pass gate applies to this single look. Each row below requires complete numerical reports, exact identity, independent rule agreement and the bypass audit. Conditional on those checks the deterministic gates pass jointly by construction. There is no assumed unconditional fit success probability. The last two columns give the **earlier** provisional 4,400-draw registration sensitivities in the frozen pilot, for context only. They are conditional union lower bounds.

| Law and target | Group | Fresh draws before selection | Smallest expected inner cell / minority | At target | Plug-in |
|---|---|---:|---:|---:|---:|
| D EY1 | All | 6,400 | 480 / 96 | .99694 | .914 |
| D EY1 | Final unlabelled | 6,400 | 480 / 96 | .99675 | .912 |
| D ATE | All | 6,400 | 480 / 96 | .99694 | .627 |
| D ATE | Final unlabelled | 6,400 | 480 / 96 | .99675 | .621 |
| W EY1 | All | 6,400 | 480 / 96 | .99694 | .852 |
| W EY1 | Final unlabelled | 6,400 | 480 / 96 | .99675 | .849 |
| W ATE | All | 6,400 | 480 / 96 | .99694 | .360 |
| W ATE | Final unlabelled | 6,400 | 480 / 96 | .99675 | .353 |

Each of the four projected yield probabilities exceeds .9999999999999 at .999 assumed yield. Frozen at-target family and joint bounds were .974752 and .974714. The old sensitivity alone cannot justify registration. In particular, match Dprimary EY1 to its level-scale performance check when implementing binding sizing. The inherited sensitivity uses inference-scale pilot inputs.

- From `drtmle_sparse_support_laws.py` lines 75–83 and 121–187, the two arms share means .2 and .8, hence EY1 = .38 and ATE = 0. The per-observation efficient variances are .0756 + .16(.7/.25 + .3/.75) = .5876 and .16(1/.25 + 1/.75) = .853333. D fits the correct tables. W keeps both outcome levels distinguishable and distorts g to .15 and .85 on prognostic v. Its main-only coefficients 2/p − 1/g give SD ratios about .591 and .629. These paired diagnostics are far from unity even at a nominal log half-width .02576 and have no rejection gate. No new adaptive, non-H1 or comparator claim.
- At n = 8,000, minimum expected cell size is 600, then 540 and 480 in the training complements. At dispersion .80, 6,000 gives .01033 and 6,400 gives .01000 log SD at full yield. Nominal coverage MCSE is .002724. A shift of log(1.0318) has about .71 probability of upward exclusion under this normal approximation. Smaller shifts can remain unresolved. No top-up, selection by results or power guarantee.

## Verified, no finding

- `drtmle_sparse_support.py` lines 172–252 replay the provisional stream reservation first, including historical exclusions and primary samples. Fixed-width keys distinguish smoke, fresh and pooled streams. Primary expansion fails on collision. Other allocations retry deterministically. The new driver tests check distinctness, pilot schedule pin, bypass indices and prefix stability on expansion. Repeat at actual registration R.
- I hashed the canonical manifest and summary from `11b74042d4ff:rows/X314/pilot-data/pilot` with the terminating LF. Both matched the full pins in `drtmle_sparse_support_extension.py` lines 13–18. The archived schedule digest starts `ce91c00c27f5`, matching the test. The driver checks the frozen schedule, metadata, run, individual and aggregate digests before execution. I inspected draw zero for each of ten settings for score shape and names. Full replay of all 4,000 records remains a driver check.
- The CLI maps smoke and pilot to separate ext_smoke and extension job keys. Two draws per law exercise the bypass. Before any extension fit the driver verifies the prior and rechecks the finished smoke against its manifest and recomputed summary. An incomplete smoke, stale environment, failure marker or complete requested phase stops execution. Resume schedules missing keys only.
- `drtmle_sparse_support_metrics.py` lines 333–360 require exact phase and draw pairs. Each fresh law retains bypass draws 0–19, each descriptive pool retains both sets of 20. The 10,000 paired resamples reuse complete indices within a law and analysis, reselect masks and recompute within-group SD on both scales. Empty or degenerate legs stay unresolved. Exact 99% coverage uses the corresponding observed count.
- `drtmle_sparse_support_confirmation.py` lines 41–181 retain numerical exits including failed closing flags and singleton strata. W and SW omit the mechanism equation. Score magnitudes relative to SE are descriptive. The diagnostics distinguish direction from exclusion and flag missing legs, low yield, fewer than 3,000 eligible reports and weak plug-in projections. Only fresh D/W replace their selected originals for projections. The sizing validator requires 6,400 for both and 400 for each other law. The descriptive pool cannot enter.
- The only shared tier edit places the new no-fit driver tests in ONCE alongside the existing sparse driver. The design tests add substitution, phase, denominator, stream, exit and diagnostic witnesses. No threshold, route, exemption or floor changed. The earlier minor is resolved in `pilot-diagnosis.md` line 13, which calls small-rung coverage preliminary pending independent ladder confirmation.

## Findings

None in this extension. Static review and archived evidence checks only. No imports, fits, tests, resampling, simulations or cloud work. Preserve the one-look diagnosis and independent predictive sizing review before declaration.
