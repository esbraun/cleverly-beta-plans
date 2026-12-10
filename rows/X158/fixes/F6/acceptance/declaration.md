# X158-F6 acceptance study: declaration

Declared 2026-12-10, before any declared run. Plan: `../plan.md` Rev 4, "Acceptance study" and
"Floor reading". This study decides the provisional node-Kish floor 60 for the fixed dose-curve
TMLE (part A, weighted fluctuation with the curve SE from the initial-`Q` residual; part B, the
node-Kish `supported` label at floor 60).

## What runs

- **Code:** cleverly-tmle branch `claude/project-thread-gkxxdp` at `dd485959` (`law.PINNED_COMMIT`).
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
| alarm-a-1000 | alarm b 0.6 | 1,000 | 300,000 | [0.5, 4.5] | 2.5, 3.5, 3.59, 3.68, 4.0, 4.25 | 0.8, 1.2 | oracle | near-oracle | small n |
| alarm-a-2000 | alarm b 0.6 | 2,000 | 310,000 | [0.5, 4.5] | 2.5, 3.5, 3.71, 3.80, 3.88, 4.0, 4.25 | 0.8, 1.2 | oracle | near-oracle | A1's G1 cell; C-interior |
| alarm-a-lin | alarm b 0.6 | 2,000 | 310,000 | [0.5, 4.5] | as alarm-a-2000 | 0.8, 1.2 | oracle | near-oracle | linear fluctuation |
| alarm-mis-2000 | alarm b 0.6 | 2,000 | 310,000 | [0.5, 4.5] | as alarm-a-2000 | 0.8, 1.2 | misspecified (logit in A, W1) | near-oracle | targeting does real work |
| alarm-a-4000 | alarm b 0.6 | 4,000 | 320,000 | [0.5, 4.5] | 2.5, 3.5, 3.90, 4.0, 4.05, 4.25 | 0.8, 1.2 | oracle | near-oracle | larger n |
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
that each node-Kish band from 45 to 120 holds at least one pair at the cell's n. Pairs per band
by population node Kish:

| cell | pairs | [30, 45) | [45, 60) | [60, 80) | [80, 120) | [120, 200) | 200+ | under 30 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| alarm-a-1000 | 12 | 1 | 1 | 2 | 2 | 0 | 2 | 4 |
| alarm-a-2000, -lin, -mis | 14 | 2 | 2 | 1 | 2 | 2 | 2 | 3 |
| alarm-a-4000 | 12 | 0 | 3 | 1 | 2 | 0 | 4 | 2 |
| alarm-b | 14 | 1 | 1 | 2 | 2 | 3 | 2 | 3 |
| twin | 14 | 3 | 2 | 1 | 2 | 2 | 2 | 2 |
| contrast | 24 | 4 | 4 | 6 | 6 | 4 | 0 | 0 |
| dial | 14 | 1 | 2 | 2 | 2 | 2 | 2 | 3 |
| strata (both strata) | 36 | 2 | 8 | 4 | 6 | 8 | 6 | 2 |

A fit's node Kish varies around the population value, so a pair's fits spread over neighbouring
bands; the band rule keys each fit by its own node Kish, never by the pair.

**Learners.** The alarm law and its oracle `Q` and near-oracle hazard are A1's
(`rows/X158/studies/a1/law.py`). The contrast law is the registered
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
difference, and on near-oracle cells the density statistic. Per pair (and stratum): truth `T`,
`psi`, `se`, the interval `lo, hi`, the label and inference, node Kish, sample Kish,
`below_floor`, the population node Kish, the one-step and its SE, the C-interior controls (one-step
without the residual, residual sign flipped), the fluctuation `eps`, the validity differences, and
on near-oracle cells the one-step with the true density. A refused fit records its error and
counts as a refusal.

1. **Validity.** `target_pair` on the captured outcome regression, density, rule and stratum
   mask reproduces the library's estimate to 1e-10; the node Kish rebuilt from the captured
   density reproduces `PairSupport.kish` to a relative 1e-9; on oracle-`Q` cells the captured
   regression equals the closed form to 1e-9. The smoke's mutation control (density read one
   bin off) must break the check on every cell.
2. **Interval identity.** `lo, hi = psi -+ z se` on every pair to 1e-9 (read.py).
3. **Oracle density check.** On near-oracle cells the median over fits of the per-fit statistic
   (A1: weighted median of `|g_hat / g - 1|`) is below 10%; the driver reads it every 20 fits.
   The smoke's dial control at b = 0.6 must fail it.
