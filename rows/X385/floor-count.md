# X385 few-cluster floors and computing decision

**Rule (b) defaults 281 entries to 40 against the frozen `3447345d` lookup.** After X353 only entries still below 40 rise. The list, lower limits and order stay fixed. A floor changes the few-cluster label for a count between today's floor inclusive and 40 exclusive. It does not remove the interval. A precautionary 40 says the new rule has no measurement supporting a lower floor. It is not a measured failure. The separate constant-level test can remove an interval.

**Floor budget.** The proposed cap is **800 CPU-hours** across all shards. **Until the owner agrees, 384 CPU-hours stay in force.** Record the owner's answer in [row.md](row.md). The frozen queue covers 14 of 43 study and design combinations. Its estimate stays at 342.25 CPU-hours, including 81.27 for pilots. All 43 would cost about 3,336 CPU-hours including 419 for pilots. The remaining 29 cost about 2,994. The build can proceed with the default labels.

| outcome | entries | queued | CPU-hours queued | CPU-hours all |
| --- | ---: | ---: | ---: | ---: |
| end of study | 129 | 67 | 183 | 1,192 |
| survival | 88 | 18 | 119 | 827 |
| competing risks | 64 | 6 | 40 | 1,317 |
| total | 281 | 91 | 342 | 3,336 |

