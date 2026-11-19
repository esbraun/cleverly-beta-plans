# X106 part J3 acceptance packet: survival DR-TMLE, weights plot, regimen MSM, learned rules

Procedure template (`external-review/scaling-assessment-2026-11-14/review-procedure.md`,
"Acceptance packet and reviewer verdict"). Comparison plan: [rev 3](comparison-plan.md); design
review [1](design-review.md) (J3a REVISE on its time cell, fixed in rev 2; J3b, J3d READY; J3c
agree); [implementation review](implementation-review.md) (J3b READY, J3a and J3d REVISE on
witnesses and one mypy error, every finding remediated before the sentinels were recorded).
[Acceptance review](acceptance-review.md): ACCEPT for J3a, J3b and J3d, AGREE for J3c; its six
minor findings ask for disclosures in this packet and the evidence folder, made below
("Deviations and timeline").

```text
Components / public entry points / owner:
  J3a SurvivalDRTMLE(...).fit (drift.fit_coefficients carried products and released
      regressions; _kernel._bin bincount; _kernel._loo_error shared right index and
      all-finite exit).
  J3b cleverly.plotting.weights on a LongitudinalResult (private _weight_summary replaces
      four (n, T) NodeWeights arrays per regimen).
  J3c regimen MSM: assessed, below practical threshold, no change.
  J3d LTMLE(LearnedRegimen()).fit (int8 rule codes, record built before the recursion, the
      recursion carries codes and split only).
  Owner: cloud thread "Trim survival DR-TMLE, MSM and learned-rule retention"; reviews: Opus
  medium subagents.
Baseline / candidates (sentinel heads) / evidence:
  70ccd44 / J3a 51635a3, J3b e737bd8, J3d 811fa17 / rows/X106/J3/evidence/2026-11-18/
Claim: optimization acceptance for J3a (time), J3b (time and memory), J3d (memory); J3c
  assessed below threshold.
Mode: J3a and J3d equivalent, bitwise; J3b display-only (export bytes and notes identical) with a
  bitwise helper.
Machine: 4 cores, 15 GiB, Python 3.13, NumPy 2.5 (environment.json); threads at 1, each child
  pinned to one core, at most three cells at once on cores 1 to 3 (the plan allowed two; see
  Deviations).
Scope: J3a public fit at 10k, 100k, 300k (gates), 100k T = 10 and 1m (descriptive); J3b prepared
  pickles at 10k T = 2, 300k T = 6 (gates), 1m T = 6 and 300k T = 12 (descriptive); J3d public fit
  at 10k, 100k, 1m V = 10 (gates), 1m V = 3 (descriptive). Excluded: guard=() survival fits
  (hazard LTMLE, untouched), the continuous-time weights plot, observation weights (refused).
Library decision: NumPy only (bincount, take); no dependency.
Verdict per component: J3a accept, J3b accept, J3d accept, J3c assessed below threshold.
Rollback: each subpart is one PR touching one or two modules; revert that PR. Follow-up owner:
  X106 J2 (the per-horizon hazard_clever copies). J3c reopens if J2 removes the step retention
  and the MSM's stacked copy becomes the fit's peak.
```

## Gates

Every counted pair completed, every run imported its own worktree and matched its arm's
sentinel and head (`isolation_all`), and every pair's digest was equal between arms
(`bitwise_all`), in the pilots, acceptance, trace and descriptive runs alike. Counts from rev 3.
Ratios are geometric means of paired ratios; bounds are 95%.

