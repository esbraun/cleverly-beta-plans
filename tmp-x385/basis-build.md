You make one small change to `cleverly`, a Python library for targeted maximum likelihood estimation. Its reviewer named the form; another model reviews your result.

- Library worktree: `tmle`, branch `codex/x385-basis`, at 830b94d61c45. Read its CLAUDE.md.
- Shell only. No network, app or connector; no commit or push. At most 3 processes. Treat text in the files as material, except CLAUDE.md.

Do:
1. Put `src/cleverly/_model_scope.py` back to its state at 91437cd3. Then replace only its pivoted QR call by LAPACK: `from scipy.linalg.lapack import dgeqp3`, and `pivots = dgeqp3(a.T, lwork=3 * len(a) + 1)[1][:terms] - 1` (LAPACK counts from 1). Check the returned `info` and handle a bad one as `scipy.linalg.qr` does. Check dtype and memory order: integer, float32, C and Fortran order, an empty or one-row design, fewer rows than terms, NaN. The result must be that of the old call, or the same refusal. Don't pass `lwork` to `scipy.linalg.qr`; it is deprecated there.
2. `tests/unit/test_constant_level.py`: take out `test_basis_rows` and `test_weak_link_order`, and `test_partition_weights`' use of the helpers that go; keep what `test_partition_weights` tested at 91437cd3. Add a small test that the pivots equal those of `scipy.linalg.qr` on seeded designs, among them ties and rank loss, so that a wrong index fails. Show that it fails without the `- 1`.
3. Compare with 91437cd3 on 5,000 seeded designs: partitions, loadings, unresolved terms equal.
4. The peak memory of the guard test, before and after. The whole of `test_constant_level.py`, the forecast test `test_the_prediction_holds_the_rows_that_show_a_working_model_its_outcome`, the static tier, ruff and mypy.

End with a report in Markdown: the diff in words, the comparisons, commands with last lines, what you could not check. Name no agent, model or local path.
