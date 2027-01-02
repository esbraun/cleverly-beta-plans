# X419: independent review of the build

**Merge once CI is green** · 0 blockers, 0 majors, 0 minors. Read: `git diff 99dbbbdf...8b61b727` of cleverly-tmle against [plan.md](plan.md) rev 2, finding 6 of [the plan review](independent-plan-review.md) and the [build report](build-report.md). I changed no code. cleverly-tmle PR 1409.

- **The rule.** [own.py](evidence-review/build/own.py) rebuilds the expected message by brute force from the saved fit and compares it word for word: 130 random fits with two or three arms, weights with zeros, strata, one to three repeats, pooled, in-sample, fold updates and fold evaluation. 71 warn, 44 of them for only some groups, 59 are silent, no mismatch.
- **Two-phase fits.** The flag sits on the copy of the first pass alone, and the reported pass warns once.
- **Mistakes planted.** Six of my own ([mut.sh](evidence-review/build/mut.sh)): all rows in the total, empty groups counted, fold evaluation ignored, fold updates ignored, phase-two mask dropped, code printed for the label. Each fails a test, as the builder's 13 do by the report.
- **Nothing else moves.** The method only reads arrays and raises a warning. The builder's 50 comparisons with main are identical; I did not repeat them. No threshold, label, seed or older test changed.
- **Tests.** The 28 new tests pass here. The full suite and the docs build run in CI.
- **Docs.** The page and the release note are true, and say that a constant positive prediction draws no warning.

Departures: the control for an unfitted model uses `ey_obs` instead of my `ey`. Right, as a fitted arm mean may warn. The four local failures in the report also fail on main or need absent study rows.
