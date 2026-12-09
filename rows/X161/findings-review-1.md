# X161 findings review 1

Reviewer: a fresh subagent on the review model (plan section 5, step 5), 2026-12-09, at
cleverly-tmle `7f92b9e2`, on a loaded machine (wall times loaded; memory figures are not).
The subagent could not write files, so the row thread saved this record from its report.

## Verdicts

| finding | verdict | severity, class | required edits |
| --- | --- | --- | --- |
| X161-F1 | confirmed, not a duplicate (X150-F8 is the `n_jobs` memmap cause; no finding cites `_design_rows`/`_rule_key`) | major, memory | R1, R2, R3 |
| X161-F2 | confirmed; a third stale sentence of the same kind | minor, docs | R4 |
| X161-F3 | confirmed (close to a nit: the scale is what is wrong) | minor, docs | none |
| X161-F4 | confirmed | minor, refusal | none |

F1 rerun: plug-in 2.519 GB (2.95 designs) against ATE 0.808 GB (0.95) above the baseline at 300k,
a gap of exactly 2.00 designs. Ablation (row source passed through, rows built inside each predict)
drops R0 from 3.13 to 1.13-1.23 designs with every estimate identical. Three-arm R0: 4.15 against
1.15 designs.

## Required items and their remediation

| item | remediation |
| --- | --- |
| R1: quote the two-point extrapolation and the narrow two-arm margin | done in F1 (8.2 to 8.4 GB; 3% to 6% over) |
| R2: remove the per-arm path sentence | done in F1 (the per-arm path adds no copy without an intermediate) |
| R3: arm and level multiplier, three-arm cell, in-sample fit, X150 as hot-file owner, regression test scope | done in F1 |
| R4: the stale `OptimalRuleValue` compositions sentence | added to F2 as item 3 (`probes/p12_comparators.py`) |
| G1: `FrozenLearnedRule` replay unprobed; a reordered frame replays silently, `supported` | probed (`probes/p11_frozen.py`) and filed as blocker X161-F5 |
| G2: T58 stochastic, combined and natural-course refusals unprobed | pass (`probes/p12_comparators.py`): labels T58.stochastic/natural_course/combined under both reports; the combined fit's columns equal the single-comparator fit exactly; `ey_natural_course` equals mean(Y); an intermediate beside a natural course and two natural courses refuse |
| G3: T57 optimal compositions not recorded | recorded in promises (P29) and coverage C5 |
| G4: smoke, fuzzer and R1 pending | tracked in coverage; read before the audit phase closes |
| G5(a): size F1 with an intermediate | `probes/p13_mem.py`: a study fit at one level holds the same extra designs as without (4.46 against 4.41, against 2.34 for the ATE on that probe's scale); an engine fit evaluates both levels |
| G9: sensitivity and refutation promises on the learned-rules page | added to promises (P30) with their owning rows |

Optional items G5(b)(c), G6, G7, G8, G10, G11 are noted in coverage where run, or left to the
owning rows.
