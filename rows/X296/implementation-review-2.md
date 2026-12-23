Merge after fixes

0 blockers, 0 majors, 0 minors, 0 nits

Focused repeat of the X296 implementation review, a4ebd8a405d44b5c04aabfaaa9673a78485e0e00..8bdf35b659df364c51fd4b440340cf785a7e6fbe. Both prior findings are resolved in source. Runtime and mutation checks remain pending on GCP. No tests ran in this review.

## Verified, no finding

- M1. The weighted policy fixtures have full start width four. The declared linear bases give p = 3 and 5, retaining one and two columns respectively. Both intervention views preserve the eager 32-byte row stride. The first shares read-only ones and the second fills a separate prefix per policy. Neither requires sorting discarded columns. Observed starts still multiply by the cell.
- The eager comparison bypasses prefix truncation and checks the stride independently. Weights must span over three orders of magnitude and blocks must have at least 128 rows. The test checks block contributions, accumulated moments and Grams, fitted records, estimates, influence curves, work counts and zero versus one sorted training vector per fold. Removing padding would fail stride equality even on a platform where the sums agree.
- The old starts can survive while the next block is built. Consecutive blocks cover disjoint rows, so the documented bound of 8 times full width times min(r, 2b) per backing array holds. The guard counts one array for the shared intercept, one per policy for wider truncated starts and no extra array for full starts or theorem tuning. It adds support and backing to each fold and combines their independent maxima in the synthetic candidate.
- Shared test additions exercise both sides of the block bound, the policy preview and differing support and backing maxima. They retain the original checks and add no exemptions, threshold relaxations or red-cell acceptance.
- m1. The module and field descriptions now agree with point and node classification masks, forced continuous dose and fold-specific support. The technical reference matches the added memory calculation. No changes to nuisance fitting, evidence or study gates.

## Findings

None.
