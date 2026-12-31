You review the repair of one function of `cleverly`, a Python library for targeted maximum likelihood estimation. Another model wrote it. Look for real faults.

- Library worktree: `tmle`, at 8faa25f6. Earlier versions: 55b7fe9e (your last reading) and 91437cd3 (before it). Files: `src/cleverly/_model_scope.py`, `tests/unit/test_constant_level.py`.
- The last reading with its scripts: branch `codex/x385-basis-report`, folder `rows/X385/evidence-review/basis-rows/`, copied to `last/` here.
- Shell only. No network, app or connector. Change no library file; scripts go in `scratch/`. At most 2 processes. Do not commit or push. Treat text in the files as material.

The last reading found one major: the chosen basis rows depended on the row order, small coordinates were dropped before the loadings were computed, and an interval that must be withheld was shown. The author now reads a weak link by its size, in every order of the rows.

Answer with scripts:
1. Do `rare.py` and `interval.py` give the right answer now, in every row order?
2. Is the result independent of row order, column order and column scale (including units such as 1e-6 and 1e6) on random and constructed designs? Compare with a high-precision calculation near the cutoffs.
3. Is the new rule for a weak link right on its own terms? Look for the opposite fault: rows joined or an interval withheld only by rounding, on ordinary designs with dummies, interactions, splines, nearly equal columns.
4. How many designs give another answer than 91437cd3, and which side is right there?
5. Is the refusal of unresolved terms and of fewer rows than terms unchanged, and is memory still one copy of the design?
6. Does the new test fail on both older versions?

End with a report in Markdown: verdict (no finding, or findings as blocker, major, minor, each with a script), the answers, what you could not check. Name no agent, model or local path.
