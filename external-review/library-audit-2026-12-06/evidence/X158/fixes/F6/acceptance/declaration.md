# X158-F6 acceptance study: declaration

Declared 2026-12-10, before any declared run. Plan: `../plan.md` Rev 5 (Rev 4 plus the review changes in its "Rev 5 changes"), "Acceptance study" and
"Floor reading". This study decides the provisional node-Kish floor 60 for the fixed dose-curve
TMLE (part A, weighted fluctuation with the curve SE from the initial-`Q` residual; part B, the
node-Kish `supported` label at floor 60).

## What runs

- **Code:** cleverly-tmle pinned run branch `claude/x158-f6-run` at `dd485959` (`law.PINNED_COMMIT`); the
  same commit is on `claude/project-thread-gkxxdp`, which moves on.
  The driver records the commit, the dirty state and the module hashes in each chunk's provenance.
- **Files:** `law.py` (laws, learners, cells, seeds), `truths.py` (true curve values, population
  node Kish, true densities), `driver.py` (fits, records, validity checks, smoke), `read.py`
  (every rule below), `test_read_rules.py` (unit checks of the band merge and clustered MCSE).
- **Estimator:** `DoseResponseTMLE` with the cell's curve (`law.Cell.curve`), fluctuation and
  strata, the library's default density bins, and the cell's learners (below).

## Cells

R = 6,000 replicates per cell, replicate `r` at seed `first_seed + r`. Cells that share a first
seed draw the same data (alarm law, n = 2,000, b = 0.6), so their comparisons are paired.

| cell | law | n | first seed | support | doses | bandwidths | Q | density | role |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| alarm-a-1000 | alarm b 0.6 | 1,000 | 300,000 | [0.5, 4.5] | 2.5, 3.27, 3.5, 3.59, 3.68, 4.0, 4.25 | 0.8, 1.2 | oracle | near-oracle | small n |
| alarm-a-2000 | alarm b 0.6 | 2,000 | 310,000 | [0.5, 4.5] | 2.5, 3.5, 3.71, 3.80, 3.88, 4.0, 4.25 | 0.8, 1.2 | oracle | near-oracle | A1's G1 cell; C-interior |
| alarm-a-lin | alarm b 0.6 | 2,000 | 310,000 | [0.5, 4.5] | as alarm-a-2000 | 0.8, 1.2 | oracle | near-oracle | linear fluctuation |
| alarm-mis-2000 | alarm b 0.6 | 2,000 | 310,000 | [0.5, 4.5] | as alarm-a-2000 | 0.8, 1.2 | misspecified (logit in A, W1) | near-oracle | targeting does real work |
| alarm-a-4000 | alarm b 0.6 | 4,000 | 320,000 | [0.5, 4.5] | 2.5, 3.5, 3.77, 3.90, 4.0, 4.05, 4.25 | 0.8, 1.2 | oracle | near-oracle | larger n |
| alarm-b | alarm b 0.6 | 2,000 | 310,000 | [0.5, 4.5] | 2.5, 3.5, 3.60, 3.72, 3.82, 4.0, 4.25 | 0.8, 1.2 | oracle | learned (registered study's hazard learner) | fitted density |
| twin | alarm b 0.6 | 2,000 | 310,000 | [0.5, 5.5] | 2.5, 3.5, 3.72, 3.83, 3.91, 4.0, 4.25 | 0.8, 1.2 | oracle | near-oracle | wider support; A1's worst [45, 120) law |
| contrast | registered law | 2,000 | 330,000 | [0, 5] | 0.1, 0.18, 0.25, 0.5, 4.5, 4.75, 4.82, 4.9 | 0.4, 0.5, 1.0 | oracle | near-oracle | light-tailed law |
| dial | alarm b 0.45 | 900 | 340,000 | [0.5, 4.5] | 2.5, 3.5, 3.65, 3.78, 3.87, 4.0, 4.25 | 0.8, 1.2 | oracle | near-oracle | finite fifth moment |
| strata | registered law with V | 4,000 | 350,000 | [0, 5] | 0.05, 0.15, 0.25, 0.4, 2.5, 4.6, 4.75, 4.85, 4.95 | 0.5, 1.0 | oracle | near-oracle | `strata=["V"]`, per-stratum curves |

Smoke: seeds 360,000 and 360,001 on every cell, and 360,010 to 360,019 for the dial's
b = 0.6 oracle-density control. Confirmation block (run only if 60 does not pass, below): each
cell's seeds plus 70,000 (370,000 to 425,999). The four ranges are disjoint, and none meets A1's
seeds or pilot 1 and 2's.

**Doses.** A1's doses plus doses chosen from the population node Kish (`truths.kish_table`) so
that each node-Kish band from 45 to 200 holds at least one pair at the cell's n (design review:
3.27 on alarm-a-1000 and 3.77 on alarm-a-4000 put both bandwidths in [120, 200), population node
Kish 144 / 157 and 167 / 131, inside the band after the 5 to 10% upward spread of a fit's node
Kish). Pairs per band by population node Kish:

