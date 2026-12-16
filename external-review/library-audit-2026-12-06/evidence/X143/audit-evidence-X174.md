# X174 audit evidence for X143: longitudinal `refute()` tests at scale

Audit row X174 (refutation of longitudinal fits: `placebo`, `future_treatment`,
`random_common_cause` with `noise_nodes`, and the default test set on an LTMLE fit), measured with
the X145 harness on cleverly-tmle `4b50873d`, 4 cloud cores, BLAS on one thread. Route:
`external-review/library-audit-2026-12-06/evidence/X143/x174/refute_route.py` (the base LTMLE fit, always vs never, runs in the build stage;
each timed stage is one `refute()` call of one test, so the fit counts read the test's own cost;
the `fit` cells time the base LTMLE fit itself, the per-refit reference). Data: the harness's
`longitudinal` family, 5 nodes, binary outcome and treatment, p = 100 (the widest history design
is 284.8 MB at n = 100k), the LTMLE default `n_folds`. L0 learners. Specs in
`external-review/library-audit-2026-12-06/evidence/X143/x174/specs/`; records (`record.json`, `markers.jsonl`) and the rendered table in
`external-review/library-audit-2026-12-06/evidence/X143/x174/scale/`. R1 (CatBoost) cells run under `external-review/library-audit-2026-12-06/evidence/X143/x174/brief-R1.md`; their table
is appended when the runner reports.

One record is flagged `LOADED`: `R0-placebo`'s measured call ran while audit probes shared the
machine. Its cold call (1,547.0 s, no other load) is used for the per-refit reading.

## Cells

| cell | status | n | p | learner | wall s | learner s | overhead s | peak GB | peak above data, designs | fits counted | planned |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| X174-R0-fit | completed | 100000 | 100 | L0 | 79.5 | 4.6 | 75.0 | 1.49 | 4.37 | 200 | - |
| X174-R0-future_treatment | completed | 100000 | 100 | L0 | 10.0 | 0.6 | 9.5 | 1.85 | 1.56 | 20 | 22 |
| X174-R0-placebo | completed (LOADED; cold call 1,547.0 s) | 100000 | 100 | L0 | 1629.4 | 86.0 | 1543.3 | 1.52 | 2.41 | 4000 | 4000 |
| X174-R0-rcc-noise | completed | 100000 | 100 | L0 | 1894.5 | 107.2 | 1787.3 | 1.83 | 2.58 | 4000 | 4000 |
| X174-pilot-fit | completed | 10000 | 100 | L0 | 5.3 | 0.9 | 4.4 | 0.40 | 5.06 | 200 | - |
| X174-pilot-future_treatment | completed | 10000 | 100 | L0 | 1.1 | 0.1 | 1.0 | 0.39 | 3.64 | 20 | 22 |
| X174-pilot-placebo | completed | 10000 | 100 | L0 | 77.1 | 14.3 | 62.9 | 0.41 | 2.08 | 4000 | 4000 |
| X174-n30000-fit | completed | 30000 | 100 | L0 | 20.3 | 1.6 | 18.6 | 0.65 | 5.12 | 200 | - |
| X174-n30000-placebo (4 draws) | completed | 30000 | 100 | L0 | 86.6 | 6.7 | 79.9 | 0.64 | 2.32 | 800 | 800 |
| X174-n300000-fit | completed | 300000 | 100 | L0 | 311.7 | 13.8 | 298.0 | 3.97 | 4.06 | 200 | - |
| X174-n300000-placebo (2 draws) | completed | 300000 | 100 | L0 | 667.1 | 28.7 | 638.4 | 3.94 | 2.27 | 400 | 400 |

The harness's peak column is GiB. `planned` is blank for the `fit` cells because the route times
the fit itself, not a `refute()` call. Placebo and `random_common_cause` run 20 draws unless the
cell says otherwise; each draw refits the whole LTMLE (200 learner fits), so 4,000 fits per call.

## Readings against the plan's thresholds (section 4)

