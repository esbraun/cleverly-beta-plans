# X151-F5 D6 result

Run RUN=9b388841 on cleverly f07a51ada9, seed x151-f5-d6. 4 shards, 188 units each, 0 errored
replicates, 0 parity violations. Selection: `result/select-output.txt` (tmle venv Python).

**SELECTED A2**: ship `CLUSTER_ARM_ALLOWANCE = (z^2 + 1) / 2 = 2.4207294103470627` with
`CLUSTER_ARM_TRANSFER = False` and `CLUSTER_ARM_LABEL = False`.

| arm | stratum rules 1-2 | guard | twin | controls | verdict |
| --- | --- | --- | --- | --- | --- |
| A0 (D5 rule) | fail: rule 1 rejects ATT30_0.85_id ey1; pooled contrast 0.9375, arm mean 0.9363 | pass | pass | pass | fail (D5 finding A replicated) |
| A1 (kappa, transfer) | fail: pooled contrast 0.9414, arm mean 0.9401 | pass | pass | pass | fail |
| A2 (kappa, no transfer) | pass: min p 0.447; contrast 0.9498, arm mean 0.9478, ATT 0.9647 | pass | pass | pass | **PASS, selected** |
| A3 (4, no transfer) | pass | pass | pass | pass | pass (not reached) |
| T (twin label) | pass | pass | pass | fail: iid_equal100 att keeps 0.975 < 0.99 | fail |

D5 finding A cells under A2: L0.02_id ATE 0.9483 (5649 fits), EY1 0.9455 (5610).

Rule 4' at A2 files L0.01_id ATE and EY1 (73/82 = 0.890, CP99 < 0.92; 82 fits, under the 200-fit
test size). Owner X151; the claim scope excludes clustered bands this small, as with the ATT stratum.
A0's outside rejections (D5's rule, filed): mix6_id ATE [F,4F/3) SE ratio; [F,2F) pooled contrast and
arm mean under the full Holm-0.95 rule.

## Post-run check fix (does not change the selection)

`checks` stopped on one row: mix6_id ATE rep 165 meets T's twin-label condition (c_lab 20.77,
c_fac 17.18, treatment varies) but lab_T was False. A refit of that replicate shows the estimate
already carries `few_cluster_plugin`, which outranks the sparse-arm status in `_labelled`
(precedence), so the recorded status cannot show the sparse label. `checks` now still refuses any T
label outside the condition, reports pre-empted rows, and sets `drop_T` to the condition. Only arm T
reads `drop_T`; T fails on the controls either way, and A2 is selected before T is reached, so the
outcome is the same with or without the fix. Supported sets use `c_lab >= F`, not `lab_A0`, so the
same precedence (5 mix6_id ATE rows with c_lab < F) does not touch A0-A3.