| cell | pairs | [30, 45) | [45, 60) | [60, 80) | [80, 120) | [120, 200) | 200+ | under 30 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| alarm-a-1000 | 14 | 1 | 1 | 2 | 2 | 2 | 2 | 4 |
| alarm-a-2000, -lin, -mis | 14 | 2 | 2 | 1 | 2 | 2 | 2 | 3 |
| alarm-a-4000 | 14 | 0 | 3 | 1 | 2 | 2 | 4 | 2 |
| alarm-b | 14 | 1 | 1 | 2 | 2 | 3 | 2 | 3 |
| twin | 14 | 3 | 2 | 1 | 2 | 2 | 2 | 2 |
| contrast | 24 | 4 | 4 | 6 | 6 | 4 | 0 | 0 |
| dial | 14 | 1 | 2 | 2 | 2 | 2 | 2 | 3 |
| strata (both strata) | 36 | 2 | 8 | 4 | 6 | 8 | 6 | 2 |

A fit's node Kish varies around the population value, so a pair's fits spread over neighbouring
bands; the band rule keys each fit by its own node Kish, never by the pair.

**Learners.** The alarm law and its oracle `Q` and near-oracle hazard are A1's
(`external-review/library-audit-2026-12-06/evidence/X158/studies/a1/law.py`). The contrast law is the registered
`tests/studies/dose_response_law.py`. The near-oracle hazards return the true bin hazard on the
fit's own bin edges. They declare `bin_design = "index"` (`cleverly.learners.density.INDEX_ONLY`),
so the library's pooled hazard design is `[covariates, bin index]` and the hazard reads the bin
from the last column. At `dd485959` the default design also carries drop-first bin indicators
after the index, so A1's hardcoded column no longer carries over; `law._bin` refuses a design
whose last column is not integer-valued. The index-only design changes what the learner sees,
not the library's density: the density check (below) gates that the fitted density matches the
truth.

## Per-fit records and study validity (a failure stops the run)

Per fit: seed, n, wall time, library time, quadrature nodes (all and used), the oracle-`Q`
difference, and on near-oracle cells the density statistic and the worst weighted node's. Per pair (and stratum): truth `T`,
`psi`, `se`, the interval `lo, hi`, the label and inference, node Kish, sample Kish,
`below_floor`, the population node Kish, the one-step and its SE, the C-interior controls (one-step
without the residual, residual sign flipped), the fluctuation `eps` (library and independent), the
validity and independent-check differences, and
on near-oracle cells the one-step with the true density. A refused fit records its error and
counts as a refusal.

