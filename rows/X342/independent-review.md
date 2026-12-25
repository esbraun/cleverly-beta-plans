# X342 independent review

# Verdict — Changes requested

**1 blocker · 3 major · 2 minor**

The two new studies pass their declared numerical gates. The most important missed issue is a T12 counterexample that retains the published mean risks, cluster design and regression specification, yet produces serious undercoverage while every fit reads `supported`.

## Findings

### 1. Blocker — T12 supports a design with demonstrably poor coverage

**Location** — `src/cleverly/_support_families/_tmle.py:265–282`, `tests/studies/_design_width_clusters_law.py:149–165`, `docs/technical-reference/method-evidence/in-sample-design-width-clusters.md:166–174`

**Failing input.** Use the new study's `j40` treatment design, cluster sizes, independent covariates, propensity learner and outcome learner. Change the cluster-specific outcome risks to

- \(U_c^0=0.375\) with probability 0.96 and \(U_c^0=1\) otherwise.
- \(U_c^1=0.5\).

The risks remain independent of treatment and covariates. Both fitted regressions remain correctly specified for the conditional means. The marginal risks are exactly 0.4 and 0.5, as stated in the new limits.

**Evidence.** The probability of observing no high-risk cluster is \(0.96^{40}=0.19537\). Conditional on that event, I ran 200 small simulations using the library's actual fit and the study's treatment-generation code.

| Reading | Result |
|---|---:|
| All five targets supported under T12 | 200/200 |
| Upper endpoint of `ey0` below 0.4 | 179/200 |
| Lower endpoint of ATE above 0.1 | 122/200 |

Even granting perfect coverage whenever a high-risk cluster occurs, the implied upper bound on `ey0` coverage is approximately

\[
1-0.96^{40}(179/200)=0.8251.
\]

Using the lower endpoint of an exact two-sided 99% interval for the conditional miss probability still gives an upper bound of **0.8385**. This is substantially below the study's 0.92 calibration threshold.

The existing X238 limitation warns about rare responding clusters. The new limits nevertheless omit this failure mode for the arm mean on the very design used to justify the width exception. The study's uniform risk distributions provide much less skewed cluster heterogeneity.

This also challenges the plan's premise that cluster-level noise covariates identify the hard case. They exercise regression width but leave another important source of finite-sample failure unexplored.

**Confidence** — High.

**Smallest fix** — Explicitly limit the claimed calibration to the measured cluster-risk laws and add a rare-cluster stress cell before treating the width exception as generally supported. If the support contract requires empirical coverage for the admitted design class, narrow the exception until that additional gate passes. The example does not establish that removing one regression column would repair coverage.

### 2. Major — The wide control changes three things at once

**Location** — `tests/studies/_design_width_clusters_law.py:102–110`, `tests/studies/in_sample_design_width_clusters_properties.py:73–87`, `docs/technical-reference/method-evidence/in-sample-design-width-clusters.md:27,109–110`

**Failing state.** Compare the gated `j68` ATE against `j68_wide`.

| Component | `j68` | `j68_wide` |
|---|---|---|
| Outcome columns | 3 | 21 |
| Propensity | Logistic GLM | Constant prior |
| Treatment draws | Conditioned on qualifying | Unconditioned |

The negative control records an SE ratio of 0.786685, upper endpoint 0.802857, and coverage 0.885875. Those readings establish that the instrument detects underestimation in the combined alternative.

They do not isolate width as its cause. In particular, the wide control admits treatment allocations outside the tier being investigated. Its gate could pass if changing the propensity or the conditioning caused the defect.

The source acknowledges both changes and cites separate development measurements of 0.96 and 0.98. Neither matched narrow comparison appears in the committed study's positive or control cells. The documentation describes the result as evidence that the study detects excessive regression width.

The plan deliberately chooses this control, so this is a gap in the plan itself.

**Confidence** — High.

**Smallest fix** — Add a matched three-column control using the same propensity and treatment-draw rule as `j68_wide`, with an explicit acceptable calibration criterion. Alternatively, retain the current control and describe precisely the combined failure it detects.

### 3. Major — The same-number exception can survive without a relevant equality test

**Location** — `tests/unit/test_support_scope_sources.py:922–953,1175–1182`, `tests/unit/test_support_same_numbers.py:30–35,65–89`

**Failing state.** Change the test name associated with `T31` in `SAME_NUMBERS` to `numbers`, `percentile`, or the C11 test's name.

The existence check still succeeds because it verifies only `callable(getattr(module, test))`. The exception-removal code uses the declared extra families and never reads the test name. The registry comparison therefore still discards the T31 discrepancy.

There is a second independent gap. The equality test runs at 20 bootstrap refits, which cannot earn the registered percentile label. The 200-refit test compares labels only. A defect that changes the larger fit's percentile endpoints at the supported count could pass both tests.

I independently compared smaller and larger T31 fits at 200 refits. They agreed on my draw, so I found no current numerical failure here.

