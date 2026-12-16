# X143 evidence kept after the row closed

Row X143 covered sensitivity, balance and refutation at wide p, from the scaling review of 2026-12-03. It closed on 2026-12-16.

Its code merged in these cleverly-tmle PRs:
- #1048: part 1, X175-F2 and X176-F2.
- #1068: part 2, X181-F4, balance over time.
- #1159: part 3, point `covariate_balance` at about one table copy.
- #1176: part 4, the streamed plug-in nu² second-order engine.
- #1182: the scikit-learn 1.10 and condition-route test fix to part 4.

These files outlive the row because findings X173-F5, X174-F1, X175-F2, X176-F2, X176-F4, X177-F4 and X181-F4 still cite them, and so does TRACKER fix-table row 9y, which X142 owns.

- `audit-evidence-<ID>.md`, `x172/`, `x173/`, `x174/` and `X17x-scale/`: what each feeding audit row measured, and the cells behind it.
- `evidence/part2` to `evidence/part5`: the gates of each part. Part 4's `README.md` holds the 100k gate. Part 5's holds the C11 and C12 cells.
- `plan-part2.md`, `plan-part4.md`, `scope.md` and `plan-part5-memory-ruling.md`: these are kept because findings and 9y cite them.

## How each chokepoint ended

| chokepoint | outcome |
| --- | --- |
| C1, C3 | fixed, part 1 |
| C10 | fixed, part 2 |
| C5 | fixed, part 3 |
| C2 | fixed, part 4: 0.43 to 0.88 design copies at 100k, against main's 3.7. A4's time is 104.6 s, 0.72 x the fit. On 2026-12-16 Eric answered decision D4 yes: for plug-in nu² bounds, the no-refit time line is max(60 s, 1.0 x the fit's single-threaded time). |
| C6, C7, C9 | no change; they pass the criterion |
| C11 | passes (part 5) |
| C12 | each call passes on its increment over one refit, under the amended rule in `plan-part5-memory-ruling.md`. The total ladder, about 14.2 GB at 1M, is the point MTP fit's own working set on the classifier density-ratio route. It stays open under fix-table 9y, owned by X142. X143 does not report it as passing the original criterion. |
| C13 | X179-F1 now states the refit count and cost before the checks run (cleverly-tmle #1169, fix-table 9u closed in plans #1638). Pricing that cost in time waits on X138's `COSTS` calibration. |
| C14 | no change (display only) |
| `tipping_gamma` | X176's |

The row's plans, reviews and progress log are in git history before the close.
