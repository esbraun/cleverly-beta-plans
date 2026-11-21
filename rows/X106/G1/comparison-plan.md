# X106 part G1 comparison plan: replayable subset and banded-placebo draws

Rev 2.1, 2026-11-20 (amendments before any acceptance pair: section "Amendments 2.1"). Rev 2 adopts every finding of [design review 1](design-review.md) on G1 (findings 1 to 8 and 22; 3 major, 4 minor, 1 nit). Plan: `rows/X106/plan.md` rev 3, section 3.7 G1. Procedure:
`external-review/scaling-assessment-2026-11-14/review-procedure.md`. Harness and counting rules:
part A's (`rows/X106/A/comparison-plan.md`, "Harness" and "Counts and rules"), reused unchanged
except where this plan says otherwise.

Owner: cloud thread "Bound refuter memory and add refit preview". Design review and
implementation review: independent Opus medium subagents. Baseline: cleverly-tmle main after X104
(#733) and G4 (#734) merge, re-pinned to G1's branch point when the branch is cut. Code is cited
at main `6e54011d`; #733 and #734 do not touch `validation/refute.py` or
`validation/_continuous_survival_refute.py` (checked on their heads `95873299`, `a83f0b90`).
Candidate: branch `claude/x106-part-g1`. Evidence: `rows/X106/G1/evidence/<date>/`. Mode: **E,
bitwise** (plan 2.1).

## Public entry points and configurations

`cleverly.validation.refute()` and every facade that reaches it (`result.diagnostics.refute()`,
`CausalStudy` results, the X104 variable-importance facade, which runs each candidate's own
`refute`). Three retention sites, every adapter that has one:

| site | adapter | what is retained today | locator |
| --- | --- | --- | --- |
| S1 `subset` | point, longitudinal, structural (all through `refute()`'s main loop) | every drawn index array (`drawn`, 20 arrays of `0.7 n` int64 by default) until the last subset refit; a clustered fit retains `flatnonzero(isin(...))` arrays of about `0.7 n` | `refute.py:5599-5615`, `_subset_draw` `:4999-5017`, structural check `_structural_refute.py:182-228` |
| S2 `subset` | continuous survival | `subset_draws`, the same 20 arrays, drawn before any test and held until the subset test runs, after placebo and noise | `_continuous_survival_refute.py:319-331, 436` |
| S3 banded `placebo` | point (`PointBands`) and panel (`PanelBands`), whenever the dose declares a function support | every replacement data set (`_band_placebo_sets` list): a new `(n,)` or `(n, d)` treatment per draw, and on a panel an `(n, T)` treatment plus the placebo known mechanisms | `refute.py:5330-5352`, `:4837-4877` |

The non-banded placebo, the noise draws and every generated or bootstrap draw already stream, and
are out of G1.

## Diagnosed cost

The assessment measured S1 at about 112 MB decimal at 1m iid subjects under defaults (report table
"Refuter", `subset` row) and flagged S3 as retaining every replacement data set. Sizes by
construction (allocation bound, plan 2.2):

- S1/S2: `R * floor(0.7 n) * 8` bytes, `R` = draw count (20 default). 1m: 112 MB; with
  `n_replicates=100`, 560 MB.
- S3 point: `R * n * 8` bytes for the treatment, plus `R * n * d * 8` on a vector. 1m: 160 MB at
  20 draws, 800 MB at 100.
- S3 panel: `R * n * T * 8` for the treatment plus the placebo known mechanism arrays of
  `placebo_known_mechanisms` (one `(n,)` probability column per declared known node and level).
  100k, `T = 4`: at least 64 MB at 20 draws.

Each data set is retained during every refit of the test, so this memory adds to the refit's own
peak. The refits themselves are unchanged and remain the dominant cost; G1 changes memory only.

## Proposed change

`refute()` shares one generator across all tests (`rng = np.random.default_rng(seed)`,
`refute.py:5324`). It is consumed by the banded sets before the test loop (`:5347`), then in test
order by the non-banded placebo (`:5442`), the noise columns (`:5560`) and the subset draws
(`:5600`). `refit` (`:5366-5392`) and `frozen_rule()` never read it; the generated and bootstrap
tests use child seeds. Per-draw seeds would change every draw and every later test (plan M7), so
the draws keep today's generator and today's consumption order. Two forms, chosen per site
(review finding 4):

**One pass (S1 on point and longitudinal fits).** Nothing runs between the subset draws and the
first subset refit on these fits (the structural check runs only when `structural`, `:5601`), and
`refit` never reads `rng`. So draw `k`, refit it, drop it, then draw `k + 1`, all with the shared
`rng`. The generator is consumed in the same order and by the same calls as today, so this is
bitwise by construction, with no second generation and no private generator.

**Two passes from recorded generator states (structural S1, S2, S3).** Here a check of every draw
(structural fold variation, `_guard_subset`, the banded preflight and the pooled extremes check), or
another test's draws (S2's subsets are drawn before placebo and noise), sits between generation
and refit.

1. **Pass 1 (validate).** Before draw `k`, record `snapshot[k] = copy.deepcopy(rng.bit_generator.state)`
   (a small dict: PCG64 state, increment, `has_uint32`, `uinteger`; the getter already returns a
   fresh dict). Make the draw with the shared `rng` exactly as today, run today's check on it
   (structural S1: the fold check for that draw; S2: `_guard_subset` for that draw; S3:
   `_placebo_preflight` with today's `_on_draw` label), then drop it. The two list checks are
   refactored to take one draw. They return the first failing draw in draw order today, so
   checking one at a time in the same order gives the same refusal (the continuous-survival
   message carries the draw number; the structural one carries none, so W3 compares reason and
   condition there). S3 runs `_band_extremes_check` after the loop, as today. The shared `rng` ends
   where today's code leaves it, and every later test's draws are unchanged.
2. **Pass 2 (refit).** For draw `k`, build a private generator in the form the repo already uses
   for a stored state (`survival/engine.py:1513-1514`): `twin = np.random.default_rng()`, then
   `twin.bit_generator.state = snapshot[k]`. A guard asserts that the shared generator's bit
   generator is `PCG64`, which `default_rng` returns, so a mismatch fails loudly rather than
   replaying a different stream. The OS-entropy read of the unseeded construction is overwritten
   on the next line and is not a nondeterminism mark (`utils/random.py:38-40`); the site is added
   to `_SAFE` in `tests/unit/test_assessment_cache_budget.py` with that reason (review finding 5).
   Regenerate the draw with today's function (structural `_subset_draw`; S2 `rng.choice` +
   `np.sort`; S3 `bands.draw` + `with_treatment`, or on a panel `bands.placebo` +
   `with_treatment(..., known_mechanisms=placebo_known_mechanisms(...))` rebuilt from the
   regenerated draw), refit, keep the scalar fit record, drop the draw. The shared `rng` is never
   touched in pass 2.

`numpy.random.Generator` keeps no state outside its bit generator (unlike the legacy
`RandomState` Gaussian cache), and no replayed draw calls `spawn`, so equal bit-generator state
gives equal draws for every method these functions call (`choice` on both of its algorithm
branches, `permutation`, `integers`, `normal`, the kernel's draw). The review's probe confirmed
this, and W5 pins it in the suite.

What stays retained: the snapshots (`R` dicts, under 1 KiB each) and the scalar fit records. S3
pass 2 does not rerun `_placebo_preflight` (the regenerated data set is bitwise equal to the checked
one, and the refit runs the same preflight itself).

**Cost added (two-pass sites only).** Each draw is generated twice: structural S1 and S2, one
`choice` without replacement plus a sort over `n`; S3, one permutation or index draw, the band
mapping, and `with_treatment`'s arm check (`np.unique`, a sort over `n`). On a vector band, each
draw also evaluates every declared support function twice (`band.support.bounds(frame, n)`,
`_band_placebo.py:535-547`), and on a panel the policy frames in `_mapped` twice. **A declared
support must be a function of its frame**, as the band check already assumes; the technical
reference says so, and W1's vector fixture counts the calls (two per draw). Bounded at 100k by the
acceptance rule below.

**Alternatives considered.** Retaining compact draws (a boolean mask, 1 byte per row, or `uint32`
indices) cuts S1 by 8x but still grows with `R`; the one-pass and two-pass forms are O(1) in `R`.
Seeding each draw from a child `SeedSequence` would be simpler but changes every draw and every
later test (M7). No library offers replayable draws beyond the bit-generator state API used here.

## Equivalence witnesses (fast suite)

The reference is the baseline code run in the same test process, never a committed hash list:
NumPy gives `Generator` no cross-version stream guarantee and refit floats move with scikit-learn
and BLAS, so committed hashes would fail on a library release that is not a real change
(CLAUDE.md; review finding 2). The test module keeps a verbatim copy of the baseline draw paths
(today's `drawn` list comprehension with the structural check, the continuous-survival
`subset_draws` list with `_guard_subset`, `_band_placebo_sets`), drives it and the candidate from
twin generators, and compares. Committed hashes from the acceptance runs go in the evidence packet
only. Result comparison is bitwise by a field walk that compares every float through
`struct.pack("<d", x)` and tuples and strings exactly, because `==` on a frozen dataclass treats
two `nan` values as unequal and `-0.0` as equal to `0.0` (finding 22).

- **W1 per-test bitwise.** A deterministic stub estimator whose `refit` hashes each replacement's
  arrays in order: candidate hashes equal the in-process reference's. With a real estimator, the
  candidate's `RefutationResult` equals the reference's under the field walk. Fixtures: point iid,
  point clustered, structural with a categorical node, continuous survival, point banded scalar
  dose, point banded vector dose (with a support function that counts its calls: two per draw),
  panel banded.
- **W2 later tests unchanged.** Each fixture runs the G1 test first and a later shared-generator
  test after it: the non-banded `placebo` or `random_common_cause` after `subset`, and
  `random_common_cause` or `subset` after a banded placebo (a banded and a non-banded placebo cannot
  share a call). The later test's replacement hashes equal the reference's, and the shared
  generator's end state equals the reference's end state. Mutation control: pass 2 drawing from the
  shared `rng` instead of the twin must fail W2.
- **W3 refusal identity.** A draw that fails its check (structural fold variation; continuous
  survival arm with no event; banded preflight on draw 3) refuses with the reference's reason
  code and condition, and draw number where the message has one. Mutation control: checking only
  the first draw must fail.
- **W4 retention guard (differential, plan 2.2).** At `n = 20,000` with the stub estimator, the
  `tracemalloc` peak of the test satisfies `peak(R = 50) - peak(R = 5) <= 2 * floor(0.7 n) * 8`
  for subset (one-pass point and two-pass structural), S2, and S3 with a scalar banded dose
  (`n * 8` in place of `floor(0.7 n) * 8`). The reference gives about `45` draws' worth. The
  difference cancels the per-refit `data.subset` and sliced-fold allocations that both arms make.
  Mutation control: pass 2 appending each regenerated draw to a list must fail W4.
- **W5 generator replay.** For each draw function, the twin set from a snapshot gives a bitwise
  equal draw, including a snapshot taken with `has_uint32 == 1`, and the shared generator's state
  after pass 1 equals the reference's.

## Studies

Bitwise mode (plan 2.4): no registered study moves and none is regenerated. The refuter
calibration studies (`refuter-calibration-point`, `-longitudinal`, `-band`, `-continuous-survival`)
evaluate these paths; W1 and W2 cover their draw laws on small fixtures, and the implementation
review confirms that no arithmetic on a reported number changed.

## Measurement (acceptance)

Public workflow: one `refute()` call per fresh subprocess, stages marked (import, fixture, fit,
refute), whole-process peak RSS and incremental refute-stage RSS (polled at 20 ms, labelled
incremental), plus wall time. Learner: the assessment's configured logistic/linear learners,
`n_folds=2`, so the refit is cheap and the retained draws are visible beside it. Threads 1.

| cell | test | n | R | role |
| --- | --- | ---: | ---: | --- |
| M1 | `subset`, point iid | 1m | 20 | acceptance (memory) |
| M2 | `subset`, point iid | 1m | 100 | acceptance (memory) |
| M3 | banded `placebo`, scalar dose | 300k | 100 | acceptance (memory) |
| M4 | `subset`, continuous survival | 100k | 20 | descriptive |
| M5 | banded `placebo`, panel `T = 4` | 100k | 20 | descriptive |
| T1 | `subset`, structural (two-pass; the point one-pass form adds no work) | 100k | 20 | wall-time bound |
| T2 | banded `placebo`, scalar dose | 100k | 20 | wall-time bound |
| N1 | `subset` + `placebo`, point iid | 10k | 20 | nonregression |

Rules, fixed now:

- Memory acceptance (M1, M2, M3): incremental refute-stage peak RSS, paired, candidate below
  baseline by at least 80% of the allocation bound above, at the cell's own n (M1: 90 MB; M2:
  450 MB; M3: 80% of `100 * 300,000 * 8` = 192 MB). Before the pilot, a `tracemalloc` run on the
  baseline measures what one S3 replacement data set retains (`with_treatment` goes through
  `dataclasses.replace`, `data/causal_data.py:1861-1918`); where that exceeds `n * 8` bytes, M3's
  floor is 80% of `100 *` that measurement, recorded before any pilot pair. Count rule: n is the
  smallest count of at least 7 with `t(0.975, n-1) * s_80 / sqrt(n) <= (mean pilot reduction -
  floor) / 2`, `s_80` the upper 80% confidence bound of the pilot SD of the paired reductions;
  REVISE above 30 or if the pilot mean is at or below the floor. Acceptance reads the lower 95%
  bound of the mean paired reduction against the floor. Pilot pairs do not count.
- Wall time (T1, T2): candidate over baseline upper 95% bound at most 1.05 (tighter than the 1.15
  default, because the added work is one extra draw per refit).
- N1: plan 2.2 small-data nonregression (wall 1.10 with a 0.05 s floor; incremental RSS 1.05 with
  a 20 MiB floor).
- Budgets: 600 s per subprocess at 1m, 300 s at 300k, 120 s at 100k and below; 12 GiB tree RSS
  guard. A budget stop is recorded as censored.
- Where it runs: M1 to M3 (1m with up to 100 refits per run, over 90 minutes with pilots and two
  arms) go to a run-only runner thread under the study-runner rules (plan 2.2), with a mechanical
  brief from this thread. M4, M5, T1, T2 and N1 run in this thread.

Failure route: if a memory cell misses its floor, the packet reports it and the component is
REVISE (the floors are allocation bounds, so a miss means the draws were not the retained peak).
If a wall-time cell fails, the fallback is retaining `uint32` index arrays at the two-pass sites
under its own revised plan.

## Amendments 2.1 (2026-11-20, before any acceptance pair)

Recorded after the implementation and smoke runs (one unpaired run per arm, `evidence/2026-11-20/smoke.jsonl`), before any pilot pair.

- M3 floor: the baseline tracemalloc run (`harness/s3size.py`, 100k) retains 8.02 bytes per row per replacement data set, so the floor stays 192 MB.
- Learners: the banded cells (M3, T2, M5) use the classifier density ratio with the dose law's point learners (`tests/dose_declarations.py`). The density-ratio refit takes 79 s at 100k against 4.7 s for the classifier, which would put M3 at about four hours per process.
- Budgets: M1 1,200 s, M2 and M3 3,600 s per process (100 refits at 1m or 300k), T2 300 s, M5 900 s. The rev 2 budgets were set before any refit was timed; a budget only censors, it moves no rule.
- M4 runs at n = 5,000: one continuous-survival fit with the Cox learners takes 564 s at 20,000 rows. It stays descriptive.
- Harness: `evidence/2026-11-20/harness/` (`measure.py` one call per process, `drive.py` pairs in seeded random order, `analyze.py` the count rule and acceptance bounds). M1 to M3 go to a runner thread with `runner-brief.md`.
- Witness deviations accepted by the implementation review (`implementation-review.md`): W1's real-estimator check compares the reported values (the stub W1 shows every refit's input is identical); W4 allows one recorded state per draw (45 KiB over 45 draws) and runs survival at n = 2,000 and the banded cell at n = 5,000 to keep the fast tier fast.

