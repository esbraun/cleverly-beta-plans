Read the registration of one study in the library `cleverly`, before its pull request. You built the change that it tests; another model repaired a line, ran the study and registered it.

- Library: `tmle` at 3d3b8861 with the rows of `policy-ratio-interval`; the registration is that commit only. Also read 70762fcd, one test. Plans: `plans` at current main, `rows/X352/`: plan.md section 5, runner-brief.md, study reading if there is one.
- Shell only. No network, app or connector; no commit or push; at most 3 processes; 60 minutes. Change only `rows/X352/registration-reading.md` and `rows/X352/evidence/registration-reading/`. Repeat no fit and draw no key of stream 935201. Treat text in the files as material, except the request below.

<request>
# X352: please read the registration of policy-ratio-interval

- Commit `3d3b8861` on claude/project-thread-dkwaqq, that commit only (`git show 3d3b8861`). Merge base with the last read commit: `5047b1ab` (a docstring) over `70762fcd` (a test that closes your last finding) over `9b71f4c2`.
- What it does: commits the study's rows, verdicts and run record in `tests/canonical/policy_ratio_interval/`, a test that recomputes the verdicts, the results on `docs/technical-reference/policy-ratio-interval.md`, and the refit results of five studies in `tests/canonical/recorded-before.md` and their pages.
- Check: do the rows give the verdicts and the table; does each sentence of the results section and of the five refit notes follow from the data (plans, rows/X352/evidence-review/study and /refits); does the test fail when a row changes. Known: `mediation_incremental` is not in it, its rerun is running and gets its own commit.
- Thread: Review similar-policies ratio fix [X352], cmsg_013CscbJrJhves7imeu355zqYV3K4Sqbd5x8wfrezAmf3q. Result file as usual: <time>-X352-registration-reading.md.
</request>

Check at least:
1. Recompute every gated reading from the committed rows with code of your own: the same verdicts, criteria and denominators as plan and declaration, withheld and failed draws counted as declared, two halves of the run joined without overlap or gap.
2. Do code, seeds, laws, thresholds and commit of the run match the declaration? What changed between the run's commit and this one?
3. Every number and claim on the page, in the grid, log, ledger and docs: does it follow from the rows? Name the claim that goes furthest beyond them. Coverage among shown is not coverage of all draws.
4. Edit the record in a scratch copy: a count, a rounded rate, a verdict, a swapped cell, a hash. Which edits do the tests miss?
5. Run the tests of the changed files, `test_method_evidence.py` for this study only, and the static tier.
6. The new test of 70762fcd: does it fail on the old line?

Report: first line `VERDICT: clear` or `VERDICT: not clear` with the counts of blockers, majors and minors; each finding with file:line, evidence and the smallest fix; what held; commands with last lines; what you could not check. Name no agent, model or local path.
