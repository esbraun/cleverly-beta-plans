# X388 tests review — 82ad4d0a

## Findings

**High — The node 3 witness fails on unchanged code.** The two files gave 98 passes and 1 failure. In `test_longitudinal_projection_units.py:71`, the reference error rose from 1.38e-12 to only 4.76e-9 without refinement. Both versions fail the negative control requiring more than 1e-8. Fit seeds 1, 2 and 3 reproduced this. Shuffling rows with those seeds gave 2.22e-8, 4.75e-9 and 1.05e-8. At scale 1.25 in original order, both nodes missed the reference floor (1.89e-9 at node 3, 7.31e-9 at node 1). Use a separate floor for the negative control or a fixture with more margin.

**Lower — The blip reference comes from the same regression.** Independent weighted least squares on enumerated histories agreed within 3.34e-16 in original order. The effect target is analytic and node 1’s contrast is independently enumerated. Removing each call separately in memory left the helper intact and failed line 68 numerically for the effect (1.82e-12 to 7.76e-7) and node 1 (reference 8.21e-14 to 1.78e-8, contrast 7.21e-14 to 2.96e-8). Both pass intact. The effect passed all three shuffles at both scales.

## Curve bound

`test_blip_units[1-3]` peaked at 35.10 and missed by 3.10e-8 with correct code and each of the seven mutations. Node 1 skips the pre-node stage. Neither bound catches any there. The edit covers all six cases, whose largest clean error was 6.18e-8.

| T6 mutation | Largest node 3 recoding error | Error on detecting control | Multiple of 1e-6 |
|---|---:|---:|---:|
| Drop κ | 6.18e-8 | 49.53 | 4.95e7 |
| Reverse reference | 6.29e-8 | 1.553 | 1.55e6 |
| Lose off-risk term | 6.18e-8 | 0.2933 | 2.93e5 |
| Subpanel mass | 6.18e-8 | 1.869 | 1.87e6 |
| Transpose packed order | 6.18e-8 | 105.72 | 1.06e8 |
| Observed Gram | 3.21e-8 | 37.51 | 3.75e7 |
| Coded loadings | 2.17e8 | 2.17e8 | 2.17e14 |

Only coded loadings breach the recoding bound. The first six errors use Q’s independent node 2 derivative (clean 2.20e-13, unchanged tolerance 1e-10). Reversal and observed Gram also fail the coefficient check by 0.105 and 0.0316.

**Judgment.** The wider bound preserves mutation coverage, but I prefer a maximum error of `1e-8 × max(1, max(abs(reference curve)))`, which allows 3.7e-7 at 37 and stays tighter on smaller curves.

No unrelated numerical tolerance was within a factor of three. The closest was `test_longitudinal_units[competing]` at 2.92e-7 against 1e-6 (3.42×). No other threshold, seed or law changed.

**Unchecked.** I could not reproduce the other machine’s 1.11e-7 here. A half-scale blip trial stopped at rank admission, so I used 1.25 for the alternate unit.
