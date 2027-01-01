# X385 pair repair

**Stop. The maximum fails even with identical scored followers.** The two
cuts can represent different people within the same mean. No library edits.

## Derivation

For one common risk h and m independent followers, a zero count has
probability (1−h)^m. At 95% the one-sided limit is q = 1−.025^(1/m).
Use units of n times the risk difference. A shift from zero on mass M
moves the mean by hM. For two readings of the same error on the same people the
larger reach suffices. For masses G and L with partial overlap, the shift
can be h times the mass of their union. The maximum pays only q times
the larger mass. A partial match of scored rows stays separate under the
proposal. Even a complete match does not establish containment of mass.

In `src/cleverly/inference/_hidden.py:523,562` the earlier group uses
design mass and counts observed followers. At lines 673–693 the full
level uses observed net loads. Those totals can agree exactly by chance.

## Smallest case in the search

Two binary visits, independent rows, known chances P(A=1)=1/2 and
P(B=1)=2/3. Each observed triple gives A, B and the outcome.

| Stratum | X | Z | Observed |
|---|---|---|---|
| S | 11 | 00 | 110 |
| D | 10 | 00 | 000, 001 |
| T | 01 | 10 | 100, 101 |
| U | 00 | 10 | 000, 001 |
| C | 10 | 10 | 101 |

Only X at B=1 is flat. The early X group at A=1 represents S+D.
The full level represents S+T. Both see just row 0 in S with weight 3.
All other gap groups show both outcomes with tied orders. Each reach
is .975 × 3 = 2.925. After credit the floor gives 2.86529121. The
proposed reach is 2.925 and the current one is 5.79029121 in both orders.

Give X risk .9 in S,D,T, holding everything else fixed. Each individual
shift is 2.7. Together they move the target by .9 × 5 = 4.5. Conditional
on assignment the only observed X follower there shows zero with
probability .1. Neither different risks nor residual credit cause the gap.

## Public fit and checks

With 20 rows each in S,D,T,U and 160 in C, the rare X path in each of
S,D,T has probability .025. One follower again represents both masses
of 40. X risk .9 there and .2 in U, with Z risk .2 outside C and identical
plans in C, give a true difference of .175. The estimated difference is
−.045455. Substituting just the proposed scalar in memory gives
[−.268276, .148797] against [−.462343, .317980] on `36abfc21`.
Reversing policies reflects both intervals. The conditional
example disproves the reach argument. Marginal coverage remains unmeasured.

Run these checks from `evidence/ratios-pairs-repair/` with library source on PYTHONPATH.

* `python search.py` found 218 shortfalls in 384 cases. Smallest had
  eight rows and one follower. Last line reports shift 4.5 and probability 0.1.
* `python -W ignore fit.py` ended with the reverse interval
  [−.14879701, .26827619], missing −.175. Both fits restored the pair.
* Ruff passed on both scripts. No registered keys or studies ran.

The stop instruction leaves the mixed median, docs, plan, release note
and runner brief unchanged. No precision rerun, ordinary comparison,
library tests, static tier or library lint and type checks ran.
