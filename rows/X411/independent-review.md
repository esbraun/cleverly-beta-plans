# Verdict — Amend draft 2

**2 blockers · 5 majors · 1 minor**

Keep the three outcomes and retire configuration matching. The proposal is directionally right for the owner’s goal. However, two ordinary analyses would lose useful warnings despite substantial undercoverage. Several proposed row closures also conflate missing variance with ordinary finite-sample limitations.

## Blockers

### B1. A small low-overlap group defeats both the 5% rule and arm counts

**§§5.2–5.3 · `proposal.md:127–130,164–170`, `mapping.md:33` · High confidence**

I simulated a binary subgroup whose treatment probability is .01, versus .50 elsewhere. The outcome risk is .10 except among treated subgroup members. The analyst fits ordinary main-effect logistic regressions, missing the interaction.

| Setting | Coverage of nominal 95% interval | Today |
|---|---:|---|
| 6,000 rows, 4% subgroup, subgroup treated risk .65, propensity floor .05 | 155/400 = **.388** | `experimental` |
| Same, subgroup treated risk .35 | 287/400 = **.718** | `experimental` |
| 1,200 rows, 8% subgroup, declared true treatment probabilities, no clipping | 248/400 = **.620** | Mixed |
| Last setting, `supported` draws only | 16/160 = **.100** | `supported` |

Evidence in `binary.py`, `milder.py` and `counts.py`, seeds `[4111,i]` and `[4113,i]`, 400 draws each.

In the first setting the treatment regression is correctly specified before clipping. The subgroup never exceeds 5% of rows. Every arm has at least 248 observations of each outcome. Today the interval explicitly warns that truncation leaves a first-order remainder. The proposed threshold removes that warning.

The remainder contains

\[
E\left[\frac{g-g_0}{g}(Q-Q_0)\right].
\]

Clipping .01 to .05 can leave approximately \( .04 \times .8 \times .55 = .0176 \) error despite affecting only 4% of rows.

In the declared-mechanism example, 160 draws had no treated subgroup member. All read `supported` under T31. There were 514–594 treated people overall. The other 240 draws were flagged and 232 covered. The ordinary TMLE asymptotic justification still holds with the wrong outcome regression here (`docs/technical-reference/point-treatment-tmle.md:1839–1851`).

These are stress cases, but a small subgroup rarely offered treatment and a missed interaction are realistic observational-study problems.

**Smallest fix.** Flag active deliberate truncation and report its magnitude. Count followers in material low-propensity groups of the target population, including groups with zero followers. Add both examples to X413. The existing wording about where an estimate is decided does not specify this check for an ordinary arm mean.

### B2. Skewed costs lose their only visible caution

**§§5.2–5.3 · `proposal.md:143,161–172`, `mapping.md:36` · High confidence**

`cost.py` fits an in-sample linear TMLE for the treated mean with 1,000 rows, randomized treatment, one independent normal covariate and lognormal costs with log-scale SD 2.5. Both regressions are correctly specified.

| Measurement | Result |
|---|---:|
| True mean | 22.76 |
| First interval | [6.70, 15.07] |
| Coverage, seeds `[411,i]` | **493/600 = .822** |
| Monte Carlo SE | .016 |
| `experimental` today | 600/600 |
| `OutcomeTailWarning` today | 600/600 |
| `SparseInfluenceWarning` today | 0/600 |

The current explanation names undeclared bounds and unseen extreme costs. Draft 2 removes the warning and relegates the explanation to assumptions in the full summary.

Heavy-tailed expenditure is a credible application. Large arms and low regression dimension cannot recover unsampled large bills. The retained sparse-influence warning did not detect this example.

**Smallest fix.** Retain a visible, exportable tail caution for continuous means without credible bounds, deduplicated across estimates. Remove the routine warning for genuinely binary outcomes. Direct users to external tail evidence or sensitivity analysis.

## Majors

### M1. The DR-TMLE exception names the wrong boundary

**§5.2 · `proposal.md:133–145` · High confidence**

**The argument for plain output is strong.** At the true primary nuisances both corrections vanish. With the product rates, reduced-regression and solve conditions, the interval is justified. Plain TMLE offers no general one-wrong-model interval guarantee either.

A declared complete mechanism eliminates the offending term. With a wrong outcome regression and a correctly specified logistic maximum-likelihood treatment mechanism, the projection argument gives conservative inference under its regularity conditions.

