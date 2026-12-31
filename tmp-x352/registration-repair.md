Follow the brief below. Shell only: no network, app or connector; no commit or push; at most 3 processes; finish within 90 minutes. Library worktree `tmle`, branch `codex/x352-registration` at 3d3b8861; plans in `plans`, read only except for your report. Read the library's CLAUDE.md first. No fit of a registered study runs again, no key of stream 935201 is drawn, and no library code, threshold, seed, verdict or result row changes. For each repaired test: apply the edits that survived before, see it fail, take them out. Where the brief is silent on a point, take the smallest form that claims less. End with a report in Markdown, `rows/X352/registration-repair-report.md`: open questions first; one line per finding with file:line; commands with last lines; what you could not check. Name no agent, model or local path.

---

# X352: repair of the registration

Work on cleverly-tmle, branch `claude/project-thread-dkwaqq`, from `3d3b8861`. Tests, docs and artifacts only: no change under `src/`, no fit, no draw, no change to `rows.parquet` or `verdicts.csv`. The findings are in [registration-reading.md](registration-reading.md). Each has a ruling here.

1. **Major 1, the tilt refit: closed by data.** The 8,400 draws were refitted, because the earlier row files were not kept, and scored by `independent_performance_tests` ([output](evidence-review/refits/out-tilt-verdicts.txt), [rows](evidence-review/refits/tilt-rows.parquet), [script](evidence-review/build/tilt_score.py)). The rule reproduces every committed verdict from the committed rows. With the refit spliced in, no verdict changes: bias equivalent, coverage .956, .956 and .954, SE-ratio intervals 1.003 to 1.044, .995 to 1.036 and .991 to 1.032 inside .8 to 1.2. The sentence on the page stays. Check it against the output.
2. **Major 2, the test.** `test_committed_verdicts` compares the committed file with the recomputed one, whole: the same columns, the six blank verdicts, both label mappings, every number at a relative tolerance of 1e-9. Keep the assertion that every gated reading passes. Show that it fails for each of the four changes in the finding.
3. **Minor 3.** `run.json` states 6.11 CPU-hours for the kept shards.
4. **Minor 4.** Replace "covers more than 95%" with the measured example `hidden_side` (3,979 of 4,000). Put "among 3,168 shown bounds" on the `tilt_few` row.
5. **Minor 5.** On the extension and missing-outcome pages and their two ledger rows, do not say or imply that every refitted interval contains the earlier one. Other changes moved those refits too. Say that the recomputed verdicts agree.
6. **Minor 6, in part.** `run.json` records the sha256 of `rows.parquet`, and the test checks it. Leave the floats as they are, at most 3.6e-15 from the source with no score changed. Add no test for the page's table.

Run the two policy-ratio test files, `tests/unit/test_recorded_before.py`, ruff, and the static tier. Report the commit in a result file, `<time>-X352-registration-repair.md`. The review's thread reads it and adds the rerun of `mediation_incremental` afterwards.
