# The declared run of cumulative-bound-omission

Run at cleverly-tmle `1af7b0df` in three shards ([brief](../../brief-run.md)): 202,000 draws, no failed fit, 9.5 hours of shard time in all.
**All 84 gates pass**, so no reading of a red cell was needed. [gates.csv](gates.csv) and [readings.csv](readings.csv) are copies;
the page in cleverly-tmle, `method-evidence/cumulative-bound-omission.md`, is the record.

- The nine harmful cells cover .034 to .838 at the bound, and every interval is withheld.
- Shown intervals cover .937 to .948 in K1 to K4, E1 and E2. In B1 they cover .919 (lower 99% limit .912), and the ones that only the
  reach keeps .917 (.910), where the unclipped fit covers .958. The accepted line is .90.
- Reported: R1 and R3 lose intervals that cover .914 and .920. R2 shows .23 of its intervals and they cover .688, as the unclipped fit does
  there (.690): the saturated outcome model leaves no residual in a stratum with a handful of followers.

**After the run.** Main was merged with X355 (`unseen_history_plugin`). Draws 0 to 11 of every cell, both arms, were fitted again: all equal.