**The argument for a caution is stronger when presenting DR-TMLE’s extra robustness claim.** Conditioning on a fitted index can leave a remainder linear in its error. Even a correct parametric outcome regression need not rescue an incorrect mechanism. The cross-fitted boosting example covered .63 at 4,000 rows despite the additional equations.

The proposal’s emphasis on an estimated *treatment* mechanism also misses two routes.

- A randomized trial with declared treatment probabilities still estimates the observation mechanism when outcomes are missing.
- Survival DR-TMLE can have declared treatment and estimated censoring.

See `docs/technical-reference/dr-tmle/theorem.md:47–51,138–148,618–642,666–696,714–725,758–771`.

**Smallest fix.** Keep the interval. Attach the qualification to the exported result wherever a relevant mechanism is estimated, including observation and censoring. Mark the additional one-wrong-model claim `experimental`, or explicitly drop that claim and state the ordinary two-nuisance contract for both methods. Preserve the known-mechanism exceptions and existing projection withholding.

### M2. The longitudinal fallback mistakes a design label for the problem

**§§2.4, 5.3 · `proposal.md:76–86,162,170`, `evidence/longitudinal.py:7–20` · High confidence on the counts, moderate on causal attribution**

Fresh draws of the proposal’s law produced the following results.

| Clusters | Coverage | Mean followers | Fits already flagged for regression width |
|---:|---:|---:|---:|
| 39 | .775 | 63 | 200/200 |
| 60 | .835 | 97 | 200/200 |
| 100 | .825 | 161 | 200/200 |
| 200 | .940 | 323 | 0/200 |

Evidence in `width.py`, 200 draws per size starting at seed 411000.

The proposal’s script omits the existing regression-width reason (`longitudinal/_node_widths.py:439–472`). Four columns require 200 followers. The retained `same_rows` rule therefore catches the clearest failures already. My 200-cluster result has Monte Carlo SE .017 and does not settle that case.

**Why the interval misses.** The chance of never treating multiplies three factors of the form

\[
\frac{1}{1+\exp(x)+\exp(2x)},\qquad x=.4W_2+.5L.
\]

High-\(W_2\) histories rarely follow the regimen and receive large weights when present. At 100 clusters only 1.91 followers on average had \(W_2>1\), although that subgroup represents about 16% of the population.

In `panel.py`, the half of draws with smaller maximum realized weight share had a *higher* average Kish count, 62 versus 33, yet worse coverage, .77 versus .88. Mean SE was .059 against empirical SD .079 in that half. Bias was small.

Missing influential histories can make the observed sample look healthier.

`control.py` supplied a further comparison using 300 draws at 100 clusters.

| Assignment law | Coverage |
|---|---:|
| Original | .843 |
| Uniform assignment | .917 |
| Two levels preserving the original never-treatment probabilities | .863 |

These controls implicate cumulative overlap and underestimated residual variation. They do not isolate every cause.

**Smallest fix.** Test follower counts in material baseline groups with low predicted path probabilities, alongside the existing width rule. The \(W_2>1\) split is a diagnostic for this law. Validate a general rule on other laws. Drop the blanket three-visit, three-level fallback unless residual silent failures justify it. It would flag sound fits and miss analogous two-level problems.

### M3. The own-data check can simulate away the failure

**§§5.4, 8 · `proposal.md:184–196,240` · High confidence**

I approximated the proposed check on draw 2 of the declared-mechanism binary example. The sample contained no treated subgroup member.

`check.py` uses the fitted logistic outcome regression, known treatment chances and 400 refits starting at `[4112,0]`.

| Simulated outcome law | Coverage | Coverage among 148 supported draws |
|---|---:|---:|
| Fitted regression | **379/400 = .948** | 136/148 |
| Change only the empty subgroup’s treated risk from fitted .090 to .65 | **254/400 = .635** | 19/148 |

Both choices are compatible with the observed outcomes in that empty cell. Printing .948 can reassure falsely without ever printing the word “pass.”

There are additional limitations.

| Caution | What fitted-law simulation can establish |
|---|---|
| `thin_data` | Can reproduce sparse counts and some finite-sample failures. Cannot recover unseen risks or tails. |
| `few_clusters` | Requires a generator preserving within-cluster dependence. |
| `same_rows` | Can reproduce overfitting under the chosen law. Misspecification may disappear. |
| `limits_bind` | Simulating from clipped probabilities can remove the original clipping bias. |
| `not_solved` | Can measure recurrence of numerical failure if failed refits are counted. |
| `fixed_weights` | Requires regenerating and re-estimating weights to measure their omitted uncertainty. |
| `experimental` | Cannot establish a missing theorem. |

