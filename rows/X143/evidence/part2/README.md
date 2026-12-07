# X143 part 2: the 100k gate (X181-F4)

Plan rev 6, section 4. `gate100.sh` runs the X181 probe `p03_scale.py` (plans `46326dd6`) at
n = 100k, p = 100, default threads, 4 cores, on the audit's commit `4e57880a` and the branch head,
interleaved, two repeats each. Times are seconds, memory is the RSS peak above the pre-call level.

| run | head | reading |
| --- | --- | --- |
| `gate100.out` | `4ff088ff` | discarded: review agents' tests overlapped it (load 5) |
| `gate100b.out` | `7c7b1b15` | superseded by the final run |
| `gate100c.out` | `958323b8` | gate 3, rev 6 rule: a **miss** on the plot cell (below); also the worktree was edited during the run |
| `gate5.out` | `590cdf76` | the rerun under the X181 owner's rule (plan rev 7 section 4) |

## Gate 3 (`gate100c.out`): a miss

Machine factor `f` = mean of the two `4e57880a` `covariate_balance` repeats over the audit's
141 s = (116.14 + 114.74) / 2 / 141 = **0.819**, so the limit here is 30 f = **24.56 s**.

| cell | `4e57880a` (s, MB) | head (s, MB) | worse head repeat vs 24.56 s |
| --- | --- | --- | --- |
| `covariate_balance(result)` | 116.1 / 3381, 114.7 / 3381 | 23.69 / 658, 23.49 / 655 | **pass** (23.69) |
| `balance(result)` plot | 116.1 / 3357, 116.0 / 3399 | 24.35 / 684, 24.79 / 683 | **miss by 0.23 s** (24.79) |
| point `covariate_balance` | 10.89 / 906 | 5.84 / 904 | (reading) |

Memory passes in every cell: about 0.66-0.68 GB against 3.4 GB at the audit's commit, under the
1 GB gate. On the audit's machine the head's `covariate_balance` reads about 28.9 s and the plot
about 30.3 s (head time / f). The plot is `covariate_balance` plus about 1.1 s of drawing, which
this row did not change. Gate 2 (`gate100b.out`) read the plot at 23.9 and 22.7 s and
`covariate_balance` at 25.2 and 20.2 s, so run-to-run noise here is about +-2.5 s, larger than
the miss.

By rev 6's rule (worse repeat under 30 f) the plot cell, the one the audit filed, missed. The
X181 owner then set the rule for the rerun (plan rev 7 section 4): five interleaved repeats from
pinned checkouts, medians, factor included.
