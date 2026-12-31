# Amend draft 2

**2 blockers · 5 majors · 1 minor**

Keep named, exportable cautions and retire configuration matching. Repair the silent cases and keep numerical fixes separate before committing to the row closures.

### Blocker · A small low-overlap group defeats both the 5% rule and arm counts

§§5.2–5.3, proposal.md:127–130,164–170 and mapping.md:33 · High confidence

binary.py and counts.py use seeds [4111,i], i = 0…399. A binary subgroup S gets treatment with probability .01 versus .50 elsewhere. Risk is .10 except .65 for treated S. The analyst fits ordinary main-effect logistic regressions, missing the interaction. These are stress cases for strong effect modification and poor overlap.

* At n = 6,000, prevalence .04 and g_bounds=(.05,.95), the treatment regression is correctly specified before clipping. Only 155/400 treated-mean intervals cover .122 (MCSE .024). S never exceeds 5% and at most nine treated rows belong to it. Every arm has at least 248 of each outcome. Today all read experimental for the bound, with only OutcomeTailWarning besides the learner deprecation. Draw zero gives [.0937,.1209]. The proposed per-arm rules lose the warning. Even reducing .65 to .35 gave 287/400 (.718) covering .110, all below 5% subgroup share, all ordinary influence-curve intervals with the truncation reason (milder.py, [4113,i]). The remainder contains E[(g−g₀)(Q−Q₀)/g], so clipping .01 to .05 can leave about .04 × .8 × .55 = .0176 error even on a small share.
* At n = 1,200, prevalence .08 and declared true probabilities, no clipping, 248/400 covered .144. In 160 draws nobody in S received treatment, near the predicted (1−.0008)^1200 = .383 probability. All 160 read supported (T31) and only 16 covered. There were 514–594 treated overall and at least 38 of each outcome per arm. The 240 draws with a treated member of S were flagged and 232 covered. The fit is asymptotically justified even with wrong Q (docs/technical-reference/point-treatment-tmle.md:1839–1851).

Flag any active deliberate truncation and show its magnitude. Check material low-propensity groups among all target rows, including those with zero followers, e.g. report target share, expected and observed treated counts by propensity tail. Add both laws to X413. A generic reference to “where decided” does not specify this check for an ordinary arm mean.


### Blocker · Ordinary skewed costs lose their only visible caution

§§5.2–5.3, proposal.md:143,161–172 and mapping.md:36 · High confidence

cost.py, seeds [411,i], i = 0…599, fits an in-sample linear TMLE for the treated mean at n = 1,000, fair randomization, one independent normal covariate, lognormal(0, 2.5) costs. Both conditional means are correctly specified. The truth is exp(3.125) = 22.76. Only 493/600 intervals covered (.822, MCSE .016). Draw zero gave [6.70,15.07]. All 600 read experimental and raised OutcomeTailWarning. The first cited undeclared bounds. None triggered SparseInfluenceWarning. The other warning was a learner API deprecation.

These are common cost-analysis ingredients, albeit with a heavy tail. Large arms and low design dimension cannot recover unsampled large bills. The proposal relegates the only relevant warning to assumptions. Keep an estimate-level tail warning for continuous means without credible bounds, including exports, once per affected group. Remove it for binary outcomes. Point to external tail evidence or tail sensitivity analysis.


### Major · The DR-TMLE exception names the wrong boundary

§5.2, proposal.md:133–145 · High confidence

The case for plain output is strong if the claim is ordinary two-nuisance inference. At truth both corrections vanish. With the product rates, reduced-regression and solve conditions the interval is justified. Plain TMLE offers no general one-wrong guarantee either. A declared complete mechanism removes the offending term, and with wrong Q a correctly specified logistic maximum-likelihood mechanism gives a conservative projection under the stated regularity conditions.

But “estimated treatment” misses a randomized trial with declared treatment and estimated observation probabilities, and survival with estimated censoring. Conditioning on a fitted index can leave a covariance linear in its error. Even correct parametric Q need not rescue wrong g. The cross-fitted boosting example gives .63 at n = 4,000 despite the extra equations. See docs/technical-reference/dr-tmle/theorem.md:47–51,138–148,618–642,666–696,714–725,758–771.

Keep the interval. Attach the qualification to the exported result wherever a relevant mechanism is estimated, including observation and censoring. Mark the extra one-wrong claim experimental or explicitly drop that claim and state the two-nuisance contract for both methods. Preserve the known-mechanism exceptions and projection withholding.


### Major · The longitudinal fallback mistakes a design label for the problem

