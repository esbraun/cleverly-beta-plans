# X132 Part B: declaration of `inverse-weight-calibration-longitudinal`

Rev 2.1, 2026-12-05 (rev 1 reviewed in `study-review-declared-B.md`, remediated in section 7;
rev 2 cleared by `study-review-declared-B-2.md`, "run as is"). Declared at tmle
`claude/project-thread-nzzhpp` `07893b522a`: `tests/studies/inverse_weight_calibration_longitudinal.py`
(module docstring holds the group table), `inverse_weight_calibration_longitudinal_properties.py`,
`tests/canonical/inverse_weight_calibration_longitudinal/regenerate.py`,
`tests/unit/test_inverse_weight_calibration_longitudinal_design.py` (27 pass),
`_inverse_weight_longitudinal_laws.py` (LB5c and LBC added). Pilot inputs: P0-B (`p0b-reading.md`,
tmle `claude/x132-partb-p0` fea5083891), five probes and one diagnosis on their own streams
(`probe-B/`). `DECLARATION_PENDING` is cleared. Runner brief: `brief-declared-B.md`.

## 1. What changed since plan B 5.3

1. **A bug in the over-time balance bands, fixed in the code (b93b192e16).** The clustered path
   and calls above the work cap fell back to a normal reference and printed bands, p-values and
   findings from it. Nothing calibrates that reference for over-time rows (no theorem, no pilot
   measurement). Those rows now print the SMD and its null-form SE with no band, p-value or
   finding, with a note naming why (`_balance_time_bands.NORMAL_UNCALIBRATED`, form
   `_NORMAL_FORM = "descriptive"`). Docs (`validation-methods.md`, `assessment.md`) and tests
   updated. So plan 5.3's "band cell on the normal fallback path" becomes a **reading**: B-LBC
   patches the form to `"gated"` and records the rate the normal bands would have had, so the
   docs can state the measured rate behind the choice. It gates nothing. On rev 2's LBC, probe 7
   read the gated normal bands finding on 133 of 400 fits (0.33). The docs cite this clustered
   rate only; the above-cap path is backed by the reasoning, not a measured rate (review finding
   7).
2. **The tail cells (T-LB0, T-LB3) are one-sided ceilings at `1.5 alpha'`**, `alpha' = 0.05/23`.
   P0-B's gate (ii) also had a lower end at `0.4 alpha'`. The validity claim of a Bonferroni-gated
   member is the ceiling; a lower end would gate closeness to nominal, which the method does not
   claim (P0-B read the redraw conservative at the learned family, 0.65 to 0.83 of `alpha'`).
   Power at this tail is what the lower end protected, and the cumulative detection floors
   (D-LB1-4000, D-LB4, D-LB5) already gate it at the learned family with the same redraw. (Rev 1
   said the two-sided gate was unreachable; the review showed it is a cost question, 0.956 at
   100,000 keys a group. The reason above replaces that one.) The docs cite each T cell's rate
   over `alpha'` with its 99% interval as the measured conservatism.
