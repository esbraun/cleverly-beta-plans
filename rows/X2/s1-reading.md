# X2 S1: the reading of the declared run

## Merge

- Shard 1: `claude/x2-s1-shard-1-data` at `44a9927fc`, one 16 MB part, wall time 6.4 h.
- Shard 2: `claude/x2-s1-shard-2-data` at `bbc1292f2`, two 40 MB parts, wall time 6.9 h.
- Both shards ran at `9e1de8e96` on 4 cores, with Python 3.13.14, numpy 2.5.4, scipy 1.18.1,
  pandas 3.1.1 and scikit-learn 1.9.1. The merge ran in the locked environment
  (`uv sync --locked --extra dev --python 3.13.14`), so the resume keys matched.
- `--merge D1 D2` reused 187,600 checkpoints and fitted only the primary, in 115 s. There were no
  failed replicates in any cell.
- The artifacts (rows, summary, properties, equivalence, manifest, run log) are committed to
  `claude/project-thread-xe2yph` at `99a003563`.

## Primary

Arm `a31_linearized_brr`, n = 1,240, 1,000 replications: 3/3 independent tests passed, and the
maximum standardized bias is 0.0728.

## Property cells, read by the declared red-cell reading

Of the 56 property rows, 41 are positives, 13 are controls and 2 are diagnostics (54 gated).
Every row passed, and no positive is red. With no red cell there is nothing to classify: no
power shortfall, no finite-sample red, no defect suspect, and no withdrawal.

| cell | positives | SE ratio (lowest to highest) | coverage, lower CI end (lowest) |
| --- | --- | --- | --- |
| A15 | linearized BRR, Fay, JKn, bootstrap; refit BRR, Fay, JKn | 0.967 to 0.982 | 0.937 |
| A31 | the same 7 | 0.979 to 0.987 | 0.941 |
| A63 | the same 7 | 0.992 to 0.997 | 0.942 |
| A31m | refit BRR, Fay, JKn | 0.956 to 0.980 | 0.933 |
| B15 | linearized BRR, Fay, JKn, bootstrap | 0.965 to 0.966 | 0.943 |
| B31 | the same 4 | 0.974 to 0.975 | 0.937 |
| B63 | the same 4 | 0.983 | 0.939 |
| S3 | linearized JKn, bootstrap | 0.990 to 0.992 | 0.943 |
| U | linearized JK1, bootstrap | 0.982 to 0.983 | 0.938 |
| P | linearized BRR, estimated weights | 1.017 | 0.953 |

Every control failed its paired positive as declared. The paired SE-ratio values follow.

| control | A31 | B31 | other |
| --- | --- | --- | --- |
| `iid_control` (below) | 0.681 | 0.698 | |
| `cluster_ic_witness` (at least) | 1.570 | 1.551 | |
| `fay_with_brr_constants` (below) | 0.500 | 0.500 | |
| `fay_with_one_minus_rho` (below) | 0.707 | 0.707 | |
| `jkn_with_jk1_constants` (above) | 1.403 | 1.403 | |
| `p_not_recalibrated` (above) | | | P: 1.614 |
| `linearized_under_misspecification` (above) | | | A31m: 1.379 |
| `unweighted_bias_control` | | | UW: coverage 0, bias CI beyond twice the margin |

The R0 diagnostics are reported, not gated: SE ratio 0.973 and coverage 0.938.

## df floor

The declaration's clause fires only on a red df-15 calibration failure with green df-31 and
df-63 rows of the same arm. Every df-15 row is green, so the clause does not fire, and
`REPLICATE_DF_FLOOR` stays 15.

The bootstrap at 15 strata (A15 and B15) passed, but its effective design df (about 13.95) is
below the floor. Its fits key `replicate_below_floor`, so no support row covers them, and the
docs say so.

## Registration

- Rows `T59` (T57 and T58 were already taken): 12 configuration rows, all with fixed weights.
  The estimated-weights row was dropped after the post-run review (M1); see
  `post-run-review.md`. They are keyed on route, splitting, type and weighting,
  with `outcome_by_arm=True`, never on a learner class.
- The study is registered in `tests/studies/evidence/registry.py`. Its page is
  `method-evidence/replicate-weight-tmle.md`, and the validation grid has a new row.
