# X315 two-phase registered fix design

Planning at library `fbbda62f121` and plans `38ca17ab750c`. No study authorization.
Require [plan](plan.md) §§5 and 8, the safety results, final impact refresh, a pushed
declaration marked **fix**, a `rerun pending` ledger entry, implementation and independent
§7 design review to clearance and then reviewed smoke before the registered run.
No fits or draws entered these calculations.

## Population, keys and resolution

Freeze `tests/studies/{two_phase_tmle,_two_phase_tmle_law,two_phase_tmle_properties}.py`
and `tests/unit/test_two_phase_tmle_design.py` for X7 S1 statistics. One rung n = 4,000.
Keep `two-phase-tmle-small` separate. Subject `cleverly-two-phase-tmle`, roots 20271701
and 20271702 (resampling). Keep `replicate_seed`, primary `fit_seed` with primary tag,
property `property_sample` and `fit_seed` with interval_calibration tag, family and
zero-based replicate, and existing bootstrap and efficiency_noise keys. Share each
draw across arms and derived controls. Each family has 1,200 primary draws × four arms
and 3,600 independent property draws × seven arms. Expect 9,600 primary rows and
108,000 property rows including eight derived controls per draw before failures.
Use `label` for primary keys and `PROPERTY_CELLS` verbatim for property keys.

Independent check by 128-point Gauss–Legendre integration against standard normal
density over ±10 per normal coordinate, summing the binary states and solving the
share equations. For full-data influence D and M = E[D | V], the efficient and
reweighted variances are E[M² + (D−M)²/π] and E[D²/π]. Condition on Y as well as
the observed W components. D adds to the centered conditional target the residual
Y−Q times exp((A−E[A|W])/2−1/8) for shift or (2A−1)/P(A|W) for ATE.

* Shift uses independent N(3,1), Bern(.6), Bern(.3) covariates, unit-variance
  normal dose with mean 2(W2+W3), s = sum(W)/3, outcome logit s−A and sampling
  logit −2.62890358+s+Y. V = (W,Y). Mean under +.5 is .332843875, efficient
  and reweighted SDs .564788 and .939372 per √n. Of 1,200 expected sampled rows,
  counts by (W2,W3) = 00,01,10,11 in Y=0/1 order are 54.95/277.96,
  65.12/77.99, 227.91/272.97 and 175.90/47.20.
* Case-cohort uses independent standard normal W1 and Bern(.5) W2, treatment
  logit −.2+.5W1+.6W2 and outcome logit −2.86546900+.8A+.7W1+.8W2.
  V = (W1,Y). All 600 expected cases enter and 850 of 3,400 controls enter
  at logit −1.15183303+.8W1. ATE .087707284, SDs .813882 and .829409.
  Expected phase-two counts by (W2,A) in the same order are 237.82/61.83,
  221.04/136.22, 157.28/89.58 and 233.87/312.36.

These are expected counts for every arm, without fold splitting. Sampling and
treatment have positive support with Gaussian tails, without a uniform lower bound.
Check actual minima, bound hits including sampled hits, tilt steps and score.
The 320-bin shift density is evaluated from the law. No separate fit per bin.
Keep logistic Q on A,W, logistic binary treatment, degree-two phase-one regression,
true, correctly fitted logistic and shallow regularized booster sampling routes,
certainty for cases and the complete-case phase-two outcome specification.
Continuous W1 prevents binary saturation. The fitted sampling and phase-one regressions
can err. Report pi_rmse and pi_ratio_min/max without learner gates. Preserve the raw
first pass and all shift evidence. Guarded calibration can move the augmented ATE
second pass and eligible standalone binary fits. Check every output.

## Forecast for Python

Use `tests/studies/two_phase_tmle_pilot.csv` (X7, root 20271703, disjoint 2,000 draws
per family, zero failures), `mtp_study_tools.py` and design tests around line 555.
The eight implied spread constants range from .921978 to 1.057448. Thus use
c = max(shared 1.06921589, pilot constants) = 1.06921589. No pilot extension.
For planning with zero failures take s = c/√(2R), z = Φ⁻¹(.995). For ratio ρ use
normal mass with mean ρ and SD s inside the band inset by zs at both ends. For
standardized bias b use SD 1/√R and inset ±.25 by z/√R. Compute exact binomial
mass at coverage p for the successful counts below. Combine legs by subtracting
summed miss risks from one. This approximates bootstrap behavior and ignores
Monte Carlo error in pilot inputs.

