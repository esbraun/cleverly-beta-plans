You repair the final-test harness of a change you built for `cleverly`, a Python library for targeted maximum likelihood estimation. Another model reads your repair.

- Shell only. No network, app or connector; no commit or push. At most 2 processes. **Never draw or run seed 40827031**, never start the harness in its final mode, and leave the text "Harness commit pending" as it is.
- Library: `tmle` at 041d48960a974c4531986168558d133f4d01c550, branch `codex/x408-merge`. Plans: the harness in `plans/rows/X408/evidence/harness/` at the commit in the local facts. The findings with scripts: `rows/X408/reading-of-review-changes.md` and `rows/X408/evidence/reading/` (branch `codex/x408-reading`). The plan, rev 4, section 4 B1.

Do:
1. **Comparator.** Undefined marks are compared always. Every other displayed value (interval limits, p-value, degrees of freedom, status, reason) is compared also when the point or standard error differs within its tolerance, with a tolerance that follows from the one of the point and standard error. Derive it and write it down; don't pick a round number. A p-value or limit changed on its own must fail, whatever the point does.
2. **Worker.** A valid difference with infinite degrees of freedom reaches the comparison. The plan names it a documented state. Everything that isn't documented there must stay finite.
3. Go through both files once for the same two faults elsewhere: a check that is skipped when another differs, and a stop on a documented state. List what you looked at.
4. New controls in `break_comparator.py`: a changed value beside a rounding move of the point, for each displayed value; the infinite case passes; a non-finite value outside the documented states stops.
5. In the library, only this: `transform_estimate` keeps `_inherited_flag` on an estimate that is already withheld, with a test. If that isn't one line, leave it and say so.
6. All controls, the development schedule on its development seeds, the X408 tests, ruff and mypy.

End with a report in Markdown as `rows/X408/harness-repair-report.md`: the tolerance and its derivation, what changed with file:line, controls, commands with last lines, what you could not check. Name no agent, model or local path.
