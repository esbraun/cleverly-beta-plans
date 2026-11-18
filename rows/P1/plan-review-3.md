# P1 plan review 3 (plan rev 2.1, plans `afe9960`, code at `709e2207`)

**Verdict: implement.** Write finding 1 into 3.3 before coding.

Counts: blocker 0, major 0, minor 1, nit 0.

This review is narrow: it checks the four points the coordinator asked for, against the code at
`709e2207`.

## The four checks

| check | verdict | evidence |
| --- | --- | --- |
| The second group fits the `tmle.py:5112-5176` loop | **yes in substance, but not as 3.3 describes it** (finding 1) | The loop gives each group its own fluctuation from the shared `nuisance` (`fluctuations[group] = fluctuation`, `:5176`), so a second fluctuation is architecturally ordinary. Three points of the description do not hold. First, `_groups` is a static map over the requested names (`tmle.py:5372-5378`, `groups_for` at `targets/__init__.py:133-145`); it cannot read `data.has_strata`. Second, each target belongs to exactly one group (`TARGETS[name].group`), and `targets_for` builds only the targets whose group matches (`targets/__init__.py:148-153`), so a new group key produces no `log_crr_projection` names unless they are routed to it. Third, in the loop every group calls `_estimates_for` for the marginal names (`:5195-5204`) and then, under strata, `_stratum_estimates` (`:5208-5220`). With two groups on one target, the stratified group would also emit marginal names, read from the wrong fluctuation, and `pooled_report.update` would let whichever group runs later win silently. The marginal group would reach `_stratum_estimates` with `targeting_submodel = None` from the `needs_projection` branch |
| The stacked joint covariance is right | **yes** | Both groups start from the same initial nuisances, and neither fluctuation moves what the other starts from. So each estimator expands as `P_n IC + Rem`, with its own single-group product remainder of order `o_P(n^{-1/2})`. The stack `(IC_beta, IC_s1, ..., IC_sK)` is a fixed-dimension vector of asymptotically linear estimators, which is jointly normal by Cramér-Wold. The plug-in `P_n[IC_n IC_n']` across the two groups' curves is consistent, and it is what `estimate_covariance` already computes across groups, clusters included. The shared nuisances enter only through the remainders, which are each `o_P(n^{-1/2})` and do not affect the joint limit. ST2b pins `covariance()` over one marginal and one stratum name |
| The difference-scale argument holds, including at a wrong `Qbar` | **yes** | `effect_modification_submodel` ignores `arm_fractions` (`fluctuation/submodel.py:1250-1251`), and its numerators do not read the coefficients (`effect_modification.py:520-527`). So block `s` built in `_stratified_submodel` (`tmle.py:5574-5598`) is exactly `1{S=s} H / P_n(S=s)` with the fit's weighted `P_n` (`_strata.py:42-48`). Then `sum_s P_n(S=s) block_s = H` holds row by row, so solving the block scores solves the marginal score `P_n[w H (Y - Q*)] = 0` in sample at any `Qbar`. It needs no consistency, only the solver's tolerance. The composite route changes only `g` to `g_c,a` and leaves the argument unchanged. ST2 checks it at a wrong `Qbar` |
| No section still refers to the deleted refusal | **yes** | `grep -n "R7-strata-crr\|marginal.*refus\|stratum names only" rows/P1/plan.md` matches only the history tables (rev 2.1 lines 29-30, rev 2 line 49), which mark it superseded. 1.3 has no bullet for it. 4.2 has ST2b (witness) and ST2c (mutation). The docs rows (`:982-983`) describe the two-group construction. `strata_crr_4k` is back to 9 rows, and the count is 45 rows in 12 arms (12 + 6 + 9 + 9 + 9) |

The recomputed sizing for 45 rows matches the rev 2.1 table exactly. With true ratio 1, `tau = 0`
and `rho` 0.3, 0.5, 0.8, 1.0:

| pilots per arm | `rho` 0.3 | 0.5 | 0.8 | 1.0 |
| --- | --- | --- | --- | --- |
| 2,400 | 4,800 | 5,600 | 7,200 | 9,600 |
| 3,200 | 4,400 | 4,800 | 6,000 | 7,200 |
| 4,800 | 4,400 | 4,400 | 4,800 | 5,600 |

With 3,200 pilots at `rho` 0.5, a true ratio of 0.98 gives R = 10,400 and 1.02 gives 12,400. Command:
`.venv/bin/python <scratch>/sizing_rev21.py` from the cleverly-tmle root. The 660 CPU-h top of the
range is consistent: `rep3_sl_2k` alone is 12,400 × 111 s ≈ 382 CPU-h.

## Finding

### 1. Minor: section 3.3 does not say how the second group is keyed, routed and kept apart

**Evidence.** See the first row of the table: `tmle.py:5372-5378`, `targets/__init__.py:133-153`
and `tmle.py:5195-5220`. As written ("`_groups(requested)` adds the marginal group ... takes the
existing `needs_projection` branch unchanged"), an implementation could emit the marginal names
twice and keep the wrong copy. ST2b would catch that, which is why this is minor and not a gap in
the evidence. Still, the design should be stated, not discovered.

**Remediation.** Write the mechanism into 3.3. Keep `effect_modification_ratio` as the unstratified
group: it reports the marginal names, skips the `_stratum_estimates` branch, and takes the
`needs_projection` branch unchanged. Add one new group key for the stratified log-ratio
fluctuation. It reports only the stratum names (no pooled marginal names) and appears in the group
list only when the fit has strata and the log-ratio scale. Pass `data` (or a flag) to the group
selection, because `groups_for` cannot see strata. Check the downstream readers keyed by group:
`res.fluctuations[group]`, `RepeatFit.fluctuations`, the retarget and truncation-curve replay, and
save/load. Add to ST2b that each name is produced by exactly one group.
