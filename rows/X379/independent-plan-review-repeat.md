# X379: reading of plan rev 2

2027-01-01. **Verdict: cleared, build it.** 0 blockers, 0 majors, 0 minors open. Plan at plans `ec349f6e`, changed parts only, prototype run at cleverly-tmle `810f4aeb`. Main is now `30b94302`. Since then `learners/parametric.py` and `_oat_stack.py` have not changed, and `ctmle.py` only passes one new argument through.

| finding | closed by |
| --- | --- |
| M1 | the raw gap is gone as a gate. The input rounding bound is the one derived in the review, and the added test s > 16ρ closes a hole in my repair: a flat fit has zero slope, so my bound alone let pure noise through |
| m1, m2, m3 | coverage of the recovered fits, the corrected prevalence and the argument for the studies are in §1 and §5 |

What I ran again, on one kernel (Haswell):

- `amend.py`'s rule on inputs of my own: predictions constant up to 1, 3, 10 and 1,000 spacings of noise, degrees 1 and 3, and a flat target, at centres −.85, 4, 9 and 13. No retry accepts one. At centre 0 the raw fit already succeeds on main and is returned unchanged, as the plan says.
- `challenge.py`: the recoveries of the panel agree with the separate optimum within 1.3e-15, raw successes are unchanged, and strict and quasi-separated cuts are refused.
- `readers.py`: with `coef_` poisoned, the quadrature curves agree within 2e-12. The review had missed these two study readers, and the plan now covers them.

I read the 13-law table of the check and did not repeat it. Its rates agree with mine.

**Cautions.** The rule in `guide/cautions.md` changes nothing in the build. The plan sets no label: a recovered fit takes the status that a raw success takes today, and X413 carries both over alike. No new caution is needed. `not_solved` does not apply, because a recovered fit has passed the next-step and the rounding tests. Under §4 there, a repair with no new term, estimator or threshold for a caution needs tests and no study. Two sentences of the plan changed with this reading: §7 no longer asks for text on the limits of labels, and the stop rule says "interval" for "supported interval".

Start the build from current main and refresh the line anchors. The finished change gets its independent review before the merge.