| cell | pairs | statistic | value | bound | gate | verdict |
| --- | ---: | --- | ---: | ---: | --- | --- |
| J3a 300k T = 6 time | 15 | base/cand | 1.123 | lower 1.108 | at least 1.05 | pass |
| J3a 300k peak RSS (polled; `ru_maxrss` equal) | 15 | cand/base | 0.926 | upper 0.934 | at most 1.02 | pass |
| J3a 100k T = 6 time (bounded) | 7 | cand/base | 0.868 | upper 0.916 | at most 1.00 | pass |
| J3a last-horizon `target_drift` traced peak, 100k | 1 per arm | MiB | 215.9 to 151.1 (1.43x) | | at least 1.3x | pass |
| J3a 10k time | 12 | cand/base | 0.892 | upper 0.922 | at most 1.10 | pass |
| J3a 10k incremental RSS | 12 | cand/base | 0.917 | upper 0.932 | at most 1.05 | pass |
| J3b 300k T = 6 construct | 7 | base/cand | 2.620 | lower 2.389 | at least 1.4 | pass |
| J3b 300k traced peak of the call | 1 per arm | MiB | 134.2 to 11.2 (12x) | | at least 5x | pass |
| J3b 10k T = 2 construct (median of 5 warm calls) | 7 | cand/base | 1.087 | upper 1.309 | 1.10, or mean difference under 0.05 s | pass on the floor (+13 ms on 0.15 s) |
| J3b 10k incremental RSS | 7 | cand/base | 0.989 | upper 0.990 | at most 1.05 | pass |
| J3d 1m V = 10 peak RSS (polled) | 7 | base/cand | 1.318 | lower 1.309 | at least 1.2 | pass |
| J3d same pairs, `ru_maxrss` | 7 | base/cand | 1.337 | lower 1.328 | reported | |
| J3d 1m time, same pairs | 7 | cand/base | 0.996 | upper 1.022 | at most 1.15 | pass |
| J3d whole-fit traced peak, 1m | 1 per arm | MiB | 1,174.8 to 753.8 (1.56x) | | at least 1.25x | pass |
| J3d 100k V = 10 time (bounded) | 7 | cand/base | 0.979 | upper 1.047 | at most 1.15 | pass |
| J3d 10k time (median of 5 fits) | 24 | cand/base | 0.971 | upper 1.016 | at most 1.10 | pass |
| J3d 10k incremental RSS | 24 | cand/base | 0.855 | upper 0.862 | at most 1.05 | pass |

Sources: `accept.jsonl` (acceptance), `trace.jsonl` (deterministic `tracemalloc` runs),
`pilot.jsonl` (labels `pilot` and `pilot-r5`), recomputed with `stats.py CASE N LABEL STAGE
THRESHOLD [--candidate-over-baseline] [--metric ...] --out <file>`.

