# X158 audit evidence for X142: the dose-response curve and the continuous-dose MSM at 100k rows

Audit row X158 (dose-response curve and MSM projections) measured these cells with the X145 harness on cleverly-tmle main `5535a74b`, on 4 cloud cores with BLAS on one thread. Other audit jobs shared the machine, so every record is flagged `LOADED` and the walls are upper bounds; memory is not affected by load.

- **Routes:** `rows/X142/X158-scale/dose_routes.py`.
  - `curve`: `DoseResponseCurve` on the study route, with doses at the treatment's 10/25/50/75/90th percentiles, bandwidths 0.5 and 1.0 sd, and support from the 1st to the 99th percentile.
  - `msm`: `MSMProjection(MSM.linear(doses=(q10, q90)))`.
  - `curve_direct`: `DoseResponseTMLE` itself, with 10 folds and `max_memory_bytes`.
- **Data:** the harness `point` family, with a continuous treatment, a binary outcome and p = 100 (the design is 285 MB at n = 100k). L0 learners.
- **Specs:** in `rows/X142/X158-scale/specs/`. The records were scratch and are not kept; the tables here carry their numbers.
- **Finding:** [X158-F9](../../external-review/library-audit-2026-12-06/findings/X158-F9.md) (major), owned by X142.

## Cells

Each row below is the cold fit. Where the cell repeated, the warm medians agree within 7%.

| cell | route | n | status | wall s | learner s | overhead s | peak GB | peak above data, designs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| curve-n10000 | curve, default bins | 10,000 | completed | 217 | 4.5 | 213 | 1.73 | 47 |
| curve-n30000 | curve, default bins | 30,000 | completed | 1,008 | 18.0 | 990 | 6.09 | 67 |
| curve-R0, -n100000, -p20/100/300, -n300000 | curve | 100,000+ | refused: quadrature nodes need 5.6-24.9 GiB against the fixed 4 GiB node budget | | | | | |
| R0-curve-mem, -b17-mem | curve, `runtime.max_memory_bytes=13e9` | 100,000 | refused: "the dose-response curve does not yet take runtime.max_memory_bytes ... X95 tracks this" | | | | | |
| R0-curve-direct-mem | direct, default bins (167), `max_memory_bytes=13e9` | 100,000 | refused by the density guard: 32.6 GiB, "Pass density_bins=17 or fewer" | | | | | |
| R0-curve-direct-b17-mem | direct, 17 bins, `max_memory_bytes=13e9` | 100,000 | completed | 1,665 | 23.9 | 1,641 | 6.88 | 22 |
| msm-n10000 | MSM, default bins | 10,000 | completed | 69 | 4.6 | 64 | 2.08 | 56 |
| msm-n30000 | MSM, default bins | 30,000 | completed | 395 | 13.3 | 382 | 8.09 | 56 |
| msm-R0, -p20/100/300, R0-msm-mem | MSM, default bins | 100,000 | refused: 1,944 quadrature doses need about 30 GiB | | | | | |
| msm-R0 (b17) | MSM, 17 bins | 100,000 | completed | 540 | 14.7 | 525 | 8.83 | 29 |

The planned fits match the counted fits (20 of 20) in every completed cell. Every refusal comes before any learner runs, and each one names a way out.

## What this means for X142

Measured against the plan's section 4 lines:

- **Default settings:** neither route fits at 100k x 100 (R0). The curve fails on its fixed 4 GiB node budget, which the study route will not let a user raise. The MSM fails on about 30 GiB of quadrature arrays.
- **The largest admitted density (17 bins):**
  - Its overhead is 1,641 s for the curve and 525 s for the MSM, against a learner time of 24 s and 15 s. The line is max(2 min, 0.5 x learner).
  - Its peak is 6.9 GB (22 designs) and 8.8 GB (29 designs), against the 3 GB / 8-design line.
- **Growth from 10k to 30k:** the wall exponent is 1.4 for the curve and 1.6 for the MSM, and the overhead exponent is 1.4 and 1.6, against the 1.3 line. Memory grows faster than n: from 47 to 67 designs for the curve.
- **Profile of the curve at 10k** (cProfile, 214 s; `external-review/library-audit-2026-12-06/evidence/X158/probes/p08_profile.py` gives the same picture at 20k x 20):
  - 161 s goes to the outcome `predict_all` at the quadrature nodes. Of that, 116 s is `CausalData._gather` (37,460 calls), which gathers per node, and 37 s is `vstack`.
  - 37 s goes to the density's `_long_expansion`. This is the chokepoint X156 recorded; see `audit-evidence-X156.md` for the row-block fill it suggests.
- **Profile of the MSM at 10k:** the density takes 41 s and the node predictions 24 s.
- **Chokepoints for X142:**
  - The per-node covariate gathers and stacking in the node prediction pass: build the node design once per fold and reuse it.
  - The density long expansion.
  - The fixed node budget, and the curve's study route refusing `max_memory_bytes` (X95).
- **R1 (CatBoost) was not run.** At R1 the overhead line rises to 0.5 x the learner time. X156's R1 density cell gives about 600 s on that line, still below the 1,641 s here, and the memory line does not depend on the learner. Confirm R1 when X142 starts on these chokepoints.
