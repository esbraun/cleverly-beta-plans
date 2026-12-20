# R · Historical resource checks through X162

**Hold for independent design review and coordinator release. Request only the eight
fixed checks first.** This supersedes no earlier assignment. Keep
[the original pilot, including the failed import](../R-scale-pilot-results.md),
[seed-1 warning pair](R-search-warning.md), odds, historical and dose validation
outputs separate. No registered study or simulation. The law fixes the inputs to
a cost check. No truth, coverage or Monte Carlo SE is judged.

Use the [audit protocol](../../external-follow-up-audit.md), [handoff](../handoff.md)
and [VM guide](../../../guide/study-vm.md). From the audit directory at the
coordinator's reviewed, clean detached plans commit `REV` on one private unused
8-vCPU, 32-GiB Linux GCP worker with a one-hour lease, after launch approval only,

```bash
bash briefs/short.sh res-early-fixed "$REV" fixed
```

[short.sh](short.sh) checks pins, installs locked Python 3.13 with dev and study
extras and sets native numerical threads to one. Library
`e42b72ba6b8aea7dde178f4c02ab8eb85654a62e` read-only, src checkout only.
Plans sparse path `external-review/external-follow-up-audit` alone suffices.
[Dispatch](../probes/R/res_early.sh) fetches only the relevant historical plans
parents, extracts files outside both checkouts, verifies physical blob hashes
and logs the manifest. Use E's harness modules from [the source index](../R-scale.md)
even for X155. Its original harness uses identical data and learners. The
only routes.py difference from E is E's optional Workload.measure field, unused
in X155. No harness worker or historical timeout runs.

Each task uses `one`, fresh interpreter, GNU time, started only with at least
25 GiB available and a further 240 s reserved before 3,300 s shell elapsed.
Stop the process group below 3 GiB available or on surviving children.
The [driver](../probes/R/res_early.py) limits address space per process to
6,000,000,000 bytes for the four X155 narrow checks, 12 GiB for other fixed
checks and pilots, 24 GiB on subsequent releases. Sum RSS and PSS across
descendants at boundaries and at nominal 50 ms intervals. Record /dev/shm,
available RAM and aggregate threads, which include idle workers. Compare
absolute, above-input and above-pre-fit peaks separately. Include baseline and
stage before/after values. Sampling can miss short peaks. The RSS sum can
double-count mapped pages. Use PSS for the historical parallel comparison.
RSS ratios alone cannot establish independent allocations.

## First gate

| Case | Cap in seconds | Historical input and expectation |
| --- | ---: | --- |
| meter | 60 | Seed 0. One instrumented L0 fit, then one extra fit with ten retained 16 MiB float designs. Require counts 1 and 2 and both incremental tree metrics above eight designs. |
| counts100, counts300 | 420 each | X153-F2 plan_counts.py, one original width per process, nine plans each, n=100k, data seed 0. No fits. Capture searches, bound/exact status and notes. |
| widecodes | 120 | X154-F1 10k × 100 binary point frame, source seed 13. Change only category dtype to integer codes vs the prior wide pilot. Check width, estimated bytes and any named guard. Stop at first wrapped fit on admission. |
| mean, contrast | 90 each | X155-F1 p01 same seeded 600-row, three-node law and regimes. Narrow the analysis history to x001 alone, with empty time-varying adjustment blocks, for an admissible default dictionary. Check both planning and fit. No effect interpretation. |
| tensor, sieve | 90 each | X155-F2 p02 same n=600, seed 0. Two factors instead of eight, 49 tensor terms with and without the same sieve. Require successful plan and estimate below R-D4's 4,096-column cutoff. |

The cap sum is 1,380 s plus setup, retrieval and uploads. Expect minutes.
Inspect all exceptions the original scripts print or suppress. The planning
grid retains the original warning suppression and unused truth size 10k.
With encoded widths 355 and 1,051, expect greedy search fits
25 × w(w+1)/2 with cross-fitting, 16 × w(w+1)/2 without it. Ordered uses
25 × w plus its separate preorder. Inspect patience bounds, lasso, OAT
and the three DR plans separately. Compare search counts over 100,000
with the documented notice rule. This grid cannot show warning timing.
Use the separate paired entry probe for that. Read the original excessive
dictionary refusals alongside these positive controls. Neither check alone
licenses the guard.

## Subsequent pilots, all held

After independent review of these outputs and explicit release by group only,
use one new worker per group, same hardware, settings and pins. Substitute
an approved group name literally for GROUP in both places.

```bash
bash briefs/short.sh res-early-GROUP "$REV" GROUP
```

| GROUP | Cases and change within pair | Cap each in seconds |
| --- | --- | ---: |
| search | X153 p10 5k × 20 ordered and greedy, each in sample and cross-fitted. Measure reachable arrays and cache sharing. | 240 |
| trial | X154-F2 solver 600 × 20 codes vs categories, otherwise the original trial spec. | 600 |
| light | X155-F5 10k codes vs categories, X161 10k plug-in vs ATE, X162 10k multi vs binary. | 180 for X155, 210 otherwise |
| parallel | X150 10k CatBoost jobs 1 and 4. X157 10k serial two vs three tilts, then four jobs with default, 15e9 and 30e9 byte limits. | 420, 150 and 135 respectively |
| projection | X159 10k for 30 interactions modifiers, linear 70 and interactions 70. | 540 |
| rank | X160 3k × 100 with 100 candidates, discard vs retain. | 630 |
| dosecheck | X158 100k preflights only. Three routes, both bin settings, plus both study routes under 13e9 bytes in addition to their defaults. | 105 |
| dose | X158 six admitted-work pilots at 3k. Release only after the corresponding preflights. | 270 |

These are cold checks. Allow roughly 2–20 minutes per group excluding setup
and uploads. The largest group ceiling is 1,620 s. Original archived p06 and
p10 use Gaussian data seed 1, fit seed 0, LogisticRegression(max_iter=500)
and tracemalloc. Their historical text is preserved, with each loop restricted
to one case and additive path hooks. Only use their timings for feasibility.
The rest use archived route builders and seed 0 throughout, default categories
unless specified, p=100 unless specified, L0 first-five-column learners and
one job except where stated. The unused auxiliary sample is reduced to 1,000
after drawing the observed frame. Long and narrow positive controls retain
their original auxiliary settings. Do not combine clocks across probes.

Review the [larger checks and forecasts](R-res-early-large.md) separately.
No production, warm timing, confirmation or automatic expansion is released.

## Every assignment

Keep the runner active with foreground polling every few minutes until done,
including after a restart. Never end a turn mid-run. Save the environment and
each `re-TASK` packet immediately to private storage. The coordinator verifies
each SHA-256 and contents, then commits and pushes every checkpoint. Keep
`runs/wave-res-early-*.txt` and `runs/R-res-early/TASK.{jsonl,stderr,time,status}`.
Only summaries and historical stdout, no raw learner logs or frames. Inspect
the start, inputs, stages, exceptions, warning order, resources and finished
status even on zero exit. An entry stop is successful instrumentation only.
An inspect_refusal record needs manual verification of reason, alternatives
and fit count. Logged child calls measure completions, not attempted entries.
Confirm VM and disk cleanup.

On error, nonzero exit, cutoff or interruption stop and inventory all VM logs,
private packets and branch files. Retain partials. No result-driven reruns.
A ceiling is inconclusive. Resume only unstarted cases at the identical pins
after coordinator review on a fresh worker with a unique job suffix and
a fourth argument listing untouched names comma-separated. The runner changes
no inputs, thresholds, scripts or decisions. On a new design write a new brief.
