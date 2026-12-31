Read one commit in `cleverly`, a Python library for targeted maximum likelihood estimation: `git show 82ad4d0a` in the library worktree `tmle`, tests only, two files, about 50 lines. It follows the review of the build of X388 (335d7804), a better solve for working models with covariates in extreme units. Plan: `plans/rows/X388/plan.md` rev 2, section 4; build report: `plans/rows/X388/build-report.md`.

Shell only. No network, app or connector. Change nothing in the worktree; scratch goes beside it. Do not commit or push. At most 3 processes. Finish within 30 minutes.

Check:
1. Two new witnesses. Each must fail when `_refine_projection` is taken out of its own route (`EffectModificationSet.project`; the blip `regress`), and pass with it, in memory and one at a time. Does the failure show the wrong number, not a changed helper name? Do they pass for the right reason: is the compared value independent of the code under test? Try three other seeds and one other unit.
2. One bound of `test_blip_units[1-3]` moves from 1e-7 to 1e-6 on a curve that reaches 37, since rounding gave 1.11e-7 on another machine. This departs from T6 of the plan. Judge it: how large is the error here with the code right, and with each named mutation of T6? Does the wider bound still catch each of them, and by what factor? Would a bound relative to the curve's size be the better form?
3. Is any other test of these files close to its bound, within a factor of three?
4. No threshold, seed or law of another test changed.

End with a short Markdown report naming no agent, model or local path: findings by weight, each with the number that shows it, or none; your judgment on the bound in one sentence; what you could not check.
