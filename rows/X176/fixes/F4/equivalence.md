# X176-F4 equivalence sweep (one-off)

Probe `equivalence.py` in this folder, run on cleverly-tmle `claude/x176-f4-tipping-speed`
(3a15ad34) on 2026-12-07, against the test-local copy of the `4e57880a` dense search in
`tests/unit/test_tipping_search.py`. 30 seeded laws (binary outcome, n = 1,000, GLMs, missingness
15 to 40%), four calls each; raw records in `equivalence.json`.

| call | laws | agree (within 2e-4, or both `None`) | dense s (sum) | new s (sum) |
| --- | --- | --- | --- | --- |
| `ate`, shared tilt | 30 | 30 | 86.4 | 3.8 |
| `rr`, opposing direction `{1: -1, 0: 1}` | 30 | 30 | 66.9 | 4.4 |
| `ate`, mixed magnitudes, null at the curve's mid-range (nonmonotone) | 30 | 30 | 85.9 | 3.7 |
| `ate`, `use_ci=True`, opposing direction | 30 | 30 | 67.5 | 5.6 |

120 of 120 agree; 30 are `None` on both. The largest difference between two crossings is 3.9e-5
(both `brentq` with `xtol = 1e-4`, on different brackets). Total time 306.6 s dense against 17.4 s.