1. **Validity.** `target_pair` on the captured outcome regression, density, rule and stratum
   mask reproduces the library's estimate to 1e-10; the node Kish rebuilt from the captured
   density reproduces `PairSupport.kish` to a relative 1e-9; on oracle-`Q` cells the captured
   regression equals the closed form to 1e-9. The smoke's mutation control (density read one
   bin off) must break the check on every cell.
   **Independent reimplementation** (design review finding 5; `target_pair` is library code and
   cannot see a wrong fix). `driver.independent_target` writes the weighted TMLE from the plan's
   formulas with no library code: epsilon solves `sum omega (w/g)(y - Q_eps) = 0` by bracketing
   and bisection (`brentq`; closed form if linear), the plug-in is `P_n omega int w Q_eps`, the
   curve `omega (H (y - Q0) - c + int w Q_eps - psi)` with `c` the weighted mean residual at the
   clipped initial regression, the SE `sqrt(var(IC, ddof = 1) / n)` times the outcome range. It
   must reproduce the library's estimate to 1e-5 absolute and its SE to a relative 1e-7 (the
   library's Newton steps stop at a mean score of max(1e-10, 1e-6 x score SE), so psi differs by
   up to 2.3e-7 at node Kish 4.5 in the re-check; the smallest control moves are 2.2e-5 on psi
   and 1.6e-6 relative on the SE, so both controls still break),
   on every pair of every fit. Smoke controls, each of which must break its check on every pair:
   the score without `1/g` (psi), the curve's residual at the targeted regression (SE), the node
   Kish without `w(a_k)`, and on the strata cell the node Kish with n in place of the stratum's
   rows.
2. **Interval identity.** `lo, hi = psi -+ z se` on every pair to 1e-9 (read.py). A pair with a
   missing or non-finite interval counts as a miss in every coverage reading (neither a lower nor
   an upper miss).
3. **Oracle density check.** On near-oracle cells the median over fits of the per-fit statistic
   (A1: weighted median of `|g_hat / g - 1|`) is below 10%, and so is the median of the worst
   weighted node (design review finding 8: at each used node carrying at least 1% of the clever
   weight, the weighted median over rows of `|g_hat / g - 1|`; the tail nodes the pooled median
   can hide, as on twin). The driver reads both every 20 fits. The smoke's dial control at
   b = 0.6 must fail the pooled statistic.
4. **C-interior.** alarm-a-2000, pair (0.8, 2.5): TMLE coverage at least 0.93, one-step minus
   TMLE coverage within 0.02, per-draw median `|psi - os| / os_se` below 0.1; the two one-step
   mutations must give at least 0.1.

## Rules (read.py; inconclusive is not acceptance)

Coverage is the fixed TMLE's own interval: `lo <= T <= hi`, a missing interval a miss. A miss
is "below" when `hi < T` and "above" when `lo > T`; both rates are reported for every pair and
band.

alarm-a-lin is read only (design review finding 4): its label is never `supported` (the linear
fluctuation is not a registered supported configuration), so it sits outside G1, the band rule
and the floor decision; its pairs, bands and paired difference against alarm-a-2000 are reported.