**Confidence** — High.

**Smallest fix** — Bind each exception to its specific collected equality test and assert the row and added families the test exercises. Compare the small and large requests at 200 refits in the existing label test. Retain the seed control.

### 4. Major — The clustered scope audit accepts partial evidence

**Location** — `tests/unit/test_support_scope_sources.py:80–87,772–814`

**Failing state.** Suppose `j40__ate__correctly_specified` passes but another `j40` target fails, or the wide control fails.

`_clustered_designs()` takes individually passing positive cells. It reconstructs a width from any surviving cell and removes dominated designs. Consequently, the scope audit can still conclude that three columns on 40 clusters are measured.

That differs from the declared rule. Every target and the shrunken control must pass, larger designs must pass, and failure of the wide control removes the pair altogether.

The separate `test_the_row_holds_the_pair_that_the_run_measured` at `tests/unit/test_in_sample_design_width_clusters_design.py:163–168` does check the full verdict. That protects the current suite, but the supposedly independent source audit would disagree with a correctly narrowed registry after such a failure.

**Confidence** — High.

**Smallest fix** — Filter S2 through the complete per-design verdict and the declared descending fallback rule before contributing designs to the source audit. Add mutations for a single failed ratio, a failed shrunken control and a failed wide control.

### 5. Minor — The paired-gain interval is incorrectly called exact

**Location** — `docs/technical-reference/method-evidence/band-t-reference-stochastic.md:26`, `tests/studies/evidence/properties.py:460–519`

**Failing state.** Read the published paired improvement of the t band over its normal-reference control.

The page describes exact 99% intervals for the gain. The implementation pairs the draws, subtracts coverage indicators and calls the percentile-bootstrap mean-difference interval.

The committed counts are 5,294 and 5,256 out of 5,600, a gain of 38/5,600. The published bootstrap interval is 0.004107–0.009821. For comparison, the exact binomial interval for 38 gains in 5,600 nested comparisons is approximately 0.00429–0.00994.

The discrepancy concerns the stated procedure. The gain is reported only, so the support decision is unaffected.

**Confidence** — High.

**Smallest fix** — Describe coverage intervals as exact binomial intervals and the paired-gain interval as a paired percentile bootstrap.

### 6. Minor — The explanation of joint coverage is mathematically incorrect

**Location** — `docs/technical-reference/method-evidence/band-t-reference-stochastic.md:137`

**Failing state.** Consider two band members where one has marginal coverage 0.90 and the other has coverage 1.

The limitation says that overcoverage of one estimate can offset undercoverage of another. Joint coverage satisfies

\[
P\left(\bigcap_j C_j\right)\leq\min_jP(C_j).
\]

The example's joint coverage cannot exceed 0.90. Increasing another member's coverage cannot conceal a marginal failure below the joint coverage floor.

**Confidence** — High.

**Smallest fix** — Explain that the joint criterion does not establish nominal marginal calibration or efficient interval widths for each member.

## Checks with no finding

### Theory and numerical invariance

**C11.binary — no finding.** The arm equations and additional observed-outcome equation support the section 1 argument. I independently fitted the two ratios alone and with all three population targets on the same binary sample.

| Target | Estimate | SE | Interval |
|---|---:|---:|---|
| RR | 1.717338213496068 | 0.04332974464364083 | 1.577356156494605–1.8697429413075954 |
| OR | 2.7986398126120315 | 0.08092804685242021 | 2.3876972924724824–3.280308950983733 |

All displayed numbers agreed exactly between requests. The P2 restriction on simultaneous bands remains separate.

**T31 — no finding on the numerical rule.** The independent 200-refit comparison produced identical ATE estimates, SEs, Wald limits and percentile limits.

- ATE 0.2481701565971292
- SE 0.01843210505744763
- Percentile interval 0.20995811458991973–0.2845234161697365

Only the ATE percentile interval read supported. The other six read experimental. The implementation also requires complete usable refits, which protects against transferring support after dropped replicates.

The rule is sound when equality holds as a property of the estimation procedure across the relevant sampling distribution. Equality on a finite collection of draws alone cannot establish that property.

### Registry and boundaries

**Evidence slugs and maps — no finding.** The directory-to-slug mapping adds the stochastic study to `G08.in_sample`. The cross-fitted row retains the static study. The T12 pair and exemption registration agree with the green committed verdict.

**G08 classification — no finding.** I exercised actual two-visit fits with the t reference.

| Plans | In-sample | Five-fold |
|---|---|---|
| Three static plans | Supported | Supported |
| `mix` and `taper` alone | Experimental | Experimental |
| Three static plans plus `mix` and `taper` | Supported | Experimental |

The stochastic-only request used `mix` as reference. Its unmeasured contrast restriction explains the in-sample experimental result. The cross-fitted fit additionally reports the new static-family restriction.

**Cluster boundary — no finding on implementation.** With 200 rows per cluster, alternating treatment counts of 90 and 110, two covariates, and the five requested targets, I observed the following.

