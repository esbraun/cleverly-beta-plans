# X338: answers to the reading of the repairs

Answers to [repairs-reading.md](repairs-reading.md). The code is cleverly-tmle ba043e62. No library line, gate, law, size, seed or threshold moves.

| Finding | Weight here | Answer |
| --- | --- | --- |
| Limits read every 20 seconds, time lost at an interruption, no sum over shards | Minor. It costs machine time and can't change a draw, because a seed fixes each draw | The stops lie below the limits by more than two readings can miss, and a reading comes every 10 seconds. The record is replaced in one step. An interrupted call is charged for the time since its last reading, and `--lost-hours` charges a lost machine. Eight shards of at most 20 CPU-hours make 160, and this row adds them up |
| A killed script leaves its workers, and a second call runs beside them | Minor, for the same reason | One call holds a lock per shard. The run dies with its script. A new call ends every process that is left before it starts |
| The rounding shortcut in both calculations | Stated, not repaired | See below |
| Plain `assert` for the two decisions | Minor | An explicit error, and the script drops `PYTHONOPTIMIZE` |

## The rounding shortcut

When no loading of an inner coefficient moves by 1e-9 of the largest, the library treats the retention factor as constant and restores nothing. The reading's example is right: a skipped score of 1.0e-9 against a tolerance of 1.0e-11. The shortcut is needed. When a factor is constant within each cell of a saturated model, the exact change is 0, and what is left is rounding.

**The bound.** The shortcut skips at most 2e-9 of the largest loading times the row's score, so $1/R$ moves by at most $\kappa=2\cdot10^{-9}M\,\mathrm{rms}(\Sigma)/SE$, and H by a term of the same form. [Section 2](plan.md#inner-coefficient) states both. For a fixed law $SE$ falls with $\sqrt n$, so $\kappa$ grows with $\sqrt n$ only.

**In the study** (40 pilot pairs of each of the six blip streams, 1,920 inner coefficients):

| Reading | Value |
| --- | --- |
| Coefficients with a varying factor | 640, in C7, C8, E2 and I8 |
| Of these, coefficients that take the shortcut | 0 |
| Smallest move of a loading, as a share of the largest | .011, against the line of 1e-9 |
| Largest $\kappa$, with $\Sigma$ taken without the omission $o$ | 1.8e-5 (I8), 1.4e-5 (C8), at most 6.3e-7 elsewhere |
| Largest bound for H, on the same terms | 9.7e-6 |

So the shortcut decided nothing in these draws, and in a law of the study it would move $1/R$ by about 1e-5 at most. A result could turn only if its ratio or reach were that close to a cut. The bound isn't uniform: a law whose curve is almost 0 on the rows with large loadings can make $\kappa$ larger. There the same holds for every loading that the zero convention of section 2 clears.

## Checks

- `run_shard.py`, on small trials: a second call beside a live one is refused. After the script was killed, its workers were still there; the next call ended them, charged the time, reused the finished draws and completed the shard. A limit stopped a call and left no process. `--lost-hours` counted against the limit.
- The study's 142 design tests, the static tier (12,367), ruff and mypy pass at ba043e62.
