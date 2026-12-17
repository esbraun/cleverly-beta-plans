# Design review 3 of the re-pin at ATT_ARM_FLOOR = 24 (Opus, 2026-12-16, confirming)

Narrow repeat of review 2. Reviewed tmle 9b25b9a3..210b5f3f on `claude/x151-f5-floor24` against
review 2's findings and remediation table, and the plans change to `registered/runner-brief.md`.
At 210b5f3f, `pytest -q -n 2 tests/unit/test_sparse_arm_support.py` gives 21 passed, and `plan
--shards 4` prints a power of 1.0000 for `att_weight`.

## What checks out

- **M1: the control can now fail, and it stays silent when the mutation does nothing.**
  - `_mutations` reads `supported(z, "att_weight_") & ~supported(z)`. That is the set of fits the
    shipped rule labels and the mutation supports. It is disjoint from the shipped supported set.
  - The mutation replays only the counts, so a fit that supplies no inference stays unsupported
    under both rules. An inert mutation therefore gives `n = 0`. `coverage` returns
    `pass = False` at `n = 0`, so without `ATT_WEIGHT_MIN` the control would fire on nothing. The
    guard `n >= ATT_WEIGHT_MIN` blocks that case, and the witness's first case pins it.
  - The witness also fails if the `~supported(z)` term is reverted. In its first case, 265
    shipped fits cover at 0.85, and the old mask would have fired on them.
- **The development proxy is fair.** To check it, I ran 1,600 `mix6_noid` replicates through
  `one_rep` on seeds the run never reads (reps 100000 to 101599), with the mutated counts
  recorded. Nothing was written to the checkout.
  - 1,474 fits have `c_lab < 24`. The mutation newly supports 1,463 of them (99.3%). The
    remaining 11 stay under 24 at the mutated count, the lowest at 6.7. The mutated count's
    median on these fits is 140, and its 1st percentile is 27.5.
  - On the newly supported fits the mutated interval is a median 1.7% wider than the raw interval
    (maximum 9.9%). Mutated coverage is 0.852 and raw coverage 0.846 on the same fits. The 99% CP
    lower end of the mutated coverage is 0.827, against the bar of 0.92.
  - So raw coverage on the `c_lab < 24` fits (D7: 2766/3335 = 0.829) is a slightly optimistic
    proxy for the mutated reading, by under 0.01. That gap is immaterial when the margin to 0.92
    is about 0.09.
- **`mutation_power` is right.** The expected count is `R * n / N` = 3,335. `enough` is
  `P(Binom(R, n/N) >= 200)`. Their product stands in for `E[1{M >= 200} p_fail(M)]`, which is
  exact up to the approximation that the count equals its expectation. Both factors are about
  1, so the error is nil.
- **m2.** The twelve-cell `[F_att, 4F_att/3)` band is added through `att_pool_counts(...,
  members=ATT_POOL_D7, bands=[(1, 4/3)])[0]`, which returns the correct `(n, x)` pair.
- **m3.** The runner brief now gives 172,400 replicates, 8.0 core-hours, 218 units and 42,600
  replicates a core shard, and the plan check's `core 8.0`. The pins line includes
  `'ATT_ARM_FLOOR': 24.0`, in the order of `PINS`.
- **m4.** The docstring is reworded.
- **m1.** Review 1 now has its remediation table.

## Findings

- **m1: the declaration does not list the new reported band.** The module docstring's
  "Reported (`att_reported`)" sentence lists D7's twelve-cell pool and the eight cells'
  `[F_att, 4F_att/3)` band. It mentions D7's twelve-cell `[24, 32)` reading (0.933) only in
  parentheses, as a development number. It does not say that the run reports that band. The
  docstring is the declaration, so add the band to the list.
- **nit: the witness pins `ATT_WEIGHT_MIN` only at `n = 0`.** A case with, say, 100 newly
  supported fits that cover poorly would pin the 200-fit minimum itself. As written, lowering
  `ATT_WEIGHT_MIN` to 1 passes the test.
- **nit: development `n` and the smoke.**
  - The development `n` counts the `c_lab < 24` fits rather than the fits the mutation supports.
    In my simulation 0.7% of those fits stay labelled. This is immaterial and could be stated in
    `source`.
  - Nothing tells the smoke reader what to expect. On a short `mix6_noid` smoke, the
    `att_weight` row shows `n` at about 0.93 of the ATT fits and `fires=False`, because `n` is
    under 200. If a smoke is run on this head, say that in the brief or the smoke notes.

Verdict: CLEAN
