# X106 G1 implementation review

Reviewer: independent implementation review (Opus subagent), 2026-11-20.
Candidate: `claude/x106-part-g1` at `1c0ab672d` (one commit on `origin/main` `1e784e971`).
Plan: `rows/X106/G1/comparison-plan.md` rev 2.

## Verdict: READY AFTER FIXES

The change is correct. I found no path where the shared generator's consumption differs from
the old code, and no reported number moves. All findings are minor or nit. Three minor findings
close gaps in the witnesses and one small retention in the survival path. None of them needs
another review round once fixed.

## What I checked and how

**Bitwise equivalence, by reading the code.**

- One pass (point, clustered, longitudinal, learned rule): between draw `k` and draw `k + 1` the
  new code runs `refit`, which calls `frozen_rule()` (`_frozen_rule(result)`, no generator),
  `_sliced_folds`, `data.subset`, `_intermediate_option` and `fitter.refit(random_state=seed)`.
  None of them reads the local `rng`. `rng` is local to `refute()`, and the test loop has no
  `try`, so a refit that raises ends the call. A refusal or refit error part way through
  therefore cannot leave a later test with a shifted stream.
- Structural two pass: pass 1 calls `generator_state(rng)` (reads state, consumes nothing), then
  `_subset_draw(data, rng, ...)` exactly as before. `structural_subset_refusal(result, [index])`
  returns the first failing draw. The old call on the whole list scanned in the same order and
  returned the same `Refusal` (`_structural_refute.py:209-227`), so reason and condition are
  identical. The message carries no draw number. Pass 2 reads only twins.
- Continuous survival: `_arms`, `T`, `D` and the causes are now computed before the draws rather
  than after. None reads `rng`. The refusal text with `k of count` is unchanged.
- Band-rank placebo: the draw and `_placebo_preflight` stay inside the same `try`, so a draw error
  still gets the `on placebo draw k` label. `_band_extremes_check` still runs after the loop.
  Pass 2 passes `placebo_mode`, which is the `mode` given to `_band_placebo_states`
  (`refute.py:5356-5362`, `:5449`). `bands.draw` and `bands.placebo` call no `spawn`, read no
  `seed_seq`, and use only `permutation`, `integers` and the kernel draw.
- Twins: `replay` builds a PCG64 twin whose `seed_seq` differs from the source's. That is safe
  only because no replayed draw reads `seed_seq` or calls `spawn`, which I confirmed by grep over
  `_band_placebo.py`, `refute.py` and the survival module.

**Bitwise equivalence, empirically.** I ran `refute()` with real estimators on `origin/main` and on
the candidate, each in its own process, and compared a SHA-256 field walk of the whole
`RefutationResult`. The walk is the test module's `digest`: floats by bytes, with
`RefutationResult` and `RefutationTest` both dataclasses. All eight cases matched:

| case | tests (`n_replicates=3`) |
| --- | --- |
| point iid | subset, placebo, random_common_cause |
| point clustered | subset, random_common_cause |
| structural | subset, random_common_cause |
| continuous survival | placebo, subset, random_common_cause |
| point banded scalar dose | placebo, subset, random_common_cause |
| panel banded (LTMLE) | placebo, subset |
| learned-rule TMLE (`test_learned_rule_arms._real`, `hold_rule` path) | subset, random_common_cause |
| LTMLE, non-banded longitudinal | subset, placebo, random_common_cause |

This comparison is worth recording in the evidence packet as the full-result W1 check (see
finding 5).

**Memory.** Nothing keeps a draw past its refit. One-pass: `del index` runs before the next
`_subset_draw`. Two-pass: pass-1 draws are temporaries or deleted. Pass-2 draws are call
arguments, or `rows` with `del`. `subset_fit` closes over nothing per draw. The only exception
traceback that holds a draw is on the refusal path, which ends the call. Measured W4 differences
`peak(50) - peak(5)` against the bound `2 * width * 8 + 45 KiB`:

| fixture | difference | bound |
| --- | --- | --- |
| point | 17 KB | 270 KB |
| structural | 40 KB | 270 KB |
| survival (n = 2,000) | 31 KB | 68 KB |
| banded | 47 KB | 366 KB |

The old code would retain about 45 draws: 5.0 MB for point and structural, 0.5 MB for survival,
7.2 MB for banded.

**Tests run.** `tests/unit/test_refuter_draw_replay.py`: 33 passed in 22 s with `-n 4`.
`test_band_placebo.py` and `test_continuous_survival_refute.py`: 103 passed. The W9 site check in
`test_assessment_cache_budget.py` passed. `test_documentation_prose.py` passed, so the ledger is
not stale. Ruff check and format, and mypy on the three source files, are clean.

**`_SAFE` entry.** Justified. `utils/random.py` is in `_MARKS`, so without the entry the
unseeded `np.random.default_rng()` in `replay` would have to sit within five lines after a
`note_fresh_entropy()`. That call would be wrong here, because the OS entropy is overwritten on
the next line and never reaches a draw. This is the same reason as the existing
`survival/engine.py` `default_rng()` entry. See nit 8 on narrowing the fragment.

## Findings

1. **minor**: `src/cleverly/validation/_continuous_survival_refute.py:339`. The `guard` closure
   from `_subset_guard` captures `T`, `D` (an int copy of `data.event`) and `A` (from `_arms`),
   about `16 n` to `24 n` bytes. It stays alive until `continuous_survival_refute` returns,
   through every placebo, noise and subset refit. The old `_guard_subset` freed these on return.
   The cost is constant in `R` (about 24 MB at 1m rows), so W4 cannot see it, but it is a small
   regression against baseline that M4 would carry. Fix: `del guard` after the pass-1 loop, or
   keep the check loop inside a helper, for example
   `subset_states = _checked_subset_states(rng, guard, count, subset_draw)`, so the closure dies
   with the helper.

2. **minor**: `tests/unit/test_refuter_draw_replay.py:398-429`. The vector-band witness never
   runs candidate code. It reimplements pass 1 and pass 2 inside the test by calling
   `generator_state`, `bands.draw` and `replay` itself. The assertion "two support calls per draw"
   is therefore true of the test's own loop by construction, and would hold even if `refute()`
   still retained every set. The plan's W1 fixture runs the vector dose through the refuter's
   draw path. Fix: drive `refute_module._band_placebo_states(SimpleNamespace(data=data), bands,
   rng, None, 3)` with `_placebo_preflight` and `_band_extremes_check` monkeypatched to no-ops
   (or to a call that consumes the data set). Then regenerate with
   `refute_module._band_placebo_draw(data, bands, refute_module.replay(s), None)` and compare
   digests with the reference. Also assert that the shared `rng`'s end state equals that of the
   reference generator after the three reference draws. The support-call count then measures the
   candidate path. A fit-free form is fine; no vector refute fixture exists to reuse.

3. **minor**: `tests/unit/test_refuter_draw_replay.py:382-395`. Panel banded has W1 but no W2.
   The plan requires every fixture to run a later shared-generator test after the G1 test. The
   panel path rebuilds `placebo_known_mechanisms` from the regenerated draw, which is the most
   intricate replay. A later `subset` test works on this fit; I ran `("placebo", "subset")` on
   it. Fix: run `tests=("subset", "placebo")` and expect `tail + sets`, with the tail from
   `reference_subsets(data, rng, 3)` on the same generator after `reference_band_sets`, as in the
   point band test at `:350-364`.

4. **minor**: `tests/unit/test_refuter_draw_replay.py:584`. The band W3 matches only the draw
   label. The plan asks for the reference's reason code and condition as well. Fix: compute the
   reference error from `reference_band_sets(...)[k - 1]` through `_placebo_preflight` inside
   `pytest.raises(CleverlyError)`. Wrap it with `refute_module._on_draw(error, label)`, then
   assert `caught.value.refusal.reason is expected.refusal.reason` and
   `caught.value.refusal.condition == expected.refusal.condition`.