4. **C-interior.** alarm-a-2000, pair (0.8, 2.5): TMLE coverage at least 0.93, one-step minus
   TMLE coverage within 0.02, per-draw median `|psi - os| / os_se` below 0.1; the two one-step
   mutations must give at least 0.1.

## Rules (read.py; inconclusive is not acceptance)

Coverage is the fixed TMLE's own interval: `lo <= T <= hi`, a missing interval a miss. A miss
is "below" when `hi < T` and "above" when `lo > T`; both rates are reported for every pair and
band.

**G1 per pair** (every pair and stratum of every cell). Coverage among `supported` fits; on
alarm-a-lin, whose label is never `supported` (the linear fluctuation is not a registered
supported configuration), among fits with node Kish at least 60.

- At least 3,000 selected fits: at least 0.93 passes, below 0.92 is a finding, between is
  inconclusive.
- Selected share under 0.5: the pair is band-read only (its fits are read in their bands); it is
  a finding if coverage + 2 MCSE is below 0.92.
- Refusals above 1% in the cell make its pairs inconclusive.
- G1 passes when every pair passes or is band-read only.

**Band rule at F = 60.** Per cell, every fit's pair records (all labels) are keyed by their own
node Kish into bands [60, 80), [80, 120), [120, 200), 200+. A band with under 900 records merges
with the band above (the top band with the band below); merging never crosses F. Coverage per
band is pooled over the cell's pairs and its MCSE is replicate-clustered (A1's formula,
`sqrt(sum (c_r - p m_r)^2 R / (R - 1)) / sum m_r`). Every band must reach 0.93 within one MCSE
(`est + MCSE >= 0.93`); a band with MCSE above 0.01, or in a cell with refusals above 1%, is
inconclusive and blocks. [30, 45) and [45, 60) are readings only, as are the supported-only
bands.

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

- **Per pair.** R = 6,000 gives every pair whose supported share is at least 0.5 at least 3,000
  supported fits, so G1 reads it; a pair supported in fewer than half its fits is band-read.
  At 6,000 selected fits the binomial MCSE at 0.93 is 0.0033. A pair with true coverage 0.94
  passes with probability 0.999, 0.935 with 0.94, 0.93 with 0.50.
- **Per band.** Each band at or above 60 holds at least one pair by population node Kish, so
  about 6,000 records before spread; the MCSE at 0.93 is about 0.0033 for one pair and smaller
  when pairs pool (larger when a replicate's pairs move together, which the clustered MCSE
  reports). 900 records give an MCSE of 0.0085, so a band that survives the merge stays under
  the 0.01 block. A band with true coverage 0.93 passes the `est + MCSE` rule with probability
  0.84 at one MCSE.
- **Open point for the design review.** G1's inconclusive zone (0.92 to 0.93) at 6,000 fits
  catches pairs whose true coverage sits near 0.93, and the plan expects 0.92 to 0.93 at node
  Kish 60 to 120 on the heavy-tailed laws (A1 band reading; plan "Floor reading"). With about
  150 pairs, a few such pairs would make G1 inconclusive even when the band rule passes.

## Smoke (passed, 137 s, `smoke/`)

`python driver.py --smoke --out <dir>` at `dd485959`, 2 fits per cell:

- validity max difference 1.1e-16, node-Kish relative difference 2.2e-15; the mutation control
  breaks the check on every cell (largest pair move per fit 1.4e-03 to 1.2e-01);
- interval identity exact;
- oracle density statistic medians 0.04% (strata) to 3.3% (dial); the dial b = 0.6 control
  fails as it should (median 69%);
- C-interior per-draw median 0.027; the controls give 1.44 (no residual) and 2.86 (sign flipped);
- no refusals.

## Compute and runners

Seconds per fit on one cloud core (smoke): alarm-a-1000 1.7, alarm-a-2000 4.7, alarm-a-lin 1.5,
alarm-mis-2000 3.9, alarm-a-4000 9.2, alarm-b 4.7, twin 4.9, contrast 6.2, dial 1.7, strata 19.5;
about 58 s per replicate over all cells, so about 97 CPU-h at R = 6,000. Four runner shards on
4-core containers, about 6 h each, in `driver.RUN_ORDER` (the cells nearest the floor first).
`python driver.py --list-chunks <size>` lists the chunks; each chunk checkpoints per fit and
resumes from its `.ckpt`. Results go to `results/<cell>/` on the plans branch named in the brief,
pushed during the run.