For example, clusters of 40 with exchangeable outcome correlation .2 multiply the variance of a mean by \(1+39(.2)=8.8\). Resampling cluster covariates and independently generating outcomes sets that residual dependence factor to one. The actual panel law contains a shared latent (`tests/studies/clustered_panel_laws.py:17–32`).

**Smallest fix.** Initially support designs with a specified generator and independently computed target. Display the simulated assumptions, omitted mechanisms, failed refits, withholding and coverage among shown intervals. Stress plausible alternative laws or explicitly say which caution cannot be checked. Keep cautions regardless of the result. Narrow X412’s acceptance gate accordingly.

### M4. The study screen can clear a defective interval even on the right law

**§§2.4, 5.5 · `proposal.md:74–85,202–208` · High confidence**

At 300 independent draws, the probability of observing at least .90 coverage when true coverage is .89 is

\[
P\{\operatorname{Binomial}(300,.89)\ge270\}=.329.
\]

At .92 true coverage, the probability is .913. `counts.py` computes these exact probabilities.

A concrete fault is a .90 multiplier accidentally applied to the SE in a combination’s interval builder. The exact target and influence function can remain correct. Gaussian coverage becomes approximately

\[
2\Phi(1.96\times.90)-1=.922.
\]

The proposed screen will usually clear it, and a caution on the thin law clears that law automatically. The registered clustered-arm calibration requires coverage at least .935 and an SE-ratio interval within [.93,1.07] (`tests/studies/clustered_arm_reference.py:741–743,876–885`).

The few-cluster studies also require more than .90 observed coverage. They check bias, availability, excessive SE and a confidence bound on all-draw coverage, counting lost and withheld draws as misses (`tests/studies/few_cluster_sequential.py:8–28`).

**The .90 line is defensible for urgent triage.** It is too permissive as the definition of a defect. An interval covering .92 misses 60% more often than advertised.

**Smallest fix.** Prespecify the ordinary and targeted stress laws. Check interval construction, bias, SE calibration, both tails, failures, withholding, caution frequency and coverage among silent fits. Escalate borderline or systematic misses according to simulation precision. Retain cheap checks for routine combinations, including a screen when changing visits or repeats changes the deciding observations or dependence.

### M5. Several row closures would leave missing variance or bypassed withholding

**§§5.1, 7–8 · `proposal.md:117,226–231,241` · High confidence on the distinction, moderate on the exact repair**

The most concrete implementation inconsistency is **X401**. With two regimens and identity-link design rows \((1,0)\) and \((1,1)\), the slope is exactly the risk difference. SDR withholds the difference yet can show the same quantity after projection.

`projection.py`, seed `[382,0]`, reproduced this on the pinned library.

| Report | Estimate | Status | Interval |
|---|---:|---|---|
| Risk difference | −.163043 | `constant_node_plugin` | Withheld |
| Working-model slope | −.163043 | `influence_curve` | [−.234872, −.091214] |

Both estimates read `experimental`.

See `X401/scope.md:5–9,24–30`, `longitudinal/estimator.py:5324–5342,7333` and `longitudinal/msm.py:1480`.

A passing average coverage result does not justify bypassing a withholding decision for the identical quantity.

The other important rows divide as follows.

| Row | Recommendation |
|---|---|
| **X385** | Retain the continuous-outcome withholding. For binary outcomes, require a bound demonstrating negligible omitted variance before releasing material constant levels. |
| **X387** | Keep the targeted restoration work. Most benign binary cases cover, but the four-follower law covers .619 conditional on a constant level, occurring about 13% of the time. |
| **X352** | Retain the missing-component and degenerate-interval repairs. Distinct policies can produce [1,1] when neither deciding side has events. The rare mediation ratio covered .753 in 1,500 fits. |
| **X384** | Preserve variance components across repeated splits. One probe gives .655 for the median versus 1.000 for a single split with the component. |
| **X396** | Keep the single-split variance work open. The label repair was already assigned elsewhere. The proposed numerical candidate needs further validation. |
| **X395** | A caution is reasonable for ordinary log-ratio skew. The .889 figure is a bare Wald calculation. The minimum reported coverage among supported package fits in the main table is .915. |

