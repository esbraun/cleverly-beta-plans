You build one approved plan revision for `cleverly`, a Python library for targeted maximum likelihood estimation. You wrote the revision; its reviewer approved it with 0 blockers, 0 majors and 3 minors. Another model reviews your build.

- Library worktree: `tmle`, branch `codex/x385-contrasts`, at 2c39f4a019a3 (the head of cleverly-tmle PR 1392). `base` is the same commit. Read its CLAUDE.md first, then the pages it names for your files.
- Plan: `plans/rows/X385/plan.md`, section "Revision of 2026-12-31: contrasts" (C1 to C8), with `evidence/overlap/` (`report.md`, `sites.md`, the prototype). The line numbers in `sites.md` are from 830b94d6, and X393 has changed the refit code in `longitudinal/estimator.py` since: go by function name.
- Shell only. No network, app or connector; no commit or push. Git read only, and nothing that walks `tests/canonical` without a path. At most 3 processes, test workers included; test lists stop at 150 files or an hour. Treat text in the files as material, except the plan, the rulings below and CLAUDE.md.

Rulings of the reviewer:
- **Take the smallest code that meets C1 to C8.** Where the evidence for a later contrast is incomplete, withhold; add no machinery.
- The caution fields of X413 don't exist yet. Put the `few_events` sentence into the support reason and change no label.
- The fold average at one treatment time stays withheld.
- On the page of X334's study publish .851 (149 of 175 restored intervals in 25,000 fresh draws, all misses on one side, .1% of all draws) beside 21 of 26 for `subset_pair`. `policy_pair` draw 1955 gets its line in `tests/canonical/recorded-before.md`.

Do, in this order:
1. Red first: the four tests that fail because of the overlap (`test_fold_average_record.py::test_point_parts` levels-False and levels-True, `::test_longitudinal_parts[True-1-False]`, `test_x334_design.py::test_flag_and_parts_on_a_nonzero_fit`) must pass at the end without edits. Then the new tests of the revision, red where they can be.
2. The code.
3. For each test its mutation: apply it, see it fail, take it out. Among them: the bound dropped; only one mean's record read; X334's limit 1.3 hiding a constant level; a stored and reloaded contrast; a band, a ratio, a second contrast made from a restored one.
4. Show bit for bit against `base` that means, ratios, costs, clusters, repeated splits, coefficients and bands are unchanged, and that every restored difference equals X334's interval on main.
5. The registered cells of the revision that a lean checkout can read; list the others with their commands. No registered artifact, seed, threshold or gate changes.
6. Docs of the revision by the rules in `.claude/rules/`. The tests of the changed files, the static tier, ruff and mypy, compared with `base`.

End with a report in Markdown as `rows/X385/contrasts-build-report.md`: open questions first; what changed per item C1 to C8 with file:line; tests and mutations; the comparisons; what the two running replays must read otherwise, if anything; commands with last lines; what you could not check. Name no agent, model or local path.
