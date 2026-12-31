# X393 observations, 2026-12-30

At fcae02df915bfdb07c1e94d8c87d6d709453331f. Run the scripts under probes with src and repository root first on the Python import path, one numerical thread. J is stacked point jackknife, R point JK1, L longitudinal JK1.

## 1. Reproduction

Full targeting warns and can return both estimate and interval. See [full](probes/full.txt), [script](probes/full.py). At bound 1e-5 and one iteration all three full flags fail. J and R fail the support score check and L passes. Point support checks equations excluding constant-arm exceptions, longitudinal support reads solver residuals or the declared ratio. Failure adds an experimental condition, distinct from a withholding status. See src/cleverly/estimators/tmle.py:1594-1634, longitudinal/estimator.py:7044-7064, _support.py:5002-5149, fluctuation/iterative.py:1062-1096. X369 rev 4 item 5 and T7 retain whole-refit failure for longitudinal jackknife.

[Seed 370](probes/repro.py), [output](probes/repro.txt). With full convergence J and R at five steps and L at one have 8/10, 2/16 and 3/16 false flags. Zero recorded failures and zero convergence warnings. All three display experimental intervals. Max relative residuals 9.25e-8, 7.55e-10 and .0003933. All pass their child support score tests.

## 2. Incidence

[Script](probes/rates.py) and [results](probes/rates.csv). Thirty seeds per cell, reused across routes. Conditional on these designs and logistic learners, default targeting. Counts of returned refits only. The first pilot read std_error on withheld fits and tried six clusters on J (refused). Replayed withheld cases reading supplies_inference and used ten for J. The table keeps each final input once.

- Ordinary J/R/L 0/300, 0/540, 0/540 flags, 0/90 fits. Independent uniform weights identical counts. Few (10/16/16 groups of six), 0/300, 0/480, 0/480. L at six groups 0/180.
- Four percent events J/R/L 56/300, 23/540, 3/540 in 17, 6, 3 fits. Max absolute score 9.71e-13 or smaller, relative below 9.60e-13. None of those fits supplied the tested interval. Separation can veto a tiny score (fluctuation/iterative.py:1066-1068).
- Covariate-dependent treatment and outcome with lognormal weights, 0/130, 0/471, 0/540. 13 J and 3 R attempts raised, including effective sample size refusals. No zero denominators counted as successes.
- All 464 returned full fits experimental. No newly lost interval seen among the 433 shown (sum the interval column to verify). Small screen only, no coverage or population-frequency claim. Keep S3 provisionally.

## 3. Smallest repair and 4. Can it work?

[Root comparison](probes/oracle.py), [output](probes/oracle.csv). Rebuild SE on the same returned children and independently compare with default settled children, preserving the original full centre and accepting only complete, interval-supplying fits. Empty rows are outside the full-settled, child-flagged screen. The first candidate was just a counted warning. R seed 370 bound .003 cap 8 leaves one of 16 flagged and passes child checks. Warning keeps SE .0891826613 against .0891826590 and a null-containing CI. Withholding costs this interval. L .003 cap 1 loses one too (.04334186 against .04329599). J seed 371 .005 cap 12 misses by -4.12%, with 5/10 flagged and 3 score failures.

[Exact witness](probes/truth.py), [output](probes/truth.txt). Both W levels equally represented within every arm-outcome-group cell with observations. Every group has m/2 treated, m/4 treated successes, controls have m/4 plus alternating +/-2 successes. With balanced A at each W the propensity is constant, each solved arm equation gives its sample mean and standardization leaves it unchanged. Full ATE zero, each deletion +/-4/(15m). Exact JK1 SE sqrt(15)*4/(15m), same weights, zero deletions, bounds, split and reference. At m=8 the default agrees within 1e-12. Bound 1e-5 and cap 1 leaves all 16 refits short, full fit settled. A count alone keeps .114813 instead of .129099. At m=24 the relative residual .000262 still accompanies a 4.28% SE shortfall. Score-condition counts alone also catch settled children near zero thresholds. Try X369 failure next. Its aim is zero silently incorporated short solves, no calibration gain claimed.

