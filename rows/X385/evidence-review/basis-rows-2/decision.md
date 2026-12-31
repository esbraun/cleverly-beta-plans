# Decision on the basis rows

2026-12-31, by the independent review of the X385 build. Both majors of the [second reading](report.md) are accepted.

**The rule of the build ships unchanged** (`_model_scope.py` at `91437cd3`), with less memory. The repair of the review (`55b7fe9e`, `8faa25f6`) goes out. It was a new numerical rule written to cure a memory fault, and it brought a fault of its own.

The memory is cut by calling LAPACK's `dgeqp3` with its smallest workspace in place of `scipy.linalg.qr`:

    pivots = dgeqp3(a.T, lwork=3 * len(a) + 1)[1][:terms] - 1

- The pivots are the same on 2,000 designs each with SciPy 1.17.1 and 1.18.1, so no answer of the rule changes.
- The peak on the design of the memory guard is 398 MB, against a forecast of 447 MB, on Python 3.11 and 3.13.
- `scipy.linalg.qr(..., lwork=...)` is no way out. SciPy 1.18 deprecates the argument, and the guard still fails with it on SciPy 1.17.

What stays open is how a working-model coefficient with a link near the rounding limit is read. Ordinary designs show no difference between the two rules (900 tried). [X417](../../../X417/scope.md) owns it. The replays used the rule that ships.
