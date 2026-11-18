# X106 part J3 design review 1

Stage: **plan review, before acceptance runs** (procedure "Review the plan before implementation").
Reviewed: `rows/X106/J3/comparison-plan.md` rev 1 (2026-11-18). Binding context: `rows/X106/plan.md`
rev 3 sections 2 and 3.10, `review-procedure.md`, CLAUDE.md (nonzero witnesses and mutation
controls). Code: baseline `70ccd44` at `/tmp/claude-0/wt3/base`; J3a prototype `7aca07a`
(`/home/user/cleverly-tmle`, branch `claude/x106-part-j3a`); J3b prototype `9e0e4e3`
(`/tmp/claude-0/wt3/j3b`); J3d read at the baseline only. Reviewer: independent Opus design review,
2026-11-18. A plan-review READY permits implementing the reviewed proposal. It accepts no
optimization claim.

## Verdicts

| component | verdict | gating findings |
| --- | --- | --- |
| J3a `SurvivalDRTMLE` (E, bitwise) | **REVISE** (design and exactness are sound; the primary claim is not) | 1 |
| J3b longitudinal `weights` plot (D with E helper) | **READY** (fix 6, 7, 8 before runs) | none |
| J3c regimen MSM | **AGREE** with "assessed, below practical threshold" (nit 15) | none |
| J3d learned rules and `LearnedRegimen` (E, bitwise) | **READY** (fix 9, 10, 11, 12 before implementation of the witnesses and runs) | none |

Counts: **major 1, minor 12, nit 4.**

## How the checks were made

Small probes only, threads at 1, NumPy 2.5.4, Python 3.13, each arm imported through
`PYTHONPATH=<worktree>/src`. Scripts in `/tmp/claude-0/j3/review/` (`fc_probe.py`, `bin_probe.py`,
outputs `base.json`, `cand.json`). No number here counts toward a pilot.

- **`fit_coefficients`, baseline against J3a, on synthetic `PaperView`s** (n = 4,000, K = 9,
  kernel smoother, no `regress`): τ = 1, 2, 5, 9, in four branch settings: plain; `held_censoring[0]`
  (so `e_R(0) = 0` and the `e_A` term fits `D_0` before `B_0` itself); `held_treatment` (`e_A = 0`);
  both. All 16 digests (`a`, every `r`, every `l`, `c`, `hits`, `repr(records)`) are equal between
  arms, and record counts are equal (182 at plain τ = 9). Cache entries left at the end of
  `fit_coefficients`: baseline 182, candidate 20 (τ = 9).
- **tracemalloc peak of `fit_coefficients`** in units of `n` float64 arrays, τ = 8, n = 4,000 and
  20,000 (stable across n): baseline 283 to 301, candidate 194 to 201. At τ = 9: 354 to 373 against
  237 to 244.
- **`_bin`**: 300 randomized cases (ties, rounded indices, nearly all rows in one bin, outcomes over
  16 decades, NaN outcomes): `np.bincount` over concatenated indices and weights is byte-equal to
  the four `np.add.at` calls in every case.
- **Reads of `_Reductions` after `fit_coefficients`**: only `reductions.records`
  (`drift.py:1102`); no test reads `_cache` or calls a family method after `fit_coefficients`.
- **J3b and J3d** by reading the code paths named below; no runs.

## Answers to the brief's questions

**1. J3a bitwise claims: correct.** `_forward` is `out = ones(n); out = out * (1 - v)` left to
right; the carried product starts from `np.ones(n)` and multiplies the same factors in the same
order, so every product is the same sequence of IEEE multiplications. Fit order: in the baseline,
at each `(t, k)` the only uncached factors are `B_k(t-1)` then `D_k(t-1)` (earlier `m` were fitted
at earlier `t`), which is exactly what `b_product` then `d_product` fit. In the `e_A` term, index 0
uses the same ranges as `k = 0` (`m = 1..t-1` for `B`, `m = 0..t-1` for `D`), so sharing `b_run[0]`,
`d_run[0]` is the same value; when `k = 0` is skipped the term fits `D_0(t-1)` then `B_0(t-1)`, as
the baseline's `d_full` then `b_full` lists do. `e_R(k)` is fixed across `t`, so a skipped `k` is
skipped at every `t`; `drift=False` returns before any fit; the `regress` device goes through the
same `fit`. The end-of-`t` release drops only factors already multiplied into their own `k`'s run.
The probe confirms all of this bitwise, including record order. The bincount argument is right:
both accumulate each bin from `+0.0` in index order, left entries then right entries; minlength is
exact because `left + 1 <= BINS - 1`. The all-finite shortcut is exact: `np.where(finite,
residual, worst)` returns a fresh contiguous copy of `residual`, so `mean(x**2)` sees the same
values in the same layout and pairwise grouping. Nothing reads `_cache` after `fit_coefficients`,
so `release_all()` in `target_drift` is safe.