## 5. Stop for a decision

[Mixed fits](probes/mixed.py), [counts](probes/mixed.csv), [records](probes/mixed.txt), [whole-refit trial](probes/verify.py), [checks](probes/verify.txt).

Two static regimens on the same 30 rare-event samples as L, 18 JK1 groups of ten, independent Bernoulli(.04) outcomes, one visit, defaults for all targeting settings. Five of 540 returned refits had separation and a false flag (one each in five fits, relative score 3.79e-13). All full fits converged. The library already withheld the affected mean and the difference in each. The other mean had an interval. Inserting whole-refit failure at the covariance call removed five of the 54 displayed arm intervals, all experimental. In all five cases all 18 estimates for the other regimen agreed with fitting it alone to 1e-13, the intervals to 1e-12, and all five contained .04. A check on these inputs alone says nothing about coverage in general.

Seed 39301, column r1. The treated mean .010945 and difference .043825 already have replicate_refit_plugin. The control mean .054770, SE .021158, interval [.010130,.099409] would keep only its value. Saved and reloaded results verify both sides. These are ordinary calls with few events. The first rule left a known wrong SE and the second removes independently reproducible intervals under defaults. Stop before a third design or a plan.

Code under src/cleverly at the pin. Point reads every draw's fluctuations (validation/_fit_record.py:484), longitudinal every regimen (longitudinal/estimator.py:3779, longitudinal/sequential.py:1445). The three silenced worker exits are estimators/tmle.py:6355-6367 and :6442-6454 and longitudinal/estimator.py:8252-8271. The variance code already distinguishes whole-refit failure from an unusable estimate (inference/cluster_jackknife.py:750-775, inference/replicate.py:1046-1068). JK1 centring and scale are data/replicates.py:360-364,828-829 and inference/replicate.py:308-319.

Decision requested. Accept whole-refit loss as for X369, or investigate limiting failure to estimates that depend on the short solve, naming and counting the affected refits. Recommend the latter. The five separate fits show what could be saved. No general dependency rule verified. A count alone retains all five but also the 11.1% short SE. No change to X369.

Stop point precedes completion of route attacks, study impact counts and sizing. The rates table records 317.41 CPU seconds, the root comparison 41.69 and the five-case trial 6.91. These exclude startup, other probes and discarded attempts. No registered study ran. On resumption check the current X369 revision, resolve the unit of failure, then finish steps 5-7. No study verdict inferred.

## 6. Decision test, 2026-12-30. Stop before plan

At the same pin, [declared.py](probes/declared.py) changes the stopping rule on the exact R law above. Seed 39381 is nominal because the flat law overwrites W, A and Y. There are 16 groups of 24. Compare the unbounded default iteration budget with step_bound=1e-5 and max_iter=1. Every full fit converged at zero, every fit displayed an interval and the only warning category was OutcomeTailWarning. The script checks that the displayed SE equals the SE reconstructed from the children to 1e-12. Six fits took 5.90625 CPU seconds after imports.

| Rule | Limited | Scores passing / 48 | Converged children / 16 | Max ratio or relative norm for relative | JK1 SE |
| --- | --- | --- | --- | --- | --- |
| relative | no | 48 | 16 | 1.04e-16 | .043033148291194034 |
| relative | yes | 0 | 0 | .000261666379 | .04119160821436864 |
| scaled_var | no | 32 | 0 | 64.8785761 | .043033148291194034 |
| scaled_var | yes | 32 | 0 | 41.5888308 | .04119160821436864 |
| sample_size | no | 48 | 16 | 1.67e-15 | .043033148291194034 |
| sample_size | yes | 48 | 16 | .007720282082 | .04116436554551814 |

The accepted limited sample_size fit misses by -4.34266%. Its largest relative norm is .000265538157. The settled fit under the same declared rule agrees with the exact sqrt(15)/90 = .04303314829119352. Removing one group shifts the control mean by 2/180 in either direction, leaves treatment at one half and keeps W balanced. Thus all 16 squared deviations equal (1/90)^2. No choice of full centre or change to the full fit explains the gap. The split would lose two of three limited intervals, neither within 1%, and keep the third in error. It would also lose the accurate unbounded scaled_var interval, a nondefault setting.