These prices cover complete new floor runs only. Regenerate pilots and looks from seed in a fresh record. Use no results from earlier runs or the paired replay. The [library comparison](probes/rev5/results.md#replay-check) shows why the same draws can give different stopping points. The estimate assumes the old step requests, rates, looks and resolution. X353 can make gates harder to pass.

**Why 800 hours.** For each queued fit in `property-timing.csv`, multiply its CPU seconds by 8,000 and divide by its recorded draws. Property alone rises from 226 to 585 CPU-hours before overhead. Add recorded pilot seconds and apply each study's factor below. This comparison excludes imputed step fits and extra resolution prefixes. It gives **757.4 CPU-hours** for all 14. Only ranks 1–8 fit within the old 384 hours. They take **356.2 CPU-hours** for **53 of 91 entries**. Rank 9 brings the total to 439.0. Actual step requests, stops and costs can change.

## Separate replay cost

Exclude the three floor studies. The nine one-visit raises in [section 5](plan.md#5-studies) add no run. Count once per fit configuration and draw across shared cells. Use all registered draws for known masks without fitting. For fit-dependent class B masks count up to the first 400 draws per cell. Add two fits per flagged class A draw for equality. Check both adverse verdicts on committed class B rows. At .1 to 1.1 CPU-seconds per fit, divide total seconds by 3,600. The review estimates up to 493,000 screening fits and under five CPU-hours of pairs. Shard replay by study and block of draws. Stop and report at **160 CPU-hours** summed across replay shards. This is in addition to the floor hours.

Only a gate that could turn gets a full fit. Price both complete streams on frozen main, including readers, summaries and each side's stopping path. Report the price for a separate decision before starting. This fit is outside the 160 hours. Allow separately for finished-code verification and extra baseline fits for label checks.

## Entries

Of 628 shipped entries, 470 start below 40. The 281 reachable ones span 26 categorical designs. Their floors run from 5 to 39. The [entry list](probes/rev4/entries.csv) gives every changed family, design, kind, shipped value, screen, default and queue decision. Static means and contrasts and continuous designs are outside this change. A categorical projection uses a shared link entry even when a particular fit has only static plans.

| kind | end | survival | competing | (b) raised | (a) raised | in queue under (b) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| rule mean | 23 | 14 | 14 | 51 | 51 | 17 |
| rule contrast | 20 | 12 | 12 | 44 | 44 | 14 |
| stochastic mean | 20 | 14 | 14 | 48 | 37 | 16 |
| stochastic contrast | 20 | 12 | 12 | 44 | 32 | 14 |
| identity | 16 | 12 | 4 | 32 | 32 | 10 |
| log | 15 | 12 | 4 | 31 | 31 | 10 |
| logit | 15 | 12 | 4 | 31 | 31 | 10 |
| total | 129 | 88 | 64 | **281** | **258** | **91** |

At most 87 of the 91 could come back below 40 even with perfect reruns. Four of ten queued identity entries inherit a 40 from outside this queue. Measured static raises under X353 remain in the final maximum and can block more. The earlier coverage-only [guess](probes/close-check/rerun_guess.out) without X353 put 52 of 54 readable queued entries and 177 of 214 overall below 40. It omits other gates. At least 194 of 281 therefore stay at 40. No forecast of recoveries uses the 100 retained audit draws or assumes coverage is the only gate.

## What the alternative saves

- The earlier property screen gives 214, or 227 after inheritance. Adding the scaled pilot gives 250, or 251 after inheritance. Those counts approximate the coefficient support from plans. The [closing check](independent-plan-review-close-check.md) already lists the omissions.
- For (a), [masks.py](probes/rev4/masks.py) rebuilds masks from the data in each non-projection entry. It streams declarations by row, unions both mechanisms and arms by draw, and searches each phase independently until a witness or exhaustion. It checks the first array draw of each searched key against the actual frame. The ordinary and adverse rules require matching every level through the horizon. The stochastic plan allows zero and the top level. Finite treatment at the horizon rules out prior events, and a finite outcome rules out censoring. Among these followers require variation overall and a single value on a nonempty level at any visit. Each contrast reads the same nonstatic mean against a static plan. See `tests/studies/clustered_panel_laws.py:162-207,354-404` and `few_cluster_longitudinal_designs.py:392-413,448-455,735-756,950-955`.
- The 928,038 property draws searched through the deciding look at and above the shipped floor touch 151 of 187. The two pilots were screened on 146,910 scaled and 99,138 step draws. Across *all* ladder counts the 400-draw scaled pilot touches 153 and the step pilot 47. Their union with property touches 164. The step pilot contributes five otherwise clean entries, all cross-fitted stochastic entries. The two one-visit three-level designs each add mean and contrast, and `k3_l2_censored_end` adds its contrast. Their first witnesses at four clusters are draws 244, 72 and 123 in [gates.out](probes/rev4/gates.out), with both mechanisms tried. Some were already withheld. A screen does not certify a changed decision.
- Step pilot seeds take the original size name and stream `step`. Property step seeds take the step name and `property-step` (`few_cluster_longitudinal_pilot.py:180-198`, `few_cluster_longitudinal_looks.py:143-147`). Count even step cells that did not join. All rule entries are touched, including the class affected by adverse removal. Stochastic follow shares are data-only and independent of adverse removal (`few_cluster_longitudinal_designs.py:672-709`, `few_cluster_longitudinal_pilot.py:382-418`). Count every fit-dependent projection as flagged, 94 more. [Masks](probes/rev4/masks.csv) and [totals](probes/rev4/floors.out) give 258, with the final maxima applied.
- Thus (a) would preserve 23 more labels, all stochastic end outcomes. Sixteen are already queued. A checked screen could later restore the other seven without new fits. It needs complete dependency and support checks, including proof of absence for each exemption. Rule (b) needs none to set a floor. Both require complete new measurement to lower a touched entry. The [two constructions](probes/rev4/attack-floors.out) demonstrate why a missed gate or stale maximum is unsafe.

## What a complete measurement costs

Each line below is a union of whole study and design combinations. A key consists of phase, design, size law and count within a study, with the configurations sharing it charged once. Rule and stochastic lines overlap. Coefficients use a separate study. The [order](probes/rev4/order.csv) gives the inputs and cumulative prices, including all entries outside the queue.

| coverage | combinations | pilot CPU-h | total CPU-h |
| --- | ---: | ---: | ---: |
| all rule entries, including shared stochastic work | 26 | 176.22 | 2,220.17 |
| stochastic entries alone | 24 | 158.80 | 2,144.86 |
| all three links | 17 | 243.05 | 1,115.90 |
| union | 43 | 419.26 | 3,336.07 |
| selected designs study | 9 | 37.03 | 192.53 |
| selected coefficient study | 5 | 44.24 | 149.73 |
| selected union | 14 | 81.27 | 342.25 |

**Pricing.** In each study sum the committed CPU seconds in `pilot-timing.csv` and `property-timing.csv` for the entire design, both families and ladders included. Using a complete design lets the driver regenerate all gates and resolve deferred cells without splicing in earlier decisions. Count each fit of a shared key once. Include all configurations, even those with no eligible entry on their own. [floors.py](probes/rev4/floors.py) computes this pricing and [gates.py](probes/rev4/gates.py) tested restriction to one design on six combinations, reproducing 66 routes.

1. Measured pilot seconds for the reachable designs give 296.76 hours. The earlier rough 430 hours are not the price of this subset. Across all designs including unaffected ones the two shipped timing tables sum to 494.63 hours. The tables omit step fits that fed no gate (`few_cluster_longitudinal_pilot.py:215-226`). Compare against all configurations of `pilot-cells.csv.gz`. Price the 2,360 missing configurations at the matching scaled cost for that study, design, count, size and fit. This adds an estimated 44.18 hours.
2. The property records give 2,620.56 hours. Resolution replaces the original timing for a rerun configuration (`few_cluster_longitudinal_looks.py:836-847,927-941`). For each fit whose final length exceeds the last nondeferred decision, add its final CPU seconds times that earlier length divided by final length. With no earlier decision add zero. This estimates another 1.00 hour. Read only cell, look and decision from the looks in batches. Total before allowing for the new checks is 2,962.50 hours.
3. Apply fixed planning factors 1.01 for designs and 1.46 for coefficients to each combination, pilots included. In [ordinary](probes/rev4/timing-designs.csv) and [projection](probes/rev4/timing.csv) probes the checks took .0453 on 17.1406 and 6.7031 on 14.6563 CPU seconds. Round the added percentages up to whole points. Each probe uses three new seeds at 10 and 30 clusters on four designs for two configurations. Four of 48 projection attempts raised `CapabilityError` before a mask, contributing fit time only. These are local, small timing probes. They cannot predict machine speed, new stops, step selection, resolution or final implementation overhead.
4. Use decimal seconds. Round each adjusted total to the nearest microsecond, ties to even. Sort by increasing cost, then study (`designs` before `msm`), then design name in lexical order. The original rule froze the longest prefix within 384 CPU-hours. Rank 15 would have raised the total to 384.11. That rule fixed ranks 1–14. Keep the list even if some finish early. Do not substitute or extend it.

**Execution limits.** Work in rank order. Run independent shards of whole keys with `--shard` and `--shards`. Limit each shard to one machine. Allow at most four one-thread workers and 14 GB per machine. Use one commit and the same package versions across all shards. For each design, finish and combine all shards of a phase before its next phase. Different designs may run at the same time. Start them in rank order. Run the scaled pilot, required step pilot, property and required resolution in order. Declare gates before property. Stream the merge by design and table part.

Select one queued design at a time. Both pilot drivers accept repeated `--only DESIGN:SIZES` for all scaled chains and then the requested step chains (`few_cluster_longitudinal_designs.py:1567-1603`, `few_cluster_longitudinal_msm.py:421-447`). The shared property driver takes the full study for both property and `--resolve` (`few_cluster_longitudinal_looks.py:1043-1080`). Add a design selector for both paths. Pass `dataclasses.replace(spec, designs=(name,))` to `run_shard` and `run_resolution`. Use that design's new timing and gates. Timing must cover exactly its property keys (`few_cluster_longitudinal_looks.py:959-965`).

At 8,000 draws the longest queued key takes about **9.7 hours** on one worker. This sums adjusted fit times for `msm`, `k2_l2_censored_competing`, `equal40`, 39 clusters. Never run a key on two machines at once. Stop it before moving it. Resume from its checkpoint with the same seed and stamp. Never reset a look or split a decision.

Stop each shard at seven wall hours to save its checkpoints, with a hard limit of eight hours, and continue the key in a new shard. After a memory stop halve the shard's workers, down to one. A key that still cannot finish leaves its combination incomplete. Price a newly required step key without a timing at its scaled partner's cost, or at the same study's largest key if it has no partner.

At `3447345d` the split was checked on two keys in each study. Six draws in one call gave bit-for-bit identical rows to two calls for draws 0–2 and 3–5.

Sum actual CPU time across all floor shards, including setup, merges and restarts. Stop at the cap in force (384 CPU-hours, or 800 once the owner agrees). If the cap binds, drop whole combinations from rank 14 back toward rank 1. Dropped and incomplete combinations stay at 40.

To reproduce the old counts in a copy at `3447345d`, run `masks.py`, then `floors.py`, `attack_floors.py` and `gates.py` in [probes/rev4](probes/rev4/) from the workspace root, with the library source and root first on the import path and one numerical thread. The mask ledger resumes by key. The two timing scripts are for sensitivity only. Keep the frozen factors and order. New results get their own record. The reused prefix, possible new tails and outcome-dependent costs preclude independent confirmation or reusing the original error guarantees.