§§2.4, 5.3, proposal.md:76–86,162,170 and evidence/longitudinal.py:7–20 · High confidence on the counts, moderate on causal attribution

width.py, 200 draws per size starting at 411000, got .775, .835, .825 and .940 at 39, 60, 100 and 200 clusters. The script in the proposal omits the existing width reason (longitudinal/_node_widths.py:439–472). It appeared on 200/200, 200/200, 200/200 and 0/200 respectively. Four columns require 200 followers. Mean counts were 63, 97, 161 and 323. Thus the retained same_rows already covers the clearest misses. My last figure has MCSE .017 and does not settle the 200-cluster risk.

The chance of never treating multiplies three factors 1/(1+exp(x)+exp(2x)), x=.4W2+.5L. High W2 histories rarely follow and get large weights when present. At 100 clusters only 1.91 followers on average had W2>1 despite that group's 16% population share. In panel.py the half with smaller maximum realized weight share had higher average Kish count (62 vs 33) yet worse coverage (.77 vs .88). Bias was small, mean SE .059 versus empirical SD .079 in that half. Missing influential histories can make the sample look better.

control.py, 300 draws at 100 clusters, gave .843 originally, .917 with uniform assignment and .863 with two levels preserving the never probabilities. The last two have the same never target. This implicates cumulative overlap and residual underdispersion, without isolating every cause. Test counts of followers in a material baseline group with low predicted path probability, including zero, alongside width. W2>1 is a diagnostic here, not a general cutoff. Drop the blanket three-by-three fallback unless residual silent failures justify it. Validate on held-out laws and report overlap with existing triggers.


### Major · The proposed check can simulate away the failure

§§5.4, 8, proposal.md:184–196,240 · High confidence

check.py approximates §5.4 on binary.py draw 2 with the fitted logistic regression and known treatment chances. Of 400 refits starting at [4112,0], 379 covered the simulated truth (.948). Changing only the treated risk in the empty subgroup from fitted .090 to .65, equally compatible with the observed data, gave 254/400 (.635). Among 148 supported draws the counts were 136 and 19. No pass label is needed for false reassurance.

A fitted conditional mean does not specify a continuous distribution or a cluster joint law. In cost.py a Gaussian error law with the same mean and variance has the same regression and radically different tails. For clusters of 40 with exchangeable outcome correlation .2, the variance of the mean is multiplied by 1 + 39 × .2 = 8.8. Drawing cluster covariates then independent outcomes sets the residual factor to 1. For the actual panel, a shared latent by first treatment creates precisely this dependence (tests/studies/clustered_panel_laws.py:17–32).

The check can reproduce thin counts, few independent units, same-row fitting and numerical failures under a specified law. It cannot validate unseen tails, missing dependence, a theory gap, or fixed estimated weights without regenerating and re-estimating them. Drawing from clipped probabilities can erase clipping bias. A single upper risk with zero events misses intermediate risks and heterogeneity. A near-.95 number still reassures.

Limit the first command to designs with a specified generator and independently computed target. Print assumed law, omissions, refit failures, withholding and coverage among shown intervals. Stress plausible alternatives or say the specific caution cannot be checked. Keep cautions regardless. Replace the universal X412 gate with named reproducible cases and explicit blind spots.


### Major · The screen can clear a bad interval even when it tests the right law

§§2.4, 5.5, proposal.md:74–85,202–208 · High confidence

For 300 independent draws at true .89, P(Bin(300,.89) ≥ 270) = .329 (counts.py). At .92 it is .913, though misses are 60% more frequent than advertised. A concrete fault is an SE multiplier of .90 in a combination's interval builder. Exact target and influence checks pass, Gaussian coverage is 2Φ(1.96 × .90)−1 ≈ .922, and a caution on the thin law clears that law automatically. The registered clustered-arm calibration requires coverage at least .935 and an SE-ratio interval within [.93,1.07] (tests/studies/clustered_arm_reference.py:741–743,876–885). An inflated SE also passes this screen. The actual few-cluster rule checks excessive SE, bias, availability and a confidence bound on all-draw coverage (tests/studies/few_cluster_sequential.py:8–28).

Use .90 for urgent triage only. Specify the ordinary and targeted stress laws before running. Check interval construction, bias, SE calibration, both tails, failures, withholding, caution frequency and coverage among silent fits. Require a precision-based escalation for borderline or systematic misses. Keep routine combinations cheap, but route changes in deciding rows or dependence through the screen even when only visits or repeats changed.


### Major · Keep missing variance and lost withholding separate from skew

§§5.1, 7–8, proposal.md:117,226–231,241 · High confidence on the distinction, moderate on which repair to use

