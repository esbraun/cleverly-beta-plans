# X156 audit evidence for X142: the binned dose density at 100k rows

Audit row X156 (continuous modified treatment policies and densities), measured with the X145
harness on cleverly-tmle main `4e57880a`, 4 cloud cores, BLAS on one thread. Every record is
flagged `LOADED`: other audit jobs shared the machine, so walls are upper bounds. Route:
`rows/X142/X156-scale/mtp_routes.py` (a point `ModifiedTreatmentPolicyEffect` with
`Shift(0.0)` and `Shift(0.5)`, `cap=None`). Data: the harness `point` family, continuous
treatment, binary outcome, p = 100 (355 encoded columns; design 285 MB at n = 100k). L0
learners. Specs: `rows/X142/X156-scale/specs/`; records were scratch and are not kept (HOWTO rules); the tables here carry their numbers.

## Cells

| cell | route | n | status | wall s | learner s | overhead s | peak GB | peak above data, designs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pilot-cls | classifier (default) | 10,000 | completed | 0.9 | 0.1 | 0.8 | 0.60 | 2.9 |
| pilot-den | density, default bins | 10,000 | completed | 33.7 | 1.2 | 32.5 | 1.56 | 45.3 |
| R0-cls | classifier (default) | 100,000 | completed | 11.9 | 1.1 | 10.9 | 1.73 | 3.2 |
| R0-den | density, default bins (167) | 100,000 | refused by the memory guard (32.6 GiB) | | | | 0.82 | |
| R0-den40 | density, 40 bins (82 after refinement) | 100,000 | refused by the memory guard (13.5 GiB) | | | | | |
| R0-den17 | density, 17 bins | 100,000 | completed | 210.5 | 6.6 | 204.0 | 6.89 | 21.0 |

Warm fit shown; the cold fit of R0-den17 was 213.0 s. The guard's refusal is clean
(`MethodConfigurationError`, `invalid_declaration`, before any learner) and names the largest bin
count that fits: "Pass density_bins=17 or fewer".

## What this confirms for X142

- The pooled hazard table is the chokepoint X142 lists. At 100k x 100 with 12.6 GiB free, the
  default bins and 40 requested bins are refused, and the largest admitted count (17) breaches the
  audit's 3 GB / 8-designs line at 6.9 GB, 21 designs above the data.
- Overhead, not the learner, dominates the density route: 204 s of 210 s at R0-den17, 32.5 of
  33.7 s at 10k. At 10k (default bins) a cProfile puts 32.1 of 35.7 s in `_long_expansion`
  (`src/cleverly/learners/density.py:1544`, the dense branch; `rows/X142/X156-scale/profile_density_10k.py`
  and its output `profile_density_10k.txt`), in the loop
  `np.take(covariates[:, j], rows, out=design[:, j])`. Each column write is strided by the row
  width of a C-order design (p + K columns), so every write touches a new cache line. Filling
  row blocks (`design[block, :p] = covariates[rows[block]]`) copies the same values with
  contiguous writes and a bounded temporary, so it should be exact and analysis-preserving; that is
  untested here and is for X142 to confirm.
- The classifier route (the default for a dose policy) passes R0: 11.9 s and 3.2 designs.
- R1 (CatBoost, runner thread, no `LOADED` flag; [R1-table.md](X156-scale/R1-table.md)):
  the classifier route takes 220 s (learner 207.5 s, overhead 12.2 s), 2.07 GB, 4.6 designs. The
  density route at 17 bins takes 1,431 s (learner 1,206 s, overhead 225 s), 9.63 GB, 33.8 designs
  above the data; CatBoost fits 19.6M hazard records against 2.7M stacked rows on the classifier
  route. Its overhead is within max(2 min, 0.5 x learner time), but the memory breaches both the
  3 GB and the 8-designs lines at R1 too.

Owner of any fix: X142. X156 files no finding for this chokepoint.
