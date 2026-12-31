# X388 independent review of the finished change

**Verdict: the change is right and may merge.** Nothing goes back to the builder.

Read at cleverly-tmle `335d7804` against its base `0f6148eb`, then with main merged in (`cce54349`), next to [plan](plan.md) rev 2, [decision](decision.md) and the [build report](build-report.md).
Counts: 0 blockers, 1 major, 2 minors, all repaired. The repair in the library repository is `82ad4d0a`, corrected in `e94342bc` after its [second reading](tests-reading.md) (0 blockers, 1 major, 1 minor, both taken). It touches tests only.

## The open question

**Keep the rule and correct the example.** Section 2a promised that the JK1 interval stays exact. The parent passes the raw check, but 5 of the 40 refits fail it on their own weighted Gram matrix, so the rule refines those five. That is the rule of `decision.md`: numbers stay equal bit for bit wherever the solve's own Gram matrix passes, and nowhere else. Each endpoint moves by 6.9e-12, and the other 35 refits are identical. An exception for JK1 would make one solve depend on who called it. The plan now gives the move.

## Findings

1. **Major, repaired: two solves could lose their correction unseen.** The code is right in both places. With the two corrections removed, `EffectModificationSet.project` (difference scale) and the blip regressions in `longitudinal/blip.py` still passed the two new test files and the neighbouring effect and blip tests. The first then misses by 8e-6 at 45000.13 + Z, the second by 6e-8 at 8000 + Z. One test for each now fails without the correction. A correction that drops the weights fails too. The first version of the blip test asked for a loss above 1e-8, and another machine loses only 4.8e-9. The floor is now 1e-10: over 16 row orders and units, corrected errors stay below 2.8e-12 and uncorrected ones above 1.8e-9.
2. **Minor, repaired: one test bound was tighter than rounding allows.** `test_blip_units[1-3]` failed on the review machine: a curve moved by 1.11e-7 against the bound of 1e-7. The curve reaches 37, so the miss is 3e-9 of its size, and the coefficients agree to 2e-14. The bound for this one comparison is now 1e-8 times the largest value of the reference curve, at least 1e-8. That is 3.7e-7 at 37, which **departs from T6 of the plan**. All 30 of the builder's planted faults and the same faults of mine still fail.
3. **Minor, repaired: the JK1 sentence** of section 2a, above.

## What was checked

- **Own inputs.** The scripts of the plan review ran against the finished code: the exact four-atom law, regimen, hazard and blip fits, the public effect scales, clusters, zero weights, strata, bootstrap and the pre-node stage, at kelvin, year of birth, calendar year and scales of 1e±12. The largest coefficient error at these origins is 1.7e-10, and 6.4e-8 at 45000.13.
- **Fits outside the change.** 20 of 20 fits that the base admits are identical byte for byte.
- **Placebo check.** No false exact zero in 20 trials at 1e12, where the base gave 20 of 20. True zeros stay zero.
- **Planted faults.** Nine of my own ([script](independent-review/mut_build.py)). Seven are caught, three of them only since the repair. The other two pass: leaving the curvature check unscaled, which changes no verdict that the tests reach, and solving the reference projection with the pre-node matrix instead of its own. That second gap is older than this change: the two matrices agree on every exact law.
- **Edited shared tests.** `test_projection_fold_rank.py` asserted the false refusal in two cases and now asserts the recovery. `test_blip_projection_exact.py` and `test_blip_projection_stack.py` plant the same faults where the code now does the work. No threshold moved.
- **Docs.** The site builds with warnings as errors, and the five waivers are true.
- **Neighbours.** X356 (PR 1388) and X381 (PR 1382) merge without conflict. With both merged in, 857 tests in 16 projection, blip and effect modules pass.
- **Static tier:** 12,347 passed. Lint and format pass. `mypy` stops with an internal error on a file this change does not touch, so CI decides that one.
