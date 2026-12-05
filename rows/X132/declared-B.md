# X132 Part B: declaration of `inverse-weight-calibration-longitudinal`

Rev 1, 2026-12-05. Material: tmle `claude/project-thread-nzzhpp` at `d331d8cb1b`:
`tests/studies/inverse_weight_calibration_longitudinal.py` (module docstring holds the group
table), `inverse_weight_calibration_longitudinal_properties.py`,
`tests/canonical/inverse_weight_calibration_longitudinal/regenerate.py`,
`tests/unit/test_inverse_weight_calibration_longitudinal_design.py` (26 pass),
`_inverse_weight_longitudinal_laws.py` (LB5c added). Pilot inputs: P0-B (`p0b-reading.md`, tmle
`claude/x132-partb-p0` fea5083891) and four probes on their own streams (`probe-B/`).
`DECLARATION_PENDING` is still set: a declared run is refused until the study design review
clears it.

## 1. What changed since plan B 5.3

1. **A bug in the over-time balance bands, fixed in the code (b93b192e16).** The clustered path
   and calls above the work cap fell back to a normal reference and printed bands, p-values and
   findings from it. Nothing calibrates that reference for over-time rows (no theorem, no pilot
   measurement). Those rows now print the SMD and its null-form SE with no band, p-value or
   finding, with a note naming why (`_balance_time_bands.NORMAL_UNCALIBRATED`, form
   `_NORMAL_FORM = "descriptive"`). Docs (`validation-methods.md`, `assessment.md`) and tests
   updated. So plan 5.3's "band cell on the normal fallback path" becomes a **reading**: B-LBC
   patches the form to `"gated"` and records the rate the normal bands would have had, so the
   docs can state the measured rate behind the choice. It gates nothing.
2. **The tail cells (T-LB0, T-LB3) are one-sided ceilings at `1.5 alpha'`**, `alpha' = 0.05/23`.
   P0-B's gate (ii) also had a lower end at `0.4 alpha'`. At P0-B's own counts (T-LB3 always
   81/57,500, rate 0.0014 = 0.65 alpha'), the posterior of the rate puts real mass below
   `0.4 alpha'` resolution at any count we can afford: the two-sided pass probability tops out
   near 0.94 alone. A conservative member (rate below `alpha'`) is not a defect of a
   Bonferroni-gated test, so the ceiling is the claim. **The review should confirm this.**
