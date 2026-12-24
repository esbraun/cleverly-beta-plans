# X315 OVB plug-in rerun design for review

**Fix, reporting, held for review and safety.** At library `16e98f3f6fd` the
record at `tests/canonical/omitted_variable_bound_plugin/` (D below) is
X151's `96a5f0a2bcf` from `4940e26bc9fc`. X315 owns
`interval_calibration/binary_unbalanced_atc_{lower,upper}__correctly_specified`.
Require both to pass the full reader for closure. Retain all other rows.
[Plan §5](plan.md), [inventory](run-inventory.md) and
[development review](diagnostic-reading-review.md) govern. This is a forecast
from small summaries and analytic calculations only. No run or declaration here.

## Frozen design

Read `tests/studies/omitted_variable_bound_plugin.py` (S, including
`CONFIGURATION`, `RED_CELL_POLICY`, `fit`, `rebuild`, `parameter_rows` and
`account_failures`), its `_properties.py` sibling (P) and
`tests/unit/test_omitted_variable_plugin_design.py` (T, especially
`cells`, `control_power` and lines 626 onward). One rung n=1,000.
TMLE, random_state=0, LinearRegression Q, simultaneous=False, unpenalized
logistic g with max_iter=2000 unless stated. All exogenous normals are
independent standard normals. Keep the following exact prefixes.

| Scenario | Law and fit | Expected arm counts in sample or training / validation |
| --- | --- | --- |
| binary_logistic | B in sample | 500 each |
| binary_logistic_crossfit | B folded | 400 / 100 each |
| binary_logistic_ridge | B in sample, C=1, max_iter=1000 | 500 each |
| binary_logistic_ridge_crossfit | B folded, same ridge | 400 / 100 each |
| binary_known | B in sample, known treatment_probabilities | 500 each |
| binary_unbalanced | U in sample, wide | 811, 189 |
| multinomial_logistic | M in sample, wide | 321, 340, 340 |
| multinomial_logistic_crossfit | M folded, wide | 257, 272, 272 / 64, 68, 68 |

* B is `make_linear_ate`, W of dimension four, logit .3W1−.2W2+.1W3,
  Y=2+1.5A+W1+.5W2−.8W3+.4W4+error. U adds −1.5 to the logit.
* M uses W of dimension three, logits (0,.3W1−.2W2,−.2W1+.3W2),
  Y=.6(0,1,2.4)[A]+W1−.5W2+.2W3+error. Reference 0.
  Folded means five folds with q_bounds=(−40,45). Wide means
  (.005,.995) for marginal and conditional g. Preserve defaults elsewhere.
  Continuous outcomes have no event floor. Smallest expected training arm
  exceeds 180 even in U. Counts describe raw rows, never effective support.
  True probabilities are positive a.s. without uniform overlap. T's clipping
  check gives <1e−6 per row at the applicable bounds. Near-bound fitted logits
  still trigger refusals. No learner or adaptive-rate claim, reduced regression
  or new linear remainder. Continuous scores vary and confound the contrast.

For each binary scenario read ate, att, atc and for M read ate_2v0, att_2v0,
atc_1v0. At cf_y=cf_d=.5 and rho=1 the population ends are effect ± √(ν²/2)
with residual variance 1. Effects are 1.5 for B/U, 1.44, 1.44 and .6 for M.
Independent checks use E exp(±index)=exp(±intercept+.07). B ATE has
ν²=2+2 exp(.07), ends .060379 and 2.939621. B ATT and ATC have 4 exp(.07),
ends .035413 and 2.964587. In U, p=.1888743824 by integrating expit against
the standard normal on [−9,9] in steps of .01 after scaling by √.14 and
shifting by −1.5. ATC has ν²=exp(1.57)/(1−p)²=7.305772 by combining the
flat and odds terms, ends −.411252 and 3.411252. Integrating softmax on
[−6,6]² at .05 spacing gives M shares (.320781,.339609,.339609).
Retain S's 80-node rules and T's independent curve checks. No efficiency gate.

