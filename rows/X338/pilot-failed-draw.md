# X338: the failed draw of the pilot

Shard 3 lost one draw: stream I8, ID 5737. The study compares each omitted curve with a second calculation, and one of 4,530 values differed by 1.3e-9 against a tolerance of 1e-11.

**Cause.** The second calculation, not the library. Section 2 of the [plan](plan.md) reads a loading below $10^{-9}$ of the largest as zero, also after the prefix is restored. The library does so. The second calculation did it only before the restoration. In this draw one row has a restored loading of $5.6\times10^{-10}$ of the largest, because its covariate is almost exactly where the loading changes sign. Only a stream with a continuous covariate (C8, I8) can meet this.

**Repair.** cleverly-tmle 477fd17a applies the rule to every loading of the second calculation. A test holds this draw. The same block, IDs 5700 to 5749, was refitted there. The other 49 pairs are identical in every value to those of the shard, and ID 5737 gives a pair.

**How the pilot is read.** Fixed on 2026-12-31, before any table of the pilot was built. Only the ratio, reach and status of ID 5737 were seen.

1. The shards go on at d41222c4. The change touches a comparison alone, so no row changes.
2. The collection at d41222c4 is reported as it is. It will read `failed draw` for I8 and `stop` for the whole.
3. A second table takes the pair of ID 5737 from the refitted block. It decides, if the first table shows no other reason to stop.
4. Another failed draw is treated in the same way only if the repaired comparison passes and the cause is the same. Any other failure stops the pilot.
5. The declared run uses the repaired comparison.
