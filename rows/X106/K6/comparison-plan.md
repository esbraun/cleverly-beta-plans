# X106 part K6 comparison plan

Rev 2, 2026-11-15. Rev 2 adopts every finding of [design review 1](design-review.md) (1 major, 6
minors, 3 nits; K6a READY, K6b REVISE). K6b is withdrawn (finding 1).

Owner (implementation): cloud thread "Implement plans PR 646 next". Design
review and implementation review: Opus medium subagents, each independent of the implementer's
context. Plan: `rows/X106/plan.md` rev 3, section 3.11 K6. Procedure:
`external-review/scaling-assessment-2026-11-14/review-procedure.md`. Harness and rules: those of
part A (`rows/X106/A/comparison-plan.md`, sections "Harness" and "Counts and rules"), reused
unchanged except where this plan says otherwise.

Baseline: cleverly-tmle main `132849b6` (contains parts A, B and C1), re-pinned to the branch point
when the PR opens. Candidate: branch `claude/x106-part-k6`. Baseline is re-pinned to main `b2cc2573` (K6's branch point). Evidence:
`rows/X106/K6/evidence/<date>/`. Machine: the cloud class of part A, thread variables at 1,
recorded in `environment.json`.

## What the profile found, and the change of target

Plan 3.11 K6 says the target is repeated basis work, not the draws. A profile on main
`132849b6` contradicts that. The probe's conditional TMLE fit at 100k (`Linear(["W1"])`, default
10,000-draw Mammen band) took 9.41 s. `simultaneous_bands` took 8.36 s of it, and 7.13 s of that
went to `_fill_multipliers` (250 calls of a 40 x 100k block). The `xi @ centred` products took
about 1.2 s. With a 12-term `BSpline` basis the fit took 10.2 s, the band 9.37 s and the fill 7.33 s.
Everything in `tmle.py` that touches the basis (submodel, solve, estimates, modifier cells)
took under 0.6 s together. Repeated basis work is therefore below any practical threshold at
these two fixtures (linear and 12-term spline bases, two estimands, 100k), and the withdrawal covers only them (5). It is recorded as "assessed, below practical threshold" and not changed.

The plan's caution about the draws is about the analysis: switching Mammen to Gaussian, or
cutting draws, changes the band. This plan changes neither. The multipliers stay bitwise identical,
draw for draw, from the same generator state. Only the way the float buffer is written from them
changes. That is an equivalent implementation (mode E, bitwise), so the plan's restriction does not
apply. This deviation from the plan text is declared here; review 1 accepted it (5). After
acceptance, plan 3.11 K6 gets a note that its target changed.

Plan 3.11 quotes the assessment's 100k profile, bands 10.2 s of 16.3 s. Today's 9.4 s fit is
shorter mainly because part A1 removed the 3.2 s constant-cell check; the band itself is about the
same (8.4 s here, 8.1 s critical value in review 1's unprofiled run). The profile script and raw
output, with an unprofiled time beside the profiled one, go in the evidence directory (5).

Timing per 40 x 100k block on the review container (5 repetitions, one thread):

| step | current | proposed |
| --- | ---: | ---: |
| Mammen: uint32 draw | 10.0 ms | same |
| Mammen: compare to threshold | 2.6 ms | same |
| Mammen: `copyto(HIGH)` then `copyto(LOW, where=flags)` | 19.0 ms | `multiply(flags, LOW - HIGH, out)` then `add(out, HIGH, out)`: 4.7 ms |
| Mammen: whole fill | 29.8 ms | 15.0 ms |
| Rademacher: whole fill | 24.1 ms in rev 1, a cold-buffer artifact (first-touch page faults); 5.5 ms warm (review 1: 5.2 to 5.9) | 4.4 ms |
| `xi @ centred`, k = 3 (synthetic; the fixture has k = 2) | 6.3 ms | unchanged |

## K6a Mammen fill

- Change: in `_fill_multipliers`, the Mammen branch writes `out = flags * (LOW - HIGH) + HIGH`
  with two in-place ufuncs. Exactness: a `False` flag gives `0.0 * (LOW - HIGH) = -0.0` and
  `-0.0 + HIGH = HIGH` exactly. A `True` flag gives `LOW - HIGH` and then `(LOW - HIGH) + HIGH`.
  Both `LOW - HIGH` and `(LOW - HIGH) + HIGH` are exactly representable doubles (checked with
  `Fraction`), so neither step rounds: rounding mode, SIMD loops and FMA cannot change the result,
  and two separate ufunc calls cannot be contracted (2). A unit test pins both with `Fraction`.
  Precondition: `out` is float64; both callers (`_two_point_statistics`, `_multipliers`) allocate
  it so, and the code comment says so (3). The generator call, its dtype, the threshold and the
  draw order are unchanged.
- Entry points: kernel `_fill_multipliers(rng, out, "mammen")` on a 40 x 100k buffer; public, the
  probe's conditional TMLE fit at 100k with its default band (the A1 fixture with
  `simultaneous=True`, i.e. the call with `simultaneous=False` removed). Stage `estimate`.