Per phase use 10,000 draws per scenario, 24 parameter groups and 240,000
parameter fits, with shared samples within scenario and separate parameter
failures. Primary `replicate_seed` uses 20262601 and S.SEED_OWNERS, P uses
`stream_seed(STUDY,"property_sample","interval_calibration",scenario,k)`
under 20262602, k=0…9999. Preserve bootstrap streams. Both ends and their
controls share the fit. Primary names are scenario_token and plugin_token_end.
P uses scenario_token_end with double underscore and the suffix below.
No R comparator. Preserve empty schema-valid equivalence.csv.

| Every row covered by this expansion | Count | Exact reading at 99% | Conditional design chance per row |
| --- | ---: | --- | ---: |
| Primary, each end | 48 | Bias CI inside ±.25 empirical SD, exact coverage lower ≥.90, SE/SD CI inside [.80,1.20] | >.999999 |
| correctly_specified, each end | 48 | SE/SD CI inside [.93,1.07] and coverage CI inside [.92,.98] | >.99999999 |
| inflated_se_control, estimated ATT and ATC both ends | 28 | Lower ratio endpoint >1.07 | >.99999 |
| shrunken_se_control, known ATT and ATC both ends | 4 | Upper ratio endpoint <.93 | >.99999 |

These are fixed-center, complete-execution forecasts below. Use S's corrected
plug-in ν² and unscaled end-specific influence SE. `parameter_rows` inverts
the one-sided limit with the actual `interval_reference` per sign and unit
SE √leverage factor, then checks the rebuilt curve at tolerance 1e−8.
The static z description in CONFIGURATION is stale for this inversion.
The study's coverage uses ±z.975 SE. Keep the signed bias derivative,
estimated-mechanism score, ridge penalty, fitted folds and truncation.
The inflated control removes the reconstructed mechanism term, the known
control adds the study logistic term. The ATE reflection preserves variance,
so this mutation has teeth only on conditional targets. T's population
second and fourth moments give ≥.99 power for each control, inflated ratios
>1.11 and shrunken maximum ≈.8533. T's minimum grid point for its .95
positive family is 3,600 and product forecasts at .98 and 1.02 are .9999
and .9997. Retain 10,000 under the registered rerun rule.

## Forecast with shared draws

Use plans `669391b9e6a1`, `_x26/pilot/no_vc_fresh/{pilot.py,summary.csv}`
and `X26-design-review-pilot2.md`. This independent 1,000-draw
`x26_pilot2_sample` stream uses the plain influence variance. The earlier
variance-corrected pilot is inapplicable. The fresh pilot predates X151 and
the guard, lacks an exact library pin and has noisy centers. For each row
take s=log(U/L)√(m/10000)/(2z) from its ratio CI and successful m,
z=2.575829. Approximate log ratio as normal with SD s and CI half-width zs.
At ratio r sum Φ(z+log(.93/r)/s) and Φ(z+log(r/1.07)/s) for a positive
miss. For inflated use Φ(z+log(1.07/r)/s), for shrunken Φ(z+log(r/.93)/s).
Use r=1 on positives and the pilot's own control ratios. No independence
assumption in the sum of misses.

* Largest s=.008040. Across 48 positives ratio misses sum to 5.65e−9
  or less, largest 2.68e−9. Exact two-sided binomial inversion accepts
  9,270…9,762 covered at R=10,000, miss <1.6e−23 each at .95.
  Across 32 controls misses sum to <4.26e−6, largest 4.19e−6 on known
  ATC lower. For primary use the matched positive s and ratio 1,
  normal standardized bias SD .01 and zero center, coverage .95 with
  at least 9,078 covered. Even at absolute bias .126 (pilot max .12514
  rounded up) remaining distance after z is >9 SD. Each primary miss
  is <1e−12. Joint lower forecast >.999995 across 128 readings.
