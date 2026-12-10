# D7 result: the ATT/ATC label floor (X151-F15)

Key `3b952a27cf_17bbd63c2b` (plans 3b952a27, cleverly-tmle 17bbd63c2b, scikit-learn 1.9.1).
Both shards complete: 124/124 units, 49,600 ATT/ATC fits, 0 errored, 0 without an interval,
error flag share 0.0000, provenance clean. Full output: [selection.txt](selection.txt).

**Valid. SELECTED F_att = 24.**

| F_att | verdict | rule 1' (per cell, 0.935) | rule 2' pooled bands (null 0.945, CP99 >= 0.92) |
| --- | --- | --- | --- |
| 20 | fail | mix6_noid ATT [F,2F) rejected (p 0.0002) | [F,2F) 8469/9040 = 0.9368, p 0.0005, rejected |
| 24 | pass | 0 of 27 rejected | [F,2F) 13726/14580 = 0.9414 (CP99 lo 0.9362); [2F,inf) 17158/18159 = 0.9449 |
| 28 | pass | 0 of 22 | [F,2F) 0.9415; [2F,inf) 0.9478 |
| 32 | pass | 0 of 25 | [F,2F) 0.9431; [2F,inf) 0.9485 |
| 40 | pass | 0 of 21 | [F,2F) 0.9446; [2F,inf) 0.9482 |

Monotone selection: 24 and every larger candidate pass, 20 fails. Controls: the raw interval at
24 fails (required); no in-sample flag; error share 0 (required at most 0.005). Supported share
of ATT/ATC fits at 24 is 0.827 (0.619 at the provisional 40). Rule 6' did not fire. The forecast
gave 24 a 0.13 chance of being selected.

**Rule 4' (filing, reporting only) at 24: 11 of 66 readings filed**, all in [F,2F) or whole-cell
readings of four families:

- SATT0.01_3 ATT: whole 0.9215, [F,2F) 0.9094, [2F,4F) 0.9316 (X151-F16, reported cell).
- SATT0.015_3 ATT: whole 0.9337, [F,2F) 0.9239.
- SATT0.02_4 ATT: whole 0.9344, [F,2F) 0.9354, [F,4F/3) 0.9303.
- mix6_noid ATT: whole 0.8792, [F,2F) 0.8792, [F,4F/3) 0.8846 (265 supported fits).

These extend X151-F15/F16 (steep-tail and mixture ATT just above the floor). Owner X151; they go to
Eric for acceptance with F15-F17. Reported cells: IS_S0.03_3 ATT 0.9451, iid_equal100 ATT 0.9631.

## After the run (declaration)

- cleverly-tmle: `ATT_ARM_FLOOR` = 24.0 with the D7 key in its comment, the arm-leverage pin and
  witnesses moved under 24, `inference.md` and roadmap F44 name the selection. Commit 48a5b8ae63,
  patches in [../registered/repin/](../registered/repin/). It targets 0.2.12: 0.2.11 keeps the provisional 40,
  because the 0.2.11 regeneration runs at 9029c60e and its records carry labels at 40.
- Next: re-pin the registered `sparse-arm-support` study at that commit, adding `ATT_ARM_FLOOR` to
  its pins and an ATT pooled reading at 0.945, then its Opus design review, then its runners.
