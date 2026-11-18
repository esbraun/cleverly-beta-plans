# X106 part K6 acceptance packet

Procedure template (`external-review/scaling-assessment-2026-11-14/review-procedure.md`,
"Acceptance packet and reviewer verdict"). Comparison plan: [rev 2.1](comparison-plan.md); design
review [1](design-review.md) (K6a READY, K6b REVISE and withdrawn);
[implementation review](implementation-review.md) (merge; nits 1 and 2 fixed in test-only commits
`ee3a264d`, `4c62d410`). [Acceptance review](acceptance-review.md): REVISE on evidence only (M1, the
public band digest); every finding addressed below.

```text
Component / public entry point / owner:
  K6a Mammen branch of inference.multiplier._fill_multipliers, reached by every simultaneous
  band with multiplier_kind="mammen" (the default); timed through
  ConditionalContrast(...).estimate(...) with its default 10,000-draw band.
  Owner: cloud thread "Implement plans PR 646 next"; reviews: Opus medium subagents.
Baseline revision / candidate revision / evidence directory:
  b2cc2573 / dadd9ea7 (later commits are tests and the roadmap line only; the code sentinel is
  unchanged) /
  rows/X106/K6/evidence/2026-11-15/
Claim: optimization acceptance (K6a); withdrawn, below practical threshold (K6b Rademacher fill;
  repeated basis work at the two profiled fixtures).
Mode: equivalent implementation, bitwise.
Scope: kernel 40 x 100k fill; public conditional TMLE fit at 10k, 100k (acceptance), 300k, 1m
  (descriptive); untimed bitwise cells: point TMLE band over three counterfactual means, a
  clustered conditional band (1,003 clusters), EffectCurve.band (Mammen, 2,000 draws). Explicit
  logistic/GLM learners and seeds as declared. No default draw count, kind, block, learner or
  fold changed.
Plan/design review: design review 1, K6a READY; K6b withdrawn after its major finding.
Measurement: fresh subprocess per arm, PYTHONPATH per worktree, imported path, HEAD and the
  _fill_multipliers code sentinel checked on every run (all isolation_ok, all completed; no
  timeout, guard or failure). Seeded per-pair arm order. Paired log ratios, t intervals. Kernel
  stage: median of 5 fills after a warm-up. Parent-side psutil RSS polling at 20 ms.
Acceptance limits: comparison plan rev 2, fixed before runs; rev 2.1 (before acceptance) re-ran
  the kernel pilot after the first overlapped a review process, both pilots kept.
Results: below.
Semantics: every pair bitwise identical. Kernel: the multiplier buffer bytes. Public timing cells
  (pub): each estimate's psi, variance, influence curve, inference and support plus the printed
  summary. The printed summary rounds the band, so the band itself is compared bitwise in the
  `bitwise2` cells (review M1): critical value, every band's limits and the per-draw critical
  values as exact hex, for the point TMLE band over three means, the clustered band and the
  conditional band at 10k, both arms identical. EffectCurve.band: estimate, limits and critical
  value. Unit witnesses: tests/unit/test_exact_hot_paths.py (14 new tests: shapes, five
  NaN-prefilled views, generator state, exact-arithmetic pins, mutation control).
  Study impact: none (bitwise).
Library/native decision: NumPy only.
Verdict per component: K6a READY: acceptance review REVISE on M1 (band digest) only; the
  `bitwise2` cells it asked for are bitwise in every band field, which was its stated condition for
  READY. K6b withdrawn.
Rollback / follow-up owner: one branch of one function; revert it alone. Post-merge check (done
  2026-11-18 on main 5d34744c, `drive_main.py`, `postmerge.log`, 3 pairs, all isolation_ok and
  bitwise): public 100k estimate 1.96x (per pair 2.23, 1.87, 1.82), consistent with acceptance. Plan 3.11 K6 gets a note that its target moved
  from basis work to the multiplier fill.
```

## Results