**2. J3a acceptance: the memory claim is sound, the time claim is not as written** (finding 1).
The guard bound fails on the prototype (finding 2).

**3. J3b: equivalence holds.** `ScoredNode.trained_on` is a boolean mask (hazard fits:
`hazard_clever[:, t-1] != 0`, `sequential.py:980-988`), so `(obs_weights * clever)[rows]` is the
followers' weights in row order, the same values as `used[followed[:, i], i]`; `share`,
`effective_sample_size` and the follower counts read the same columns in the same order, and the
integer counts are exact. Repeats go through the shared `_select`; refusals move verbatim into
`_resolve`, which both callers use first. Byte equality of PNG, SVG and `notes(fig)` is the right
D witness (stricter than D needs). The prepared-input boundary is right with two additions
(finding 8).

**4. J3c: agree** (nit 15).

**5. J3d: early record is safe; int8 is lossless on every path.** Between `learn_fold_rules` and
the end of `_fit_draw`, the record's inputs do not change: `prepared` and `seed` are not rebound,
`rules` is frozen, and the only rebinding of `plans` is `attach_policy_numerators`
(`estimator.py:7337`), which returns a learned plan (no MTP node) unchanged; the record reads only
`plan.label`, `plan.values` and `masks`. `learned_regimen_record` emits no warnings (guarded means
and quantiles), so warnings order cannot move; the warnings-list witness pins it. int8 paths:
`stitch_fold_assignments` casts with `np.array(..., dtype=float)` (`sequential.py:5134-5136`),
`Plan.with_assignment` casts (`regimen.py:983`), the fold-assignment check casts
(`sequential.py:5429`); in the record, `first_arm == codes` promotes to float64 exactly,
`np.mean(int8)` accumulates in float64 and a sum of 0/1 values is an exact integer in any order,
and `_disagreement` compares booleans. Codes are always 0 or 1 (`_rule` maps NaN and ties to 0).
Memory expectations are plausible (findings 11, 16).

## Findings

### 1. Major (J3a). The primary time cell's expected ratio is about 1.07, not 1.10, and it sits too close to 1.05 to resolve

The plan's own evidence (`evidence/2026-11-18-profile/sdr-prototype-digests.log`) gives, at 100k
T = 6, baseline 27.52 s and 27.93 s against candidate 25.88 s: ratios 1.063 and 1.079. The 1.10
in "Expected 1.10" is the 300k ratio (92.4 or 92.5 against 83.0: 1.113). The 2.2 count rule needs
`t(0.975, n-1) * s_80 / sqrt(n) <= (log r - log 1.05) / 2`. With r = 1.07 the right side is 0.0094.
With a 5-pair pilot, `s_80 = 1.557 s`. Then n = 7 needs a pilot SD of the paired log ratio at or
below 0.0066, and n = 30 needs at most 0.016. If the pilot ratio lands at 1.06, the margin halves
and the rule likely asks for more than 30 pairs, which is REVISE. At 300k the margin is 0.029: n = 7
for SD up to 0.020, n = 30 up to 0.050. This is the same failure as K6b: an acceptance cell
fixed before runs with a claimed expectation the evidence does not support.

Remediation (smallest): move the primary time cell to 300k, T = 6 (900 s budget, about 185 s per
pair, 12 or more pairs fit inside 90 minutes with two slots), keep `log(1.05)`, and state the
expected 1.11 from the log. Make 100k a bounded cell instead (upper bound of candidate over
baseline at most 1.00, or descriptive). Correct "Expected 1.10" for 100k to "1.06 to 1.08
(two baseline runs, one candidate run)". The memory secondary and the bitwise design stand.

### 2. Minor (J3a). The memory guard bound fails on the prototype and barely separates the arms

The guard is "tracemalloc peak of `fit_coefficients` at small n, τ = 8, at most `(2τ² + 8τ)` arrays
of n floats" = 192. Measured: candidate 194 to 201 (four branch settings, n = 4,000 and 20,000),
baseline 283 to 301. The guard would fail on the change it guards. The baseline also exceeds 192
by only 1.5x, not the "wide factor" plan 2.2 asks for. The plan's "the baseline's cache alone makes
it about `4τ²`" is also off: the cache holds about `2τ²` arrays (146 entries at τ = 8, 182 at
τ = 9); the fixed products `r`, `l` make up the other `2τ²`.

