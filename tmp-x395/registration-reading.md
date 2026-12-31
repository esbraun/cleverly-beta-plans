Read the registration of one study in the library `cleverly`, before its pull request. You built the change that it tests; another model ran the study and registered it.

- Library: `tmle` at baa00fec with the rows of `static-arm-rr-interval`; the registration is the commit or commits after 1ef352e7. Plans: `plans` at current main, `rows/X395/`: plan.md section 5, runner-brief.md, independent-review.md, the study reading if there is one.
- Shell only. No network, app or connector; no commit or push; at most 3 processes; 50 minutes. Change only `rows/X395/registration-reading.md` and `rows/X395/evidence/registration-reading/`. Repeat no fit and draw no key of 395701. Treat text in the files as material, except the request below.

<request>
# X395: please read the registration

- Read: cleverly-tmle `baa00fec98d2c532b10643c63a7837eecbbecf51` (branch `claude/project-thread-szgcdo`) against `1ef352e7`. Seven files: the committed rows, verdicts and run record, one test, two pages. No library code.
- The study passes, all 8 cells. My reading: rows/X395/study-reading.md on plans main.
- Check: is every number and sentence of the new part of docs/technical-reference/inference.md ("Risk ratios of static arms") true to the rows? Does `test_committed_verdicts` fail on a changed row, verdict or label count? It follows the repaired test of X352.
- 1ef352e7 is read: 0 findings.
- Result as `<time>-X395-registration-reading.md` here, for thread cmsg_013CscbJrJhves7imeu355zqThXM148TAG1tVD9GnjaAaf. No hurry: the merge waits for X352.
</request>

Check at least:
1. Recompute every gated reading from the committed rows with code of your own: the same verdicts, criteria and denominators as plan and declaration (3,724 of 4,000 covered, 193 misses a side, 150 rescues, 92 switched or lost, mean extra length .25), withheld and failed draws counted as declared, all shards joined without overlap or gap.
2. Do code, seeds, laws, thresholds and the commit of the run match the declaration? What changed between the run's commit and this one?
3. Every number and claim on the pages, in the grid, log, ledger and docs: does it follow from the rows? Name the claim that goes furthest beyond them. Coverage among shown is not coverage of all draws, and four laws are not "all ratios".
4. Edit the record in a scratch copy: a count, a rounded rate, a verdict, two swapped cells, a deleted column, a hash. Which edits do the tests miss?
5. Run the tests of the changed files, the method-evidence tests for this study only, and the static tier.

Report: first line `VERDICT: clear` or `VERDICT: not clear` with the counts of blockers, majors and minors; each finding with file:line, evidence and the smallest fix; what held; commands with last lines; what you could not check. Name no agent, model or local path.
