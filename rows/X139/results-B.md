# X139 PR B results (plan 11.6)

Runs: cleverly-beta-plans branch `claude/x139-pr-b-run` at f87d069f, `rows/X139/evidence/pr-b/runs/`.
Cloud runner with 4 vCPU and 15.7 GiB, OMP 1 (`machine.txt`). Base 564c2de8 (PR A head). Candidate
0749ea70 (PR B before main was merged in). Fix 2fa1d7ae (the whole walk hands its initial fit
over; memory only).

| cell | gate | measured | verdict |
| --- | --- | --- | --- |
| 5.1 equivalence, `continuous_time_longitudinal` | plan 5.1 rule | regenerate false, no flips, worst scaled difference 5.6e-14 | pass |
| L1 n 2,000 p 20 | wall at most 0.8x base, paired | base 211.8, 267.0, 272.3 s; candidate 151.7, 149.5, 168.7 s; ratios 0.72, 0.56, 0.62 | pass |
| L2-base | refuses | refused | pass |
| L2 | completes under 13 GiB | 866 s, prediction 6.33 GB whole, max RSS 7.9 GB | pass |
| L2s, 0.25 GiB budget | frame bitwise equal to L2; traced peak at most the prediction; wall at most 4x L2 | same sha; 220.7 MB against 233.4 MB; 1.26x | pass |
| L3 rounded grid n 20,000 p 50 | walk_node seconds per cell within 1.5x L1; traced peak at most the prediction | 3.96e-7 against L1 mean 3.86e-7 (1.03x); first run 1.250 GB against 1.057 GB (fail, see below); on the fix 1.026 GB (prediction/peak 1.03) | pass on the fix |
| L4 guard against peak | prediction between 1 and 1.5x the peak | first run: n 2,000 whole at 0.83x (fail); on the fix: n 2,000 whole 1.025, 1.027; streamed 1.107, 1.125; n 300 1.17 to 1.18 | pass on the fix |
| L5 | completes under an 8 GiB budget | 834 s, walked whole (prediction 5.11 GB) | pass |

## The L4 and L3 failure

The first L4 run peaked at 1.20x the whole walk's price at n 2,000, and L3's traced run at 1.18x.
Phase tracing (n 1,000 and 2,000) showed five node states alive inside `walk_node` where the guard
prices four. `walk_node` deleted its own name for the initial fit, but `walk_blocks` passed it as
a bare argument, and CPython keeps a call's arguments alive until the call returns. Fixed in
cleverly-tmle 2fa1d7ae: the fit goes over in a one-element list that the walk empties. A witness
test (`test_the_walk_frees_the_initial_fit_after_its_first_step`) fails when the list is kept.
The rerun (`runs/perf-fix/`) leaves every frame hash unchanged and brings every peak under its
prediction. Its n 300 cells did not need a rerun, but they now measure at 1.17x. The first run's
n 300 whole cells (1.04x) carried the same extra state.

Main's underflow and non-finite refusals (9a1807ef, f81e70e9) were merged into PR B after the
candidate. They change only fits with a deep cell or a non-finite input, which none of these
cells has. The equivalence base and candidate both predate them.