X385/scope.md:5–17,29–35 documents a level contributing no residual variation. Withholding continuous outcomes is sound. For binary outcomes the four-follower law covers .619 conditional on a constant level, which occurs about 13% of the time (X387/scope.md:9–18). Four independent fair outcomes agree with probability 2/16 while their mean has variance .25/4. Zero observed variance cannot establish negligible risk. Benign cases also exist. Keep X385's check through contrasts and withhold material constant levels until a bound justifies release. Retain X387's narrow restoration work. Check the pinned code before redoing its cap, already present on the mass-aware path (longitudinal/sequential.py:5495–5517).

X401/scope.md:5–9,24–30 names the clearest implementation inconsistency. With two regimens and identity design rows (1,0) and (1,1), the slope is exactly the risk difference. SDR withholds the difference yet can show it after projection (longitudinal/estimator.py:5324–5342,7333, longitudinal/msm.py:1480). projection.py, seed [382,0], reproduces −.16304 withheld versus [−.23487,−.09121] shown, both experimental. Keep a regression check and propagate withholding to coefficients that read the affected cell. A passing coverage average cannot justify bypassing a status.

Retain the zero-width and missing-component parts of X352 and X384. Distinct policies can yield [1,1] with no deciding events (X352/plan.md:80). The rare mediation ratio covered .753 in 1,500 fits (X352/plan.md:163–165). Repetition loses the component, .655 versus 1.000 in one probe (X384/scope.md:7–24). X396/scope.md:25–31 explicitly leaves the single-split repair open after the label fix. Keep that dependency, without assuming the candidate is proven. Withhold degenerate unsupported inference or carry the component consistently in a separate numerical change before replay. Preserve the owner's explicit X391 exception. X395/scope.md:11–24 supports a caution for ordinary log-ratio skew. Its .889 is a bare Wald calculation. The displayed supported minimum there is .915.


### Minor · Simplify the messages and sequence the migration

§§5.2–5.5, 8, proposal.md:123–143,157–170,202–204,239–244 · High confidence

Group thin_data and few_clusters under one data warning with the unit and count. Group same_rows, limits_bind and fixed_weights under fit settings while retaining distinct actions. Keep numerical failure and theory limits separate. Deduplicate inherited messages, preserve reason codes in exports, and show the cutoff on expansion. Remove the 5% exemption and the proposed design fallback. The evidence does not justify pooling 20, 24, 160 or the design degrees of freedom.

Keep numeric fixes outside the bit-identical replay. Explicitly resolve whether the many new thresholds require registered studies under §5.5 or can use prespecified reanalysis with sufficient stored information. Close documentation rows after X414 checks corrected citations, figures and control roles.



## What holds

The three outcomes are simpler. Keep propagation through derived quantities, the 20 withholding statuses, and replay of refusals and assessment results. I reproduced 1/7,404 below .90 for the filtered point-estimate cells at 20 or more nominal clusters. Twenty is a reasonable warning threshold. The table heading says effective clusters, while floors.py:5–10 bins nominal counts. Among longitudinal design cells at 20 or more with some intervals shown but less than 98% shown, 361/877 were below .90 among shown intervals.

Retire label-only work and floor-only reruns. Preserve X211–X259 evidence corrections, including separation of controls from positive evidence. X357, X391 and X406 suit targeted diagnostics. X386 should retain a check for raw earlier events, X399 depends on X352's tilt decision, and X403 needs a restricted public view while preserving internal split records. F47 and X314 can move to evidence with their observed limitations.

## Limits

I verified both pins and the source import. I read each affected scope, using row.md for F47 and X54. I read the first review only after writing my findings. These are small independent probes and source checks. The proposed interface is unbuilt. I did not run suites, registered studies, unmerged builds or a full replay. Large replicate files were unavailable. I used the committed few-cluster properties tables. The panel probes fit never alone and reused seeds across controls. Coverage in selected subsets is descriptive.

## Commands and tools

- PowerShell with Get-ChildItem, Get-Content, Select-String, Select-Object, Where-Object, ForEach-Object, Measure-Object, Get-Date, Set-Content and Add-Content
- git -C plans rev-parse HEAD and git -C tmle rev-parse HEAD
- Python 3.13 with tmle/src and tmle first on PYTHONPATH, bytecode disabled and numerical threads set to one. Import check for cleverly.__file__ and NumPy. Ran cost.py, binary.py, milder.py, counts.py, check.py, panel.py, control.py, width.py and projection.py using the supplied interpreter. Each has a matching .txt output.
