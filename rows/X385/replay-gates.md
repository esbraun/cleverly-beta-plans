# Replay gates at 3447345d

The registry has 248 studies. Leave out the three floor studies. Of the other 245, 76 have reachable gates. The 169 `scope` rows in [the table](replay_gates.csv) explain the exclusions. All committed row sets were present. No fits ran.

| Gate cells | Closed | Could turn | Need a mask fit |
| --- | ---: | ---: | ---: |
| A, fixed values | 508 | 0 | 416 |
| B, other or uncertain | 880 | 0 | 843 |
| Total | 1,388 | 0 | 1,259 |

A cell is one performance, paired, parity or property verdict. The table lists 476 reports separately. Of these, 193 are closed and 283 await fits. Closed means the verdict holds, even where it was already false. Fourteen gates failed at baseline. Two are closed and twelve await fits.

## Checks on committed rows

Of 880 known B gates, 870 had no flags. All ten others passed both with misses and with omissions.

- `default-simultaneous-bands` had two survival flags and one competing risk flag in 2,400 draws each. Both bands started at 2,264 hits. They kept 2,262 and 2,263. Both pointwise controls held.
- In `hazard-time-varying-multinode`, draws 348 and 505 at size 1,000 flagged. Among followers treated at visit two, all 49 and 54 outcomes at visit three were zero. The reader checks the whole fit. Both controls and all four slopes held. The table gives coverage and slopes in original, miss and omit order.
- Two diagnostic rows of `long-horizon-sdr` had 14 and 4 flags in 2,000 draws each. Neither has a threshold.

The hand count for `deterministic-regimes` gave two performance, two paired and 17 property gates. A separate check split followers by arm on all 16,000 draws. None flagged. For `longitudinal-repeated-sdr`, 31 of 1,000 correction draws flagged across visits. The uncorrected control at `tests/studies/sdr_repeated_properties.py:731` reads 21 at visit three.

For an incomplete simultaneous band apply all four conditions.

1. Require the gate to hold both counting incomplete bands as misses and omitting those draws. Stop and report a pass in only one reading.
2. Count a miss only in the band's row. Read retained plug-in intervals for the pointwise control. Require identical control rows on both sides. Stop if any control, including identity scale or normal reference, would gain a miss.
3. Require the missing names to equal exactly the declared members with status `constant_node_plugin`. Raise on any other difference. Count a band unbuilt because too few members remain as a miss under the same check.
4. Report without a verdict the count of incomplete bands, coverage among complete bands and the fraction of incomplete bands covering their remaining members. Use the whole family's critical value from retained curves in the row.

## Open work and price

After both merges, compare declarations and readers. The 43 studies awaiting masks need learned rules, tilts, loadings or stacked scores. The estimate reserves 400 draws per stream, including A streams whose mask needs a fit. Use the one-sided 99% upper limit for sampled masks. The table charges each stream once in `fits`. Each known A pair costs two fits in `pair_fits`.

- Gates need 122,800 screen fits and 952 paired fits. At 0.1 to 1.1 CPU-seconds per draw this costs 3.44 to 37.81 CPU-hours.
- Including reports gives 142,800 screen fits and 1,212 paired fits, or 4.00 to 44.00 CPU-hours. Pairs found by sampling are additional. The screen and pairs must stop at 160 CPU-hours.
- No full fit is indicated yet. Price and report any such fit separately before a decision.

Run [replay_gates.py](replay_gates.py) with `all` to rebuild from the frozen registry. It saves the table after each study. The adapters use the declared scenarios, shared plans and property cells. Recheck them if the registry changes.

The reviewer checked one gate per class and traced the studies left out ([checks](evidence-review/gates/README.md)). `adaptive-iptw-pairing` does fit known rules, but none of its draws flags, so it stays out.
