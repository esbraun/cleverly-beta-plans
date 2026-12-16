# X143 part 3 evidence

Gate of `plan-part3.md` rev 4 section 5, run 2026-12-15 18:33-18:43Z on a 4-core cloud session,
nothing else running: `gate3.sh` (probe `p3_gate.py`, sha256 in `gate3.out`), main `5535a74b`
against the head `d66d2c42`, both pinned clean detached checkouts, interleaved, five repeats.
A table copy is n x (table rows / contrasts) x 8 bytes.

| cell (n = 100k) | commit | median s | median peak above pre-call | copies (psutil) | copies (`VmHWM`) | digest |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| p = 300, two arms | main | 16.69 | 2,626 MB | 3.04 | 3.04 | `53f37e51...` |
| p = 300, two arms | head | 10.87 | 914 MB | 1.06 | 1.06 | same in 10 of 10 |
| p = 300, three arms | main | 40.02 | 2,628 MB | 3.04 | 3.04 | `b04fa341...` |
| p = 300, three arms | head | 28.14 | 925 MB | 1.07 | 1.07 | same in 10 of 10 |
| p = 100, two arms | main | 5.74 | 893 MB | 3.06 | 3.06 | `6bd23701...` |
| p = 100, two arms | head | 3.89 | 320 MB | 1.10 | 1.10 | same in 10 of 10 |

**Pass.** Both p = 300 cells hold at most 1.25 copies (1.06 and 1.07), the two readings agree
within 0.01 copies, the head's median time is below main's (by 35% and 30%), and every digest
matches between the commits. The p = 100 cell (the audit's 100k x 100 reference cell) extrapolates to 3.2 GB at 1M x 100 (10 x 320 MB),
under 8 GB; main's reads 8.9 GB. Not judged: 1M x 300 at the head is about 9.1 GB.

Other files: `gemv.py` (rev 1, column-blocked products are not bitwise), `plugin300.py`/`.out`
(C2 on main, for part 4), `review3/` (review 3's probes: `oracle3.py` 45 cells, `gm3.py`,
`refills3.py`, `mem.py`).
