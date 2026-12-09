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

## Gate 5 (`gate5.out`): the X181 owner's rule, a pass

Pinned detached checkouts `590cdf76` (head) and `4e57880a`, dirty count 0 before and after,
module and probe hashes logged; nothing else ran; five interleaved repeats, 16:08:18-16:48:28 UTC. One overlap: at 16:44:37-48 a plans-repo fetch, checkout and commit ran during rep 5's `4e57880a` `long` block, a repeat that feeds neither `f` nor the head medians.

| cell | `4e57880a` five repeats (median) | head five repeats (median) | RSS peak, worst |
| --- | --- | --- | --- |
| `covariate_balance(result)` | 114.44, 121.42, 107.08, 111.74, 116.19 (**114.44**) | 19.87, 19.44, 21.62, 24.17, 22.81 (**21.62**) | 3,382 MB vs **659 MB** |
| `balance(result)` plot, `long` block | 117.92, 118.07, 114.58, 111.18, 112.73 (**114.58**) | 25.62, 22.32, 23.63, 20.48, 21.56 (**22.32**) | 3,406 MB vs **683 MB** |

`f` = 114.44 / 141 = **0.812**, limit 30 f = **24.35 s**. The plot's head median 22.32 s is under
it (about 27.5 s on the audit's machine), and so is `covariate_balance`'s 21.62 s (about 26.6 s).
Spread of the head's plot: 20.48 to 25.62 s. Memory under 1 GB in every run. **Pass.**

`f` comes from the `covariate_balance` cell and is applied to both cells (rule since rev 6): the
audit's single 162.2 s plot run was about 19 s over its own `covariate_balance` plus drawing, so
a plot-based factor (0.706, limit 21.19 s) would rest on that outlier, and the gate would miss
under it. The pass also holds with `f` as the mean of the five (limit 24.29 s). The probe is the
X181 probe from plans `46326dd6` with two additions: the `X143_ONLY` filter (unset in every gate
run) and the table digest.

**Bitwise at 100k.** The table digest (the bytes of every row and of `band_note`, `draws`, `seed`, `family_size`, `min_expected_count` and `dropped`) is
`72ef0026...6b27fa5` in all ten `covariate_balance` calls, five at each commit: the head's table
is the audit commit's table, bit for bit.