Ratios are baseline over candidate (above 1 means faster) unless marked "c/b". Intervals are 95%
t intervals of the mean paired log ratio, acceptance pairs only.

| cell | pairs | baseline s | candidate s | ratio [95% CI] | limit | verdict |
| --- | ---: | ---: | ---: | --- | --- | --- |
| kernel fill, 40 x 100k (acceptance) | 7 | 0.0286 | 0.0164 | 1.75 [1.52, 2.02] | lower ≥ 1.5 | pass |
| public fit, 100k (acceptance) | 7 | 8.62 | 4.68 | 1.84 [1.75, 1.94] | lower ≥ 1.25 | pass |
| public fit, 10k (nonregression) | 7 | 0.818 | 0.443 | c/b upper 0.555 | ≤ 1.10 | pass |
| public fit, 10k incremental stage RSS | 7 | 37 MiB | 37 MiB | c/b upper 1.005 | plan 2.2 | pass (one baseline run under-sampled) |
| public fit, 300k (descriptive) | 3 | 24.5 | 12.7 | 1.92 [1.81, 2.04] | none | |
| public fit, 1m (descriptive) | 3 | 88.1 | 51.3 | 1.72 [1.54, 1.93] | none | |
| point TMLE band, 3 means, 10k (bitwise) | 1 | | | 1.96 | none | bitwise |
| clustered band, 10k (bitwise) | 1 | | | 1.36 | none | bitwise |
| EffectCurve.band, 10k (bitwise) | 1 | | | 1.86 | none | bitwise |
| band digest (`bitwise2`): point 3 means, clustered, conditional, 10k | 1 each | | | | none | bitwise |

Notes.

- The band is most of the fit at every size, so the whole fit gets about 1.8x faster: at 1m the
  default band now takes 51 s instead of 88 s. Whole-process peak RSS is unchanged (300, 350 and
  604 to 631 MiB at 100k, 300k and 1m in both arms); the fill writes the same buffer.
- Kernel pair count (review m1): the kernel is a declared acceptance cell, and it passes on the
  declared rule: lower bound 1.519 over the 7 pairs sized from `pilot2`, every per-pair ratio
  above 1.38. Its acceptance spread (sd of the log ratio 0.154) is close to the overlapped first
  pilot's (0.149), not `pilot2`'s (0.044), and the extra spread is in the candidate arm, so the
  overlap does not fully explain the first pilot's spread; a 15 ms stage is sensitive to cache and
  scheduler noise. The count rule applied after the fact would ask 32 pairs. That is recorded,
  not acted on: the cell's verdict stays the declared one.
- Pilots: `pilot` (seed 51, overlapped the implementation review's fuzz checks; ratios 1.31 to
  1.90), `pilot2` (seed 56, 1.76 to 1.97), public 100k pilot 1.71 [1.63, 1.79], 10k pilot 1.79.
- Profile (review m2): the plan's figures came from main `132849b6`. Re-run on the baseline
  `b2cc2573` (`k6_profile.py`, raw output `profile.log`): linear basis, fit 8.60 s, band 8.31 s,
  fill 7.07 s; 12-term spline, fit 9.21 s, band 8.66 s, fill 6.96 s. Unprofiled acceptance
  baseline 8.62 s.
- Concurrency (review m1): no other work ran in this session during the acceptance script
  (the implementation review had finished; the acceptance review started after it). The harness
  does not record load, so this rests on the session log, not on recorded evidence. Environment: the session venv
  (Python 3.13.14, NumPy 2.5.4), same for both arms; not a `uv sync --locked` environment, as in part A (review m5). CPU model,
  quota and memory in `environment.json`.
- Raw records: `results.jsonl`, `pilot.log`, `pilot2.log`, `accept.log`; scripts `child.py`,
  `drive.py`, `stats.py`, `pilot.sh`, `accept.sh`, `accept2.sh` (the `pilot2` command and the
  `bitwise2` cells, review m3), `sentinels.json`, `k6_profile.py`, `profile.log`, `environment.json`.
