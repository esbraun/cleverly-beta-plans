# B2 wide marketing journey · excluded pilot and proposed main

This is a single synthetic customer dataset per size. The pilot checks the code, guards,
counts, and feasibility only. Do not use either size to judge bias or coverage. There is
no Monte Carlo decision, alarm, MCSE or promotion to supported evidence. Resampling
inside the package is part of the public workflow. It does not replicate this exercise.

## Release and assignment

The source pin is `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. The coordinator records a
clean, pushed plans SHA on `external/follow-up-audit-2026-12-19`, the independent design
review and release, launcher budget and expiry, assignment and worker identity.
Use only the dedicated private budget launcher on GCP. No local execution or library
changes. Stay on the source environment of [short.sh](short.sh) with the study extra
for CatBoost. Require 8 available CPUs and a 32 GiB worker, one running stage at a
time. Environment and subprocess records must show the actual OS, dependencies,
source path, pin, memory and thread settings. Keep all previous B2 and H files.

Once released for pilot only, the coordinator dispatches the following from
`external-review/external-follow-up-audit/` with `sha` set to the assigned plans SHA.

```bash
bash briefs/short.sh b2-pilot-a "$sha" 10300 ate,ep,rule,gain,rank,refute
```

Each part calls [wide.py](../probes/B2/wide.py) with **10000** and the named stage.
The supervisor wraps each as follows, with the output directory created first.

```bash
one "b2-$n-$stage" "runs/B2-wide/$n-$stage" 1200 probes/B2/wide.py "$n" "$stage"
```

Reserve three hours for the pilot assignment including setup, upload and inspection.
Allocation estimate before pilot is several minutes per original fit and a longer
sampled refutation. The analogous binary point fit in
[H's pilot](../runs/H-ladder-pilot/point-L1-10000-100.jsonl) took about ten seconds
at a third of the width. This is a scheduling reference only. Multiclass models,
by-arm regressions and the draw stage have different costs.

**Hold all larger rows.** Main would use the same six independent commands at
`n=1000000` with the outer limit 3570 seconds per stage. Require a separate reviewed
release with pilot-based time and memory estimates and assignment splits before
running anything larger. In particular check the sampled refutation against the time
for 61 rather than 10 refits. If a stage cannot fit safely, seek a separate reviewed
assignment for the remaining ladder 30000, 100000, 300000 rows at 300 columns,
retaining earlier observations. Fit log time or log tree peak against log n for the
same completed scope only. State all input sizes and label extrapolations. Never
combine pilot and main refutation times without accounting for the changed draw
count. Do not trigger another attempt after a refusal, timeout or failure.

## Fixed inputs and checks

[wide_cell.py](../probes/B2/wide_cell.py) runs once per stage as a fresh process.
Seed 119 controls generation, model seeds, folds, refutations, multiplier and
half-sample draws. Use the original B2 law, a non-default permuted index, x uniform
on [−1, 1] plus 299 independent standard normal features, randomized equiprobable
a in {0, 1, 2}, and independent t(3) noise. The two auxiliary binary candidates
and score=x are outside the 300-column adjustment set. The raw outcome is
`a*(.4+x)+noise`. Cross-fitting it without known bounds should refuse before
learning. Do not infer support from observed extremes. The separate bounded
experiment replaces the noise by its symmetric clip at ±20 and uses the declared
range [−22, 23], covering [−21.2, 22.8]. Symmetry leaves the conditional mean
`a*(.4+x)` intact. Every bounded digest should agree at a fixed size across stages.

Each nuisance is native CatBoost with 500 iterations, depth 6, eight threads,
no file writes and zero verbosity. Keep one fold worker and two folds, as in H's
large-data fit. Each customer gets predictions from a model trained on the other
half. The rule value is specific to this training size. This changes the fold count
from the small B2 walkthrough. BLAS, MKL and OpenMP settings stay at one. A
pass-through counter on each CatBoost class's fit method records calls in the
disposable child. Its signature and returned value are preserved. Counts are for
these models only. This is a workflow check, with no repeated warm timing claim.

| Stage | Expected checkpoints and deliberate controls |
| --- | --- |
| ate | Raw planning and fitting should each name q_bounds and do zero fits. Bounded planning and estimation should show four fits and the two experimental ATE rows in order, population .4 and .8. Reject swapped labels. Read support, assessment and notes on forest. Expect E-value ambiguity. Verify the 2 vs 0 omitted-confounding center at zero and strictly wider bounds at .05 on both axes. Compare the saved table, summary and n exactly, and reject a changed estimate. |
| ep | Identify arm 2 vs 0. Expect two propensity and six outcome fits. Cosine capacity 12 accommodates the measured schedule of six terms per component at 10k and twelve at 1M. Inspect five predictions against .8+2x. Verify the experimental label, row alignment and failure of reversed predictions. Expect interval refusal. Inspect the plot notes. |
| rule | Four fits, fold-evaluated value. Compare realized arms with their names and each assigned conditional mean with the row oracle. Verify saved replay and a reversed assignment control. The x-specific oracle chooses arm 2 above −.4 and arm 0 below. Integrating 2 max(0,.4+x) yields .98. A noisy estimate may exceed this, and learned policies can do worse. |
| gain | Preview the underlying ATE only, four fits. Use the external x score on 2 vs 0, quintile grid, 2,000 half-samples and a 1 GiB draw budget. Check the experimental label, both plots, TOC(1)=0 and gain(q)=q*(ATE+TOC(q)) within 1e−10. Reverse the gains to break alignment. The mean x among the top q equals 1−q. Population TOC is 2(1−q), AUTOC integrates it to 1 and Qini integrates q times it to 1/3. |
| rank | Twelve fits. Use native a and two independent nulls email and sms, adjusting for the same 300 columns in each fit. Drop fitted objects. Expect four rows with effects .4, .8, 0 and 0 by name, experimental multiplicity support and finite adjusted probabilities. Reject a missing row. Compare native arm results by label against ate, irrespective of sorted output. |
| refute | Recreate the same four-fit ATE and compare with ate. Preview full default cost on 2 vs 0, 60 refits or 240 learner calls. Run the default three tests only on the documented sample_limit=2000 route. Pilot uses three draws each. Main uses twenty each. Include the sampled baseline, for 10 or 61 refits and 40 or 244 learner calls. Compare each reference with this sampled fit. Inspect failures, warnings, draw counts, a missing-draw control and verdict scope. |

Read all warnings, raw numbers, mismatches and diagnostics. Retain the full
distinct warning texts and counts. Compare every printed ranking adjustment
set before truncation against all 300 names and a missing-column control.
The reversed rule checks saved replay only. It cannot verify policy training or
the original assignments. These numerical population
references are descriptive. They are not tolerances for a noisy finite sample.
The sampled tests have no power to clear the full-size pipeline. Neither a fixed
preflight nor one draw licenses an empirical inference claim.

## Memory, exits and recovery

The million-row float64 matrix alone occupies 2.4 GB (2.24 GiB). A half training
design adds roughly 1.12 GiB before any conversion, counterfactual data, predictions,
native working space or persistence. The external cap is about 10.7 input matrices
including interpreter and all child state. This ratio is not a copy count. Keep
rank candidates sequential and discard their fitted objects. Save and load only
the arm result and learned rule within their own stages. Temporary files stay on
worker disk. The [memory guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/run-time-and-memory.md)
excludes learner workspace from the estimate and has no equivalent guard for EP
or learned rules. The gain budget bounds only its resampling step.

Require 27 GiB available and 12 GiB free scratch before every stage. Sample the
child tree every 20 ms. Kill on 24 GiB combined RSS or under 5 GiB available,
or after 1,140 seconds for pilot and 3,450 for a larger stage. Polling can miss
short peaks. Preserve the separate outer GNU time and watchdog records. Read
code 77 as host preflight or resource stop and 124 as timeout. Code 2 records
an unexpected library refusal, 3 a completed check mismatch, 1 an unhandled
error, and 128 plus signal a killed child. A valid zero needs all expected
records, no failures, and a completed and exit pair. Investigate stopped stages
from the last flushed step. Never call an external stop a library OOM.

Sol keeps the session active to completion with foreground sleep and checks
every few minutes. Never end the turn mid-run. Preserve each environment and
stage snapshot as soon as available, including partials. The coordinator verifies
private hashes, paths, source cleanliness, parameters, statuses and records, and
commits and pushes each checkpoint on the assignment branch. Check both live
workers and all backed-up or local partials after an interruption. Resume only
unstarted stages under a fresh assignment and unique snapshot prefix. Preserve
every started result. Report raw records without reinterpreting or changing
parameters, seeds or thresholds. Verify backups before deleting the worker and disk.
