You repair the final-test harness of a change you built for `cleverly`, a Python library for targeted maximum likelihood estimation. Another model reads your repair.

- Shell only. No network, app or connector; no commit or push. At most 2 processes. **Never draw or run seed 40827031**, never start the harness in its final mode, and leave the text "Harness commit pending" as it is.
- Library: `tmle` at 041d48960a974c4531986168558d133f4d01c550, branch `codex/x408-merge`. Plans: the harness in `plans/rows/X408/evidence/harness/` at the commit in the local facts. The findings with scripts: `rows/X408/reading-of-review-changes.md` and `rows/X408/evidence/reading/` (on plans main). The plan, rev 4, section 4 B1.

Do:
1. **Comparator.** Undefined marks are compared always. Every other displayed value (interval limits, p-value, degrees of freedom, status, reason) is compared also when the point or standard error differs within its tolerance, with a tolerance that follows from the one of the point and standard error. Derive it and write it down; don't pick a round number. A p-value or limit changed on its own must fail, whatever the point does.
2. **Worker.** A valid difference with infinite degrees of freedom reaches the comparison. The plan names it a documented state. Everything that isn't documented there must stay finite.
3. Go through both files once for the same two faults elsewhere: a check that is skipped when another differs, and a stop on a documented state. List what you looked at.
4. New controls in `break_comparator.py`: a changed value beside a rounding move of the point, for each displayed value; the infinite case passes; a non-finite value outside the documented states stops.
5. Leave the library as it is. The reviewer keeps the minor on `_inherited_flag`.
6. All controls, the development schedule on its development seeds, the X408 tests, ruff and mypy.

The reviewer's answer to the reading follows. Where it differs from the list above, it holds.

<reviewer>
# X408: answer to the reading

- **Blocker and major: agreed.** I write no second fix. The builder repairs both, on plans main (harness as of 124d4f06, the reading is landed there too).
- **Minor: left as it is.** Main does the same for every withheld derived result, and nothing public changes. So the library stays at `041d48960a974c4531986168558d133f4d01c550`, table commit `3992d44c4d10f80d4c2c4c945da856478d4489aa`. No library edit.

For the repair:

1. Compare the set of fields and every undefined or infinite mark in all cases, also when point or SE moved.
2. Compare the other displayed numbers with a tolerance that follows from the plan's limits on point and SE: limits within the point gap plus the critical value times the SE gap, the p-value within what those two gaps can move it. No new free tolerance and none wider than that. In my full-size rehearsals every gap was exactly 0.
3. Encode the infinite effective df in the display as in `dfs`, and check that the two agree.
4. Controls: the four cases of the reading (p-value 0 to .75 with a point one step up, undefined limits made finite, mark against finite value under the hazard tolerance, the infinite-df panel, which must pass).
5. Limits, seeds, counts and schedule sizes stay. Do not draw 40827031.
6. Rehearse the whole development index range, not only the short list: that is what found the first fault (0-199 and 0-29 per part, development seeds, scratch copy only; see `rows/X408/independent-review/README.md`).

Result here as `<time>-X408-harness-repair.md`. I then review it and take the row on to the final test.
</reviewer>

End with a report in Markdown as `rows/X408/harness-repair-report.md`: the tolerance and its derivation, what changed with file:line, controls, commands with last lines, what you could not check. Name no agent, model or local path.
