# X190 paired assessment cost declaration

The question is how much the complete first and repeated point assessment cost on the
audit law, which work is avoidable and whether the candidate preserves the seeded
reading. This is descriptive engineering evidence. All correctness checks gate the
run. No timing, memory, calibration, power or support threshold gates publication.
No new estimator, R comparator, validation-grid row, inference or study registration.

## Frozen execution

[Driver](benchmark.py) and [design test](test_design.py). Use the plans commit and
candidate library commit frozen in the separate runner brief. The baseline is
`6a08da3dad963ac066f1ece5abcb7a0e8b53be9c`. Use one GCP machine, one serial job
and clean lean library checkouts at those exact revisions. Use the candidate
environment's Python 3.13 with psutil installed for both, with no import hook that
overrides PYTHONPATH. The driver verifies loaded module locations. Allow one
single-thread CPU-hour initially and extend for completion if necessary. No local
measurements. Independent design review and remediation precede any smoke or run.
The candidate also needs implementation review before measurements.

In the plans checkout with the brief's environment loaded, run these commands in
order, stopping on any error. Read the smoke result before proceeding to full.

```bash
"$PY" rows/X190/test_design.py
"$PY" rows/X190/benchmark.py --base "$BASE" --candidate "$CAND" --candidate-sha "$CAND_SHA" --output "$O" --stage smoke
"$PY" rows/X190/benchmark.py --base "$BASE" --candidate "$CAND" --candidate-sha "$CAND_SHA" --output "$O" --stage full
```

Start with empty scratch `$O` outside the checkouts. Keep stdout and logs outside it.
Commit all JSON to `rows/X190/evidence/`, preserving names. H2.json is followed by
`{smoke,full}-{H1,fault}-{base,candidate}-{mode}.json`. Copy checkpoints after
each finished process and at least hourly as specified in the brief. Each checked
iteration updates a partial file atomically. After interruption restore all JSON and
repeat the interrupted command on the same machine and inputs. The driver rechecks
completed cells, preserves interrupted partials and starts an unfinished process at
its cold iteration to avoid mixing cold and warm reads. It refuses recorded errors,
changed pins or environment differences. On a correctness failure preserve the error
and data, stop and return to the row owner for diagnosis and a reviewed correction
before any rerun. Never select a repeat or rerun for a better time.

## Cells and controls

Reproduce [H1](../../external-review/external-follow-up-audit/probes/H1/point.py).
Each process generates a single frame with NumPy default_rng(402), 100 independent
standard normal columns x0 through x99, independent fair binary a and independent
uniform noise on (-1, 1), in that order. Set y = 0.5 a + tanh(x1) + noise. The
ATE is 0.5 and the treatment mechanism is 0.5. Use point ATE reference 0, all 100
adjusters, Q bounds (-2, 2.5), two folds, n_jobs=1 and random_state=402. Linear
regression Q and logistic regression G take the first five columns of their
respective design matrices with sample weights. The fault still fits G but returns
(0.8, 0.2) for every prediction. These learners reproduce a workload only.

| Process group | Rows | Approximate training rows per fold / per arm | Iterations per mode |
| --- | ---: | ---: | ---: |
| [H2](../../external-review/external-follow-up-audit/probes/H2/inspect_assess.py) baseline first, cumulative cProfile of assess only | 10,000 | 5,000 / 2,500 | 1 |
| Smoke H1 and fault separately | 2,000 | 1,000 / 500 | 2 |
| H1 timing | 100,000 | 50,000 / 25,000 | 4 |
| Fault timing | 10,000 | 5,000 / 2,500 | 4 |

Run H2 once before smoke. Within each stage run baseline before candidate. Each
revision, cell and mode starts a fresh interpreter. Both revisions time default
and explicit include_refits=False in separate processes. Candidate adds deferred
(include_redraws=False), preview alone and recovery (deferred then full then full).
Every iteration fits anew. Timing modes call the same assessment twice on that
fit. Deferred repeats can reuse operation caches while bypassing aggregate caches.
Preview never precedes a timed first call. H2 attribution stays separate from
unprofiled measurements.

These are deterministic replays with matched inputs, including the fault. Repetition
measures runtime variability. There is no sequence of independent statistical
replications or stochastic acceptance band. As a prospective sensitivity check,
consider just the treated member in the planted cell. Its score is 0.2 and ties
give at most two groups (one rank per fold). The probability the treated fraction
is below 0.4 is at most exp(-0.02 n) by Hoeffding. Otherwise the observed Wald
statistic is at least n × 0.2² / 0.16 by Cauchy-Schwarz. Even allowing for the
1e-9 tie tolerance, a matching redraw needs at least one group of size m with
absolute count deviation at least 0.19 sqrt(n m / 2). Conditional on fixed groups,
the redraw is Bernoulli(0.2), so union over tails, groups and 2,000 draws bounds
this chance by 8,000 exp(-0.19² n). With zero exceedances 1/2,001 is below
0.05/5. The design test sums both bounds at both sizes, below 1e-16 jointly.
Replays use identical draws. This calculation addresses the fault's visibility
under the law, conditional on executing the intended diagnostic, and makes no
claim about learned-score calibration or general program reliability.

## Measurements and gates

- Set native thread variables to one before scientific imports and check detected
  pools before fitting and after each iteration. Record package versions, capacity
  and limits without machine identifiers.
- Measure elapsed seconds with perf_counter from study creation through estimate,
  then each complete call separately. Record parent plus recursive child RSS bytes
  at phase boundaries and sample every 20 ms. Maxima are sampled absolute peaks
  and can miss spikes. Exclude generation, imports and report inspection from
  wall times. Count two fits per Q and G with training sizes summing to n for
  each and zero fits elsewhere.
- Instrument _member_draws, _case_control_draws and _smd_null_draws separately.
  Require two ordinary calls of n rows × 2,000 draws on first full or restored
  use only. Require zero calls elsewhere, including complete cached reads.
  Check cold preview members, reference, family, units, residency and both bounds
  against baseline. Unlimited retention gives 400 million H1 indicators.
- Compare each estimate and full answer to the first baseline default in its
  cell, including repeat, cache and recovery. Compare validation pass, ordered
  surface statuses, attention, omissions, nuisance findings and codes, and all
  calibration fields including groups, seed, statistics, threshold inputs,
  exceedances and p-values. Require both nuisance payloads to agree, seed 402,
  two tested members, redraw reference and plus-one p-values. Numeric float
  agreement uses math.isclose with absolute 1e-12 and relative 1e-11. Discrete
  fields and strings must match exactly. Reject nonfinite readings.
- On the fault require constant planted scores, an actual member flag, the code
  inverse_weight_finding and nuisance attention. Deferred calls must have no
  nuisance payload, both statuses deferred, blocked validation, one visible
  nuisance omission, no nuisance attention and unchanged unrelated statuses,
  attention and omissions. See the design test's negative controls.
- Publish every iteration, pairing by index. Report the cold iteration and the median of three warm iterations
  separately, first minus fit and first divided by fit computed within iteration,
  redraw seconds, remaining wall time after subtraction, cached, deferred and
  preview time, fit counts, RSS and any residual excess even if unfavorable.
  H2 and smoke are excluded from headline timings. No extrapolation to other
  sizes, hardware, workloads or finite cache budgets.