5. **nit**: `tests/unit/test_refuter_draw_replay.py:294-312, 367-379`. The real-estimator W1
   compares `values` against a refit of the old draws, plus self-determinism
   (`_same_bits(report, again)`). It does not compare the whole `RefutationResult` with a
   reference result as the plan states. The deviation is acceptable for three reasons: the stub
   W1 proves that every refit receives bit-identical data; the seeds passed to `refit` are
   unchanged; the record-assembly code is untouched. The expected refit also omits
   `rule_rows`/`hold_rule`, which is correct only because the fixture is not a learned-rule fit.
   Fix: none needed in the suite. Record the cross-process old-versus-new full-result digests
   from this review, or the acceptance run's own, in the evidence packet as the full-result
   check. Optionally also compare `plugin_std_error` through the fits.

6. **nit**: `tests/unit/test_refuter_draw_replay.py:643`. The 45 KiB slack for snapshots is
   applied to the one-pass point cell, which records no snapshots, and survival runs at n = 2,000.
   Both deviations are acceptable. At n = 2,000 the survival bound (68 KB) is about 2.2 times the
   measured difference (31 KB, almost all snapshots) and about one seventh of the old retention
   (504 KB), so the test still separates the two. Fix (optional): use `45 * 1024` only where
   states are recorded, and note in a comment the measured snapshot size (about 0.7 KB each).

7. **nit**: `tests/unit/test_refuter_draw_replay.py:617-643`. The banded W4 cell takes 13 s and
   the survival cell 11.5 s, almost all in the fit. That is heavy for the fast tier. Fix
   (optional): fit the banded fixture at n = 5,000. One draw is then 40 KB, the bound 125 KB and
   the old retention 1.8 MB, so the test still separates the two.

8. **nit**: `tests/unit/test_assessment_cache_budget.py:790`. The fragment `"default_rng()"`
   classifies every unseeded `default_rng()` in `utils/random.py` as safe, including any future
   one that does draw from fresh entropy. Fix: use the fragment
   `"twin = np.random.default_rng()"` so that the entry covers only the replay line.

9. **nit**: `docs/technical-reference/validation-methods.md:3036-3037`. The phrase "a bound that
   kept state between calls would give the refit a different band" is imprecise. The
   consequence is that the refit would receive a different placebo data set from the one the
   check passed. The refit evaluates the support on its own data either way. Fix: "...a bound
   that kept state between calls would give the refit a different placebo data set from the one
   the checks passed."

10. **nit**: `src/cleverly/utils/random.py:86-108`. `generator_state` raises `TypeError` but has
    no `Raises` section. numpydoc does not require one here (`docs/conf.py:86-94`). The
    `copy.deepcopy` in both functions is redundant, since the getter returns a fresh dict and the
    setter copies, but it is harmless. Fix (optional): add `Raises\n------\nTypeError\n    If
    the bit generator is not PCG64.`

11. **nit**: `src/cleverly/validation/_structural_refute.py:187-188`. The docstring still says
    "The check reads every draw before the first subset refit". That is still true of the
    caller, but the function is now called with one draw at a time. Fix (optional): "The caller
    checks every draw, one at a time, before the first subset refit."

## Plan deviations judged acceptable

- W1 real-estimator comparison on values rather than the whole result (finding 5), covered by the
  stub W1 and the cross-process check.
- W4 snapshot slack and survival at n = 2,000 (finding 6).
- W2 and W4 mutation controls exist only at the structural site. The band and survival W1/W2
  tests would fail under the same mutation, because they compare each refit's data with the
  reference, so the controls generalize.
- No explicit "end state after pass 1" assertion inside `refute()`. The later-test hashes in W2
  imply it.

Not acceptable as written: the vector-band witness (finding 2), which exercises no candidate code.

## Docs

The roadmap (g) line is accurate: the draws no longer grow with `n_replicates`, the recorded
states are about 0.7 KB each, and draws are bitwise unchanged, including later tests'. The
technical-reference addition is accurate apart from finding 9. The prose ledger test passes.
