# X319 implementation review 5, and design review of the declaration

Fresh-context review (Opus, medium) of cleverly-tmle `6bacaa0d` (silent cells, plan rev 8) and of the declared study `projection-thin-cells`. No blocker, three majors, four minors. All fixed at `f245d568` and the commit after it.

| finding | evidence | outcome |
| --- | --- | --- |
| M1. The rule called a cell silent on its own outcomes alone, so small cells constant by chance at different values withheld sound intervals | 8 regimens over 3 nodes, 12 thin rows: 37 of 147 silent fits were not separated, and covered 0.946. The 10 separated ones covered 0 | The criterion is separation, or leverage 1. In 2,000 draws at each of 9 designs no binary fit is withheld without separation |
| M2. The rule stopped at more modifier patterns than terms, and missed the very defect in an adjusted model | 7 terms, 8 patterns, no event in 28 treated thin followers: -5.74 with SE 0.58, shown | No limit on patterns. The fit is withheld |
| M3. The plan splits the run, and the driver could not | no shard hooks | `regenerate.py` uses `PrimaryShards`, with a merge test |
| m1. Nine mutations survived the tests | list in the review | Each now fails a test: the second cause, several blip slots, events before the horizon, a competing event, a row of weight 0, the scale of the share |
| m2, m3. The study's docstring did not name `regimen_gap` or a red `withheld` gate | the rule fires in 10 of 150 draws there | stated |
| m4. The replicate file is about 550 MB of parquet | extrapolated | accepted: it splits into parts, and `few_cluster_arm_means` holds 615 MB |

Checked and found right: the laws, cells, bands, controls, sizes, seed roots, the pilot's counts, the kept-fit rule, resume and order, and driver memory (5 to 6 GB at full size). Not run by the reviewer: IPSI, trimmed or stochastic regimens, fold targeting.
