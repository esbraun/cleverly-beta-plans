# Do the old few-cluster draws come out equal?

By the reviewer of the X385 plan, 2026-12-30, after the review of X353 section 5a (`b225963a`, `rows/X353/independent-review-5a.md` on its branch) found other estimates in 4,110 of 5,788 rows.

**The draws are equal. The fits changed with X337** (cleverly-tmle merge `15be3f69`, PR 1359: targeting takes its outcome limit from the outcome). NumPy is not the cause.

[Script](evidence-review/rev4/replay_draws.py) and [output](evidence-review/rev4/replay_draws.out): the first 10 property draws of four designs at one count each, in 10 design and fit combinations, against the committed audit rows of `few-cluster-longitudinal-designs`.

| library | packages | sample size, follower share | estimates off by more than 1e-12 |
| --- | --- | --- | --- |
| `3d1c9e1f`, the study's own | NumPy 2.5.4, scikit-learn 1.9.1 | equal | 0 |
| `3d1c9e1f` | NumPy 2.6.0, scikit-learn 1.10.0 | equal | 0 |
| `3447345d` | either set | equal | 511 of 2,488, up to .014. None with one visit |

A bisection over the merges on main, on one cell (`k2_l2_none_survival`, in sample, known, 8 clusters), gives 0 changed estimates at `0bee25ff` and 37 at the next merge, `15be3f69`. X353's build thread found the same merge on its own, in the cell that the review read, and will add the missing record of X337 below.

**X337 left no record for this study.** Its row in `tests/canonical/recorded-before.md` names X340 and X355 and not X337, on main too. The coefficient study has no such note either; X337's own screen saw it move in 1 of 25 draws by 4e-5 standard errors. So the shipped floors of the designs study rest on fits from before X337, unrecorded. Whether a floor turns is not known.

**For X385.** Masks from the data, the default of 40, the queue and complete new runs do not depend on old fits. Section 5 uses the same library on both sides of paired and full fits. The [screen extension](evidence-review/sampled-gates/README.md) fits once with the rule off to identify draws. Only flags enter the rereading of committed rows.

**For X353.** Its screen multiplies a committed standard error ratio by a factor from new fits. The factor compares two readings of one fit and is sound. The committed ratio is from before X337. An entry near the limit needs its ratio from the library that ships.
