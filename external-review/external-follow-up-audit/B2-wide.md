# Marketing uplift at 1M × 300

**Status** — Design only. No wide measurements or findings are reported here.
The [original B2 report](B2.md), the two [small runs](runs/B2/) and the
[scale pilot](runs/H-ladder-pilot/) remain separate evidence.

The [pilot brief and proposed main](briefs/B2-wide.md) specify the seed,
machine, limits, six stage commands, independent controls and recovery rules
for the pinned library at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.
The 10,000 × 300 pilot has the full learner configuration and fewer sampled
refutation draws. The 1,000,000 × 300 assignment needs a separate release.

## What to read in the output

Each fresh process regenerates the same bounded customer table for its size.
Compare the SHA-256 input digests and arm estimates across the arm, ranking and
refutation stages. Review any disagreement by arm name, numerical magnitude
and actual adjustment columns. For each stage read its plan, fit count, warnings,
elapsed time, combined peak RSS and terminal status in `runs/B2-wide/`. Keep
a refusal, a completed check mismatch and an external watchdog stop separate.

| Question | Expected output under the declared law |
| --- | --- |
| Is the campaign better than control? | Raw t(3) should prompt an early refusal for missing bounds. With symmetrically capped noise, the two population effects are 0.4 and 0.8. Check the experimental caveat in the table and forest notes, the zero-strength sensitivity center, and the saved result. |
| For which customers? | The EP comparison of 2 vs 0 should approximate 0.8 + 2x. Its curve carries no confidence interval. |
| What does the learned assignment earn? | Compare the fold-evaluated estimate with the mean of assigned arm × (0.4 + x) on held-out rows and inspect saved assignments. The best possible population value is 0.98. This upper bound applies to true values, not noisy estimates. |
| Who should receive the offer first? | For external score x, the population top-fraction excess is 2(1−q). The AUTOC is 1 and Qini is 1/3. Verify both plot views and the cumulative gain identity on the fitted quantities. |
| Which exposures stand out? | Native three-arm treatment gives two contrasts. Independent email and sms have zero effect. Ranking sorts by adjusted evidence. The earlier mutually exclusive indicators asked different questions and remain in the small walkthrough. |
| How much work is a refutation? | The full default cost preview should show 60 refits. The three actual tests refit on a sample of 2,000. Verify every draw against the sampled baseline, with the full estimate printed for context. |

## Interpretation limits

The bounded experiment changes the outcome distribution. Its result cannot
justify imposing bounds on an unbounded business metric. The learned rule
is trained on half the rows and evaluated on held-out rows. The fixed external
ranking score is a different policy. The price preview for the underlying
ATE excludes the targeting curve's resampling, and a guard that excludes native
learner memory cannot guarantee a whole-job fit. The 24 GiB external RSS stop
leaves headroom on the dedicated worker. A stop records a resource limit, not
a demonstrated library failure.

One seeded journey cannot establish support, bias, coverage, power or a warm
timing envelope. No full-size refutation draws are proposed. A high-stakes
readiness judgment requires the completed records, warnings and scope checks.
