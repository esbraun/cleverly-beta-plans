# X141 part 2: C1 design (for the C1 design review)

Plan `p2/plan.md` section 5. Hook: cleverly-tmle `claude/x141-p2` 6b08955fc4,
`tests/canonical/riesz_equivalence.py` (its docstring states the rule).

## What it runs

Every key of the four canonical Riesz studies at their declared seeds: the primary replicates
(`_sample`, `_primary`) and the property draws (`_payloads`, `_draw`, `_replication`). The
primary replicates of `riesz_point`, `riesz_regimen` and `riesz_weak_overlap` are analytic
(arm `A-both`) and never reach the solver; their direct arms (`D-both`, `D-Qwrong`,
`D-alphawrong`, `C-additive`, `C-bothwrong-D`, `D-sieve`, `R-additive`, `C-fixed`,
`D-appendix`, the weak-overlap `direct` arm) are in the property draws. So C1 covers the
property draws too, which the plan's wording ("per replicate") did not say. A key that reaches
the seam nowhere is recorded once and not refitted.

Per key, five end-to-end pipelines that differ only at the seam (`direct.fit_members`,
`longitudinal.fit_streamed`): `streamed`, `small` (97 rows a block, cache forbidden), `dense`
(`tests/unit/_riesz_dense.py`), `permuted` (a fixed random permutation; the hook asserts that
the inner folds, mapped back, equal the original's), and `reversed` (the reversal) when any
pipeline disagrees with `dense` or a solve stopped at its sweep limit.

## Departures from plan section 5, for the review to accept or reject

1. Discrete items compared: `c1`, the grid's boundedness pattern, `converged`,
   `selection_converged`, `passes`, `inner_sizes`, `inner_folds`, the errors and the warnings.
   Not compared: the `Boundedness` and `lstsq` ranks, `_finish` acceptance, `_in_range`,
   `held_out_balance`'s mask and the `HeldOutLoss` flag, which `DirectFit` does not carry; the
   ones that move a value move `alpha`, `c1` or the rows, which are compared.
2. The trigger for `reversed` is a superset of the plan's (any disagreement or any unsettled
   solve), because the final `moved` is not exposed.
3. The first shard's bitwise check of the dense pipeline against pinned main is replaced by
   `test_riesz_streamed.py`'s check of `_riesz_dense.py` against main's golden records.
4. The secondary readout against the committed parquets is not implemented yet; each record
   keeps the streamed rows so that `summarize` can add it.
5. Booleans derived from compared floats (`covered`) are not compared.

## Smoke (2026-12-18, 4-core container, one BLAS thread, one process per study)

20 keys over the four studies: every one matches; streamed and small gaps against `dense` are
1e-15 to 1e-12 on `alpha` and the rows. The largest ratio is the held-out **losses** gap of a
`riesz_weak_overlap` severe draw: 7.2e-12 against a reference of 2.2e-12, ratio 3.34 (bound 4).
The losses are sums over the inner folds' rows whose summation order the blocks change, so at
112,000 keys some loss gap will likely pass 4 times the floor while every `c1` matches. Question
for the review: a floor scaled to the loss (for example `n * eps * sum |terms|`), a looser floor
for losses alone, or losses reported only (`c1`, which they decide, is compared exactly).

## Size

| study | keys | of which primary | seconds per direct key (1 core) | core-hours, all keys |
| --- | --- | --- | --- | --- |
| riesz_direct | 63,600 | 1,200 | about 4 to 21, mean about 10 | about 175 |
| riesz_point | 20,400 | 1,200 (analytic) | about 2 to 14 | about 35 |
| riesz_regimen | 17,200 | 1,200 (analytic) | about 7 to 15 | about 40 |
| riesz_weak_overlap | 10,800 | 1,200 (analytic) | about 3 to 9 | about 15 |

All keys: about 265 core-hours, eight 4-core runners for about 8 hours each. Proposal: every
primary replicate, and property draws with replicate below 400 in every group (every cell,
every n, every arm, about 1/12 of `riesz_direct`'s and 1/8 of the others'), about 30
core-hours: two runners of about 4 hours. The review decides.

## Design review 1 (Opus medium, 2026-12-18) and answers

Not ready: one blocker, seven majors, all answered on cleverly-tmle `claude/x141-p2` dc1ebb310b.

| finding | answer |
| --- | --- |
| B1: a candidate that raised in its first seam call was recorded as a non-direct match | Seam entries are counted before the call; a streamed error makes the key direct; `summarize` lists non-direct keys with errors. |
| M1: no mutation control | `control` (a 1e-9 change to member 0's observed columns on the first 50 rows, the members reversed, an error in the first call) on two keys, one with the appendix tuning; every shard runs it first and refuses if any mutation matches. Smoke: all six caught. |
| M2: the cache never held several blocks per fold | `small` keeps the cache; a `nocache` arm (97 rows, cache forbidden) runs on keys that use the appendix tuning. |
| M3: no near-tie clause | A `c1` flip is settled when dense's losses at the two values lie within the loss rule; that member's `alpha`, `level` and the key's rows are then left out. |
| M4: losses floor | `max(1e-12, 4 n eps S / (1 + |L|))`, `S = sum w (alpha^2 + 2 |alpha*|)` at the dense fit. |
| M5: subsample not implemented | `--replicates R`; `summarize` counts keys per study and group with tunings and branches reached. |
| M6: the fold assertion was swallowed | `FoldMismatch` is re-raised and becomes a crash record. |
| M7: no end-to-end link to main | `summarize` reads the streamed rows against the committed parquets (estimate, standard error, 1e-10). |

Departures: 1 accepted with `scales` and `level` added; 2 accepted; 3 accepted with M7; 4 done
in `summarize`; 5 accepted with `rejected` added to the derived fields. Minors answered (member
counts, the override's reach stated, crash records refitted, the header checks the setup,
non-finite numbers written as strings). Size: the subsample, two runners (`brief-c1.md`).

Confirmation (2026-12-18): no blocker or major. Its minors answered at 69ac9df02b: the control
requires every candidate arm to fail on each mutation (all caught), a refit's record outranks a
crash record in `summarize`, and the empty `not_direct_with_error` count is dropped. Run branch
`claude/x141-p2-c1-run` at 69ac9df02b.