* All eight primaries require 99% standardized bias interval within ±.25, exact
  coverage lower ≥.90 (≥1,107 hits) and SE ratio interval within [.80,1.20].
  At (b,ρ,p) = (0,1,.95), pass estimates per leg are .9999999988,
  .9999822766 and >.9999999999. Joint bound per cell .99998227.
* All eight `interval_calibration/<arm>_<family>__gated` require both 99%
  intervals inside [.93,1.07] and [.92,.98] respectively (3,354–3,504 hits).
  At target the corresponding probabilities are .99711149 and .99999934,
  joint bound .99711083 per cell. No efficiency gate.

Table uses each pilot's b,ρ,p as a sensitivity calculation. Size is the smallest
expected sampled stratum above. Primary and calibration columns bound the combined
legs within the model. The last two columns give control power at pilot inputs,
with 1 rounded to six places.

| Family | Arm | Size | ρ | p | Primary | Calibration | Shrink | Noise |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| shift | augmented_declared | 47.20 | 1.013916 | .9485 | .999948 | .969575 | 1 | 1 |
| shift | augmented_parametric | 47.20 | 1.013703 | .9470 | .999859 | .970690 | 1 | 1 |
| shift | augmented_booster | 47.20 | 1.010741 | .9445 | .999369 | .982734 | 1 | 1 |
| shift | reweighted_declared | 47.20 | .977799 | .9455 | .999645 | .888111 | 1 | .999993 |
| case_cohort | augmented_declared | 61.83 | .997873 | .9500 | .999982 | .996705 | 1 | 1 |
| case_cohort | augmented_parametric | 61.83 | .997951 | .9510 | .999992 | .996735 | 1 | 1 |
| case_cohort | augmented_booster | 61.83 | .999395 | .9465 | .999806 | .997019 | 1 | 1 |
| case_cohort | reweighted_declared | 61.83 | .981010 | .9460 | .999737 | .929424 | 1 | 1 |

For each stem retain `__shrunken_se_control` and `__noise_control`. Require the
upper ratio endpoint below .93. Power Φ((.93−r)/s−z) with r = .70ρ or
ρk/√(k²+1) for one independent efficient SD of added noise, k from pilot
efficiency_k. At ρ=1 the weakest is reweighted declared shift, k=1.701266,
power .997544. Other controls in these two columns exceed .999999 at target.

| Other property key | Size | Signal and pass condition | Power |
| --- | ---: | --- | ---: |
| interval_calibration/reweighted_parametric_shift__inflated_se_control | 47.20 | Omitting fitted sampling score projection gives ratio 1.528436, lower endpoint >1.07 | >.999999 |
| design_bias/complete_case_shift__control | 47.20 | Selection bias .145142 or about 9.77 SD, interval outside ±.25 | >.999999 |
| design_bias/complete_case_case_cohort__control | 61.83 | Selection bias .092222 or about 3.46 SD, same test | >.999999 |
| design_bias/reweighted_booster_shift__control | 47.20 | Adaptive fixed-weight bias .959133 pilot SD, same test | >.999999 |

Inflation uses Φ((ρ−1.07)/(ρs)−z). Bias power is Φ(√R(|b|−.25)−z).
Complete-case scales .514602/√1200 and 1.013705/√1450 omit a misspecification
term. Pilot biases of 9.115 and 3.429 SD give the same rounded powers. Preserve
`interval_calibration/reweighted_{parametric,booster}_case_cohort__reported`
as diagnostics (exact parametric ratio 1.017677 and pilot booster bias .227980 SD).