3. **O-LBC (clustered oracle) is a gated size group.** Clustered fits take the chi-square
   reference with the within-cluster term (Part A's B2C path), which no exactness argument
   covers. Every member and the family-wise rate are gated at ceiling 0.075, as the other oracle
   groups. **Rev 2:** LBC now puts a cluster intercept `b_c ~ N(0, 1)` in every node's treatment
   logit (rev 1 put the effect on `W`, which no mechanism reads, so the cross terms were zero),
   and the declared factor is the marginal given the unit's own treatments (Gauss-Hermite). R-LBC
   reads the member without its cross term, Part A's S3c, as a reading.
4. **IPSI detection is at `n = 4000`** (D-IPSI, LB1 tilted). At 2,000, probe 2 read 34 of 60
   (0.57); at 4,000, probes 4 and 5 read 229 of 260 (0.88).
5. **Exact cells.** A cell whose rate is at most 0.05 by construction is sized over its pilot's
   Jeffreys posterior **conditioned on the rate being at most 0.05** (rev 2; rev 1 read it at
   `min(pilot rate, 0.05)`, which credited a pilot point below the limit): per-node members on
   oracle scores (exact references; not LBC), and the band size cells B-LB0 and B-LB3 (Bonferroni
   over randomization bands, Part A's B2 treatment). Cumulative members and every family-wise
   cell use the unconditioned posterior.
6. **Competing members (rev 2).** O-LB5c reads every member on the law's own competing factor
   (the study patches `_Scores.competing`, the one place the members read it), so each competing
   member is exact and gated at 0.075. The learned F-LB5c fits a competing learner in `L_t` and
   `A_t` (`laws.CurrentTerms`): with the full-history GLM the out-of-fold score was overfitted
   (30 to 60 events a fit) and node 3's member read 0.105; on the true score it reads 0.055, so
   the member is sound (section 7).
7. **The bands on learned fits (rev 2).** B-F-LB0 gates the bands' false-alarm rate on correct
   cross-fitted GLM fits of LB0 at 0.075, Part A's B2L.

## 2. Cells and gates

Gates are one-sided 99% Clopper-Pearson bounds (`beta_quantile`). A fit the reader cannot read
counts on the unfavourable side of a gate; a reading counts only readable hits.

| cells | rule | bound |
| --- | --- | --- |
| S-LB0, S-LB3, S-LB5, S-LB6, S-LBC, S-LB5c, S-IPSI: `__any` and each member | ceiling | 0.075 |
| T-LB0, T-LB3 `__always`, `__never` (learned family, 23) | ceiling | 1.5 x 0.05/23 |
| F-LB0`__any`, F-LB5c`__any`, F-IPSI`__any` (correct GLM) | ceiling | 0.05 |
| D-LB1`__per_node`, D-LB1-4000`__cumulative`, D-LB4`__cumulative`, D-LB5`__cumulative`, D-IPSI`__any` | floor | 0.80 |
| M-swap, M-post (seam controls on F-LB0) | floor | 0.80 |
| B-LB0, B-LB3 (band size, oracle), B-F-LB0 (band size, learned) | ceiling | 0.075 |
| B-LB1 (confounding detection) | floor | 0.80 |
| readings: R-LB3s, F-LB0`__per_node`, M-swap`__unmutated`, D-LB1`__cumulative`, C-LB1/C-LB4 `__slope`, D-LB1-4000`__per_node`, D-LB4`__per_node`, U-LB4, D-LB5`__censoring`, F-LB5c`__competing` and each competing member at 0.05, D-IPSI`__tilt`, B-LBC`__normal`, R-LBC`__nocross` | none | |

S-LB5c is the competing members' size on the true factor; F-LB5c the false-alarm rate of a
correct learned fit, with each competing member printed at 0.05. D-IPSI's detection is carried
by the cumulative members (probe 5: tilt 82/200, cumulative 154/200), so the docs credit the IPSI
fit's family, not the tilt member. Families: `inverse_weight` and `balance`, separate (Eric,
2026-12-04).

## 3. Sizing (Part A's rule)

Each gated cell's pass probability is averaged over the Jeffreys posterior of its pilot count
(theory-exact cells over that posterior conditioned on a rate at most 0.05, 1.5); the product
over every gated cell must reach 0.95; counts are multiples of 400 (or 1,000), gated groups at
least 1,000. A greedy allocation by log-gain per measured CPU-second (`probe-B/sizing.py`,
inputs `probe-B/pilot.json` from `probe-B/pilot_counts.py`) reaches **0.9506** (rev 1: 0.953
under the old exact-cell rule); rev 2.1 raises B-LB0 and B-LB3 to 2,000 each (repeat review
finding 2), **0.9626**. The design test recomputes the product from `PILOT`.

| group | count | log-term | pilot behind it |
| --- | --- | --- | --- |
| O-LB0, O-LB3 | 3,600 each | -0.0001 | P0-B, 10,000 each |
| O-LB5 | 7,200 | -0.0021 | probe 4, 2,000 |
| O-LB6 | 3,600 | -0.0011 | P0-B, 2,000 |
| O-LBC | 14,400 | -0.0004 | probe 7, 4,000 (family-wise 171, members 0.044 to 0.055) |
| O-LB5c | 3,600 | -0.0010 | probe 7, 2,000 (competing members 0.048 to 0.054) |
| O-IPSI | 7,200 | -0.0013 | probes 4 and 6, 4,000 |
| O-LB3s | 1,000 | reading | |
| T-LB0 / T-LB3 | 34,000 / 30,000 | -0.0105 / -0.0131 | P0-B, 57,500 each |
| F-LB0 | 1,000 | -0.0003 | P0-B, 12/1,000 |
| D-LB1, D-LB1-4000, D-LB4, D-LB5 | 1,000 each | 0 | P0-B, 300 each |
| F-LB5c | 1,000 | -0.0009 | probe 7, 3/400 |
| F-IPSI | 1,000 | -0.0002 | probes 2 and 5, 3/460 |
| D-IPSI (n = 4000) | 2,400 | -0.0049 | probes 4-5, 229/260 |
| B-LB0 / B-LB3 | 2,000 / 2,000 (rev 2: 1,600 / 1,200) | -0.0014 / -0.0004 | P0-B, 24/500, 18/500 |
| B-F-LB0 | 1,000 | -0.0001 | probe 7, 6/400 |
| B-LB1 | 1,000 | -0.0001 | probe 2, 40/40 |
| B-LBC | 400 | reading | |

Primary phase: 1,000 oracle LTMLE fits of LB0, always against never, truth 1.6125 (a sanity
row; no verdict reads it).

## 4. Budget

124,000 property fits plus 1,000 primary fits (rev 2.1). Per-key times from the smoke (`probe-B/smoke.py`,
run under contention, so about 1.5 times slow) give 120 CPU-h, so about 80 to 120. The balance
groups are 67 of it (about 40 s a key: randomization redraws at every node); the tail groups 28.
Cloud, six runners, sharded by `--shard i/6` (each shard holds a contiguous block of every
group).

## 5. Probes (own streams, never read by the declared run)

| probe | stream | what | file |
| --- | --- | --- | --- |
| 2 | `x132-p0b2-probe` | seam controls (60), LB1 band detection (40), IPSI oracle, F-IPSI and LB1 IPSI at 2,000 (60 each) | `probe-B/probe2/` |
| 4 | `x132-p0b3-probe` | IPSI oracle (1,000), LB5 oracle (2,000), LB5c GLM (300), D-IPSI (60), unit weights LB4 (40) | `probe-B/probe4/` |
| 5 | `x132-p0b4-probe` | O-LBC on rev 1's law (1,000), F-IPSI (400), D-IPSI (200), the declared `key_record` | `probe-B/probe5/` |
| 6 | `x132-p0b4-probe`, keys 1,000+ for O-LBC | O-LBC on rev 1's law (3,000), O-IPSI (3,000) | `probe-B/probe6/` |
| 7 | `x132-p0b5-probe` | rev 2: O-LBC (4,000), B-LBC (400), F-LB5c (400), O-LB5c (2,000), B-F-LB0 (400) | `probe-B/probe7/` |
| diag | `x132-diag-competing` | the competing members on the learned and the true factor, 599 F-LB5c fits (rev 1 learner) | `probe-B/diag/` |

Probes 2 and 4 used one redraw and fold seed on every key (review finding 9); with at least
2,000 redraws a member the shared uniforms move the critical values negligibly. The declared run
seeds per key. Probe 5 and 6's O-LBC counts are superseded by probe 7 (the law changed).

## 6. Questions for the study design review

1. The tail ceiling without its lower end (1.2).
2. Treating B-LB0 and B-LB3 as exact in the sizing (1.5).
3. Whether each control can show its failure: M-swap and M-post mutate the observed statistic
   only; U-LB4 and B-LBC are readings.
4. Whether F-LB5c at 2,400 and the competing member's reading answer plan 5.3's competing claim.
5. The descriptive normal form (1.1): whether any over-time call can still print a band it
   cannot back.

## 7. Remediation of study review B (`study-review-declared-B.md`, fix, then run)

Code at tmle `c55a878680` (fixes 18eb283718, sizing c55a878680). Design test 27 pass.

| finding | fix |
| --- | --- |
| 1 Major: LBC had no within-cluster dependence | Cluster intercept `b_c ~ N(0, 1)` in every treatment logit (`laws.simulate_clustered`); declared factor the marginal given the unit's own treatments by Gauss-Hermite (40 nodes); design test checks it calibrated within each history of earlier treatments (cluster-robust z within 4 on 400,000 units) and the cross terms present (1.29 of the diagonal at node 1). R-LBC (reading): the member with the cross term dropped (each row its own cluster, same chi-square) read 391/4,000 (0.098) against 0.050 with it. B-LBC re-read on the new law: 133/400. |
| 2 Major: F-LB5c did not measure the competing members' size | Diagnosed first (`probe-B/diag/`): on the true competing factor the members read 28, 33, 33 of 599 (0.047 to 0.055), on the full-history learner 24, 46, 63; so no member defect. O-LB5c gates each competing member on the true factor (exact); F-LB5c fits `laws.CurrentTerms` (`L_t`, `A_t`) and prints each competing member at 0.05: 14, 17, 9 of 400. One of 600 diag fits failed at outcome-GLM separation; a failed fit counts against the ceiling. |
| 3 Major: exact cells read at the pilot point below the limit | Conditioned posterior (`conditioned_pass_probability`), reproducing the review's 0.983 and 0.9997 for B-LB3; re-sized with B-LB3 at 1,200 and B-LB0 at 1,600. |
| 4 Major: no band false-alarm cell on learned fits | B-F-LB0, ceiling 0.075; probe 7 6/400. |
| 5 Minor: tail reason | Rewritten (1.2, `TAIL_CEILING` comment). |
| 6 Minor: D-IPSI credited to the tilt member | 2 states it; docs word it as the IPSI family's detection. |
| 7 Minor: normal-form rate on the clustered path only | Docs cite the clustered rate only (1.1). |
| 8 Nit: readings counted unreadable fits as hits | Readings count readable hits only (`counts`, design test). |
| 9 Nit: shared probe seeds | Noted in 5. |
| 10 Nit: B-LBC seed | Passes `balance_seed`. |

## 8. Repeat review (`study-review-declared-B-2.md`, run as is)

Minor and nit findings, applied at `07893b522a`: B-LB0 and B-LB3 to 2,000 (finding 2); the group
table says S-LB5c's family-wise cell is read at the fit's family, 29, slopes included (finding 1,
the docs say it too); `gates.csv` records each cell's readable count (finding 5); the diagnosis
stream joins `PROBE_STREAMS` (finding 7); this header (finding 6). Finding 3 (S-LB5c
treatment[3]'s high pilot count) is a note for the reading; findings 4 and 8 need no change.

