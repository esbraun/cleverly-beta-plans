# X413: check of the independent plan review

The session that wrote the plan ran the report's scripts and probes of its own. The review comes in three parts.

## Part 1: ties of the score assessment ([report](independent-plan-review-ties.md))

| finding | verdict | what the check found | change in rev 2 |
| --- | --- | --- | --- |
| `tied_edge` is a real gap, and today's flag misses it | confirmed, major | The script gives the report's numbers: the interval covers 0.935, the band 0.908, and the flag fires in 311 of 40,000 samples. My probe adds that the worst place is beside the edge and not on it: with the block's edge 2 standard errors from the cut, the interval covers 0.891 and today's flag fires in 0.6% ([results](evidence/ties/results.txt)) | The caution fires when the edge of a tied block is within two standard errors of the cut, `sqrt(q(1−q)/n)`. It fires in 95% of samples at the edge and 2% at four standard errors. Where silence is not rare, coverage is 0.94 or more |
| `atoms` is no gap | confirmed | The steps hold: the block average is the conditional mean over random tie breaks, so the remainder shrinks under it, and the kernel's projection on the ranked row is zero. The proof covers equal weights. The areas cover 0.94 to 0.96 on three scores with atoms, also with unequal weights | `atoms` leaves `experimental` and prints nothing |

Parts 2 (the numbers of section 2) and 3 (mapping, section 3.5, tests) are to come.
