# X106 part G4 acceptance packet

Format: the review procedure's acceptance packet. The harness, raw records (`results.jsonl`),
logs, sentinels and `environment.json` are in [`evidence/2026-11-20/`](evidence/2026-11-20/).

```text
Component / public entry point / owner:
  G4a, tilted TMLE across a sweep (sensitivity/_tilt_targeting.py: solve_tilt evaluates each
  iterate once; TiltInputs holds a draw's read-only arrays and arm columns across every gamma;
  sensitivity/missingness.py shares them across tipping_gamma's root search and the probe
  frame), reached by tipping_gamma() and missingness_tilt().
  G4b, the continuous marginal-sensitivity sides run on the fit's n_jobs
  (sensitivity/marginal.py: _draw_sides, _captured_side, _replay), reached by
  marginal_sensitivity_bounds() on a continuous outcome fitted with n_jobs > 1.
  G4c, the guarded DR-TMLE truncation curve: profiled, assessed, no change.
  Owner: cloud thread "Profile slow sensitivity and truncation paths".

Baseline revision / candidate revision / evidence directory:
  baseline cleverly-tmle 8eafe154 (the branch point; main's four later commits touch none of
  the three modules). Candidate claude/project-thread-wagbtn 797f8057 for every acceptance and
  descriptive record; the pilots ran at ac5063e3..ed663efc, whose G4a sentinel equals the final
  one. Evidence: rows/X106/G4/evidence/2026-11-20/.

Claim: optimization acceptance. Mode: E, bitwise (every float of the frame or estimates, and
  the warnings the caller sees under the "always", "default" and "module" filters).

Scope: the assessment's probe fixtures (evidence fixtures.py), two covariates, binary
  treatment, linear or logistic learners; threads 1; 4 cores, 15.7 GiB.

Plan/design review: G4/comparison-plan.md rev 2.1; G4/design-review.md, READY after two rounds.
  Implementation review: G4/implementation-review.md, merge after fixes (1 major, 3 minor,
  5 nits); all fixed in 797f8057 (remediation section of the review).

Measurement: part A's harness. Fresh subprocess per run, stage wall times, process-tree RSS
  polling, worktree isolation with an import-path check and a code-hash sentinel per
  component (true in every record), alternating arm order, 5-pair pilots, n = 7 per cell from
  the plan 2.2 rule. The marginal cells warm the loky pool before the stage marker in both
  arms. Two earlier acceptance launches are superseded and not read (NOTES.md): the first was
  stopped to raise a budget, the second overlapped test runs and preceded the review fixes.
```

## Results

Every timed pair's output digest is equal between arms. For the `tipping_gamma` cells that digest
is weak: the probe fixture finds no crossing, so it hashes `None` in both arms. The tipping
values themselves are compared in the equivalence digests below, which include crossings
(2.38, 4.15 and others) and their tilted estimates.

| cell | baseline s | candidate s | ratio | 95% bounds | rule | verdict |
| --- | ---: | ---: | ---: | --- | --- | --- |
| G4a `tipping_gamma`, 100k | 215.5 | 131.5 | 1.61 | 1.56 to 1.65 | lower bound at least 1.25 | pass |
| G4b `marginal_sensitivity_bounds`, 30k, fit `n_jobs=4` | 46.1 | 12.8 | 3.62 | 3.58 to 3.66 | lower bound at least 1.5 | pass |
| G4a small data, `tipping_gamma`, 10k | 19.8 | 13.4 | 1.47 | 1.44 to 1.51 | candidate over baseline upper bound at most 1.10 (here 0.70) | pass (faster) |
| G4b small data, 10k, `n_jobs=1` | 7.90 | 7.71 | 1.04 | 0.97 to 1.11 | candidate over baseline upper bound at most 1.10 (here 1.04) | pass |

Ratios are baseline over candidate (geometric mean of the pairs); times are medians.

Memory (incremental stage RSS, median of 7; the marginal cells count the whole process tree
above the warmed pool):