Across eight primaries and 28 gated property cells, summing misses without
independence gives about **.97429 at target** and **.72932 at pilot inputs**.
These conditional planning bounds exclude pending R. The second falls below .90
and reweighted declared shift alone below .90. The legacy pilot predates the
later calibration changes, estimates each ratio with SD about .015–.017 and
confirmed no departure under the X7 rule. Keep the registered count and flag
this discrepancy for review. Neither bound predicts deterministic replay.
Keep .01 failure limits (12 primary, 36 property per cell), all failure keys,
complete-case and worst-case corrections including derived controls. Zero pilot
failures still allow a one-sided 99% upper rate 1−.01^(1/2000) = .00230 per arm.
Even a few failures can move the corrected intervals. Use the complete driver
verdict including failure accounting.

## Owned risks and decision

At `tests/canonical/two_phase_tmle/properties.csv` the three augmented case-cohort
upper ratio endpoints in declared, parametric, booster order are 1.0722, 1.0715,
1.0702. Applying the independent [development means](diagnostic-reading-review.md)
.009952, .009965, .010205 as constant log reductions gives rough endpoints
1.0616, 1.0609, 1.0593 and centers 1.02881, 1.02910, 1.02742. A hypothetical
fresh experiment centered there gives ratio pass .756, .749, .789 and, holding
the old coverage .970, .970, .9725 fixed, coverage pass .891, .891, .634.
The mean log shift need not scale the mean SE or bootstrap endpoint uniformly.
Coverage can move with widths and criticals. The 160 development pairs per route
all had sparse plugin numbers and zero jointly supported pairs.
The block-size diagnostic does not establish calibration on this law.

Keep gated publication, original red keys and X315 ownership until actual green
readings. A red stops release for diagnosis including T-A2 and nuisance checks.
A missed control is a design defect. No replacement seeds, exemptions, reporting
conversion, extra draws or new support. An unattainable gate requires Eric's
explicit decision. Remove only cleared pins in `test_red_cell_ledger.py` and
`tests/studies/evidence/red_cells.py` after review.

## Pending reference and registration contract

The current active comparison would start Docker before properties.
`tests/canonical/regenerate.py:2528` refuses skip-reference with extra artifacts,
and whole-subject reuse cannot update the cohort. No reviewed selective carry exists.
Use the Python-first precedent in [run inventory](run-inventory.md).

1. In the future declaration set STUDY.reference to None, pending_reference to
   txshift, pending_reason to the X315 Python fix and its separate named follow-up
   for the R comparison. Keep comparison “matching implementation”, both .01
   failure bounds, reference_scenarios and reference_replicates in STUDY
   (registry.py:410–453 accepts pending). No duplicate COMPARATOR_DECLARATION.
   Keep the wrapper's REFERENCE, source files, hooks, metadata, image, environment
   and runner hashes. Shared main at 2418–2450 records pending provenance and
   suppresses the process. Verify promotion with compared_record before smoke.
2. Require a pending manifest and subject-only rows, no paired claim. Recompute
   `harness.csv.gz` from fresh primary rows. Verify all eight harness columns
   against HARNESS_COLUMNS, applicability, unique scenario/replicate/estimand
   keys and exact equality of key sets to surviving subject rows. Pin that
   primary generation supplied the columns before extra_artifacts, since its
   column-absent fallback reads the old file and is only intended for R-only.
3. Keep `662dc876100` historical and label current evidence “Python property
   evidence, comparator runs pending”. Correct the canonical README's obsolete
   0.3.8 / n=1,000 wording and missing booster bias control. Update the study
   module, method page and comparator listings. Review the active-reference
   assertion in test_two_phase_tmle_design and the committed agreement and page
   tests in test_two_phase_txshift_reference. Pin pending state and empty pairing
   explicitly, retain subject mirror and mutation checks, exercise paired tests on
   promotion and restore full live assertions with R. No blanket skips.