**G1 screen per pair** (design review finding 1; every pair and stratum of every other cell).
Coverage among `supported` fits, whatever share of the fits they are. A pair is a **finding**
when coverage + 2 MCSE is below 0.92; coverage at or above 0.93 is at target; the zone between
is reported and does not block. Refusals above 1% make the cell's pairs inconclusive. G1 is a
screen for a clear shortfall at one pair; acceptance rests on the band rule. (Rev 4 asked for at
least 0.93 at every pair with 3,000 selected fits: across the 35 to 38 pairs near node Kish 60 to
130, where the plan expects 0.92 to 0.93, that rule almost cannot pass, and its share threshold
of 0.5 sat near several pairs' shares.)

**Band rule at F = 60** (design review finding 2). Per cell, every fit's pair records (all
labels) are keyed by their own node Kish into bands [60, 80), [80, 120), [120, 200), 200+. A band
with under 900 records merges with the band above (the top band with the band below); merging
never crosses F. Coverage per band is pooled over the cell's pairs and its MCSE is
replicate-clustered (A1's formula, `sqrt(sum (c_r - p m_r)^2 R / (R - 1)) / sum m_r`). Two
clauses, both required:

- **Per band.** With B the number of bands read over all cells, a band fails when
  `est + z_B MCSE < 0.93`, `z_B` the one-sided normal quantile at 0.05 / B (Bonferroni), so a
  true 0.93 in every band fails this clause with probability at most 0.05. A band with MCSE above
  0.01, a cell with refusals above 1%, or a cell with no fits at or above F (design review
  finding 7) is inconclusive and blocks.
- **Pooled.** Every fit with node Kish in [F, 2F) over all read cells (re-check finding 4: the
  bands from 2F up cover well and would hide a shortfall just above the floor), with its MCSE clustered by seed (the
  cells that share seeds are paired, so a seed is one cluster), fails when `est + MCSE < 0.93`.

[30, 45) and [45, 60) are readings only, as are the supported-only bands.

**Acceptance** needs validity, the density checks and C-interior to pass, no G1 finding, and the
floor accepted (60) or confirmed (below).

**If 60 does not pass.** The band rule is read at F = 80, then 120, on this study's data; the
smallest that passes is the candidate. The confirmation block (every cell, `driver.py --confirm`,
same R) is then run and the band rule at the candidate must pass on it alone. If no F up to 120
passes, or the candidate fails confirmation, the row goes back to the plan. The confirmation block
needs a new runner brief; it does not start without this thread's reading.

**Readings** (no verdict): per pair, coverage over all fits and over supported fits, one-sided
misses, one-step coverage, one-step coverage with the true density, median node Kish and the
population node Kish; unmerged bands from 30 over all and supported fits; paired coverage
differences of alarm-a-lin and alarm-mis-2000 against alarm-a-2000.

## Size and power

- **G1 screen.** At m supported fits the screen flags a pair when coverage is below
  `0.92 - 2 sqrt(0.92 x 0.08 / m)`: 0.910 at m = 3,000, 0.903 at m = 1,000. A pair whose true
  coverage is 0.93 is flagged with probability under 0.001 at m = 1,000 (about 0.07 over the
  about 170 pairs read); a pair at true 0.90 is flagged with probability about 0.97 at m = 3,000.
- **Per band.** Each band at or above 60 holds at least one pair by population node Kish, so
  about 6,000 records before spread; the MCSE at 0.93 is about 0.0033 for one pair and smaller
  when pairs pool (larger when a replicate's pairs move together, which the clustered MCSE
  reports). 900 records give an MCSE of 0.0085, so a band that survives the merge stays under
  the 0.01 block. With about 30 bands read at F = 60, `z_B` is about 2.9.
- **Joint pass probability** (bands treated as independent, typical MCSE 0.004, pooled MCSE
  about 0.0015). True coverage 0.93 in every band: per-band clause at least 0.95, pooled 0.84,
  joint about 0.80. True 0.935 everywhere: per-band about 1.00, pooled about 1.00. A uniform
  shortfall to 0.925 fails with probability about 0.99; one band at 0.90 with MCSE 0.004 fails
  the per-band clause with probability about 1.0 (threshold 0.918). These figures are the
  re-check's; the earlier draft's were conservative.

## Smoke (passed, 139 s, `smoke/`; re-run after the re-check fixes, same numbers)

`python driver.py --smoke --out <dir>` at `dd485959`, 2 fits per cell:

- validity max difference 1.1e-16, node-Kish relative difference 2.2e-15;
- independent reimplementation: psi difference at most 6.2e-08, SE relative difference at most
  5.6e-10;
- every control breaks its check on every pair. Smallest move per fit: score without 1/g
  2.2e-05 (a-2000/twin), targeted residual SE 1.6e-06 (a-2000/twin), Kish without w 2.9e-05
  (dial), Kish with n 2.9;
- interval identity exact;
- oracle density statistic medians 0.044% (strata) to 3.3% (dial); worst node 0.065% (strata) to
  4.4% (dial); the dial b = 0.6 control fails as it should (median 69%);
- C-interior per-draw median 0.027; the controls give 1.44 (no residual) and 2.86 (sign flipped);
- no refusals.

## Compute and runners

Seconds per fit on one cloud core (smoke): alarm-a-1000 1.7, alarm-a-2000 4.8, alarm-a-lin 1.7,
alarm-mis-2000 4.1, alarm-a-4000 10.8, alarm-b 4.7, twin 5.0, contrast 6.1, dial 1.4, strata 22.9;
about 63 s per replicate over all cells, so about 105 CPU-h at R = 6,000. Four runner shards on
4-core containers, about 6.5 h each, in `driver.RUN_ORDER` (the cells nearest the floor first).
`python driver.py --list-chunks <size>` lists the chunks; each chunk checkpoints per fit and
resumes from its `.ckpt`. Results go to `results/<cell>/` on the plans branch named in the brief,
pushed during the run.