| measure | reading | verdict |
| --- | --- | --- |
| per-refit cost vs the fit (79.5 s at R0) | `placebo` 1,547.0 / 20 = 77.4 s (0.97x, cold call); `random_common_cause` with `noise_nodes` 94.7 s measured (1.19x), 1.03x on the cold call; at 30k, `placebo` 21.7 s against 20.3 s (1.07x); at 300k, 333.6 s against 311.7 s (1.07x); at 10k, 0.73x | pass (1.3x) |
| refits against `planned_refits` | `placebo` and `random_common_cause` 4,000 of 4,000 at every n; `future_treatment` 20 of 22 (the plan also counts the two least-squares fits of its control regression, which are not learner fits: an upper bound) | pass |
| peak memory above the input, refute calls | at most 2.58 designs at R0 (`random_common_cause`, its noise columns), 3.64 at 10k (`future_treatment`, where the fixed overhead dominates a small design); at most 1.98 GB total at R0; 2.27 designs for `placebo` at 300k | pass (8 designs, 3 GB) |
| peak memory above the input, base fit | 4.37 designs at R0 (1.24 GB above the baseline), 5.12 at 30k | pass (8 designs, 3 GB) |
| growth of library time with n, base fit | overhead 4.4, 18.6, 75.0, 298.0 s at 10k, 30k, 100k, 300k: local slopes 1.31, 1.27, 1.26; 1.23 over 10k to 100k | pass (1.3), close to the line |
| growth of library time with n, `placebo` | overhead per draw 3.1, 20.0, 77.2, 319.2 s at 10k, 30k, 100k, 300k: 1.20 over the decade 30k to 300k; local slope 100k to 300k 1.29 (1.34 against the cold 100k call, about 73 s); 10k is dominated by a fixed per-draw cost. Each draw costs 1.07x the base fit at 300k, so the growth is the base LTMLE fit's (slope 1.26 above) | pass on the decade slope (1.3); the local reading sits at the line and tracks the base fit, which X137 owns |
| R1 usability of the default `refute(fit)` | unusable class, about 15 to 23 h at R1 (section below): the default set (`placebo`, `random_common_cause`, `subset`) refits about 60 times; the user guide states that cost before the call (`refutation.md`, "Each refits the analysis 20 times, so the call costs about 60 fits", and "Count the refits before a long test" with `planned_refits()`) and names cheaper options (`tests=`, `n_replicates=`, `sample_limit=`) | information for Eric, not a major, whatever the class |

## For X143's chokepoints and X137

- The longitudinal refutation tests add no memory chokepoint of their own: each draw holds one
  refit, and `random_common_cause` adds its noise columns (2.58 vs 2.41 designs for `placebo`).
- Their cost is the refit count times the LTMLE fit cost. The library overhead of the fit is 94%
  of its wall time at L0 and grows close to the 1.3 slope line; it belongs to the LTMLE scaling
  rows (X137), not to the refutation.
- **Base LTMLE memory at 1M, for X137.** The base LTMLE fit's peak above the baseline is 1.24 GB at
  100k and 3.47 GB at 300k (record `peak_rss` minus baseline: 1.598 - 0.355 GB and 4.262 - 0.797
  GB), linear in n at about 1.11 GB per 100k rows. Extrapolated to 1M x 100 it reads about 11.2 GB,
  over the 8 GB line. This route one-hot encodes the categorical baseline covariates (355
  baseline columns), so it answers the question [X164-F6](../../external-review/library-audit-2026-12-06/findings/X164-F6.md)
  left open ("whether LTMLE breaches on one-hot data is open"): it does, at L0 and serial. The fix
  belongs to the LTMLE history-memory work X137 already owns (X163-F9, X164-F6); X174 files no
  finding of its own for it, since the breach is in the fit `refute()` receives, not in the
  refutation. The X137 owner is told through the coordinator.

## R1 (CatBoost, L1)

Run 2026-12-10 under `external-review/library-audit-2026-12-06/evidence/X143/x174/brief-R1.md` (runner branch `claude/x174-r1-runner`, commit
`18b3e8a`; table `external-review/library-audit-2026-12-06/evidence/X143/x174/scale/R1-table.md`), cleverly-tmle `4b50873d`, 4 vCPU, CatBoost,
binary outcome, n = 100,000, p = 100, no record flagged `LOADED`. `placebo` and
`random_common_cause` ran 4 draws; their cold calls took over the 1,800 s warm limit, so the
table prints no warm timings and the readings below use the cold `fit` stage.

| cell | wall s | learner s | overhead s | peak GiB | fits counted | planned |
| --- | --- | --- | --- | --- | --- | --- |
| X174-R1-fit | 1,387.4 | 1,286.1 | 101.3 | 1.89 | 200 | - |
| X174-R1-future_treatment | 179.0 | 168.7 | 10.3 | 2.24 | 20 | 22 |
| X174-R1-placebo (4 draws) | 5,507 (cold) | - | - | 1.90 | 800 | 800 |
| X174-R1-rcc-noise (4 draws) | 5,353 (cold) | - | - | 2.75 | 800 | 800 |

Readings:

- Per refit: `placebo` 1,377 s per draw (0.99x the fit), `random_common_cause` with `noise_nodes`
  1,338 s (0.96x). Pass (1.3x). The learner is 93% of the fit's wall at L1; the library overhead
  (101 s per fit) is close to R0's.
- Peak memory at most 2.75 GiB total (`random_common_cause`, its noise columns), 5.49 designs above
  the input for the fit: inside the 3 GB and 8-design lines. CatBoost adds no memory chokepoint.
- Refits match `planned_refits` as at R0 (`future_treatment`'s two least-squares fits are an upper
  bound).
- **Default `refute(fit)` at R1: unusable class.** The default set refits about 60 times; 40 full
  refits (`placebo`, `random_common_cause`) at about 1,360 s plus 20 `subset` refits on subsamples
  put it between about 15 h and 23 h, over the 4 h line. The user guide states the cost before
  the call and names the cheaper options (see the usability row above), so per plan section 4 this
  is information for Eric, not a major. No new finding.
