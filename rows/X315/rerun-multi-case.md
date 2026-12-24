# X315 registered fixes for multi-arm and case-control

**Design for independent review. Hold both runs.** This supplements [plan §5](plan.md)
at plans 38ca17ab750c using library fbbda62f12124afb77693498a8dfb4da4b75ee0f.
Require the reviewed final declaration pin, passed safety work, GCP allocation and a
separate mechanical brief. Reason **fix** for all seven keys below. X151 results at
7888b059899 and 881d7f1f4ce remain authoritative pending registration. Both reruns keep
their legacy sizes under [Sizing](../../guide/studies.md#sizing), including the short
multi-arm ladder. No additional look, resizing, learner claim or linear-remainder claim.

## Reading and calculations

Run the whole original record, including unaffected targets. Use tests/studies/evidence/
registry.py, performance.py, comparison.py, property_verdicts.py and existing failure
accounting. Keep the .01 failure bounds, replicate keys, reference failures, complete
and worst-case readings, family verdicts and every refusal. Every primary requires a
99% standardized bias interval within ±.25, exact 99% coverage lower ≥.90 and 99%
bootstrap SE/SD interval within [.80,1.20]. Use log inference for ratios. Calibration
requires both entire 99% intervals inside [.93,1.07] and [.92,.98] respectively.
Keep 10,000 bootstrap draws. Diagnose every red before release under the plan and
[red-cell rules](../../guide/studies.md#red-cells). A failed control needs investigation.
Retain the gated multi-arm policy and reporting case-control policy. A reporting exit
code cannot establish X315 success. Keep owners and experimental restrictions until
all required checks pass and registration is reviewed. No retry to change a result.

The following are design probabilities over hypothetical new samples, conditional on
valid complete execution. Registered keys are already fixed. Count successes k by
inverting equal-tailed exact binomial intervals, then sum Bin(R,p) over qualifying k.
At standardized bias b use the normal mass for Z + b√R inside ±(.25√R − t(.995,R−1)),
or beyond .25√R + t in the control direction. For calibration follow
tests/studies/mtp_study_tools.py with s=c/√(2R), c at least C_FIT ≈1.0692,
and normal mass of N(ρ,s²) inside [ .93+2.576s, 1.07−2.576s ]. For the wider primary
screen apply the same construction on log scale with log endpoints. These approximate
bootstrap power and exclude execution failures and finite bootstrap error. Use union
bounds within shared draws. A missing predictive input leaves uncertainty.

## Ordinary multi-arm TMLE

Use tests/studies/{canonical_multi_arm_tmle,multi_arm_common,multi_arm_properties,
multi_arm_tmle_properties}.py and tests/unit/test_multi_arm_studies.py. Preserve seed
20260827, resampling 20261001 and all named streams including the arms batch.
All fits are in sample. For independent standard normal W, logits in source order
low, medium, high are 0, .25W1−.15W2, −.15W1+.25W2. Bernoulli Y has logit
−.5+d×code+.6W1−.3W2+.2W3 with codes 1,2,0 in that order, d=.6 except null d=0.
Strictly positive softmax, unbounded normal tails. Keep Python g bounds [.025,.975]
and the existing bound witness. No uniform overlap claim.

Independent 24-node Gaussian quadrature per dimension gives arm shares
(.32512,.33744,.33744), Y=1 shares (.16916,.23243,.11931), Y=0 shares
(.15596,.10501,.21813). Multiply by n for every fit. At null the event shares
are (.12570,.14419,.11931), non-events (.19942,.19325,.21813).
Minimum expected arm / arm-by-outcome below. At 500 the smallest arm is close
to 160 so fallback is plausible. Never condition the verdict on pooling.
Intervention means (.522490,.652875,.389202) give differences .133288 and
.263673 against high. Keep the registered Sobol truth. For medium minus high,
integrating the sum of both Q(1−Q)/g terms plus Var(Qmedium−Qhigh) gives efficiency
SD 1.18191 (.6), 1.16955 (null). Untargeted prior Q would yield zero contrast.
Both priors with targeting approach crude .68881−.35357, bias .07157 from
confounding, about 1.92 SD at historical SD .03720.

| Cell or each named member | n × R | Min counts | Correct-method forecast and control |
|---|---:|---:|---|
| multi_arm_binary each Python truth and each corresponding R truth, three means and low or medium vs high ATE, RR, OR | 1500 × 800 | 488 / 158 | At b=0, ρ=1 and .95 coverage, bias .999993, ratio .999989, coverage ≥742 passes .997736, joint ≥.99771 each. Existing R truth passes conditional on exact carry. |
| Each of nine paired rows | 1500 × 800 | 488 / 158 | See paired assumptions below. |
| double_robustness both_correct, outcome_correct | 1000 × 600 | 325 / 105 | .99960 each for bias at zero |
| treatment_correct | 2000 × 600 | 650 / 210 | .99960 for bias at zero |
| both_wrong | 1000 × 600 | 325 / 105 | >.99999 discrimination at 1.92 SD. All four require point ratio in [.1,10], negligible miss near 1. |
| root_n_and_efficiency n_500, n_2000, n_8000 | 500,2000,8000 × 400 each | 163 / 53, 650 / 210, 2601 / 840 | Each ≥376 covers passes .848978, bias .984126, point ratio [.80,1.20] >.99999, joint ≥.83309 |
| root_n_rate empirical_sd, reported_se | same ladder | 163 / 53 | Each >.9998 at slope −.5, interval inside ±.125 around it excluding −.25. Endpoint log SD ≤1.0692/√800 assumed for each statistic gives slope SD ≤.01929 by independent endpoints divided by log 16. |
| interval_calibration correctly_specified | 2000 × 1600 | 650 / 210 | Oracle Q, logistic g. Ratio .74055 at 1 (.83363 if c=1), 1500–1552 covers .98872, joint ≥.72926 |
| type_i_error sharp_null | 1200 × 400 | 390 / 143 | Upper ≤.10 allows ≤24 rejections, .848978 at .05 |
| power alternative | 1200 × 400 | 390 / 126 | Wald shift .263673√1200/1.18191=7.73, power >.9999999, ≥341 rejections for lower ≥.80 passes >.99999 |
| simultaneous_coverage arms__simultaneous_band | 2000 × 2400 | 650 / 210 | 2242–2332 joint covers, .999727 at .95 |
| arms__pointwise_joint_control | same draws | 650 / 210 | Upper <.95 allows ≤2251, >.99999 at historical .82875 |

Properties target medium minus high ATE except the shared nine-target joint batch.
Use logistic correct and prior wrong nuisances, oracle Q only where declared.
Preserve fit_joint defaults including random_state=0 and 10,000 Mammen draws
despite older configuration prose. No independent multi-arm calibration dispersion
pilot identified. The historical R=1600 interval [.96812,1.05911] implies c≈1.00
by log width ×√3200/5.152. This is sensitivity evidence only.

Carry tmle3 ed72f8a and sl3 0e8f236 through tests/canonical/multi_arm_tmle3/
regenerate.py with run_multi_arm_tmle3.R and ../multi_arm_helpers.R unchanged.
Match intercept-only Q and multinomial logistic g (nnet adapter), labelled high
reference, same samples and pointwise targets. The R script relies on package defaults
for bounds. Check provenance, exact reference payload, sample and target identities
and missing keys before accepting carry. Skip-reference alone checks only a subset.
For each comparison keep the shared conclusion and resolution rules. Conditional on
unchanged points, the paired ±.15 pooled-SD and 1.10 RMSE screens already pass
(maximum historical utilization .00751 and RMSE upper 1.00038). At zero coverage gap
and .01 discordance the −.025 lower screen passes with Φ(.025√(800/.01)−2.576)
≈.9999965. At true calibration excess .03 and assumed SD .003 the .05 upper
screen passes >.99997 and resolution .00773 clears .05. Historical maximum excess
upper .03122. These scenarios require rechecking on changed widths.

At these centers the primary and paired block has union lower about .979.
Across distinct sample streams, multiply this by .99960³, .83309³ less the
two slope miss allowances within the ladder, .72926, .848978, .99999 and
.99971 for the band pair. This gives roughly .35 joint lower under the model,
with upper .741 from calibration alone. Legacy false reds are plausible.
Do not multiply dependent targets or interpret this as a fixed-seed probability.

### Owner sensitivity

For both records use [development means](diagnostic-reading-review.md) D on 160
independent pairs. Scale the previous ratio and upper endpoint by exp(−D) as a
sensitivity only. A mean log move need not transport to a ratio of means or a
bootstrap tail. For an illustrative fresh ratio pass use s=log(old upper/old lower)/
5.152 and normal log intervals around the shifted center. Source files are the
respective performance-tests.csv and properties.csv under tests/canonical/.
The first four keys have prefix cleverly-multi-arm-tmle/multi_arm_binary/.
The last three are interval_calibration/case_control_design_{design}_{target}__gated.

| Key | D ± MCSE | Shifted ratio | Shifted upper | Fresh ratio pass |
|---|---:|---:|---:|---:|
| ate[medium vs high] | .012238 ± .000885 | 1.11242 | 1.18830 | .691 |
| or[medium vs high] | .012310 ± .000899 | 1.11088 | 1.18834 | .703 |
| rr[low vs high] | .009124 ± .000781 | 1.10887 | 1.18951 | .683 |
| rr[medium vs high] | .012115 ± .000914 | 1.10712 | 1.18864 | .683 |
| i_j1_ey0 | .045873 ± .004244 | 1.01696 | 1.04827 | .960 |
| i_j1_rr | .029643 ± .002812 | 1.01311 | 1.04453 | .980 |
| i_j3_ey0 | .012865 ± .001641 | 1.03728 | 1.06980 | .512 |

J3 EY0 has only .00020 headroom, much smaller than uncertainty in D.
J3 RR already had upper 1.06828. Do not infer passage or selectively rerun.

## Known-prevalence case-control TMLE

Use tests/studies/_case_control_known_prevalence_law.py,
case_control_known_prevalence.py and case_control_known_prevalence_properties.py.
Keep seeds 20271721/20271722, replicate_seed for primary samples, property_sample
and fit_seed as declared. No reference. Each design has 2,000 cases, 1,200 primary
samples and 3,600 independent property samples. Property arms share each sample and
fit seed. Every arm uses in-sample unpenalized logistic Q and g on W1, W2 and two
match indicators. No fold subdivision. The matched primary stays on the original
variance path. Its fixed-weight controls are distinct ordinary fits.

Independent W1 standard normal, W2 Bernoulli(.4), M split at ±.5. Treatment logit
−.3+.5W1+.5W2 and outcome logit γ+1.2A+1.2W1+.6W2 give strict positivity
without a uniform bound. Independent adaptive quadrature over [−10,10] split by
M and summed over W2,A gives γ=−3.77746922 at prevalence .10,
EY1=.13501387, EY0=.05181835 and ATE=.08319552. Use the law's original
200-node per-band constants. Each entry below applies to all four targets and
all controls of its design.

| Design | Rows | Cases A=0 / 1 | Controls A=0 / 1 | Set SD for EY1, EY0, ATE, log RR |
|---|---:|---:|---:|---|
| design_i_j1 | 4000 | 403 / 1597 | 1118 / 882 | .135096, .138036, .258791, 3.512528 |
| design_i_j3 | 8000 | 403 / 1597 | 3355 / 2645 | .093477, .108838, .191407, 2.680575 |
| design_ii_j2 | 6000 | 403 / 1597 | 1936 / 2064 | .187230, .122064, .209664, 2.571961 |

Expected case counts by M and A are (34,68), (118,365), (252,1164), rounded
independently. Matched controls are (135,69), (524,440), (1276,1555) by
2 × case band mass × P(A given Y=0,M) × 2000. Even the lowest band has about
102 sets. Models pool slopes across bands. Design I samples independently within
outcome, centering each curve separately with variance on √2000 scale
.1²Var(D|1)+.9²Var(D|0)/J. Design II uses known conditional prevalence and the
matched-set variance. Preserve all control calculations and RR on log scale.

### Forecast by key

The source is tests/studies/case_control_known_prevalence_pilot.csv, 2,000 per
design on pilot root 20271723, with tests/unit/test_case_control_known_prevalence_design.py
especially the sizing, control and pilot tests. Use this archived pilot once.
It predates the current variance change and its centers can disagree with X151.
The table pairs each primary case_control: target with its corresponding
interval_calibration/case_control_{design}_{target}__gated. Primary bias power
uses old standardized bias. Pilot ratio power uses the old center. Target ratio
power uses 1 with the same floored dispersion. Final column uses pilot coverage.

| Design | Target | Pilot c | Primary bias pass | Pilot ratio pass | Target ratio pass | Coverage pass |
|---|---|---:|---:|---:|---:|---:|
| I J1 | ey1 | .9601 | .99774 | .99023 | .99711 | .999999 |
| I J1 | ey0 | .9714 | >.99999 | .99330 | .99711 | .999999 |
| I J1 | ate | .9510 | >.99999 | .99199 | .99711 | .999990 |
| I J1 | rr | .9491 | >.99999 | .99547 | .99711 | .999999 |
| I J3 | ey1 | .9670 | >.99999 | .98356 | .99711 | .999995 |
| I J3 | ey0 | .9529 | >.99999 | .90566 | .99711 | .998763 |
| I J3 | ate | .9736 | >.99999 | .93478 | .99711 | .999966 |
| I J3 | rr | .9587 | >.99999 | .91684 | .99711 | .999701 |
| II J2 | ey1 | 1.0717 | .99923 | .99524 | .99699 | >.99999 |
| II J2 | ey0 | .9601 | >.99999 | .94492 | .99711 | >.99999 |
| II J2 | ate | 1.0476 | .99996 | .66112 | .99711 | >.99999 |
| II J2 | rr | 1.0386 | >.99999 | .42338 | .99711 | >.99999 |

At nominal coverage primary ≥1107/1200 passes .999982 and calibration
3354–3504/3600 passes .99999934. Primary ratio pass exceeds .999999 at 1.
Thus each primary passes with probability ≥.9977 using pilot bias, each calibration
≥.99698 at target. The pilot II ATE and RR ratios 1.032307 and 1.039978 are
within the original simultaneous departure screen (3.53 pilot SD). Both passed
X151 at 1.02163 and 1.02638. Keep all twelve. No new sizing or new pilot seeds.

| Each control at R=3600 | Count | Witness and forecast |
|---|---:|---|
| shrunken_se_control and noise_control on every calibration key | 24 | .70 scaling or independent one-set-SD noise divided by √2000 gives .70 or .7071 ratio at target. Upper <.93 power >.999999 each at s≤.01264. |
| iid_rows inflated_se_control I J1 EY1, EY0 and I J3 EY1, EY0 | 4 | Removing stratum centering adds squared conditional means weighted as in variance above. Exact ratios 1.559009, 1.135051, 1.729719, 1.144200. Lower >1.07 power Φ((ρ−1.07)/(ρs)−2.576) gives >.999999, .97572, >.999999, .99492. |
| design_bias unweighted I J1 and J3 all targets | 8 | Wrong outcome mixture. Absolute pilot standardized biases ≥4.65 and exact biases over pilot SD ≥4.68. Discrimination >.999999 each. |
| design_bias design_i_weights II J2 all targets | 4 | Wrong matched mixture. Exact biases .003463, −.003436, .006899, .093931 over approximate SD give absolute 1.48,1.47,1.56,1.50. Pilot magnitudes ≥1.51. Discrimination >.999999 each. |
| iid_rows I ATE and RR both J, own_weights_iid II all targets | 8 | Reporting only. I ratios 1.055562,1.002210 and 1.067328,1.002529. II drops within-set covariance. Retain even EY1 near 1.126. |

At target the calibration union lower is .965 and the whole-study union lower
about .932 with pilot primary biases, nominal coverage and the stated control
effects. This subtracts .0348 ratio, .00001 calibration coverage, .0031 bias,
.00022 primary coverage, .02936 iid and <.00006 other misses. With old pilot
centers instead, the joint upper is .424 and union lower zero. The old pilot
and shifted-endpoint scenarios quantify uncertainty only. Neither licenses a
changed verdict or predicts the exact same-seed run.

## Execution constraints for the later brief

GCP only through tools/study_vm.py under the shared cap and slot assignment.
No native sharding or merging. Separate clean pushed worktrees at the approved
pin, with git sparse-checkout add tests/canonical/multi_arm_tmle3 or
git sparse-checkout add tests/canonical/case_control_known_prevalence respectively
on the standard lean checkout. Preflight thread guards, reference presence, tree,
versions and final declaration. Each command below is for its own runner with
O a distinct new empty absolute directory outside the repository.

~~~bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python -m tests.canonical.multi_arm_tmle3.regenerate --skip-reference --keep-cache --jobs "$(nproc --all)" --output "$O" >"$O.stdout.log" 2>&1
~~~

~~~bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python -m tests.canonical.case_control_known_prevalence.regenerate --jobs "$(nproc --all)" --output "$O" >"$O.stdout.log" 2>&1
~~~

Multi-arm runs 800 primary plus 8,400 property fits (2,400 joint included),
initial 2 core-h. Case-control runs 3,600 primary plus 32,400 property fits,
initial 3 core-h. [Inventory](run-inventory.md) records .8 core-h budget and
1,649.6 seconds at four jobs respectively. Retime reviewed GCP smoke ≥2 per
group including joint multipliers and summaries before placement. Budget each
phase by count over measured throughput plus setup, snapshots, transfer and
push. Allow an hour overhead per VM and reforecast at first checkpoint if
more than 50% late. No reservation or wall-time promise here.

Use tests/canonical/regenerate.py scratch `~/.cache/cleverly/runs/<slug>/<key>/`
including checkpoints/ with slugs canonical-multi-arm-tmle and
case-control-known-prevalence. Snapshot and push partials and checkpoint tree
from a separate worktree to the assigned run branch suffixed -ckpt at least
hourly and after finished phases. Keep the session live with foreground polling
every few minutes. Restore the verified tree and scratch on restart, same key,
same command, new empty O, no --fresh. Confirm reuse in logs. Keep stdout outside O.
The shared multi-arm driver requires copying all manifest artifacts and manifest
from O to tests/canonical/multi_arm_tmle3/ after completion. The declared case
wrapper copies to tests/canonical/case_control_known_prevalence/ including run.log.
Retain all outputs even for a red verdict. Without a manifest stop and diagnose.
Verify hashes, full keys, paired provenance and missingness before registration.
Retain audit scratch through merge, then clean up per the brief.