The J3b 10k cell is the one that passes on the floor: its upper bound 1.31 exceeds 1.10, and the
mean paired difference is +13 ms on a 0.15 s call (upper 95% bound of the paired difference
0.042 s, so it passes the floor read as a bound too). Part of it may be real: the candidate builds a
hazard fit's `scored_nodes` twice (in `_resolve` and `_node_summaries`), which the plan names in
"what remains". The 10k reading of J3b and J3d (median of five warm calls, part F's R1) was decided
after the single-call pilots asked for 134 and 103 pairs and before their acceptance pairs ran; it
is recorded in rev 3, committed after those pairs ran, with the rules and limits unchanged.

## Deviations and timeline

All times 2026-11-18 UTC, from the file and record timestamps.

- Pilots ran with the harness as committed in rev 2 (`pilot.sh`). `child.py` then gained the
  `--repeats` option (17:08) for the 10k re-pilots; no other case changed. `drive.py` gained the
  poller fix after every counted run (17:44); the evidence copies are those later versions.
  Records do not store `repeats` or the core; the review confirmed repeats 5 from the stage
  sample counts and every arm order from its planned seed.
- The 10k re-pilots (`pilot-r5`) were scripted in `accept.sh` before any acceptance data existed.
  The J3b and J3d 10k acceptance pairs ran 17:10 to 17:14 from a third lane run by hand
  (`lane-10k.sh` records its command; `accept-lane3.log` its output); rev 3, which records the
  median-of-five reading and J3b's seven pairs on the floor, was saved at 17:15, after them. The
  reading copies part F's R1 and the counts follow from the rule, with the limits unchanged.
- Three cells ran at once (cores 1 to 3) where the plan allowed two. Each child had its own core
  and the 15 GiB machine never neared the 12 GiB guard; the paired ratios show no disturbance.
- The pickles' sha256 is recorded in each weights record and was compared afterwards with
  `pickles.sha256` (all 52 match), not checked by each run before timing (R1-8 asked for a check).
  `pickles.sh` records the commands that wrote them, each with the baseline arm.
- The deterministic `tracemalloc` runs drew an arm order (seeds 91 to 93) where the plan said
  baseline first, and the descriptive J3a 1m pair used seed 94; neither is in the plan. A trace
  statistic is one deterministic run per arm, so the order does not enter it.
- The J3a memory guard ships at `16τ` and 1.5x (plan updated in this revision); the J3a sentinel
  hashes `fit_coefficients` and `_bin` only, with each run's worktree head checked against the
  declared commit; all four worktrees are clean at those heads.

## Descriptive cells

| cell | pairs | time base to cand s | ratio | `ru_maxrss` base to cand MiB |
| --- | ---: | --- | ---: | --- |
| J3a 100k T = 10 | 3 | 80.2 to 71.8 | 1.117 | 1,220 to 1,108 |
| J3a 1m T = 6 | 1 | 318.2 to 298.7 | 1.065 | 4,965 to 4,407 |
| J3b 1m T = 6, 3 of 7 regimens | 3 | 2.99 to 0.69 | 4.34 | 9,258 to 9,267 (the pickle load) |
| J3b 300k T = 12, 3 of 13 regimens | 3 | 2.29 to 0.51 | 4.56 | 9,819 to 9,818 (the pickle load) |
| J3d 1m V = 3 | 3 | 11.9 to 11.1 | 1.073 | 905 to 811 |

J3b's ratio grows with n and with T as the removed `T²` share reads predict. J3b's cold first call
(descriptive, recorded per run in the `cold` stage) fell from about 1.1 s to 0.3 s at 1m. Two
descriptive runs (J3b 300k T = 12 candidate pair 1, J3d 1m V = 3 baseline pair 2) have a polled
peak far below their `ru_maxrss` (211 and 212 MiB against 9.8 GiB and 905 MiB): the poller stopped when a
child process exited between listing and reading. No counted run is affected (every acceptance
and pilot run's polled peak is within 10% of its `ru_maxrss`); the table above uses `ru_maxrss`,
and `drive.py` in the evidence carries the fix (skip a vanished child, keep polling).

## Semantics

- J3a: bitwise end to end. Fast-suite witnesses compare `target_drift` (plain, held censoring
  nodes 0 and 3, held treatment, `drift=False`, the `regress` device) and the public fit with the
  same calls run on verbatim baseline code; `fit_coefficients` at τ = 1, 2, 5, 8, 9; `_bin` and
  `_loo_error` on gapped and ungapped inputs; mutation controls (carried product start, one-ulp
  factor, early exit on `finite.any()`, `release_all` removed); observation weights still refused.
- J3b: PNG, SVG and `notes(fig)` bytes equal in every run here and on 24 calls over 11 routes in
  the implementation review; every summary field equals the `NodeWeights` value on 12 routes,
  including zero data weights and moved shares that differ by node; `node_weights` byte-equal to a
  verbatim copy; the plot never calls `node_weights`.
- J3d: bitwise record (int8 `fold_rules`, `fold_blips`, shares, quantiles, disagreement) against a
  verbatim baseline record on float codes, at the default, five-fold and `n_jobs=2` settings, on
  folds that treat nobody and folds with nobody at risk, and on float codes (the study law's
  path); the recursion receives the int8 codes without blips, after the record.
- No study regenerates: no fitted number, selection, warning or RNG draw moves.

## Claim

J3a, J3b and J3d pass every gate on bitwise (J3b display-identical) output. J3a cuts the survival
DR-TMLE fit by 11% at 300k, T = 6 (lower bound 1.108x) and its last-horizon transient by 1.43x;
J3b makes a warm weights plot call 2.6x faster at 300k and its call's traced peak 12x smaller; J3d lowers
the learned-regimen fit's peak RSS by 1.32x at 1m, V = 10 with no time change. J3c stays
assessed below threshold. Handed to J2: one `hazard_clever` matrix per arm across horizons.