| Rounded effective count | Result |
|---:|---|
| 39 | Experimental for the combined five-target request |
| 40 | All five supported under T12 |
| 41 | All five supported under T12 |

The dependence tier uses a debiased arm count and rounds it. The pooled outcome-width exception uses the Kish count of total cluster masses. These are distinct checks, consistent with the current implementation.

**Stored results, derived contrasts, repeated fits and presentation — no finding in the traced paths.** The derived support combination, BootstrapSummary finalization, longitudinal band construction, repeated-band shape restriction and summary/plot consumers I inspected did not reveal a new route that upgrades these experimental results.

### Committed study results

**S1 — no finding on the numerical gate.**

| Quantity | Recomputed |
|---|---:|
| Primary tests passing | 13/13 |
| Property replications | 5,600 |
| t-band coverage | 0.945357 |
| Exact 99% interval | 0.937058–0.952888 |
| Normal-reference coverage | 0.938571 |
| Paired gain | 0.006786 |
| Pointwise joint coverage | 0.667143 |
| Pointwise 99% upper endpoint | 0.683304 |
| Median minimum df | 63.4776 |
| Floor bindings / refusals | 0 / 0 |

The normal reference also passes the coverage gate. The plan and result discussion disclose this. The independent reproduction of the committed pilot's predictive calculation gave approximately 0.992 for the positive coverage gate. The plan's earlier pilot and committed pilot have different readings.

**S2 — no finding on the positive-cell gates.**

| Quantity | Recomputed |
|---|---:|
| Primary tests passing | 5/5 |
| Positive calibration cells | 25 |
| Replications per positive design | 28,000 |
| Coverage range | 0.946643–0.951964 |
| SE-ratio range | 0.986794–1.001376 |
| Largest absolute standardized bias | 0.021671 |
| Lowest supported share | 0.998321 |
| Wide-control SE ratio | 0.786685 |
| Wide-control upper endpoint | 0.802857 |
| Wide-control coverage | 0.885875 |

The five shrunken controls have upper SE-ratio endpoints below 0.71. The positive-cell exact coverage endpoints agree with the CSVs to floating-point precision. All bias intervals lie inside their declared margins.

The committed pilot's approximate summed predictive misses for the 25 coverage and SE-ratio gates are respectively 0.0000075 and 0.0006665. These are comfortably inside the sizing allowance.

**Conditioning and truths — no finding.** Treatment-only redraws precede risk and outcome generation. The generating laws give the stated means, ATE, risk ratio and odds ratio. Ratio estimates and truths are evaluated on the log scale.

**Historical T12 corrections — no finding.** The three old-study coverage minima are 0.952625, 0.958500 and 0.955875. The revised limits correctly report 0.953, 0.959 and 0.956, with the historical qualification.

**Estimator changes — no finding.** The production diff changes registry declarations, metadata and support conditions. I found no change to a point estimator, variance formula, interval calculation or critical value.

## What I could not check

- I did not run a test suite, regenerate either study, inspect the large Parquet replicate files, or reproduce the study-wide bootstrap distributions from raw replicates.
- I did not perform an exhaustive before-and-after label dump. I checked the relevant production diff, traced the routing code and exercised representative fits.
- I did not exhaust every stored-result, plotting, weighting, missingness, fold and estimator-option combination.
- The environment lacked `pyarrow`, preventing direct import of some canonical-study wrappers. I used the public estimators and independent law modules for the numerical checks instead.
- The conditional T12 simulation is an independent counterexample, with Monte Carlo uncertainty quantified above. It is not a registered study rerun.

## Commit and command record

**Library HEAD** from `git rev-parse HEAD`

`2965bd42535407a22fe4ee132dd30c7d29f141b1`

**Plan revision** — rev 4 at `5b6c2a138d3d5bc59bc9e2884192f1d29f5871d4`. Only `rows/X342/plan.md` was opened from that folder.

The [full shell command transcript](file:///dev/shm/review-commands.txt) is saved at `/dev/shm/review-commands.txt`. It includes the command arguments, path selections, Python heredocs, unsuccessful attempts and calculations, with repository-owner details redacted.

**Tools used**

- One persistent Bash shell through `exec_command` and `write_stdin`.
- Shell built-ins `cd`, `export`, `echo`, `printf`, `history` and variable assignments.
- `git clone`, `git fetch`, `git sparse-checkout init`, `git checkout`, `git rev-parse`, `git diff`, `git show`, `git status`.
- `cat`, `head`, `tail`, `grep`, `rg`, `sed`, `cut`, `nl`, `which`, `wc`.
- `curl` and `unzip` for the repository-pinned `narwhals` and `cloudpickle` dependencies, isolated under `/dev/shm`.
- Read-only Python calculations and small simulations using NumPy, pandas, SciPy, scikit-learn and the checked-out library.

**Apps, connectors, `gh`, pushes and posts** — none. All working files were confined to `/dev/shm`.