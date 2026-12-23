# X188 progress

## Current state

2026-12-23. The implementation phase is closed: branch `claude/project-thread-zgv9ym` in cleverly-tmle,
head `f5ad00ff`, built on main at `ac229ecb`. The [first review](impl-review.md) found one major and
six smaller points, all fixed; the [repeat](impl-review-2.md) found nothing. No PR is open.

**Next: the PR, after #1273, #1269, #1277, #1279, #1280, #1281 and #1282 have merged.** This row shares
`vocabulary.py`, `assessment.py`, `_summaries.py`, `README.md`, the quickstart and three guide pages
with them, so it cannot go first.

1. Merge main. Keep both sides of the README and quickstart paragraphs (#1280).
2. From a clean, committed tree, re-execute the six notebooks of plan section 4 with
   `scripts/execute_notebook.py`. Five stored runs are correct but their stamps say
   `cleverly_worktree_clean: false`. Three at a time, five take 1 to 11 minutes each, and
   `twins-causal-inference` about 95 (it still stores the old reading). Start that one in a clean
   worktree as soon as #1269, which changes printed notes, has merged. Only the E-value reading may differ, plus what the merged
   PRs print.
3. Check the word budget of the four edited tutorials: `separable-effects` is at exactly 2,000.
4. Run the tests of plan section 5 and `tests/unit/test_evalue_pages.py`, `tests.prose`,
   `tests.docs_impact`, ruff, mypy and the docs build.
5. Fill in "Checks" in [pr-body.md](pr-body.md) and open the PR.

Passed at `f7d86efa`: the E-value, summary, assessment, prose and tier tests, the runtime tests of the
edited pages and offline notebooks, ruff, mypy and the docs build with `-W`.
