# X327: paired probes of the registered studies

Base 36006ebb, change d099df35. Both read the committed draws of each study.

| study | probe | reading |
| --- | --- | --- |
| `snmm-near-floor`, three rare laws | 2,000 fits each | coverage of the six gated estimates +.008 to +.014, projected 99% interval at most .969 (limit .97); root-mean-square SE within 3e-5; the uncorrected controls do not move |
| `snmm-near-floor`, `dense` | 200 fits | no coverage flag changes |
| `snmm-near-floor`, GLM bands | 200 fits each; 2,000 for `three_level_n500` and `product_n2000` | +.0065 and +.0060 at 2,000 fits; every band gate (.92 to .98) passes in projection |
| `snmm-clustered-thin` | 200 fits each cell | gated cells: root-mean-square SE within 4e-4, no flag changes. The reported cell `weighted`: SE of the two thin estimates +1.4% |
| `structural-nested-mean` | 8 draws of each fit set up to n = 8,000 | SE within 4.2e-4, no flag changes, no estimate with fewer than 40 deciding rows |
| `structural-nested-mean-repeated` | 10 replicates of every cell | mean SE of a cell within .0014, 1 of 4,890 flags |
| 19 others whose row count moves | 1 replicate of every phase for the multiplier, 10 of the primary phase for the flags | multiplier within .0099, no flag changes |

Every declared verdict stands, so no study reruns. The rows are in `tests/canonical/recorded-before.md`.

The combinations of projection coefficients (`_decided`, X319) still inherit the sparse label from their inputs. X327 left that as it was.
