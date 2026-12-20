# X158-F6 recount preflight

**Design passes static review. Hold dispatch until the three deposits are sealed and independently verified.** I found no blocking implementation defect at plans `3715371aa9bcc62c055667dc2318c842e6b8037c`. I inspected source, the declarations and Git object identities only. I did not read performance records, run the reader or verify any confirmation outcome.

## Scope and arithmetic

The [recount](../probes/R/dose_recount.py) agrees with the [declaration](../briefs/R-dose-main.md), [worker addendum](../briefs/R-dose-worker.md) and the production schema at `9cd9868c5b4e270359dd25323c74a84317434d9c`. It expects four main cells and three single-assignment confirmations. Only supported index 5 in a2 and a4 and supported indices 7 and 12 in contrast receive confirmation tallies. Other confirmation rows contribute integrity checks and the declared instruments only. The historical direct alarms retain their main decisions.

The independent normal equations use the boundary-restricted dose window. Constant rescalings of the kernel and integration measure cancel in the intercept. The contrast index has variance .74. The other three cells share the outcome integrand because the milder intervention changes treatment assignment only. The reader compares both quadrature orders against the archived target before using that target for inclusive hits.

Support requires both guards to reach 60. The warning check reconstructs the sibling count from those guards. The producer stored distinct warning strings, so this cannot verify repeated emissions of the same string. Any refusal, withholding, failed control or unresolved instrument stops agreement or requires separate review. This strict census must never be satisfied by dropping an attempt.

The one-step multiplier 1.96, paired hit differences, sample-SD bias shift, sign ranks, exact 99% limits and shortened endpoints match the worker. The integer recurrence starts at the all-success numerator and subtracts the strict upper tail. Its sign compares the binomial CDF with .005, giving the strict lower and inclusive upper boundaries for the near region. The 500 minimum governs the nominal screen. The older 3,000 minimum applies to the a2 and a4 main descriptive bins only.

## Final release checklist

1. Recheck the reviewed script blob `d47c11b5620efd0f6ffba005e42bf04584dc79a4`, [brief](../briefs/R-dose-recount.md) before sealing `bc91b48191ebfd9bef208656a8d75a5e4c1e7942` and [dispatcher](../briefs/short.sh) `c6e6952e85a07752bef770c800e9b0471b79b57d`. Review the final diff. The main tree and wave blob match the two specified objects at main deposit `46af038537f69f09244401b41b08fb5cf72a218d` and the preflight revision.
2. Match each confirmation deposit commit to its checkpoint tree, terminal job log tree and environment blob in the stated order, then to the final checkout. The reader checks the three object IDs at HEAD and records the commit ID. The coordinator must verify commit-to-object provenance, archive checksums and terminal worker state separately. A recovery assignment requires renewed review.
3. Use the clean isolated no-fit route once. The wrapper sets six thread limits, guards available memory and checks for surviving process groups after timeout or exit. Its 3 GiB threshold measures available host memory. Check the separate RSS estimate against GNU time. Require both verified packets, exit and status zero, empty stderr and no surviving processes.
4. Require 8,400 distinct chunk hashes, 64,000 attempts and 28 ordered events including terminal agreement. Across 104 fit windows the reader checks 104 publication logs, 104 verification logs and seven summaries. Treat earlier output as provisional. This is a recount of recorded evidence and cannot independently reproduce a live estimator defect.
