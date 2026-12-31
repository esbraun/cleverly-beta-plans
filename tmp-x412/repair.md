You repair one build in the library `cleverly`: `result.check_interval()`. The review has no blocker; its list is below. Its reports are `plans/rows/X412/independent-review.md` and `design-review.md`; the plan is `plan.md` in the same folder.

- Library worktree `tmle`, branch `codex/x412`, at 8d5cf77d. Plans `plans`, current main; change there only `rows/X412/build-report.md`, `rows/X412/runner-brief.md` and `rows/X412/evidence/build/`. Read the library's CLAUDE.md and the rules for the files you touch.
- Shell only: no network, app or connector; no commit or push; at most 3 processes; 90 minutes.
- **The screen runs at 8d5cf77d right now and its result must stay valid.** Change nothing in the group rule, the moves, the draws, the laws, the thresholds, the seeds or the existing actions of the screen, and draw no key of 41263017. Prove it at the end: `check_interval()` with a fixed seed gives the same numbers on 8d5cf77d and on yours for six fits of different kinds, and the existing actions of `interval_screen.py` read the same laws, seeds and criteria.
- Confirm each finding on the code before you repair it. If one is wrong, say so with evidence and leave it. If the reviewer's test patch asserts something that the plan doesn't say, apply it and name it at the top of the report.
- For each new or changed test: the mutation it is meant to catch, seen failing.
- The new action of item 5 has a seed of its own, stated in the code and used nowhere else in the repository. Give its hours from a timed smoke and add it to `rows/X412/runner-brief.md` as a separate part.
- At the end: the tests of the changed files, docs_map and tiers, the static tier, ruff, mypy as far as memory allows, and the docs build if it runs offline.

Bring `rows/X412/build-report.md` up to date: a short section "Repair after the review", one line per item with file:line; the proof above; commands with last lines; what you could not check. Name no agent, model or local path.

<review>
# X412, both parts (8d5cf77d): merge after fixes. 0 blockers, 2 majors, 5 minors. The screen may run now

Report: rows/X412/independent-review.md and design-review.md on cleverly-beta-plans main (PR 3486). One list for the builder, one repair run, on top of 8d5cf77d:

1. Major. Seven deliberate errors pass the tests. Apply rows/X412/evidence/review-build/tests.patch as it is (it applies to 8d5cf77d), run mut.py beside it.
2. Minor. CostWarning points at _interval.py; it must point at the user's line, also when check_interval() is called as a function.
3. Minor. Refusals end in internal names (LongitudinalResult, learned_rule, riesz_tmle). Use plain words for every kind.
4. Minor. "Rows left out for lowest (no change in risk)." Use "Left out: lowest (no change in risk)."
5. Major, half yours. The technical page has rules and no results. Add an action to tests/studies/interval_screen.py with its own seed: fit each law 2,000 times (200 for dr), write law, fits, shown, covered. Write it, do not run it beyond a smoke. I supply the numbers and the text after the screen.
6. Minor. inference.md, coverage study: put back the reasons "the label reads experimental" and "sample size or outcome differs from the studied ones".
7. Minor. methods-learners.md: say what to do when the outcome is not yes/no or there are several visits.

Change nothing in the group rule, the moves, the draws, the laws, thresholds, seeds or existing actions: the screen runs at 8d5cf77d and its result must stay valid.
Answers: .81 for all of part C is accepted (.985 at the 3% that the evidence suggests). The plasmode passages may go; the test keeps its description in refutation.md.
Result back as a file here, X412-repair.md. The thread for this row reads it.
</review>
