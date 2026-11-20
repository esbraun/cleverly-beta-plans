# X106 part G1 comparison plan: replayable subset and banded-placebo draws

Rev 1, 2026-11-20. Plan: `rows/X106/plan.md` rev 3, section 3.7 G1. Procedure:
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
| S1 `subset` | point, longitudinal, structural (all through `refute()`'s main loop) | every drawn index array (`drawn`, 20 arrays of `0.7 n` int64 by default) until the last subset refit; a clustered fit retains `flatnonzero(isin(...))` arrays of about `0.7 n` | `refute.py:5568-5576`, `_subset_draw` `:4999-5017`, structural check `_structural_refute.py:182-228` |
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

## Proposed change (two passes from recorded generator states)

`refute()` shares one generator across all tests (`rng = np.random.default_rng(seed)`,
`refute.py:5324`), and the banded sets are drawn before the test loop (`:5345`), so later tests'
draws depend on how many numbers these draws consume. Per-draw seeds would change every draw
(plan M7). Instead:

1. **Pass 1 (validate).** Before draw `k`, record `snapshot[k] = rng.bit_generator.state` (a
   small dict: PCG64 state, increment, `has_uint32`, `uinteger`). Make the draw with the shared
   `rng` exactly as today, run today's check on it (S1: the structural fold check for that draw;
   S2: `_guard_subset` for that draw; S3: `_placebo_preflight` with today's `_on_draw` label),
   then drop the array. The checks are refactored to take one draw (the structural check and
   `_guard_subset` today loop over a list and return the first failure, so checking draws one at
   a time in the same order returns the same refusal, with the same draw number in the message).
   S3 runs `_band_extremes_check` after the loop, as today. The shared `rng` ends where today's
   code leaves it, and every later test's draws are unchanged.
2. **Pass 2 (refit).** For draw `k`, build a private generator
   `np.random.Generator(type(rng.bit_generator)())`, set its `bit_generator.state = snapshot[k]`,
   regenerate the draw with today's function (`_subset_draw`, `rng.choice` + `np.sort` for S2,
   `bands.draw` or `bands.placebo` + `with_treatment` for S3), refit, keep the scalar fit record,
   and drop the draw. The shared `rng` is never touched in pass 2.

`numpy.random.Generator` holds no state outside its bit generator (unlike the legacy
`RandomState` Gaussian cache), so equal bit-generator state gives equal draws for every method
these functions call (`choice`, `permutation`, `integers`, the kernel's draw). A unit test pins
this for each draw function. The bit generator type is read from the shared `rng`, so a future
change of `default_rng` is followed. Constructing `PCG64()` unseeded reads OS entropy once per
draw, which is immediately overwritten; the implementation may instead `copy.deepcopy` a template
bit generator if that is measurably cheaper, a choice the implementation review checks for
equality.

What stays retained: the snapshots (`R` dicts, under 1 KiB each) and the scalar fit records. S3
pass 2 does not rerun `_placebo_preflight` (the regenerated data set is bitwise equal to the
checked one, and the refit runs the same preflight itself).

**Cost added.** Each draw is generated twice. S1/S2: one `choice` without replacement plus a sort
over `n`, about 0.1 s per draw at 1m against a refit of several seconds; S3: one permutation and
one band mapping. Both are bounded at 100k by the acceptance rule below.

**Alternatives considered.** Retaining compact draws (a boolean mask, 1 byte per row, or
`uint32` indices) cuts S1 by 8x but still grows with `R`; the two-pass form is O(1) in `R` and is
the plan's chosen route. Seeding each draw from a child `SeedSequence` would be simpler but changes
every draw and every later test (M7). No library offers replayable draws beyond the bit generator
state API used here.

## Equivalence witnesses (fast suite)

- **W1 per-test bitwise.** For each site, a seeded fixture runs `refute()` on baseline-shaped code
  paths: the refit inputs are captured with a monkeypatched `refit` hook that records a hash of
  every replacement's arrays in order. The candidate's hashes equal a committed list produced at
  the baseline commit, and the returned `RefutationResult` values, standard errors and details
  are equal (`==` on the frozen dataclass fields). Fixtures: point iid, point clustered, structural
  with a categorical node, continuous survival, point banded (scalar dose), point banded vector
  dose, panel banded.
- **W2 later tests unchanged.** Each fixture of W1 calls `tests=` with the G1 test first and a
  later shared-generator test after it (`random_common_cause` and the non-banded `placebo`), and
  checks the later test's draws hash-equal to the committed list. A mutation control that makes
  pass 2 use the shared `rng` (instead of the private generator) must fail W2.
- **W3 refusal identity.** A draw that fails the check (structural fold variation, continuous
  survival arm with no event, banded preflight on draw 3) refuses with the same reason code,
  condition and draw number as baseline. A mutation control that checks only the first draw must
  fail.
- **W4 retention guard (deterministic, plan 2.2).** At `n = 20,000`, `R = 50`, the `tracemalloc`
  peak of the subset test with a stub estimator whose `refit` returns constants is below
  `5 * floor(0.7 n) * 8` bytes (baseline retains `50 * floor(0.7 n) * 8`, a factor of 10 above).
  Same for S3 with a scalar banded dose. Under the stub, the only large allocations are the draws.
- **W5 generator replay.** For each draw function, two generators set to the same recorded state
  give bitwise-equal draws, and the shared generator's state after pass 1 equals the state the
  baseline code leaves (compared with a direct baseline-style list draw in the test).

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
| T1 | `subset`, point iid | 100k | 20 | wall-time bound |
| T2 | banded `placebo`, scalar dose | 100k | 20 | wall-time bound |
| N1 | `subset` + `placebo`, point iid | 10k | 20 | nonregression |

Rules, fixed now:

- Memory acceptance (M1, M2, M3): incremental refute-stage peak RSS, paired, candidate below
  baseline by at least 80% of the allocation bound above (M1: 90 MB; M2: 450 MB; M3: 640 MB).
  Measured with the 5-pair pilot and the plan 2.2 formula applied to the paired RSS difference
  against that floor (at least 7 pairs, REVISE above 30). The decision reads the lower 95% bound of
  the mean paired reduction.
- Wall time (T1, T2): candidate over baseline upper 95% bound at most 1.05 (tighter than the 1.15
  default, because the added work is one extra draw per refit).
- N1: plan 2.2 small-data nonregression (wall 1.10 with a 0.05 s floor; incremental RSS 1.05 with
  a 20 MiB floor).
- Budgets: 600 s per subprocess at 1m, 300 s at 300k, 120 s at 100k and below; 12 GiB tree RSS
  guard. A budget stop is recorded as censored.

Failure route: if a memory cell misses its floor, the packet reports it and the component is
REVISE (the floors are allocation bounds, so a miss means the draws were not the retained peak).
If a wall-time cell fails, the fallback is retaining `uint32` index arrays (S1/S2) under its own
revised plan.

## Deliverables

One cleverly-tmle PR: the two-pass draws at S1, S2 and S3, the single-draw check refactors, W1 to
W5, a roadmap X106 (g) line. Plans: acceptance packet `rows/X106/G1/acceptance.md`, evidence,
reviews, progress line.
