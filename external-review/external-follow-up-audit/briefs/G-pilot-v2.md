# G · Independent refutation calibration pilot, revision 2

This revision supersedes [G-pilot](G-pilot.md) before execution. It adds stage guards,
draw-identity verification, mutation counts and reassignment diagnostics. It applies
the survival study's gross-error benchmark to both of its verdicts. The laws, controls,
seed schedule, sample sizes and pilot draw budgets are unchanged.

Proposed for independent design review before any run. Library pin
`e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. The coordinator records the pushed plans SHA
containing this brief and [the probe](../probes/G/calibration.py) before dispatch on
`external/follow-up-audit-2026-12-19`. Follow [handoff](../handoff.md) and
[the VM guide](../../../guide/study-vm.md). No library writes or registered study runs.
Only the pilot commands below can be released after review. A main run requires timing,
another frozen brief, independent review and a separate runner.

## What gets a level check

All line references below refer to the pin. The inventory comes from
`docs/user-guide/refutation.md:557–575`. The reference table is
`docs/technical-reference/validation-methods.md:3952–3969,5337–5399`. The verdict on a
refutation and the support label on its original estimate are distinct. Save both.

| Test | Reading and decision to measure | Code under src/cleverly/validation |
| --- | --- | --- |
| placebo | Two-sided p < .05 from the mean of 20 refits against zero. Input effects can be nonzero. No claim about finding hidden confounding. | `_readings.py:99–145`, `refute.py:5770–5799,7095–7155` |
| negative_control_outcome | The control fit's own p < .05 against zero. Check the actual p. A skew or MOVER inversion can report a normal-equivalent z. | `refute.py:7444–7524`, `../inference/influence.py:2394–2442` |
| future_treatment | Same threshold on the history-adjusted control's p, descriptive only. The control must precede the second decision with no feedback or causal path to it. | `refute.py:5685–5733`, technical reference 5243–5277 |
| subset | 20 draws of 70%. Report both tails combined at .05. Point and panel verdicts withdrawn. Survival retains a verdict with documented size .076–.093 and a looser gross-error gate. | `_readings.py:181–258`, `refute.py:5195–5220`, `_interpretation.py:1739–1829` |
| dummy_outcome, simulated_outcome, plasmode | At 400 draws count failure of any 95% interval to fit inside its band. Measure false failures and detections. The reference reports about .07 joint failures under a correct Gaussian mean. | `refute.py:4631–4705,4760–4804`, `_readings.py:408–529`, technical reference 5384–5428 |
| reassignment | Exactly 400 draws. Count confident failures only. An eligible reading must lie wholly outside its band. Never count silence as a pass. | `_reassignment_test.py:349–404`, `_interpretation.py:2820–2927`, technical reference 4251–4310 |
| random_common_cause, bootstrap_stability, bootstrap_measurement_error | Descriptive shifts and spreads. The measurement rank tail compares perturbed draws to the original estimate. No size or power promise. | `refute.py:5103–5137,4345–4437,4494–4552` |

Check each actual rung. Intended L2 cases use five folds for point and SDR placebo and
negative controls, ten for continuous survival, and the documented draw counts. See
`_interpretation.py:1396–1439,1587–1635,1798–1826,2887–3025`. Record scope departures,
withheld readings, failures and warnings. Do not turn descriptive readings into verdicts.
This samples configurations for all 11 test names. It does not cover every learner,
band-rank dose, weighted, clustered or missing-data route.

## Laws and controls fixed before the pilot

Each sample has independent rows. W, U, V and X denote independent fair signs, e and e'
independent uniform errors on [−√3,√3]. All primitive draws are independent except where
explicitly paired. Only W is adjusted for unless stated. For point and first panel treatment
draw A with probability .5 + .1 W + .25 U. Averaging over U gives g(W) = .5 + .1 W,
representable by an intercept and W in a logistic model. In every clean control, A and
the control are conditionally independent. In the planted control the conditional difference
in mean U is .25/g + .25/(1−g) = 25/24, by summing over the two signs. The causal effect
on a prior control stays zero. The observed adjusted contrast changes.

* **continuous** and **binary**, n = 2,000 each. Point TMLE of arm 1 minus arm 0.
  Continuous Y = .6 A + .6 W + e, true ATE .6. Control .6 W + e' versus the same plus U,
  adjusted contrasts 0 and 25/24. Binary Y has probability .4 + .1 W + .2 A, ATE .2.
  The four probabilities .3, .5, .5, .7 have additive logits. A shared uniform draws binary
  controls with probabilities .5 + .1 W and .5 + .1 W + .28 U. Contrasts 0 and .28 × 25/24.
* **panel**, n = 1,000. Two-node SDR with no censoring. After A draw L = ±1 with
  P(L=1) = .4 + .2 A. Draw B with probability .5 + .1 L + .25 V. Regress
  Y = .5(A + B + W + L) + e on the observed history. Always minus never is
  1 + .5(.2 − (−.2)) = 1.2. Baseline controls as in continuous. The later controls
  .6 L + e' and .6 L + e' + V use a new error. Adjust for W,A,L. Their conditional
  contrasts are again 0 and 25/24. Omitting L would leave a path in the clean case.
* **survival**, n = 1,000. Fair treatment, independent standard normal baseline,
  independent exponential event and censor times with rates 1 and .2. Conditional on A,
  event cause 1 has probability .25 + .5 A independently of time. Other events are
  cause 2. At .8 the risk difference for cause 1 is .5(1−exp(−.8)) by multiplication.
  The expected fraction of observed events by .8 is 1−exp(−.96), from integrating
  exp(−1.2t) through .8 and dividing by its integral through infinity. Use default
  ContinuousSurvivalTMLE learners, switched variance, 10 outer and 5 inner folds.
* **All four** use placebo versus a temporary mutation keeping 50% of assignments
  stale, selected uniformly afresh per draw. Shuffle the rest, or retain the kernel's other
  trajectories on the panel. The clean replacement ignores the original outcome and W.
  The stale half retains a sizeable original contrast. Report the actual detection rate.
  Recompute t from draw mean and SD. For subset recompute rho from draw SD divided by
  original SE times √((n/m−1)n/(n−1)). Compare 19 rho² to both tails of chi-square(19).
  Halve and double the input SE on the same draws, hence use 2 rho and rho/2.
  These two controls measure the statistic's sensitivity, without replaying the verdict path.
* **descriptive**, n = 1,000, continuous point law in sample. Compare 20 standard normal
  columns, added one per refit, to a leak of Y plus independent normal noise of SD .2.
  The leaked column predicts the outcome directly. Expect a smaller adjusted treatment
  coefficient. Compare 100 stability draws to 100 paired measurement draws with relative
  noise SD zero and 4 on W. The zero path should coincide draw by draw for deterministic
  learners. Increasing noise should move the mean toward the unadjusted contrast
  .6 + .6(.2 − (−.2)) = .84. This is a directional check, not a truth of .84 at SD 4.
* **dummy_outcome**, **simulated_outcome**, **plasmode**, each n = 1,000, independent
  continuous point samples fitted in sample. The default independent standard Gaussian
  has contrast 0. The other two use standardized W plus .5 A plus standard Gaussian noise.
  The difference is .5 row by row, including when the plasmode resamples W and redraws A.
  See `outcome_processes.py:192–204,231–253,327–373`. Keep all 400 records, then
  separately add .3 to each estimate or halve each SE on copies of those records in memory.
  Re-score through the public report with the identical draw identities checked. This
  isolates the decision code. Confirm the bias reading fails under the shift and both
  SE ratio and coverage fail under halving. Inspect bias [−.20,.20], ratio [.85,1.15]
  and coverage [.88,.99] separately. The 400 draws reproduce a decision budget. They
  do not supply an independent 95% coverage result.
* **reassignment**, n = 1,000. Use both W and X. Draw A with probability .5 + .25 Z and
  Y = Z + e. Pair Z=W with Z=WX using common uniforms and errors. Both causal effects
  are zero. Use `ReassignmentLaw(effect=0.0)` with default selection. Both imputed
  arms are identical for every unit (`_reassignment.py:557–570`). On the alternative,
  averaging the interaction over either sign gives zero, so both main-term learners miss
  the shared structure. The observed unadjusted difference in Z is 1. The selector
  includes the needed interaction (`_reassignment.py:225–260`). Inspect its reported
  selection and any blindness note before attributing power.

Point fits use identified ATE(reference=0), linear regression for continuous outcomes,
logistic regression for binary and treatment, max_iter=1000. SDR uses linear outcome and
pseudo-regressions with the same logistic treatment learner. Cross-fitted point and panel
fits use five folds with declared continuous bounds [−6,6] containing their full support.
In-sample point fits have no declared bounds. No data frame contains U or V.

## Recording and stop rules

* Every completed stage reports its status. Failures of the probe, incomplete or
  nonfinite refits, missing required statistics, an unintended verdict scope or
  discrepancies in the declared truths or draw counts stop that cell. Flush the
  incomplete JSON record with the reasons first, retain stderr and return a nonzero
  status. Nonfinite fields become explicit `{"nonfinite":"NaN"}`, `+Inf` or `-Inf`
  markers. A valid report that says `failed` is a statistical observation. Keep it and
  continue. Do not stop because a single pilot observation missed a detection.
* Count the calls through the temporary stale-treatment and leaked-noise mutations.
  Each must be hit exactly 20 times in its own stage. The copied-record mutations must
  each run once and match all 400 replicate numbers and seeds. Independently check
  placebo and subset p-values (absolute tolerance 1e−10 or relative 1e−9). The
  normal-tail conversion of a control's printed statistic is for display only.
* `refute.py:4367–4418,4453–4479` drops the stability records but uses the same
  design interface for both bootstrap tests. Observe `_bootstrap_design` without
  redrawing. Intercept the original `indices` result consumed by `_CopyFolds.sample`
  (`refute.py:4302–4307`, `../inference/bootstrap.py:112–137,710–754`).
  Require 100 ordered IID replicates per stage, exact equality of replicate numbers,
  seeds and ordered row positions to stability at both noise scales, and matching
  returned measurement-record IDs. Save counts and equality flags, discarding the
  row arrays. Require a maximum zero-noise discrepancy below 1e−10 before testing SD 4.
* For all four 400-draw tests save each reading's estimate, interval, band, inclusion,
  eligibility and note. Reassignment must also record the complete scope sentence
  with the selected model, selection details including `yours tied`, and fail-only
  status (`_reassignment_test.py:373–400,457–518`). Report ties alongside detections.
  Every reading must carry a verdict for reassignment. Never drop tied trials.

## Sampling and decisions

Use NumPy SeedSequence([base, position, index]).spawn(2), zero-based position in the
script's CELLS tuple. Child 0 seeds data, child 1 supplies twelve uint32 words indexed in
the script by operation. **Pilot only** uses base 7121901, index 0, one sample per cell.
Single-indicator MCSE is at most .5, .218 at a .05 reference. No pilot rate, threshold
or statistical finding. Check wiring, target names, declared effects (absolute tolerance
1e−10), draw identities, rung, controls reaching the intended branch and resource use.
A single unusual draw is no reason to replace a seed. Stop an affected cell on a failure,
record partials and review before any new design.

Proposed main, base 7121902, independent of pilot. Every cell except descriptive gets
500 null trials (indices 0–499) and controls on the first 100 paired trials. Descriptive
gets 100 paired trials only. No pooling across laws, labels or rungs. Allow decisions
only for a full eligible cell, preserving all nonfinite values, missing verdicts, failed
draws and exceptions as explicit incomplete counts. Count each trial once per endpoint.
For every fraction h report count, denominator, MCSE √(h(1−h)/R) and a 99% exact binomial
interval, including at zero or one. At R=500, MCSEs at .05, .10, .02 and .122 are
.00975, .0134, .00626 and .0146. At R=100 MCSE ≤ .05, .03 at .90.

Count rejections at reported two-sided p < .05 where applicable. Both continuous
survival tests have a documented gross-error tolerance of 122 rejections per 1,000
trials (`docs/technical-reference/validation-methods.md:5381`,
`_interpretation.py:1739–1786`). Report departures from nominal .05 for both,
including the placebo, as diagnostics. Use .122 for both gross-error screens.
The reference reports .045–.055 for its placebo and .076–.093 for its subset.
Report future-treatment and point/panel subset frequencies descriptively. No
level-violation conclusion follows from a descriptive reading.

For each of 12 proposed screens, alarm from the first count k with
P[Binomial(500,reference) ≥ k] < .001. The table gives independent design review
calculations for P[Binomial(500,departure) ≥ k]. These are operating characteristics
of the audit rule, not measured behavior of the library.

| Endpoint | Screens | Reference | First alarm k | Departure | Power |
| --- | ---: | ---: | ---: | ---: | ---: |
| Point continuous, binary and panel, placebo and negative control each | 6 | .05 | 42 | .15 | .999997 |
| Continuous survival, placebo and subset | 2 | .122 | 86 | .22 | .996671 |
| Joint false failure on dummy, simulated and plasmode outcomes, separately | 3 | .10 | 73 | .20 | .999275 |
| Reassignment confident failure | 1 | .02 | 22 | .10 | .999999 |

At its reference each screen has pass probability at least .999. The sum of
the 12 reference tails is below .012 regardless of dependence. Recompute the
exact bound with the revised 6, 2, 3, 1 multiplicities and verify the thresholds
in the main brief ahead of dispatch. A screen is a reason to investigate whether
a documented claim was broken.

* For the first 100 paired trials require at least 80 detections per planted defect,
  including each applicable band or SE direction. Count a p < .05 for each stale,
  hidden-cause or rescaled-SE alternative. For generated tests require a failed
  report and failure of the targeted reading for that detection. For reassignment
  require a confident failure. At true .90 power the probability of meeting the
  gate is P[Binomial(100,.90) ≥ 80], above .99. A failed control makes clearance
  inconclusive. It does not establish a defect.
* Report proportions of descriptive pairs with absolute leak shift in original units
  above .2, SD-4 mean drift above .10, stability spread above zero and zero-error
  maximum discrepancy below 1e−10. Require the two plants in ≥80/100 and both identity
  checks in every pair before describing agreement. No significance test on rank tails.
* Primary fit estimates and intervals provide context only. No bias or coverage claim
  about the original estimators. For any null screen with exact tail in [.0001,.01]
  predeclare one independent confirmation at base 7121903 with 2,000 trials and 400
  controls under a separately reviewed brief. Require repeat tail < .001 and both
  control gates at 80% for confirmation. Report both results. No seed shopping.

## Mechanical pilot

Use a separate expiring GCP worker with the R-cloud source environment and Python 3.13,
one process at a time. Record exact plans and library SHAs, source import path, OS,
CPU, memory, package versions and thread settings. Preflight available memory and
maintain at least 2 GiB headroom. Expect minutes for the small cells. Survival can
dominate its 61 fits. This is an allocation estimate with no prior measurements.
Allow 90 seconds per small cell, 180 for reassignment, 600 for survival, about 24
minutes maximum excluding setup and transfer. Run survival independently of the rest.
From the audit directory set py to the pinned environment's absolute Python path.
Run the block once per unstarted cell in the exact CELLS order with cell set to its name.

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export BLIS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir -p runs/G-pilot-v2
prefix=runs/G-pilot-v2/$cell
limit=90
case "$cell" in reassignment) limit=180 ;; survival) limit=600 ;; esac
test -z "$(find runs/G-pilot-v2 -name "$cell.*" -print -quit)" || exit 75
awk '/MemAvailable/ {exit ($2<3145728)}' /proc/meminfo || exit 77
rc=0
/usr/bin/time -v -o "$prefix.time" timeout -k 10 "$limit" "$py" -u -B \
  probes/G/calibration.py "$cell" > "$prefix.jsonl" 2> "$prefix.stderr" || rc=$?
printf '%s\n' "$rc" > "$prefix.status"
```

Preflight GNU time and timeout. Keep the runner active throughout with foreground
polling every few minutes. Do not end a turn mid-run. Save a private checksummed
snapshot after each cell, including partial output on interruption. The coordinator
verifies members and checksums and commits and pushes each checkpoint to the branch
above. After restart check live jobs, existing local output and private snapshots before
resuming from the next unstarted cell. Do not overwrite, replace, silently retry, or
pool incomplete samples. Report costs, exceptions and outstanding cells. Verify a
clean library and worker and disk removal. No desktop compute or public uploads.