4. Later separately reviewed comparator command on committed Python artifacts
   is `python -m tests.canonical.two_phase_tmle.regenerate --reference-only --output "$R_OUT" --jobs "$JOBS"`.
   Retain subject provenance, property bytes and harness content. Require
   `txshift` 0.4.0 first pass at max_iter 10 via `tests/canonical/txshift/run_txshift.R`,
   same bounded π, scaled law density, logistic outcome and degree-two V span
   per `tests/studies/two_phase_txshift_reference.py`. Pair all 1,200 shift draws
   on both augmented declared and parametric routes. Keep reference truth,
   similarity and noninferiority gates and every draw's absolute difference
   ≤.5 subject SE with SE ratio [.9,1.1], zero missing pairs. Historical extremes
   .21 and [.957,1.040] are context only. Retain 1e−3 mirror tolerance,
   complete-case minimum standardized discrepancy ≥5, no-augmentation minimum
   corrected ratio ≥1.3, reversed density rejection and skipped-targeting check.
   These are fixed-key checks. No new probability claim or R launch here.
   Resolve the X315 GCP-only restriction against routine local R placement
   before briefing that separate stage. R never blocks Python.

## Execution constraints for the later brief

Use [operator](operator.md) and `tools/study_vm.py` only, one unsharded 8-vCPU VM.
Check the shared three slots, USD 50 cap, time limit and measured rate. Initial
50 Python core-h allowance translates at ideal occupancy to 6.25 h plus roughly
one hour overhead, about USD .94 at .13/h before contingency. X7's 38,563.7 s
at four jobs and X151's 46,645.2 s including R at 16 jobs are historical only.
Retime primary and property separately. With eight draws per family per smoke
phase, scale phase seconds by 150 and 450 respectively, separately budgeting
aggregation, snapshot transfer, recovery and push. Revise after first checkpoint
if ETA rises >50%. Pause for capacity if needed. No shard or merge flags.

On the pinned clean pushed worktree after lean checkout add
`git sparse-checkout add --no-cone '/tests/canonical/two_phase_tmle/' '/tests/canonical/txshift/'`.
Verify `tests/canonical/study_harness.R`, sources and pilot CSV. Use the operator
environment (single-thread math, JOBS from nproc). Set S and O to distinct new
empty directories outside the repo, logs beside them. Proposed smoke commands
after clearance only, using disposable outputs. Allow small-sample statistical
misses only here. Require programmatic integrity checks including 64 subject and
harness keys, both families, no R and correct pending provenance. A count override
automatically skips properties, so time them separately.

```bash
source "$HOME/x315.env"
time python -m tests.canonical.two_phase_tmle.regenerate --replicates 8 --allow-failures --jobs "$JOBS" --output "$S"
time python -c 'import os
from tests.studies import two_phase_tmle_properties as p
rows = p.generate_property_rows(n_jobs=int(os.environ["JOBS"]), cap=8)
groups = rows.groupby(["property","cell"]).replicate
assert len(rows) == 240 and groups.ngroups == 30 and groups.nunique().eq(8).all()'
```

After smoke review the sole declared command is

```bash
source "$HOME/x315.env"
python -m tests.canonical.two_phase_tmle.regenerate --output "$O" --jobs "$JOBS" >"$O.stdout.log" 2>&1
```

Keep the operator polling every two minutes in foreground throughout, including
recovery. Preserve exit codes. Every 30 minutes, at phase boundaries and before
expiry stage completed files from `~/.cache/cleverly/runs/two-phase-tmle/<digest12>/`
as printed by the driver, including `_key.json`, completed Python phase cache,
`checkpoints/` (including completed .pkl.gz files) and completed output partials
separately. Use operator-verified snapshots and separate worktree pushes to
`<run-branch>-ckpt`, verified parts ≤90 MiB if needed (historical checkpoints
680 MB). Never load untrusted checkpoint data. Restore only verified same-run
snapshots to identical paths, versions, tree, key and HEAD. Confirm prior process
stopped. Keep partial outputs outside the clean worktree, relaunch with new empty
O, verify reuse, never pass --fresh. No checkpoint writes to the run branch.

The declared wrapper copies the complete record to `tests/canonical/two_phase_tmle/`
including manifest, run.log, primary and property rows, summaries, performance,
equivalence, harness and any failure files. Verify copies and hashes, preserve
failed verdicts with manifests and report missing manifests as incomplete.
Push all declared files to the assigned results branch. No runner edits or PR.
Retain verified audit scratch through merge outside the VM, delete the assigned
VM and disk promptly after verified transfer, and clean remaining scratch per
the brief. The branch, exact pin, checkpoint allow-list, smoke assertions, VM
hours and final resource reservation belong in the reviewed mechanical brief.