Sources include `X385/scope.md:5–17,29–35`, `X387/scope.md:9–18`, `X352/plan.md:80,163–165`, `X384/scope.md:7–24`, `X396/scope.md:25–31` and `X395/scope.md:11–24`.

For X385, four independent fair binary outcomes agree with probability \(2/16\), while their mean has variance \(.25/4\). The observed zero variance does not establish negligible uncertainty. The pinned code already contains a cap on the mass-aware supplement path (`longitudinal/sequential.py:5495–5517`), so check its applicability before duplicating that repair.

**Smallest fix.** Preserve numerical work where a component is known to disappear or a withholding status is bypassed. Propagate the affected status through projections and contrasts, or supply the missing component consistently. Make these separate numerical changes before the bit-identical migration replay. Preserve the owner’s explicit X391 exception.

## Minor

### m1. The messages can be simpler without discarding the diagnostics

**§§5.2–5.5, 8 · `proposal.md:123–143,157–170,202–204,239–244` · High confidence**

Seven internal reason codes are reasonable. Users need fewer categories to understand.

- **Data limitations** — thin rows, events, clusters, overlap and tails.
- **Fit settings** — same-row fitting, binding limits and fixed estimated weights.
- **Numerical failure** — unsolved equations or omitted numerical error.
- **Theory limitations** — the specific unestablished inference claim.

Deduplicate inherited messages. Preserve individual reason codes and measurements in exports. Show the cutoff on expansion.

The 5% exemption and blanket longitudinal fallback can go. The evidence does not justify pooling the existing 20, 24 and 160 thresholds or combining ordinary cluster counts with replicate-design degrees of freedom.

There is also a development-cost ambiguity. Section 5.5 requires registered studies for new caution thresholds, while X413 proposes several new thresholds checked on committed evidence. Explicitly allow prespecified reanalysis where stored information suffices.

## What I found sound

- The three outcomes are substantially clearer than the current configuration-based support label.
- An unstudied combination alone is a poor reason to mark an interval.
- Keeping cautions attached to estimates, plots and exports is preferable to transient warnings alone.
- Preserving the 20 existing withholding statuses and comparing refusals and assessment verdicts during replay are important safeguards.
- I reproduced **1 of 7,404** filtered point-estimate cells below .90 at 20 or more nominal clusters. Twenty is a reasonable point-estimate warning threshold. The table heading should say nominal clusters because `evidence/floors.py:5–10` bins nominal counts.
- Retiring label-only work and floor-only reruns is reasonable. Preserve X211–X259’s evidence corrections, including the separation of controls from positive evidence.
- X357, X391 and X406 are suitable candidates for targeted diagnostics. X386 should retain a check for actual earlier events. X399 depends on X352’s tilted-bound decision. X403 needs restricted public access to split inference while preserving the internal records. F47 and X314 can move to evidence with their observed limitations.

The owner can reduce the study burden substantially while retaining responsibility for formula correctness, missing variance and known systematic failures.

## What I could not check

I verified both requested revisions and the library import. I read the affected row scopes, using `row.md` for F47 and X54 where a scope file was absent. I opened the first review only after writing my independent findings.

The proposed interface is unbuilt. I could evaluate its statistical design and approximate its simulation behavior, but could not test its final implementation.

I ran small independent probes only. I did not run test suites, registered studies, unmerged builds or the full migration replay. The large replicate files were unavailable. I used the committed few-cluster properties tables. The longitudinal probes fit the never-treatment regimen alone and reused seeds across controls. Coverage within selected subsets is descriptive.

The nine probes, each with its output, and the working notes with more numbers are in `evidence/independent-review/`.

## Commands and tools used

- PowerShell — `Get-ChildItem`, `Get-Content`, `Select-String`, `Select-Object`, `Where-Object`, `ForEach-Object`, `Measure-Object`, `Get-Date`, `Set-Content`, `Add-Content`.
- Git — `git -C plans rev-parse HEAD`, `git -C tmle rev-parse HEAD`.
- Python 3.13 — verified `cleverly.__file__` and NumPy, with the requested source paths first, bytecode disabled and numerical threads limited to one.
- Python probes — `cost.py`, `binary.py`, `milder.py`, `counts.py`, `check.py`, `panel.py`, `control.py`, `width.py`, `projection.py`.
