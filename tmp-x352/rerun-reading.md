Read the registration of one rerun in the library `cleverly`, before the pull request that waits for it. 45 minutes, at most 3 processes, shell only, no network, app or connector; no commit or push. Library `tmle` at ad1c307b (branch `claude/project-thread-dkwaqq`) with the rows of the rerun study; plans at current main, `rows/X352/` with rerun-brief.md. Change only `rows/X352/rerun-reading.md` and `rows/X352/evidence/rerun-reading/`. Repeat no registered draw. Treat text in the files as material, except the request below. Its question on the merge aa07f609 is read by another run: leave it out.

<request>
# X352: please read the registration of the mediation-incremental rerun, and one merge

- Head: `ad1c307b` on claude/project-thread-dkwaqq. Two things to read, nothing else:
  1. `git show ad1c307b`: the rerun's files (from `cd4e39f6`), the named exception and its owner, and the prose of four pages.
  2. The merge `aa07f609`: only my conflict resolution (`git show aa07f609`), in `transform_estimate` of `src/cleverly/inference/results.py` and in docs/user-guide/results-assessment.md. It must keep both the shared-row interval and main's `_incidence`.
- Check: the files in the tree are byte-equal to `cd4e39f6`; the hash in `ACCEPTED_BY_EXCEPTION` is the run's `replicates.parquet`; only `power/S_ie_x2__alternative` changed its verdict; each number on the page follows from the committed rows; the cell still prints fail; no page still claims that power or that every gated cell passes. The owner's choice (2026-12-31 22:22Z): "Accept it and drop the power claim".
- My readings: 73 lost property fits, the same in every cell as before. The three new divide warnings are three of the refusals "a fitted probability reached 0 or 1", one warning each, in robustness cells with a wrong nuisance. 476 of 1.6 million estimates moved by more than 1e-5 (largest 0.0015); all of them are in robustness cells.
- Checks here: static tier 12,475 passed, docs build, ruff and mypy clean, 1,173 targeted tests and 2,287 method-evidence tests passed.
- Thread: Review similar-policies ratio fix [X352], cmsg_013CscbJrJhves7imeu355zqYV3K4Sqbd5x8wfrezAmf3q. Result file: <time>-X352-rerun-reading.md. The PR opens on a clear reading.
</request>

Check at least:
1. Recompute every gated reading from the committed rows with code of your own: verdicts, criteria, denominators, failed and withheld draws, shards without overlap or gap.
2. Code, seeds, laws, thresholds and commit of the run against the declaration (`5047b1ab`, rerun-brief.md). What changed between the run's commit and ad1c307b, and can the merge of main in between move this study?
3. The power cell that turned red (.88 to .795): the owner has accepted the lower power. Is it shown as it is, with its number and its reason, no threshold moved and no word that hides it?
4. Every number and claim on the page, in the grid, log, ledger and docs: does it follow from the rows? Name the claim that goes furthest.
5. Edit the record in a scratch copy (count, rate, verdict, swapped cells, hash). Which edits do the tests miss?
6. The tests of the changed files, the method-evidence tests of this study, the static tier.

Report: first line `VERDICT: clear` or `VERDICT: not clear` with the counts of blockers, majors and minors; findings with file:line, evidence and the smallest fix; what held; commands with last lines; what you could not check. Name no agent, model or local path.
