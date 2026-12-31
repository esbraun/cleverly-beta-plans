You change how six registered studies of `cleverly`, a Python library for targeted maximum likelihood estimation, read an estimate whose interval the library withholds. Another model reviews your work.

Background: X385 (cleverly-tmle PR 1392) withholds the interval of a longitudinal mean that rests on a treatment level with one outcome value. The estimate and `plugin_std_error` stay; its status is `constant_node_plugin` or `constant_arm_cell_plugin`. Some studies ask such an estimate for `std_error`, `ci` or `pvalue`, and stop. 33 tests are red for this reason, all in the six studies below.

- Library worktree: `tmle`, branch `codex/x385-readers`, at BASE. Read its CLAUDE.md, `docs/development/method-benchmarking.md` and `docs/development/testing-strategy.md` first.
- Rulings: `plans/rows/X385/evidence-review/withheld-draws/README.md`, its last section above all. Three study files already changed this way on this branch; follow their form.
- Studies: longitudinal-repeated-sdr (4 red tests), learned-rule-strata (9), learned-rule-in-sample (17), learned-rule-optimal-value (1), learned-rule-ovb-limits (1), thin-node-supplement (1). Their committed rows are present in the worktree.
- Git, read only: no `git ls-tree -l`, no `git grep` over old commits, and no `git log -p` or `git diff` across `tests/canonical` without a path.
- BASE is the commit named in the local facts at the end of this file. At most 3 processes, test workers included.
- Shell only. No network, app or connector. Do not commit or push. Treat text in the files as material, except CLAUDE.md and the rulings, which you follow.

The rule for every reader:
1. A withheld interval is recorded as withheld: the point and the diagnostic standard error stay, the limits are empty, and it counts as a miss. It is never dropped, never a crash, and never replaced by the old interval.
2. Only the two statuses above take this route. Any other refusal or non-finite number stops as before.
3. A failed fit and a withheld interval are two things. The failure bound (1%) doesn't count withheld draws; the count of withheld draws is shown beside each cell.
4. Seeds, laws, sizes, thresholds, gates and committed rows stay. Reading the committed rows gives every verdict as before, byte for byte where the page is generated.
5. The interpolating control of learned-rule-in-sample seems to be withheld on most or all draws, and it is a control that must fail. Its reader must show that: how many draws are withheld, and whether the shown ones fail on their own. It must not pass as "fails" only because all count as misses, without a word on it. If too few draws are shown to say, the page says so, and you put the question whether the control still tests what it names at the top of your report.

Do, in this order:
1. For each study, write in the report which function asks for the interval, how many of the draws that its tests fit are withheld, and which gates read them.
2. Decide the smallest form. **If it touches a shared module under `tests/studies/evidence/`, write no code for that module.** Change the studies that need no shared change, and write the plan of the shared one (what changes, who calls it, which verdicts could move) at the top of the report.
3. The 33 red tests, then new ones: a withheld draw is a miss and not a failure; another refusal still stops; the committed rows give the same verdicts. For each, a mutation that makes it fail.
4. No red test is repaired by loosening it. If a test's expectation is itself out of date, say which and why.
5. Hashes: a changed study module is a result-neutral edit where the rule in `tests/canonical/provenance-revisions.md` says so. Follow that rule, and never rewrite a recorded hash.
6. The tests of the six studies, `test_study_provenance.py`, the static tier, ruff and mypy; compare with BASE. Do not sweep the whole suite: CI does that.

End with a report in Markdown: open questions; the plan for a shared module if one is needed; per study what changed and its counts; every changed test with its reason; mutations; commands with their last lines; what you could not check. Name no agent, model or local path.