- Acceptance cells: kernel, lower 95% bound of the wall ratio at least 1.5 (expected 2); public
  `estimate` at 100k, lower bound at least 1.25 (expected about 1.6, from 8.4 s of band falling by
  about 3.7 s of a 9.4 s fit).
- Descriptive: public fit at 300k and at 1m, 3 pairs each (the assessment's 1m conditional TMLE timeout ran with
  the band on).
- Nonregression: public fit at 10k, upper bound of candidate over baseline at most 1.10 (0.05 s
  floor), and the plan 2.2 incremental stage RSS limit at 10k (reported as under-sampled if the
  stage has fewer than 3 RSS samples) (6).

## K6b Rademacher fill: withdrawn (1)

Rev 1's 24.1 ms baseline was a cold-buffer measurement. Warm, the current fill takes about 5.5 ms
against 4.4 ms for the two-pass write, a kernel ratio near 1.2 and a public one near 1.1, both
under any practical threshold. Recorded as "assessed, below practical threshold"; the Rademacher
branch is not changed.

## Semantics and witnesses

- Bitwise: the multiplier buffer itself (byte comparison of `out` from the same seed, both arms,
  kernel cells); at every public cell the critical value, every band's lower and upper limits,
  and the A1 digest of every estimate (psi, variance, influence curve, inference, support).
- Untimed public bitwise cells (one pair each, 10k) (4): point TMLE with its default
  multi-estimand band; a clustered band (cluster count not a multiple of 8, so the buffer width is
  odd); `EffectCurve.band` on the conditional fit's effect curve.
- Unit witnesses in `tests/unit/test_exact_hot_paths.py`. The fill is compared byte for byte
  against the old Mammen branch verbatim, run on a twin generator (4), over shapes 1x1, 1x7, 1x9,
  3x1, 5x8, 4x1001 and 257x33, and over NaN-prefilled views: contiguous, the leading block slice
  `buffer[:size]`, strided, transposed and Fortran order, each checked to be fully written (3).
  40 x 100k is left to the harness. Generator state after the fill equals the
  reference's, so the next block is unchanged. The `HIGH + (LOW - HIGH) == LOW` identity is
  pinned, and the buffer holds only the two support points. The existing moment tests stay.
- Mutation controls: swapping `LOW` and `HIGH`, or writing `HIGH - LOW` as the step, differs from
  the reference, so the byte test sees either mistake.
- The `normal` and `rademacher` kinds are untouched. `_multipliers` routes through
  `_fill_multipliers` and inherits the change; the existing fill-versus-allocate test cannot see it,
  since both its sides use the same fill, which is why the reference above is the old code (4).

## Other speedups in the draw loop, excluded (7)

- A smaller block (about 22% faster per replicate at 16 rows) moves the critical value by `dgemm`
  rounding: not bitwise, so out of scope here.
- Splitting `xi @ centred` algebraically into `HIGH * colsum + (LOW - HIGH) * (flags @ centred)`:
  not bitwise.
- Writing the comparison into a preallocated bool with `np.less(..., out=)`: exact, about 3%
  faster, below threshold.
- A cheaper uint32 draw changes the multipliers: mode A, out of scope.

## Counts, harness, budgets

As part A: 5-pair pilot per acceptance or nonregression cell, n from the 2.2 rule (at least 7,
REVISE above 30), seeded arm order per pair, fresh subprocess per arm, `PYTHONPATH` per worktree,
imported path and HEAD recorded. The sentinel is the code hash of `_fill_multipliers` (one
component now, so one sentinel suffices) (9). Budgets:
120 s at 100k and below, 600 s at 1m. Kernel cells time the median of 5 fills per process after
one warm-up fill, so one-off allocation does not dominate a 15 to 30 ms stage. Pilot seeds: 51
(kernel), 53 (public 100k), 55 (10k). Acceptance seeds: 61, 63, 65 in the same order. Descriptive
300k and 1m: seeds 66, 67; untimed bitwise cells: seed 68. Fit seed 721 as in part A.

## Library and native decision

NumPy only. No new dependency. (Comments in the changed branch describe the new write (10).)

## Study impact

None: bitwise. Every band in the library goes through `_fill_multipliers` (point TMLE target
families, conditional bands, effect curves, longitudinal bands), and every Mammen band keeps its bytes.

## Rollback

One branch of one function; a regression reverts it.

## Rev 2.1 (2026-11-15, before any acceptance run)

The first kernel pilot (seed 51) overlapped the implementation review subagent's fuzz checks
(600 random fills plus 40 x 100k fills in a second process). Its per-pair ratios ran from 1.31 to
1.90, and the count rule asked for 60 pairs. A second kernel pilot (seed 56, label `pilot2`, no
other work running) gave 1.76 to 1.97, sd of the log ratio 0.044, and asks for 7. Both pilots are
kept in `results.jsonl`. Acceptance sizes the kernel cell from `pilot2`. Pilot pairs never count
toward acceptance. Cells, limits and acceptance seeds are unchanged. Acceptance pair counts: kernel
7, public 100k 7, public 10k 7.
