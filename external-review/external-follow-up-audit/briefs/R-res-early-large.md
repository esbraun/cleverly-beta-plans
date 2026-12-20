# R · Historical resource expansion candidates

**All held. No runner release or timing claim.** Apply [the first brief](R-res-early.md)
in full, including its pins, environment, one-hour worker, separate review,
sampling controls, foreground polling, per-case backups, push, recovery and cleanup.
Read the pilot packets before writing a release with the approved individual
names, Git SHA, actual forecasts and any narrowed set. Each worker accepts
exactly one large case, or one separate timing experiment. Replace JOB and TASK
literally from that release. Give every worker a unique lowercase alphanumeric
job suffix. No unreviewed ladder loop.

```bash
bash briefs/short.sh res-early-JOB "$REV" large TASK
bash briefs/short.sh res-early-JOB "$REV" warm TASKwarm
```

Those are alternative assignments. A large case is cold. A warm experiment
has its own cold lead-in, then three repetitions of fit and report within that
fresh process. No p06, p10 or bounded greedy warm case. The 2,500 s warm cap
covers all four observations. No warm dispatch without a separate timing
release. Use medians of the last three only. Never pool completed attempts
with timeouts or infer warm behavior from cold pilots. Use the same staging
for the paired variant. No registered studies or Monte Carlo verdict.

## Forecast and review before each release

The [inventory](../R-scale.md) links the earlier findings. Use their resource
figures only for planning on a different machine and pin. New observations
must supersede these priors. Expect seconds to minutes for light 10k steps,
minutes to tens of minutes at R0. Historical 100k direct curve with 17 bins
took 1,665 s. X154's 1k solver exceeded 2,400 s. X159's 70-modifier projection
exceeded 14 GB. Do not release those targets on historical evidence alone.

1. Verify every prior packet, pin, controls, unchanged numerical environment,
   measured input width, fitted counts, refusals, issued outputs and all
   stage boundaries. A missed control, unrelated refusal, empty report,
   truncated log, worker error, missing PSS, memory ceiling or time cap leaves
   the affected comparison unresolved. Investigate before advancing. Do not
   infer failure from an artificial address limit.
2. Increase just one size at a time. Match route, jobs, encoding, budgets,
   seed and fit options. For planning only, project positive wall and absolute
   peak tree RSS separately from the last completed rung, using at least
   linear growth with n at fixed width. Use the larger of linear growth and
   the steepest adjacent observed log slope when multiple rungs are available.
   Include peak virtual size against RLIMIT_AS before authorizing a tight fit.
   Price p growth against actual encoded/history widths and allow quadratic
   work for pairwise dictionaries. For the adaptive solver allow cubic work
   in retained width up to the smaller of training size and dictionary width.
   A single narrow pilot cannot bound a changed algorithm, width or guard.
3. Require twice projected whole-case wall inside the individual cap and
   twice projected RSS below 25 GiB, including concurrent workers. For warm
   use four fit/report costs, at least the previous high-water mark and
   account for endpoint retention. No use of nominal memory budgets as
   forecasts. When growth or a guard makes the next size unsafe, hold it.
   Any additional intermediate size requires a new reviewed brief.
4. For a growth claim require at least three completed matched sizes. Fit OLS
   on log resource vs log size. For overhead subtract the union of wrapped
   learner intervals in each fit. Keep report and planning separate. Label
   every extrapolation with observed sizes, resource definition and target.
   No exponents from nonpositive increments. Old thresholds include 3 GB
   incremental at R0, eight designs and the 8 GB extrapolation to 1M at p=100.
   Compare the original metric and [§7](../../external-follow-up-audit.md)
   separately, including stated costs, guard and runtime docs. Compare
   planned bounds separately from exact counts. Inspect discrepancies over
   2× even when an exact count was unavailable.

## Frozen case names

Braces denote alternatives, with no punctuation between the selected pieces.
Numbers in n ladders denote thousands except the literal widecodes row counts.
Run in increasing size. Where warm timing is authorized append `warm` to the
full case name. Input generation and code are in [the driver](../probes/R/res_early.py).

