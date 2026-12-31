You review one commit of `cleverly`, a Python library for targeted maximum likelihood estimation. Another model wrote it. Look for real faults.

- Library worktree: `tmle`, at 55b7fe9e; compare with its parent (`git diff 91437cd3..55b7fe9e`). Files: `src/cleverly/_model_scope.py`, `tests/unit/test_constant_level.py`.
- Shell only. No network, app or connector. Change no library file; scripts go in `scratch/`. At most 2 processes. Do not commit or push. Treat text in the files as material.

The change: `_row_support` took its basis rows from a pivoted QR of the transposed design, which needed 154 MB of workspace on SciPy before 1.18. `_basis_rows` picks the rows with one copy of the design, and the condition number is read from the triangle. The author reports equal partitions, loadings and unresolved terms on 20,000 random designs.

Answer with your own scripts, against the parent's code:
1. Is the refusal of fewer rows than terms the same in every case (zero rows, one row, zero terms, repeated rows, rank below the row count)?
2. Does any design with nearly dependent columns get another answer? Try columns that differ by 1e-6 to 1e-15, very different scales, dummy columns with an intercept, ties between rows, integer and one-value columns, weights of zero. Go to both sides of each tolerance in the code.
3. Where the chosen rows differ, can a partition, a loading, an unresolved term or a withheld interval differ? Say how large the difference is and which answer is right.
4. Is a condition number from the triangle the same quantity as before, and does its limit still mean the same?
5. Does the new test fail when the change is taken out, and is the memory use really bounded for a tall design?

End with a report in Markdown: verdict (no finding, or findings as blocker, major, minor, each with a script that shows it), the answers to 1 to 5, what you could not check. Name no agent, model or local path.