* Stress the calculation with each matching D/property-failure-accounting.csv
  adverse ratio debit d=max(0,complete_case−worst_case), zero when absent.
  In the distance calculation shrink both positive edges inward by d,
  move the control edge outward by d. Keep s fixed. Positive misses sum
  .000275 rounded, largest .0002674 or less on U ATT upper. Control misses
  sum .008358 rounded up, largest .004511 or less on U ATC upper.
  Coverage debits <.002 in P, <.003 primary. At .95 even requiring
  [.922,.978] and primary lower .903 leaves negligible risk. Primary
  ratio debit <.022 and bias debit <.00147 in outcome units. At planning
  SD ≥.05 this bias debit costs <.030 standardized, leaving >6 SD at .126.
  Conditional joint lower forecast >.9913. These debits model observed
  losses, without bounding future extrema, witness errors or bootstrap noise.
* Neither figure predicts an unconditional all-green record. Passing count
  alone is easy at the historical P maximum .0032 (binomial probability
  of >100 losses about 1.6e−22). Witness and fill checks remain binding.
  Plugging in noisy pilot positive ratios gives 5.98 expected ratio misses
  and joint pass ≤.042 from M folded ATE upper alone. Adding pilot log-center
  uncertainty s√(10000/m) in quadrature to forecast SD alone gives .415
  expected control misses, known ATC lower miss .090. Same-seed replay
  with unchanged folded results would give zero chance of a wholly green
  record because of X26. Keep that distinction from X315 closure.

## Owner risk and reading

D/properties.csv and property-failure-accounting.csv give the following
numbers. The final column scales the worst-case upper by exp(−mean log
movement) from the independent 160-pair development review.

| U ATC | Ratio | Coverage | Complete upper | Worst upper | Mean move ± MCSE | Projected worst |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Lower | 1.049288 | .957816 | 1.068967 | 1.073845 | .008715 ± .000874 | 1.064528 |
| Upper | 1.050993 | .959018 | 1.070741 | 1.077707 | .008765 ± .000832 | 1.068302 |

Required moves .003587 and .007177 give normal transfer chances >.99999
and .9718 or higher, joint ≥.9717 under this fixed scaling approximation.
Upper misses the threshold at mean minus 2.576 MCSE. Only 110 pairs
changed, 138 remained sparse per end, and the 22 supported pairs moved
.005905 and .005213. A mean log shift need not scale an arithmetic average,
a maximum or a bootstrap endpoint. The pilot ratio SDs at R=10,000 are
.007405 and .007262 on log scale. Its own ratios 1.05395 and 1.04522
predict ratio-only pass .296 and .742 before movement. Preserve all
draws, including fallback and numeric sparse fits.

Run the complete original verdict and bookkeeping. Both owned ends lost
20 to truncation_active. Charge each failed parameter to every associated
row, cap 100 inclusive in both phases, retain support and range fills,
sample witnesses, all refusal keys and other failures. Audit ν² refused
counts against primary failures. M folded ate_2v0 and att_2v0 lower lost
32 each, complete upper 1.066360 and 1.065188, worst 1.078021 and 1.071657.
Retain X26-refusal-limited separately. Diagnose any red under S rules 1–8
including 20-draw IJ and numerical sandwich checks, defect repair and fresh
declaration on mismatch, reviewed n=4,000 R=5,000 contraction work where
called for, refusal-limited, finite-sample, conservative and underpowered
control readings. The existing X26 side evidence cannot clear X315.
Stop on an owned miss, new red, lost inference, changed support or failed
control for investigation. No new exceptions, retuning or retry.

## Execution dependencies

Refresh against the final integrated pin, check reruns-pending and review
before smoke. X321 integrated at `c8bb81cde7f`. Preserve its indicator,
learned-rule and limit evidence. No missing indicator in S. Check X325's
fold-evaluated variance and known ATT mass changes on integration. S's
cross_fit uses ordinary folds without cv_evaluation or clusters, binary_known
is in sample. Verify this distinction, the rebuild and shared test tiers
before dispatch. Only B logistic and ridge in sample, M in sample and U
can select the guard. Preserve cross-fit, known and refusal controls.

