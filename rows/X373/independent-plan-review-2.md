# X373: second reading, the amendment (rev 2)

**Verdict: cleared, free to build**, with one change that I made in the plan, in rule 6. The three
blockers and two majors of the [first review](independent-plan-review.md) are closed. New: 1 major, repaired, and 1 note on cost.

Read: rev 2 on plans main `c87de917`, library `ab7b9df6`. Linux x86-64, 4 cores, torch 2.16.0+cpu with MKL,
threadpoolctl 3.8.0. Windows and macOS were not tried. `probes/review/rev2.py` runs any probe with the rule of
`probes/amend.py` on the real libraries in place of its stand-ins.

## The checks left to this reading

| check | main | rev 2 |
| --- | --- | --- |
| `amend.py`, stand-ins | | passes, and each of its three mutations gives the stated wrong count |
| `wheel.py`: hidden MKL count, nesting, both overlap orders, fresh threads, five threaded fits against forced 1, training bits | fails at its first check, (4, 4) for 1 | passes |
| `real.py`: a late import, no refresh | fails (first review) | passes, .46498 both times |
| first review's `overlap.py`, after both exits and for a thread started later | (3, 2) for the first worker | (4, 4) everywhere |
| first review's `e2e.py`, `n_jobs=2` on threads, seeds that miss | 5 of 5 | 0 of 5 |
| first review's `lazy.py`, counts by fold, first call then second | 4 4 4 4 4 twice | 4 1 1 1 1, then all 1 |
| `wheel.py` timing, main against main | | runs in 80 s, lower bounds -.064 and -.040, so no false block |

## Major, repaired: a learner that sets its own count ends the limit for the rest of the fit

Rev 2 skipped every write when a nested block asked for the count already requested. Nothing then notices that
the learner changed the count in between. A learner that calls `torch.set_num_threads(self.n_threads)` in `fit` is
ordinary code. Main applies the native limit at every block, so the next block puts the count back.

`writer.py`: such a learner sets 4, `threads_per_fit=1`, five folds, torch's pool known in every arm.

| | estimate, seed 0 | torch count at predict | seeds that miss the right value |
| --- | --- | ---: | ---: |
| right value | .46498 [-.072, .972] | 1 | |
| main | .46498 [-.072, .972] | 1, but MKL 4 | 0 of 5 |
| rev 2 as written | .40834 [-1.269, 2.090] | **4** | **5 of 5** |
| rev 2 with the change | .46498 [-.072, .972] | 1, MKL 1 | 0 of 5 |

The first review shares the cause: it said that a nested block at the same count "writes nothing", and left out that its
script compared the live count first.

**The change.** At an equal count, read torch's count, and make a full torch transition when it differs. Write the native pools
every time, as main does. The read comes before the native writes, because these would set torch's visible count to
the target and leave MKL behind. Tried with `rev2.py --reapply`: `wheel.py`, `lazy.py` and `writer.py` all pass. I also changed
the two lines of section 4 that depend on it and added a mutation row. The builder should object if it reads the rule otherwise.

## Cost, for the build's report

| µs per block, torch loaded | outermost | nested |
| --- | ---: | ---: |
| main | 21 | 28 |
| rev 2 | 653 | 19 |
| rev 2 with the change | 652 | 28 |

With `threads_per_fit` that is one outermost block per serial estimator call. With `set_thread_limit` or `CLEVERLY_THREAD_LIMIT` alone it is one per learner
fit and predict, about 20 ms for 31 blocks, against a 47 ms fit of these very small learners. It occurs only with torch loaded and does not
depend on the size of the data. Acceptable for a right count. Report it as section 4 asks. If it matters later, opening one block
around the whole estimator call for an inherited limit removes it.

## Other rules read

- Removing the observer and treating unknown pools as shared, the lock order, the roots per scope, rollback, and the
  fork reset: no finding.
- Exposure window between the setter and the helper, and MKL made explicit: stated in the plan and in the docs list. Agreed.
- Studies: no finding. No rerun. The timing gate at 2%: agreed.