| cell | baseline | candidate | rule | verdict |
| --- | ---: | ---: | --- | --- |
| G4a 10k | 26.7 MiB | 26.7 MiB | ratio at most 1.05, 20 MiB floor | pass |
| G4b 10k, `n_jobs=1` | 13.2 MiB | 13.8 MiB | ratio at most 1.05, 20 MiB floor | pass |
| G4b 30k, `n_jobs=4`, process tree | 30.6 MiB | 130.6 MiB | baseline plus 4 x 64 MiB | pass (+100 MiB) |
| G4a 100k | 50.1 MiB | 49.6 MiB | reported | |

One candidate record in each of the 30k and 100k cells has no RSS sample for the stage (the
poller missed the window); its timing and digest are recorded. The parent-process increment at
30k, which includes the pool's bookkeeping, is 939 MiB baseline and 1,039 MiB candidate.

## Descriptive

| cell | pairs | baseline s | candidate s | ratio | incremental RSS, baseline / candidate |
| --- | ---: | ---: | ---: | ---: | --- |
| `missingness_tilt` (9-point grid), 100k | 3 | 3.8 | 2.8 | 1.36 | 30.6 / 42.8 MiB |
| `tipping_gamma`, 100k, `repeats=3` | 1 | 558.7 | 369.7 | 1.51 | 39.5 / 60.5 MiB |
| `marginal_sensitivity_bounds`, 100k, `n_jobs=4` | 1 | 497.4 | 130.5 | 3.81 | tree 103.5 / 394.5 MiB |
| `tipping_gamma`, 300k | 1 | 568.9 | 371.5 | 1.53 | 112.6 / 115.2 MiB |
| `tipping_gamma`, 1m | 1 | 2,032.7 | 1,305.8 | 1.56 | 301.3 / 323.4 MiB |

The shared tilt inputs cost what the plan bounded (7): one draw's arrays and arm columns above
the baseline, here 12 to 22 MiB from 100k to 1m. At 100k with four workers the marginal sides
hold about 290 MiB more across the tree, each worker's copy of its side's arrays and LP working
set. Every descriptive pair's digest is equal; for `tipping_gamma` that digest is `None` at
every n, as above.

## Equivalence at the final head

- Tilt: nine fits at 2k (binary with and without cross-fitting, att, continuous, three arms,
  fold evaluation, repeats, weighted clusters, strata, a bound-warning case with 1,619 warnings):
  `eq3-g4-cand-2k.txt` equals `eq2-g4-base-2k.txt` digest for digest.
- Marginal: three fits at 4k, frame digests equal for baseline `n_jobs=1`, candidate `n_jobs=1`
  and candidate `n_jobs=3` (`eq3-marginal-4k.txt`); `warn3-g4-cand.txt` shows the 20 package
  warnings, as the baseline does.
- Fast suite: `tests/unit/test_tilt_sweep_reuse.py` and `tests/unit/test_marginal_parallel_sides.py`
  (the witnesses and mutation controls the plan lists, plus the review's thread-backend,
  module-filter, Gamma = 1 and unpicklable-warning witnesses).

Studies: none moves. The marginal studies fit with `n_jobs=1` and take the unchanged serial path;
the tilt path is bitwise.

## G4c

The DR-TMLE truncation curve at 100k takes 26.8 s beside a 4.2 s fit, 13.3 s of it in refits.
A memo of learner fits would skip about 74% of them (2,190 fits for 562 distinct problems at 5k),
but the package does not treat a refit as a pure function of its inputs (`assessment.py`), so the
memo would not be an equivalent implementation without an allow-list of pure learners. Recorded
as assessed, no mode-E change in G.

## Open questions

- Resolved. Eric chose to plan the refit memo as G4d (2026-11-20 15:44Z). Its design review
  measured 1.147 at 100k against a 1.25 bar, and Eric withdrew it (16:13Z). See
  [G4d-comparison-plan.md](G4d-comparison-plan.md) and [G4d-design-review.md](G4d-design-review.md).
