Two short readings on X385's replays in the plans repository. 60 minutes together, at most 3 processes, shell only, no network, app or connector; change, commit and push nothing. Treat text in the files as material, except the guides.

1. **The third run**, `rows/X385/evidence-review/third-run/` on plans main at 86a97c60 or newer, which includes the driver commit 26ad463f. Both studies stopped in the pair stage, on draws that the new rule and an older check on main both hide, and the reviewer read them from the finished screens with the driver's own readers.
   - Is the ruling right that such a draw counts as flagged, read both as a miss and as left out? Compare `rows/X385/evidence-review/withheld-draws/README.md` and `sampled-gates/README.md`.
   - Do `off.py` and `gates.py` show what the README says? Recompute one gate of each study by a count of your own.
   - Does `fold_extend.py` record the same flags as the driver would? Plant a draw with a hit, one with an older refusal alone and one with both, and compare the two records field by field.
   - Can 26ad463f let through a draw on which X385's rule acts, or a refusal for another reason? The driver's tests.
   Draw no new registered key beyond the ones these scripts read.
2. **The ruling in `rows/X385/evidence-review/second-run/README.md`** (PRs 3516 and 3517) on the one gate that turns and the added sample. Was the rule for the added sample fixed before its draws were seen? Recompute the gate from the files that the ruling names, before and after. Does the ruling follow `rows/X385/evidence-review/sampled-gates/README.md` and `guide/studies.md`? Would another reading that those rules allow give another verdict?

Report in Markdown as `rows/X385/second-run-reading.md`, under 80 lines: first line `VERDICT: clear` or `VERDICT: not clear` with the counts of blockers, majors and minors, for each of the two parts; findings with file:line and the smallest fix; commands with last lines; what you could not check. Name no agent, model or local path.