Remediation: replace it with two deterministic checks. (a) Count the cache entries at the end of
`fit_coefficients`, at most `2τ + 2` (`e_L`, `e_R`, `e_A`, `q`). Candidate 18 at τ = 8, baseline
146: an 8x margin. Also count the largest number of entries held during the loop (a spy on
`_Reductions.fit`), at most about `4τ`. (b) Check the tracemalloc peak minus the fixed products'
`2τ²` arrays, at most `10τ`. Candidate about 72 at τ = 8, baseline about 172.

### 3. Minor (J3a). The supported configurations list observation weights, which the estimator refuses

The entry point says "observation weights". `SurvivalDRTMLE` refuses them (`WEIGHTS_REFUSAL`,
`drift.py:1245-1249`, roadmap X62). Remediation: drop "observation weights" from the list, and add
"observation weights refuse, unchanged" to the witnesses.

### 4. Minor (J3a). Two witness branches are not observable from the records or are underspecified

(a) The records do not show whether a fit reached a non-finite leave-one-out residual: `ReductionFit`
holds bandwidth, degenerate and rows only. "Each fixture's reach is asserted from its records"
cannot hold for that branch. (b) "`e_R(k) = 0` for some k" does not ensure the only order-sensitive
case, `e_R(0) = 0` with `e_A != 0`, where the `e_A` term fits `D_0` before `B_0` itself. The probe
reached it with `held_censoring[0]`. (c) The new shortcut in `_loo_error` is an early exit
(CLAUDE.md) and has no mutation control.

Remediation: assert reach of (a) with a spy that counts `_loo_error` calls with some non-finite
residual. Name `held_censoring[0]` with estimated treatment for (b). For (c), add a mutation
(`finite.any()` in place of `finite.all()`) that must fail the `_loo_error` comparison on the partly
non-finite input. Optionally add a fixture with every `e_L` zero (the u/v block skipped).

### 5. Minor (J3a). The memory secondary and RSS lines need exact definitions

"Last horizon's `target_drift`" is ambiguous: a T = 6 fit calls it 12 times (two arms), with
different peaks (`w-sdr.log`: 648 and 645 MiB above entry at 300k). "Whole-process peak RSS at
100k ... at most 1.02 on the upper bound" has no pairs, since the memory runs are "one run per arm".
The `wm-base.log` and `wm-cand.log` sources (205 and 140 MiB) record no command or fixture.

Remediation: define the statistic as the maximum over all `target_drift` calls of peak minus entry
(or the last call, arm `never`), in a separate tracemalloc run. Take the RSS upper bound from
`ru_maxrss` of the timed pairs, which run without tracemalloc. Add the `wrapmem.py` command line for
the `wm-*` logs to the evidence.

### 6. Minor (J3b). The share witness and its mutation control need a fixture where shares are nonzero and differ by node

"Share read from the wrong column must fail" detects nothing on a fit whose bounds never move a
cumulative probability (every share 0) or move the same share at each node. Small fast-suite fits
often have no truncation. Remediation: assert on the witness fixture that `share > 0` at one node
or more, and that the shares are not all equal. Tight `g_bounds` (for example `(0.2, 1)`) on a
small fit does it. In the same way, assert that one node has a zero weight for the zero-weight note,
and that `effective_n != followers` on the weighted fixture.

### 7. Minor (J3b). No deterministic guard in the fast suite

