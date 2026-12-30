# X393 check of the second independent review (plan rev 2)

Read: [independent-plan-review-2.md](independent-plan-review-2.md), 1 blocker, 5 majors, 3 minors. All nine scripts ran again on cleverly-tmle `17615947`.

| finding | verdict |
| --- | --- |
| Blocker: isotonic pooling hides a failed refit in an earlier horizon | confirmed, the same six seeds of 32 |
| Major: a hazard loses the spread with events left, below the bound | confirmed, `edge.py` equal in every digit. The mark of rev 2 misses these fits |
| Major: the fold repair changes fits without a bound | confirmed, 2 and 4 of 32 fits. It corrects "no number changes, only a record" in rev 2: the record changes for default fits too |
| Major: a zero-scale column removes a valid interval | confirmed, 4 of 4 |
| Major: supplied splits, the variance reads the first draw only | confirmed: reversing two splits moves the shown standard error (seeds 393, 396). It is on main today |
| Major: the declared gate is incomplete and compares unequal samples | confirmed by reading. The 20-cluster, .10 cell was declared and not run. The unbounded coverage leaves out samples without an unbounded interval |
| Minor: counts | confirmed, `price.py` equal |
| Minor: rounding in the other arm | not seen here (0 of 16 against 3 of 16). It depends on the machine; the advice, a rounding tolerance, stands |
| Minor: the warning | confirmed by reading |

This is the second stop, so rev 2 is not amended. The limit is documented in cleverly-tmle PR 1375, and [scope.md](scope.md) says what a fresh plan must solve.
