# Constant outcomes within a treatment level

A plan can have varying outcomes overall while every scored person at one
treatment level has the same outcome. The estimate remains available.
The package usually withholds the interval for the affected mean or
coefficient and functions that read it. A single-event hazard fit can
keep the risk interval when all such groups have zero events and the
extra variance covers every contributing row at that horizon. A direct difference of two
yes/no means can keep its interval if the fit accounts for the missing
variation. Sparse events can still make that interval too narrow.
A ratio cannot use this exception. A later transformation of a difference
that needed the exception now keeps the original refusal. This also applies
when combining results across splits or embedding a stratum in a larger fit.
Even a reported difference can miss variation after the plans diverge. For an
event, inspect followers still at risk at the horizon.
If the value is fixed by design, use the known value. Otherwise inspect
a clinically relevant regimen or longer horizon where outcomes vary.

## Floors awaiting verification

The few-cluster studies count a withheld interval as a miss. The new rule
affects 281 longitudinal entries and nine one-visit entries. Until a complete eligible run replaces each affected
entry, the package uses 40 clusters and records “floor not verified for this
version”. This changes the support label below the floor. It does not change
the estimate or shorten an interval. A measured failure at 40 has no such mark.

The planned runs reuse earlier draws. Earlier results and stopping times
influenced the queue. The fits, pilot decisions and stopping times may change.
Freezing the queue limits discretion. It gives no independent confirmation
and the original error rates do not carry over.

| Family | Kind | Previous | Default | Reason |
| --- | --- | ---: | ---: | --- |
| `tmle_fold_evaluated` | `learned_rule_contrast_static` | 30 | 40 | floor not verified for this version |
| `tmle_fold_evaluated` | `learned_rule_mean` | 39 | 40 | floor not verified for this version |
| `tmle_fold_evaluated` | `regime_contrast` | 8 | 40 | floor not verified for this version |
| `tmle_fold_evaluated` | `regime_mean` | 20 | 40 | floor not verified for this version |
| `tmle_in_sample` | `regime_contrast` | 15 | 40 | floor not verified for this version |
| `tmle_in_sample` | `regime_mean` | 30 | 40 | floor not verified for this version |
| `tmle_stacked` | `learned_rule_contrast_static` | 39 | 40 | floor not verified for this version |
| `tmle_stacked` | `regime_contrast` | 9 | 40 | floor not verified for this version |
| `tmle_stacked` | `regime_mean` | 30 | 40 | floor not verified for this version |

Only a complete new run may lower these defaults. Static known regime means keep their floors.
