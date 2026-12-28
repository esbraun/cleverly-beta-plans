# X365 A jackknife fit with restricted means stops when one risk is withheld

Opened on 2026-12-28 from the [implementation review](https://github.com/esbraun/cleverly-beta-plans/blob/a5053a9bb8f22cd39f1a378d07d744b75e363d2b/rows/X355/implementation-review.md) of X355, finding B1. This page is the short plan.

## Finding

`LTMLE(cluster_variance="jackknife")` gives a jackknife record to the estimates that supply inference (`reads_refits`, `src/cleverly/inference/cluster_jackknife.py`). An estimate with a withheld parameter status gets none. A function of both then stops in `shared_jackknife` (`inference/results.py`) with "the selected estimates mix a cluster jackknife variance with an influence-curve variance".

| call, one level withheld under `truncated_cumulative_plugin` | default variance | jackknife |
| --- | --- | --- |
| fit | returns | returns |
| fit with `restricted_horizons=` | returns, the restricted mean withheld | **stops** |
| `contrast()` of a shown and a withheld risk | returns, withheld | **stops** |

The message is false, because there is one fit. `replicate_variance="refit"` has the same code (`shared_replicates`). By reading only, `constant_node_plugin` and `out_of_range_plugin` do the same.

X355 repaired it for its own status, `unseen_history_plugin`: that estimate keeps the record of its refits.

Rank S3: a valid request is refused with a wrong reason, and no number is wrong.

## Reproduction

[evidence/probe.py](evidence/probe.py), ten seconds. Its [output](evidence/output.txt) is from X355's branch; static plans take the same path as on main.

## Fix

Give every estimate that is withheld by a parameter status the record of its refits, and keep its interval withheld (`keep_withheld` does this already for two statuses). The status before the withheld one is what a function of the estimate needs. X355 stores it in `design_status`; the truncation status does not, so decide between storing it there too and letting `reads_refits` accept the parameter statuses by name. A refit that itself takes the status counts as failed today (`refit_withheld`). Keep that.

## Acceptance

1. The table's two stopped calls return, with the interval withheld and a finite `plugin_std_error`, for the jackknife and for `replicate_variance="refit"`, under each of the three statuses. The mutation that restores the old `reads_refits` fails.
2. The shown estimates of the same fits are bit-identical to main.
