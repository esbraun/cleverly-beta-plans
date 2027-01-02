# X414 rev 2 — Ready for review

Build after X413 merges. **Only PR 8 waits for X418.** **Google paired replay remains pending** on the integrated candidate. No registered study, rerun or registered draw. Study CPU-hours 0. Replay estimate 1.41 CPU-hours plus grid and overhead.

1. **Blocker.** The fit test is a shown interval without cautions. Keep width data, remove support comparisons and include cautions and width in cache identity. On BASE, 229 tilt readings move from descriptive to licensed and five plain limits move the other way. These are projected names on the review grid.
2. **Replay.** Two serial runs matched byte for byte. Covered, old and new counts were 247/0/229 and 53/53/48. Removing the caution condition restored 18 and five.
3. **Floors.** Withdrawn the mapping and equality probe. The final cut deletes the longitudinal table, raises, masks and lookup. It uses X418’s confirmed line, proposed at 20 effective clusters. Historical floors stay with the studies.
4. **Missed reader.** Marginal bounds answer with the target caution for the four shown statuses. Other refusals stay. The search flagged 147 source files and found no second direct veto of those four.
5. **Evidence.** All 1,073 verdicts are accounted for, including the named exception outside the table. The one-off list groups 425 texts, including 402 limits and five shortfalls, with 114 destination pages and six display-only omissions. No public record is duplicated.
6. **Green order.** Seven PRs can proceed independently of X418. The eighth has a separate replay against its immediate parent.
7. **Wording.** Both between-cell texts change with the rule.
8. **Rounding.** The plan explains raw caution counts and rounded reference counts.
9. **Density.** The census supplies line locations. X413 answer 7 clears the 117 point floors.

The lean checkout excludes raw draws. The candidate, final editorial transfer and Google replay could not be checked. X222 attribution remains provisional and the unverified X314 endpoint stays out.

## Execution

Network destinations were GitHub for the two repositories and the Python package index through uv. No library edits, commits or pushes.

| Command | Last result |
| --- | --- |
| date -u at start | Fri Jan  1 23:40:20 UTC 2027 |
| git clone --filter=blob:none --no-checkout, sparse-checkout and checkout --detach | library 4faa773c8, plans bba0bdbce |
| git fetch origin claude/project-thread-eyeqgy | review and answers read at def8b6c8 |
| uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project | wcwidth==0.9.4 |
| Python import check | pinned source tree |
| python grid.py before, twice, then cmp | identical, 1,152 keys |
| git fetch origin claude/project-thread-eyeqgy, twice on update | Both returned “couldn’t find remote ref”. The existing tracking ref at 5e07979ce contained updated finding 3, the X418 review and floorless.txt. I used those copies. |
| python census.py | 76 source, 157 unit, 15 study, six other direct files |
| python evidence.py | 253 studies, 496468 rows, 121 point keys, moved 0, 1072 + 1, 62.58 CPU seconds |
| git diff --check and git status --short | clean diff check, five row files, library clean |
| date -u at end | Fri Jan  1 23:57:25 UTC 2027 |