Under src/cleverly, fluctuation/_score.py:735-747 gives the declared thresholds. The bounded solver judges ratio <= 1 before the first step and can return immediately (fluctuation/iterative.py:1389-1410,1448-1460). Fluctuation stores the reported rule, thresholds, ratio and best index (:568-578). The point replicate worker still has the child at estimators/tmle.py:6442-6453 and sends only estimates on success. The centre and quadratic are inference/replicate.py:308-319. Neither checking every flag nor reading every reported ratio catches this example. A declared threshold permits error on the scale of a deletion. Investigate solving children to relative precision with the same declared full fit, checking the centre separately before proposing any replacement. No new cutoff established.

For ordinary point arm estimates estimators/tmle.py:12023-12041 assigns separation by dependency. Longitudinal regimen estimates take constant-node or separation status at longitudinal/estimator.py:7165-7170. See _inference_status.py:2581-2583 and inference/cluster_jackknife.py:663-676 for the parameter test. Even with a clean parent the child status fails that column at inference/cluster_jackknife.py:758-775,798,831 or inference/replicate.py:1052-1068,1084,1122. This checks the ordinary examples only.

[split369.py](probes/split369.py) pairs X369 evidence-review/rev3/mixed-main.txt and mixed-patch.txt from mixed.py, using longitudinal/estimator.py:13451. For converged parents all 16 losses among 26 shown pass the split, maximum reported failed-fold relative score 8.650850031581491e-13. All 16 match the fixed-only vector and SE. Among unconverged parents 13/13 losses also pass (maximum 9.962484795901915e-13), without a fixed-only comparison. This is a projection from saved scores. X369 plan.md:219,237 remains unchanged.

The explicit 1% stop applies. No plan, broader screens or study classification. The smoke measures this witness only.

## 7. The next rule to try, 2026-12-30

Three rules have failed: a counted warning keeps a wrong standard error, the flag alone removes sound intervals, and the solver's own tolerance accepts a wrong standard error under `sample_size`. Each judges one refit at a time. The question is about their joint effect on the standard error, and that can be computed.

Let `t_r` be the estimate of refit `r`, `s_r` the mean of its targeting equation that is left, summed over all fluctuations that enter the estimate, and `V` the quadratic form of the variance (jackknife or replicate weights, centred as shipped). To first order `t_r + s_r` is the estimate of the settled refit. The root of `V` is a seminorm, so

    | sqrt(V(t + s)) - sqrt(V(t)) | <= sqrt(V(s)).

So one number per estimate, `sqrt(V(s)) / sqrt(V(t))`, bounds the relative error that all short solves together put into its standard error, to first order. The rule to test: withhold the estimate's interval when it is above .01, and say how many refits stopped short. It is one number per estimate, so an estimate that does not use a short solve keeps its interval. It needs no reading of flags or of stopping rules, and it does not depend on the unit.

Read but not run. To be checked first: the witness of section 6 (it must be above .043 there and near 0 in the unbounded `scaled_var` fit), the 11.1% case of section 4, the five fits of section 5, and whether every route still holds `s_r` for each estimate when the variance is formed. Second order: a refit far from its root, where `s_r` is not the change. A separated refit whose estimate does not exist is another matter and keeps its present status. If the bound proves too strict, `V(t + s)` itself is the next candidate for the test.

## 8. What came of it, 2026-12-30

The bound of section 7 was not adopted. It withholds an interval that can be repaired. [Plan rev 1](plan-rev1.md) solves the refits instead, and keeps sections 1 to 6 as its evidence.

**Corrected later the same day.** Plan rev 1 is dropped. Sections 1 to 6 compare main's standard error with that of a solved fit, which is the wrong measure for a limited one. [The check of the review](independent-plan-review-check.md) has the right measure, and [plan rev 2](plan-rev2.md) the rule that came of it.