3. **O-LBC (clustered oracle) is a gated size group.** Clustered fits take the chi-square
   reference with the within-cluster term (Part A's B2C path), which no exactness argument
   covers. Every member and the family-wise rate are gated at ceiling 0.075, as the other oracle
   groups. Pilot: 4,000 keys, family-wise 206 (0.052), members 0.040 to 0.053.
4. **IPSI detection is at `n = 4000`** (D-IPSI, LB1 tilted). At 2,000, probe 2 read 34 of 60
   (0.57); at 4,000, probes 4 and 5 read 229 of 260 (0.88).
5. **Exact cells.** The sizing reads a cell at `min(pilot rate, 0.05)` when its rate is at most
   0.05 by construction: per-node members on oracle scores (exact references; not LBC) and the
   band size cells B-LB0 and B-LB3 (Bonferroni over randomization bands, Part A's B2 treatment).
   Cumulative members and every family-wise cell use the posterior average.

## 2. Cells and gates

Gates are one-sided 99% Clopper-Pearson bounds (`beta_quantile`). A fit the reader cannot read
counts on the unfavourable side.

| cells | rule | bound |
| --- | --- | --- |
| S-LB0, S-LB3, S-LB5, S-LB6, S-LBC, S-IPSI: `__any` and each member | ceiling | 0.075 |
| T-LB0, T-LB3 `__always`, `__never` (learned family, 23) | ceiling | 1.5 x 0.05/23 |
| F-LB0`__any`, F-LB5c`__any`, F-IPSI`__any` (correct GLM) | ceiling | 0.05 |
| D-LB1`__per_node`, D-LB1-4000`__cumulative`, D-LB4`__cumulative`, D-LB5`__cumulative`, D-IPSI`__any` | floor | 0.80 |
| M-swap, M-post (seam controls on F-LB0) | floor | 0.80 |
| B-LB0, B-LB3 (band size) | ceiling | 0.075 |
| B-LB1 (confounding detection) | floor | 0.80 |
| readings: R-LB3s, F-LB0`__per_node`, M-swap`__unmutated`, D-LB1`__cumulative`, C-LB1/C-LB4 `__slope`, D-LB1-4000`__per_node`, D-LB4`__per_node`, U-LB4, D-LB5`__censoring`, F-LB5c`__competing`, D-IPSI`__tilt`, B-LBC`__normal` | none | |

F-LB5c is the competing member's size on a correct cross-fitted GLM (the engine takes no
declared competing factor, plan 5.1). Families: `inverse_weight` and `balance`, separate (Eric,
2026-12-04).

## 3. Sizing (Part A's rule)

Each gated cell's pass probability is averaged over the Jeffreys posterior of its pilot count;
the product over every gated cell must reach 0.95; counts are multiples of 400 (or 1,000), gated
groups at least 1,000. A greedy allocation by log-gain per CPU-second
(`probe-B/sizing.py`, inputs `probe-B/pilot.json` from `probe-B/pilot_counts.py`) reaches
**0.953**. The design test recomputes the product from `PILOT`.

| group | count | largest log-term | pilot behind it |
| --- | --- | --- | --- |
| O-LB0, O-LB3 | 3,600 each | -0.0003 | P0-B, 10,000 each |
| O-LB5 | 6,400 | -0.0029 | probe 4, 2,000 |
| O-LB6 | 4,000 | -0.0007 | P0-B, 2,000 |
| O-LBC | 8,000 | -0.0019 | probes 5-6, 4,000 |
| O-IPSI | 7,200 | -0.0013 | probes 4 and 6, 4,000 |
| O-LB3s | 1,000 | reading | |
| T-LB0 / T-LB3 | 34,000 / 30,000 | -0.0105 / -0.0131 | P0-B, 57,500 each |
| F-LB0 | 1,000 | -0.0003 | P0-B, 12/1,000 |
| D-LB1, D-LB1-4000, D-LB4, D-LB5 | 1,000 each | 0 | P0-B, 300 each |
| F-LB5c | 2,400 | -0.0055 | probe 4, 4/300 |
| F-IPSI | 1,000 | -0.0002 | probes 2 and 5, 3/460 |
| D-IPSI (n = 4000) | 2,000 | -0.0063 | probes 4-5, 229/260 |
| B-LB0 / B-LB3 | 2,000 / 1,000 | -0.0037 / -0.0010 | P0-B, 24/500, 18/500 |
| B-LB1 | 1,000 | -0.0001 | probe 2, 40/40 |
| B-LBC | 400 | reading | |

Primary phase: 1,000 oracle LTMLE fits of LB0, always against never, truth 1.6125 (a sanity
row; no verdict reads it).

## 4. Budget

112,600 property fits plus 1,000 primary fits. Timed on a 3-replicate smoke of every group
(`probe-B/smoke.py`, run while another probe held the CPUs, so about 1.5 times slow): 95 CPU-h,
so about 65 to 95. The balance groups are 46 of it (about 40 s a key: randomization redraws at
every node); the tail groups 28. Cloud, four runners, sharded by `--shard i/4` (each shard holds
a contiguous block of every group).

## 5. Probes (own streams, never read by the declared run)

| probe | stream | what | file |
| --- | --- | --- | --- |
| 2 | `x132-p0b2-probe` | seam controls (60), LB1 band detection (40), IPSI oracle, F-IPSI and LB1 IPSI at 2,000 (60 each) | `probe-B/probe2/` |
| 4 | `x132-p0b3-probe` | IPSI oracle (1,000), LB5 oracle (2,000), LB5c GLM (300), D-IPSI (60), unit weights LB4 (40) | `probe-B/probe4/` |
| 5 | `x132-p0b4-probe` | O-LBC (1,000), F-IPSI (400), D-IPSI (200), the declared `key_record` | `probe-B/probe5/` |
| 6 | `x132-p0b4-probe`, keys 1,000+ for O-LBC | O-LBC (3,000), O-IPSI (3,000), the declared `key_record` | `probe-B/probe6/` |

## 6. Questions for the study design review

1. The tail ceiling without its lower end (1.2).
2. Treating B-LB0 and B-LB3 as exact in the sizing (1.5).
3. Whether each control can show its failure: M-swap and M-post mutate the observed statistic
   only; U-LB4 and B-LBC are readings.
4. Whether F-LB5c at 2,400 and the competing member's reading answer plan 5.3's competing claim.
5. The descriptive normal form (1.1): whether any over-time call can still print a band it
   cannot back.