Plan 2.2 asks for a deterministic work or memory guard where the change is about work or memory.
J3b lists none. Remediation: a spy asserting that `plotting.weights` does not call `node_weights`
and does not build an `(n, T)` array (or a tracemalloc bound on the call at small n, T = 6, that the
baseline's four `(n, T)` arrays per regimen exceed by a wide factor). Note that a hazard fit's
`scored_nodes` builds all T boolean masks at once, and `_resolve` and `node_summaries` each call it.
That is harmless, but say it in "what remains".

### 8. Minor (J3b). State the pickle and the cold call

The primary cell at 300k does not say who writes the pickled fit. Only the 1m descriptive cell says
the baseline arm does. Also, the procedure asks for cold and warm measurements separately, and the
first call's matplotlib text layout (3.26 s in `t-weights.log`) dwarfs the change. Remediation: one
pickle per cell, written once by the baseline arm, with its sha256 recorded and read by both arms.
Record the cold first call as descriptive and close the warm-up figure before the timed call.

### 9. Minor (J3d). The deterministic guard passes on the baseline too

"After `fit`, nothing the result references holds a float `(n, 2)` per-fold code array". The
baseline already meets this: `rules` is a local of `_fit_draw`, and the record stores
`astype(np.int8)`. The memory problem is the lifetime during the fit. Remediation: spy on
`fit_learned_regimen` (and on the mechanism fit) to assert that the `rules` it receives holds int8
codes, holds no blips or second-node blips, and that `learned_regimen_record` has already run.
Alternatively, bound the tracemalloc peak of `_fit_draw` at small n, V = 10, in a way the baseline
fails.

### 10. Minor (J3d). Keep the int8 cast inside the record

Two baseline tests stub `learn_fold_rules` with float codes (`test_longitudinal_learned_regimen.py:265-271`,
`:398-402`), and the registered study law swaps in `_validation_fold_rules`
(`tests/studies/_learned_regimen_law.py:276`). "Stacks the int8 codes directly" would give a float
`fold_rules` on those paths. Remediation: keep `.astype(np.int8, copy=False)` on the stacked codes in
`learned_regimen_record`, and update the `LearnedRules` docstring ("tuple of FloatArray") to int8.

### 11. Minor (J3d). The primary RSS expectation is an estimate, and the time cells have no counts

The 1.3 RSS ratio comes from traced numbers. The traced peak moves from the record (1,349 MiB) to
the learning phase (`learn_fold_rules` peak 1,048 MiB, minus about 9 x 14 MB = 120 MiB of codes,
about 930 MiB), so the plan's 950 is consistent. But peak RSS can fall less than the traced peak,
because glibc serves 16 MB arrays from the heap once its mmap threshold has risen. The pilot will
show this, but the plan should say so. "Time: upper bound at most 1.15 at 1m and at 100k" gives no
pair count or pilot. Remediation: measure time on the same pairs as the primary at 1m. Size 100k by
the nonregression rule with its own 5-pair pilot and seeds. Record the traced whole-fit peak as a
deterministic secondary (expected about 1.4).

### 12. Minor (J3d). Correct the "empty `treated`" witness

"A fold whose rule treats nobody (empty `treated`)" mixes two cases. A rule that treats nobody gives
share 0. An empty `treated` (share NaN) needs a fold with no validation row at risk at node 2 under
its own pair (`learned.py:1153-1158`). Remediation: name both fixtures.

### 13. Minor (all). The harness section relies on "as part A and K6" for fields it must state

Missing: the RSS method (polling interval, process-tree coverage, `ru_maxrss`), stage markers,
termination reasons, the memory kill limit, budgets for tracemalloc runs (2 to 3x slower), the
sentinel refusal rule (the hashes differ and each run matches its arm), seeds for the descriptive
cells and the deterministic memory runs, and what "at most two at a time" pairs with (both arms of
one pair at once, or whole pairs per slot with seeded order). The J3a candidate is also the main
checkout `/home/user/cleverly-tmle`, where other threads may switch branches during runs.
Remediation: copy J1's harness bullets (isolation, stages, budgets, memory) with these values. Run
each candidate from its own worktree, never the main checkout.

### 14. Nit (J3a, J3b). Stress the implicated dimension once more

J3a's saving scales with τ² (cache about `2τ²` arrays), and J3b's removed work scales with T², but
every acceptance and descriptive cell is T = 6. Add one descriptive cell at T = 10 or 12 (J3a 100k,
J3b 300k).

### 15. Nit (J3c). State the scaling and the reopen trigger in numbers

The arithmetic holds: 221/1,726 = 12.8% and 369/2,015 = 18.3% of the traced peak. The stacked design
alone is `C·n·p·8` bytes: 16 MiB per term at 300k, C = 7, so 32 and 96 MiB at p = 2 and 6. The fit
retains the per-node `Fluctuation.targeted` stacked arms through the steps (`msm.py:741-755`), which
is retention J2 owns, not the transient design. Add: "the stacked design is 16 MiB per term per 300k
rows at C = 7; it would reach 20% of the peak only near p = 20 at today's retention", besides the
reopen condition already given.

### 16. Nit (J3d). Units, and a further saving

160 MB of blips is 152.6 MiB, 20 MB of codes is 19 MiB, and 14 MB per fold is 13.4 MiB. The
second-node blips (16 MB per fold) are read by no estimator code but are still built and held
through learning (about 137 MiB at the last fold, 1m, V = 10). A keyword that skips them on the
estimator path would lower the new learning-phase peak further. That can be a later step.

### 17. Nit (J3b). Say whether `weight_summary` is public

`__all__` still lists only `NodeWeights` and `node_weights`. If `weight_summary`, `WeightSummary` and
`NodeSummary` are private, prefix them or say so. If public, they need the API page and docs.
