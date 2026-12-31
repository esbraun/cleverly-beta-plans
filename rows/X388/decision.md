# X388: may an interval move when a refit is no longer refused?

2026-12-30, by the session that runs the local builds, open to the owner. It answers the question at which the first attempt stopped ([evidence](evidence.md), point 5).

**Yes, in reports that hold such a refit, and only there.** A bootstrap interval, a replicate or fold standard error and a count of dropped fits may move when a refit that the old rank check refused by mistake now counts. For identical inputs, results stay equal bit for bit where the solve's own Gram passes the raw check. Beyond it, moves of about 1e-9 in a coefficient in standard coordinates are accepted.

**Why**

- The dropped draws were dropped for the wrong reason. In the example 58 of 60 draws came from samples that passed the old check, so the old interval left out draws by how far their covariate stood from 0. The interval that uses all 60 is the one the page describes.
- Keeping the old omissions would mean that a refit refuses a sample on which a fit of its own succeeds.
- Nothing is taken from a user. The example's interval moves by less than .002, and in another example an interval that was withheld comes back.
- The library keeps no compatibility for numbers that rest on a defect.

**What the first attempt was asked was too strict.** "Results in ordinary units must not change" holds for unchanged inputs wherever the solve's own Gram passes raw. It was not meant for a refit that the defect removed.

**What the plan owes for it**

1. The rule for bit equality, stated for each computation: a fit, a refit, a stratum, a fold. Each solve selects its arithmetic from its own Gram, independently of admission.
2. How often it happens: the share of bootstrap, replicate and fold reports with a rescued refit, by origin and sample size, and the largest move of an interval in standard errors.
3. The study check is closed by the [full-data review](independent-plan-review.md). No recount or rerun.
4. A sentence in the docs of the bootstrap counts, and the changed fits named in the PR.

**Original candidate, superseded by [rev 2](plan.md).** The rank check alone is not enough: near the limit the raw solve misses by .0014. The second trial (a weighted QR of the design, then the shipped solve in those coordinates, then back to the user's units) is the candidate. It is tried on point fits in one tile only. The longitudinal, blip, hazard and tiled routes are open.

**Corrected on 2026-12-30, after the [second attempt](second.md).** The moves can be much larger than the example above. In a panel of 99 reports at body temperatures 32, 37 and 42 °C with an SD of 1 K, 71 hold a rescued draw. The largest move of a limit is 1.5 standard errors (16 of 60 draws return), and in one report the upper limit goes from -.003 to .073, so the interval now contains 0. The decision stands, because the old interval left out draws by a faulty check, and the more of them it lost, the less it can be trusted. The independent review of the plan may attack this.