| ID | TASK and cap in seconds | Paired reading |
| --- | --- | --- |
| X150-F8 | cat{30,100}j{1,4}, 1,800 then 2,400 | Original R1 jobs4 ATE, CatBoost 500 iterations, depth 6, one thread in both arms. Check worker participation, shared memory, tree PSS and RSS above data per 356-column design. Require matching numeric output to 1e−10 absolute before interpreting the jobs pair. |
| X153-F1,F8 | cache{20,40}{in,cf}, 1,500. path{ordered,greedy}{in,cf}, 2,100 | p06 remaining 20k rows at both widths, p10 20k × 40. Only cross-fitting changes within strategy. Require p+1 full positions, no stored targeted fits or submodels, compare cache count to accepted positions vs 211 or 821 greedy candidates. Compare path-only arrays, cache bytes and the de-duplicated union. The p06 hook retains selectors. Never treat its peak as uninstrumented. |
| X153-F1,F8 | ct{10,30}{greedy,ordered}{in,cf}, 1,800. r0{greedy,ordered}{in,cf}, 2,400 | Categorical L0, p=100, R0 n=100k. For greedy stop deliberately after 711 cache misses. Inspect high-water and live entries after 356 and 711 misses. The first includes the intercept and first 355 candidates. Retries may hit the cache. Require evidence of eviction between steps. Prefix only, no full greedy run. Ordered uses the original full route when safe. No warning verdict. |
| X154-F1,F2 | solver{codes,cat}, 2,400. widecodes{300,1000,3000,10000}, 2,200 | 1k × 20 solver pair. Lasso path timer counts serial _RLoss.path calls including the all-row selected path. Compare solver, learner and residual overhead with up-front text. The optional p=100 codes admission ladder starts only if the fixed entry check reached a learner and review supports a bounded first step. |
| X155-F5 | riesz{30,100,300}{codes,cat}, 1,800 | Reconstruct the missing launch spec from X155-F5. Binary point ATE with DirectRiesz and Linear over x001–x070. Inspect each measured StageDictionary's width, joint-level shape, bytes and marginal storage. Use 72 columns for the original dictionary ratio and show encoded design separately. No assumption that every byte is a dictionary. |
| X157-F6 | ipsi{30,100,300}p100t{2,3} and ipsi100p{20,300}t{2,3}, 1,800 | Default budget, serial, five nodes with censoring, codes. Use the archived widest history denominator. Remove only the 0.5 tilt. Keep the n=100k,p=100 intersection once. |
| X157-F7 | {default,g15,g30}j4mid for 30k, {default,g15,g30}j4 and g15j1 for 100k, 1,800 | Compare forecast and available memory with tree PSS and RSS under budgets unset, 15e9 and 30e9 bytes. Verify 350 completed learner calls where applicable. Compare identical requests under different budgets and jobs against the same estimates and intervals. The current default reads this machine's RAM. |
| X158-F9 | {direct,direct17,curve,curve17,msm,msm17} followed by mem or auto, then n{10,30,100}, 2,500 | Direct only mem (13e9 bytes), study defaults auto. A 17 suffix sets bins, otherwise use default. Check the ten gate outputs before larger work. A refused request stops there. If the explicit study budget is admitted, the extra {curve,curve17,msm,msm17}memsmall pilot (3k, 270 s) must precede its mem ladder. Check plan when present, entry, 20 expected L0 calls, warning, peak and cost. No comparison of different bin settings for equality. |
| X159-F5 | {inter30,linear70,inter70}n{30,100}, 2,400 | At 70 modifiers change only interactions vs linear. Widths 466, 71 and 2,486 respectively. Plan, fit, summary, heterogeneity test, curve and interval calls retained. Compare incremental memory per basis matrix and show the original encoded design too. |
| X160-F2 | rank{10,30,100}keep{0,1}, 2,400 | Original rank100 with 20 binary inputs and 80 added candidates, seed 160. Plan sampled from entry. Compare pre-fit, planning, fit, retained and report peaks, m vs zero kept fits, ordered keys, counts, psi and adjusted p-values within 1e−10 absolute. |
| X161-F1 | {plugin,ate}{30,100,300}, 1,800 | Match L0 ATE with plug-in learned value on identical frames. Inspect the difference in peak increment divided by 8n × 356. The two targets need not agree numerically. |
| X162-F2 | {multi,binary}{30,100,300}, 1,800 | Reconstruct the archived natural mediation command. Five continuous mediators vs one binary via the law's mediator switch. Compare bytes per row, largest observed learner design and historical design. Include the temporary save size separately. |

Every result remains subject to auditor interpretation and independent review.
Use full-precision fields for numerical comparisons. A rounded or truncated
report is insufficient for an equality verdict. Resource and fit-count
controls do not verify statistical validity.