## Deliverables

One cleverly-tmle PR: one-pass point and longitudinal subset draws, two-pass draws at structural S1, S2 and S3, the single-draw check refactors, W1 to
W5, a roadmap X106 (g) line. Plans: acceptance packet `rows/X106/G1/acceptance.md`, evidence,
reviews, progress line.

## Amendment 2.2 (2026-11-20, after the T1 pilots, before any counted wall-time pair)

The memory cells passed on the runner (M1, M2, M3, `runner/*-main-analyze.txt`). The runner's T1
pilot (`runner/T1-pilot.jsonl`, 5 one-process pairs) gave a ratio of 1.058 with upper bound
1.174, and the count rule printed REVISE; the owner's pilot (`owner/pilot-T1.jsonl`) gave 1.027.
The refute-stage times in both pilots switch between two levels near 3.8 s and 4.8 s on either
arm, independent of the arm, so one unlucky pair decides the mean. The work G1 adds to a
structural `subset` refit is one extra draw per refit, far below that spread.

- Wall-time cells (T1, T2) use blocks: each pair is `2 * 3` fresh processes alternating the arms,
  the first arm from the same seeded shuffle (`harness/drive_block.py`), and each arm of a block
  is reduced to the median of its three refute-stage times before the paired log ratio
  (`harness/analyze.py`, which leaves one-process files unchanged). The limit (1.05), the count
  rule and the acceptance bound are unchanged.
- The one-process pilots are recorded and do not count. A new 5-block pilot sets n.
- The owner's blocked T1 pilot (`owner/T1-block-pilot.jsonl`, 4-core container, clean worktrees
  at base `1e784e971` and candidate `40d276caa`): ratio 0.989, upper bound 1.051, count rule n 28.
  T1's counted blocks run in the owner thread (pair ids from 100). T2 (about 190 s per process)
  goes to the runner with the blocked design.
