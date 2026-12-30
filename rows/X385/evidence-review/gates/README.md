# Review of the replay's gate list

The reviewer checked [the list](../../replay-gates.md) at `3447345d` with code of its own. The scripts expect the library at `/tmp/w/tmle`. Verdict: the list stands, with one correction.

| what | result |
| --- | --- |
| class A premise ([fixed_values.py](fixed_values.py)) | with the status `constant_node_plugin` put on 40 longitudinal estimates of four studies, `reported_inference` and the p-value are the same bit for bit |
| class A, flagged draws ([visits.py](visits.py)) | primary draws of the survival, cross-fitted survival and cross-fitted competing studies: 2, 2 and 2 of 1,600, all as listed. The 31 correction draws of `longitudinal-repeated-sdr` agree with the plan's earlier refit |
| class B with flags ([hazard_and_iptw.py](hazard_and_iptw.py)) | `hazard-time-varying-multinode` at size 1,000: draws 348 and 505, 49 and 54 zeros, the same two gates |
| class B without flags (same script) | `adaptive-iptw`: 0 of 4,400 draws. The smallest level has 430 people |
| the 169 studies left out ([trace.py](trace.py)) | one primary draw of 148 of them was run and every plan that the study builds was recorded. The other 21 (16 stopped at the time limit, one needs PyTorch, four not reached) were only searched by name. Studies with a varying plan have a continuous dose, no interval, or report only static plans. **One was wrongly described**: `adaptive-iptw-pairing` fits known rules. [pairing.py](pairing.py) finds no flag in 1,000 draws of each of its five scenarios, so nothing changes. Its note is corrected |

Not checked: the 1,259 gates that wait for a fit, and the property fits of the studies left out, which were only searched by name. The cost of 4 to 44 CPU-hours rests on the same rates as the review of rev 5. A gate on thin cells or few events may still turn once it is fitted.

**Support labels.** [labels_longitudinal.py](labels_longitudinal.py) and [labels_point.py](labels_point.py) fit the floor studies' designs with their own models and read each entry's label. Two of the 281 entries read `supported` today at some count below 40: the rule mean and the rule contrast of the cross-fitted `k2_l2_censored_end` (rank 10 of the queue). None of the nine one-visit entries does.

[queue8000.py](queue8000.py), [upper.py](upper.py) and [shards.py](shards.py) are the checks behind the computing limits.