Future command templates from the library root with paths in a sourced
runner environment, empty independent scratch directories, clean pushed
declaration and single-thread numerical libraries follow. Use only after
the respective reviews. Time smoke with at least two draws per group.
The shared short driver skips properties so measure P separately with its
recording context. Discard smoke outputs and keep its cache separate.

```bash
git sparse-checkout add tests/canonical/omitted_variable_bound_plugin tests/diagnostics/x26_crossfit_bias
J=$(nproc --all)
M=tests.canonical.omitted_variable_bound_plugin.regenerate
python -m "$M" --jobs "$J" --replicates 2 --primary-only --output "$SMOKE" --cache "$SC"
python - "$J" <<'PY'
import sys
from tests.studies import omitted_variable_bound_plugin_properties as p
from tests.studies.evidence import replication
with replication.recording(p.STUDY.implementation, witness=p.PROPERTY_WITNESS):
    rows, extras = p.generate_property_artifacts(n_jobs=int(sys.argv[1]), replicates=2)
assert set(rows.cell) == set(p.PROPERTY_CELLS["interval_calibration"])
assert set(extras) == set(p.STUDY.property_artifacts)
PY
```

Full command and companion command are separate steps.

```bash
python -u -m "$M" --jobs "$J" --output "$O" --cache "$CK" --keep-cache
python -u -m tests.diagnostics.x26_crossfit_bias.run --jobs "$J" --output "$X26"
```

After a manifest, preserve exit status and every generated artifact even
on a red. Copy the complete driver record to D, including nu2-replicates.csv.gz,
nu2-reading.csv (from primary columns), refusal-reading.csv, failure tables,
witnesses and manifest. ν² and refusal summaries are unjudged. As in
`861e276f:rows/X151/fixes/regen/screen/rerun/h_run.sh`, include the linked
diagnostic after its review. Its in-sample bound curves can move and
`tests/unit/test_x26_crossfit_bias_reading.py` checks replicate 0 by refit.
Use its own x26-crossfit-bias keys, B paired in sample and folded at n=1,000
R=2,000 and n=4,000 R=1,000, all three targets and raw, corrected, lower,
upper rows. Preserve rows.csv.gz and reading.csv in
`tests/diagnostics/x26_crossfit_bias/`. No calibration gate or X315 credit.
No incremental resume there. Save finished canonical results first.
Retain X26 red-cell diagnostic history separately.

Allow 30 core-hours initially (3.75 compute hours at eight fully occupied
cores plus setup, checkpoints, transfer and registration). X151 budgeted
25 core-hours at 2.54 core-seconds per property replicate, with 43.67 MB canonical
and 1.27 GB saved checkpoints and logs. Verify units against actual smoke.
Reforecast 10,000 times the summed per-draw phase costs over all 24 groups
plus finalization, extras and 2,000/1,000 paired diagnostic costs at their
own n. Reassess placement per guide, including the first-checkpoint 50%
overrun rule. No sharding, R, partial carry or reuse-subject.

Review targeted T, test_omitted_variable_plugin_{limits,refusals,second_order}.py,
test_x26_{crossfit_bias,red_cells}_reading.py and the ledger and provenance
tests against the complete record before registration. Keep logs outside output. Snapshot the entire CK including `_key.json`,
checkpoints/ and cached Python phase files at least hourly and after each
part to a separate checkpoint worktree, with verified parts ≤90 MiB.
Keep the runner active and polling. Restore the same complete key, clean
commit, environment and cache with new empty output and confirm reuse.
Never use --fresh. No manifest means stop and investigate interruption
before recovery. The final brief must pin commit, paths, placement, push
and recovery commands and cleanup. No dispatch until reviews and safety clear.
