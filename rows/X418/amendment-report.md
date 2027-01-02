# X418 rev 2 — Ready for independent review

**Google confirmation pending, 9.27 CPU-hours plus startup.** No family showed a replicated clear loss. In-sample competing risks deserve attention. Newly unmarked intervals covered 140/162 in the original screen and 196/216 in the fresh smoke. The larger review found .940 across 3,584 unmarked rows in that family.

1. **Comparison corrected.** I withdraw the closure recommendation. The 49 and 139 misses came from 955 and 2,116 silent rows, giving .949 and .934 coverage. Counting misses alone penalized a rule for leaving more rows unmarked. The review found .950 and .941 on a different grid. Neither screen establishes equivalence.
2. **Rule adopted.** Use raw effective clusters below 20, keeping design df below 15 separate. Apply the point bootstrap range rule below 10. The proposed paired test checks unchanged estimates, intervals, withholding and bootstrap limits.
3. **Study adopted.** The 804-target gate has a joint pass bound of .95226 under the stated assumptions. Choose the smallest passing line of 20, 30 or 40 after red-cell diagnosis. Stop if none passes. No confirmation draws were made.
4. **Deletion and tests adopted.** X413 keeps the floors. X414 removes the runtime tables after acceptance and preserves study history. The changed rule needs another independent challenge.

The named review ref was missing on two fetches. I read the full review and scripts from commit e8f692003 in the clone. I checked the review outputs without rerunning its 6,380 fits or five bootstrap comparisons. The merged build and omitted canonical draws remain unchecked.

## Shell record

- date -u start — Sat Jan  2 00:01:31 UTC 2027
- git clone --filter=blob:none --no-checkout for both repositories and sparse checkout — HEAD at b1f6b45fb and 4faa773c8.
- git fetch origin claude/project-thread-eyeqgy — couldn't find remote ref. git log --all and git show e8f692003 recovered the review.
- uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project — wcwidth==0.9.4. Import verified against the X413 repair source copy.
- python screen.py 0 0 1 3 — CPU 119.076462 seconds. python compare.py — total 2633/2823 906/955 1977/2116 1090/1184.
- python confirm.py smoke 0 — 360 fits, 100.126 CPU seconds. python gate.py size — joint lower 0.9522644871582315. python gate.py smoke — 2,412 rows.
- Synthetic merge with injected failures — [18, 0, 0], selected 30. No statistical draws in that check.
- compileall, git diff --check and library git status --short — clean. No commit or push.
- Sites requested were github.com and the Python package index. Individual download hosts were not independently traced.
- date -u end — Sat Jan  2 00:09:37 UTC 2027

