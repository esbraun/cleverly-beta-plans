# X339 independent plan review

**Verdict — Revise before implementation.** The classifier is feasible, but the proposed checks admit models that violate the stated scope. The evidence also does not establish .75 as a reliable coverage boundary.

**3 blockers · 5 major · 2 minor**

I reviewed the plan independently against the pinned library. I ran individual fits and hand calculations, without running a test suite or study.

## Blockers

### B1. An exact site-level direction survives the proposed check

**Location** §§1–3, `longitudinal/_estimand_kinds.py:289–300`, `msm.py:184,209–232`  
**Confidence** High

I fitted a two-arm, equal-weight, in-sample logit MSM with 32 clusters of 40 rows. Its design was

\[
(1,a,W,W+bS),
\]

where \(W\) varies by row and \(S\) alternates between −1 and +1 by site. The difference between the last two columns is exactly \(bS\).

| \(b\) | Fit accepted | C detects site direction | D shares |
|---|---|---|---|
| 1 | Yes | Yes | .999998, 1, .973038, .999958 |
| .00003 | Yes | **No** | .999998, 1, .999958, .999958 |

Both fits returned floor 30 and `influence_curve` on every coefficient before the proposed change. The second would retain those readings after it.

The classifier discards eigenvectors below a relative threshold of \(10^{-9}\). The model itself accepts reciprocal condition numbers down to \(10^{-10}\). There is consequently a range of accepted designs whose site direction the classifier discards.

I also reproduced the miss with a direction nearly collinear in one arm and well separated in the other.

**Smallest fix** Use a rank-revealing decomposition of the evaluated design and its within-cluster residuals, with compatible rank tolerances. Treat numerically unresolved directions conservatively. Add both accepted examples above to test 3.

### B2. A law just above .75 can have coverage below 46%

**Location** §1, §2a question 3, `evidence/results.md`  
**Confidence** High for the constructed counterexample

I constructed a balanced binary-outcome CATE projection with 30 independent clusters, 400 rows per cluster, equal weights and two arms. The modifier takes balanced positive and negative values within every cluster, with absolute value 1 in 15 clusters and .52 in the other 15.

Its slope share is

\[
\frac{(1+.52^2)^2}{2(1+.52^4)}=0.75197645.
\]

For the ordinary clusters, control risk is .50 and treatment risk differs by ±.01 according to modifier sign and a fixed alternating site sign. Independently, each site has probability .02 of instead having a treatment effect of .45 times modifier sign. Outcomes within each balanced cell can have fixed totals with randomized row order.

The ordinary realization gave the following actual library output.

| Quantity | Value |
|---|---:|
| Slope estimate | −.000252 |
| 95% interval | [−.005114, .004610] |
| Reference df | 21.5623 |
| Inference status | `influence_curve` |
| Population projection slope, including rare sites | .010521 |

The probability that no rare site occurs is \(.98^{30}=.545484\). On that event the interval misses. Even granting coverage on **every** other realization gives an upper bound of **.454516**.

This is deliberately a stress law, not a claim about typical users. It demonstrates the limitation of a design-only share. The fit's separate support record already warned about absent kinds of clusters.

The plan's own evidence is weaker than its conclusion too. Among the lognormal draws above .75, coverage is .923 on 235 intervals, .930 on 359 and .928 on 345. The corresponding approximate Monte Carlo SEs are .017, .013 and .014. The CATE row even gives .923 on both sides of .75.

**Smallest fix** Describe .75 as a conservative design screen inherited from the longitudinal rule. Remove the implication that it establishes coverage above the boundary. If that implication is required for the support claim, obtain evidence for the admitted class and explicitly delimit the laws covered.

### B3. The equal-weight check fails the plan's own stopping condition

**Location** §2a question 4, §3 item 1, §9 question 2, `longitudinal/_estimand_kinds.py:215–216`  
**Confidence** High

I supplied the known projection-weight function

```python
lambda a, w: np.ones(len(w["V"])) * (1 + float(a) * 5e-13)
```

The evaluated fitted weights had range `5.000444502911705e-13`. The proposed `np.allclose(..., rtol=1e-12, atol=0)` returned `True`.

This is an intentional arm-dependent weight function. The fitted arrays contain distinct values. No information is missing at the classifier.

Its practical statistical effect is negligible, but the plan explicitly rejects nearly equal weights and explicitly requires redesign if an unequal function gets through. Those commitments make this a blocker under the stated acceptance rule.

**Smallest fix** Compare the evaluated positive-mass weights exactly, including across arms. Alternatively, explicitly define a numerical equivalence tolerance and amend the acceptance and stopping conditions together. Test on both sides of that tolerance.

## Major findings

### M1. D measures concentration, and cannot establish meaningful within-site variation

**Location** §1 condition C and D, §2a questions 1 and 3, §4 tests 3–4  
**Confidence** High

I used a balanced site indicator \(S=\pm1\) with row noise of scale .01 in **one of 32 clusters only**.

\[
V=S+.01\,1\{g=0\}W
\]

The equal-weight logit design was the usual \((1,a,V,aV)\).

| Check | Observed |
|---|---|
| C | False |
| D, intercept and treatment | 1, 1 |
| D, modifier and interaction | .99999999, .99999999 |
| Existing status | `influence_curve` on all four |

The proposed rule retains every entry. Squared loadings are spread almost perfectly across the sites because the site indicator is balanced. That says very little about where the within-site variation occurs.

The pilot's Gaussian site effects obscure this distinction. Gaussian site magnitudes disperse the leverage, whereas a balanced binary site variable need not.

**Smallest fix** Specify whether the intended requirement is any within-cluster variation or substantive within-cluster information. For the latter, measure the distribution of within-cluster residual variation separately. Add the balanced binary example. Remove the assertion that D generally closes C's edge unless it is demonstrated.

### M2. The admitted model class is substantially wider than the measured one

**Location** §§0–2, §7, `tests/studies/few_cluster_point_estimands.py:208–222,296–303`  
**Confidence** High

The study measured the particular four-column span \((1,a,W_1,aW_1)\) and projections on \((1,W_1)\). It supplied neither arbitrary four-term bases nor arbitrary two-term bases.

I fitted the following interaction:

\[
U_a=W+aS,\qquad X_a=(1,a,U_a,aU_a)
\]

with \(S=\pm .1\) constant by site. Each arm separately has a row-varying modifier. The difference \(U_1-U_0=S\) is entirely site-level.

The library accepted it. C returned false, and D returned `.999991, .999991, .965034, .965219`. Every coefficient would keep its entry.

The per-cell check cannot see this cross-arm relationship. It also cannot distinguish the measured basis from unrelated four-column designs. A linear reparameterization may change individual coefficient shares even when the fitted response surface is unchanged.

**Smallest fix** Either restrict the measured claim to the supported design structure, including a common row modifier across arms, or explicitly document the extrapolation. Check cross-arm combinations if the intended prohibition covers those directions. Continue assigning post-fit coefficient contrasts their separate derived floor.

### M3. The experimental-support test can pass before the change

**Location** §2a question 3, §4 tests 2 and 10, §6, `evidence/hard.py`, `evidence/byshare.py`  
**Confidence** High

At 32 clusters, my ordinary row, six-site indicator and site-only MSM fits returned the following on the unchanged library.

| Input | `estimate.inference` | `estimate.support.label` |
|---|---|---|
| Ordinary row modifier | `influence_curve` | `experimental` |
| Indicator held in six sites | `influence_curve` | `experimental` |
| Site-only modifier | `influence_curve` | `experimental` |

This held for all four coefficients. My .751976 CATE example also had experimental support before the proposed change.

`byshare.py` selects `st == "influence_curve"`. It never checks `support.label`. Consequently, its counts are evidence about the inference status, not necessarily about how many users see a supported interval.

Test 2's experimental-label assertion can therefore succeed even when support propagation is broken. Its floor, reason and status assertions still have value.

**Smallest fix** Report inference status and support classification separately. Use a positive-control configuration with genuinely supported baseline support for the support-transition assertion, or test the specific added reason and provenance when the baseline is already experimental.

### M4. Section 2a omits callers and floor consumers

**Location** §2a question 2, §3 items 2–5  
**Confidence** High for the identified code paths

The required `scope` argument makes the recursive call particularly important. A stratified estimate invokes the classifier twice.

The following inventory adds the routes and readers missing from the plan's table, or distinguishes subroutes it groups together.

| Omitted route or reader | Location and consequence |
|---|---|
| Recursive stratum classification | `estimators/_estimand_kinds.py:285` must forward `scope`. A required keyword otherwise raises `TypeError` on the recursive call. |
| Direct unit helper | `tests/unit/test_estimand_floors.py:172–173` must supply the argument for all its callers, including non-model kinds. Editing only the two model stubs is insufficient. |
| Bootstrap full refits | `estimators/tmle.py:11708` calls `_retarget_detailed` directly, with newly evaluated nuisances. |
| Bootstrap attachment | `inference/results.py:2639–2677` reads the status and individual floor and sets `below_floor` and `cluster_floor`. |
| Derived bootstrap | `inference/results.py:2340–2357` combines derived and input floor records. |
| Bootstrap reporting and plotting | `inference/_summaries.py:535–578,644–663`, `estimators/_point_summary.py:577–596`, `plotting/_diagnostics.py:1361`. |
| Smooth and ratio contrast construction | `inference/results.py:1038,1993` independently call `derived_floor`. The plan states the result but omits the two paths. |
| Public result accessors and summary grouping | `estimators/base.py:899–914`, `inference/results.py:388–430`, `_summary/_estimates.py:669–678`. |
| Marginal sensitivity refusal | `sensitivity/marginal.py:532,589–608` explicitly treats floor statuses as a reason to refuse applicable bounds. Verify target eligibility before claiming an affected coefficient can use this route. |
| Other sensitivity retargets | `sensitivity/_derived.py:54` and `sensitivity/omitted_variable.py:1531`. These include restricted targets. They need reachability classification even where no working-model coefficient is eligible. |
| Other inherited targeting engines | `estimators/ctmle.py:4381–4386`, `riesz/engine.py:716`. Distinguish inherited calls from admissible model/family combinations. CTMLE refuses the relevant models. |
| Unmeasured stacked truncation | `_inference_status.py:880–889`. Estimated-mechanism stacked TMLE with, for example, `g_bounds=(.05,.95)` has no floor family. Known-mechanism DR-TMLE also needs the stacked, foldwise route. |
| Study floor and evidence readers | `tests/studies/few_cluster_floor.py:1812`, `tests/studies/evidence/red_cells.py:295–317`, and the registry, snapshot, cluster-status and point-record unit tests. |

The production classifier entry is indeed `estimators/tmle.py:9927`. The other direct external classifier call is the study at `few_cluster_point_estimands.py:769`.

**Smallest fix** Forward the argument in the recursion and unit helper, then add a route matrix separating direct calls, inherited calls, status consumers, and refusal or no-family cases. Add bootstrap coverage to the plan.

### M5. The decision to omit the recorded-before entry is unsupported

**Location** §3 item 5, §5, `docs/development/method-benchmarking.md:637–645,673–708`  
**Confidence** High

The plan acknowledges that `package_kind` changes on some draws. That field is explicitly written by `few_cluster_point_estimands.py:792`, included in `AUDIT_FIELDS` at line 1082, read into audit rows at 1112, and written to the audit parquet at 1266.

The study's gated `kind` and the package classification are distinct. This supports keeping the existing floor calculation, but the recorded evidence is not necessarily byte-identical after regeneration.

The benchmarking document permits a study to stand without rerunning when a reporting change does not threaten its verdict. It also requires classification of affected studies and a recorded-before entry and note for a study judged to stand.

**Smallest fix** Classify this as a study that stands, document why the declared-kind gates remain valid, and add the required record and method-evidence note. Alternatively, demonstrate that no committed audit row can change.

I found no independent reason to require a full registered rerun solely for the label change. The broader coverage claim in B2 is a separate evidence question.

## Minor findings

### m1. Several proposed tests do not isolate their claimed mutation

**Location** §4 tests 1–12  
**Confidence** High

| Test | Review |
|---|---|
| 1 | A good T witness if the one-term model passes A–D independently. `evidence/strata.py` itself uses two strata and full-size models, so it does not demonstrate this witness. |
| 2 | Row and arm weights isolate ordinary B failures. Add near-equal weights and the support control in M3. |
| 3 | The intercept control is useful. Add the accepted near-collinear design, rescaling and cross-arm interaction. |
| 4 | A good D witness. My six-site example gave shares `.965158, .965158, .214375, .214375`. Add the balanced nearly site-only counterexample. |
| 5 | Require all other gates to pass independently on the three-arm examples. |
| 6 | Correctly identified as a route test. It cannot establish necessity of A alone. |
| 7 | Requires a successful zero-observation-weight fit on both engines, plus a positive-weight counterpart that fails B. |
| 8 | DR-TMLE cannot run MSM or arbitrary projection scales. Specify the difference-projection versions of tests 3 and 4. |
| 9 | Include recursive strata, bootstrap, non-family truncation and refused routes. Test the stored arrays after loading and subsequent retargeting. |
| 10 | Add bands, covariance, deciding df, bootstrap draws and interval availability. A single comparison cannot establish the complete numerical contract. |
| 11 | The upper loss limit can detect an excessively strict cutoff. It cannot detect a cutoff of zero. Add deterministic shares just below, exactly at and just above .75. |
| 12 | Explicit matrices are useful. Add numerical rank and common-scale invariance cases, and compare the longitudinal status before and after extraction. |

A further issue is that test 11 specifies only 9, 15 and 30 clusters. The pilot also reports 20 and 39, and the declared ending condition refers to every measured count.

**Smallest fix** Add independent positive and negative witnesses for each gate and state the eligible estimator, link, and family for each parameterized case.

### m2. The description of the denominator and label precedence is too absolute

**Location** §§1–2, `inference/cluster.py:2006–2064,2333–2346`  
**Confidence** High

`_cluster_shares` uses the Kish count of cluster sums of squared observation weights. The floor machinery can additionally reduce the effective count using arm information. A weighted or arm-imbalanced fit need not have the same denominator for the two decisions.

In an individual `unequal_informative` draw at eight clusters, I obtained an intercept share of **1.009674**. A share can exceed one.

Also, the new status is applied only when the current fit status permits it. An existing withheld or labelled status can prevail.

**Smallest fix** Use the denominator's actual definition throughout the plan, explain that the ratio can exceed one, and make the floor-status statement conditional on precedence. Section 2 already contains part of this clarification.

## The .75 trade-off

The evidence supports using concentration as a warning signal. It does not identify a unique cutoff.

The strongest pilot comparison is the t-distributed CATE modifier, where coverage rises from .922 on 734 draws to .954 on 1,675 draws. Elsewhere the evidence is less decisive. The five comparisons are selected conditional on an existing inference status, and the logit coefficients share draws.

There is also a straightforward good example below the bound.

I used 30 balanced clusters, with a binary signed modifier varying within 22 clusters and zero in the other eight. Its slope share is \(22/30=.73333\). In each informative cluster the treatment-effect slope is independently +.1 or −.1 with equal probability.

Actual fits around the acceptance boundary gave the following.

| Positive-slope clusters | Estimate | Interval | Covers zero |
|---:|---:|---|---|
| 11 | 0 | [−.045381, .045381] | Yes |
| 15 | .036364 | [−.005911, .078638] | Yes |
| 16 | .045455 | [.005033, .085876] | No |

The slope has 21 reference df. By symmetry and the ordinary one-sample t statistic on these balanced cluster slopes, coverage is

\[
1-2P\{\mathrm{Binomial}(22,.5)\le6\}
=0.947521.
\]

The proposed rule takes this coefficient off its entry. This is a common design pattern, with an effect modifier represented in only some participating sites.

Together with B2, this shows why the cutoff needs a limited interpretation. It can remove good fits while retaining bad ones.

## Checks with no finding

- **Basic feasibility — no finding.** The evaluated arrays are available. My ordinary MSM returned design shape `(1280, 2, 4)`, weight shape `(1280, 2)`, C false, and shares `.999961, .999961, .964064, .964064`. The existing floor was 30 on all four terms.
- **Study-design availability — no finding.** Individual `unequal_informative` draws at 9, 15 and 30 clusters produced W1 slope shares .776040, .859371 and .870934. C returned false throughout. These are feasibility checks, not an independent replication of the pilot frequencies.
- **T and A in principle — no finding.** The measured term counts and two-arm restriction match the cited study. Reading evaluated dimensions separately from reported names is justified. Checking arms before compact continuous-dose arrays is sensible.
- **Ordinary B — no finding.** The discrete evaluated weights contain row and arm information. A positive-observation-weight mask is appropriate for the projection measure.
- **Ordinary C and D — no finding.** The shared functions detected a pure site variable and distinguished the affected coefficients of the six-site indicator from the intercept and treatment.
- **Exactly rank-deficient designs — no finding.** The existing working-model rank check refuses nonidentified projections. The accepted near-collinear case in B1 remains important.
- **Post-fit contrasts — no finding.** `inference/results.py:339–385` assigns their own derived floor below 40 in an eligible family.
- **Numerical invariance of the main stamping path — no finding from inspection.** Both floor statuses supply inference. `inference/influence.py:1394–1426` computes the variance and reference through the same path. Jackknife and replicate refit logic also explicitly accommodates these statuses. I found no demonstrated change to an estimate or interval from substituting the floor status alone.
- **Retaining the study's declared-kind calculation — no finding.** It is separate from `package_kind`.

## The stated end of the row

The row cannot close under §2a question 4 as written. The unequal-weight witness already triggers its explicit redesign condition.

The other ending condition is incomplete. `cost.py` examines the W1 slope of a two-column linear projection on two laws. That is a useful proxy for the canonical interaction slopes with equal weights. It does not establish the loss rate for every coefficient, measured count and study configuration.

I would require the following before closing the row.

1. Resolve B and C against the concrete counterexamples.
2. Define the admitted design class and the meaning of .75 precisely.
3. Demonstrate that every gate independently rejects and accepts appropriate inputs.
4. Complete the route, numerical-invariance and study-record checks.
5. Apply the stated 10% rule across its declared domain, or narrow that rule explicitly.

## Limits of this review

No proposed library implementation existed. I could inspect the old numerical paths and exercise the existing longitudinal helpers on real fitted point models. I could not perform an actual before-and-after implementation comparison, mutation run, serialization regression, bootstrap regression, or confirm the proposed longitudinal zero-weight exception end to end.

I did not rerun the pilot studies, reproduce their Monte Carlo frequencies, run test suites, inspect excluded canonical subdirectories, or open any independent review or progress file. The two coverage examples above use individual fits and probability calculations.

## Commits

| Repository | Commit |
|---|---|
| Library | `45645f681277d86eeb02caeaabf3206d14cba452` |
| Plan | `1a89e496567427b44f3e539124bf23c2fdd6715c` |

I verified the library HEAD and checked the permitted plan paths against the specified commit.

## Commands and tools

The complete command history, including the inline Python probe sources, is saved in [X339-commands.txt](sandbox:/dev/shm/X339-commands.txt). Repository owner information is redacted from the clone URLs.

The individual probe sources are also available in [p.py](sandbox:/dev/shm/p.py), [q.py](sandbox:/dev/shm/q.py), [r.py](sandbox:/dev/shm/r.py) and [u.py](sandbox:/dev/shm/u.py).

The commands used were:

- `bash --noprofile --norc -i` in one persistent shell, with history-file writes disabled.
- `cd`, `pwd`, `ls`, `df`, `export`, `printf`, `echo`, `history`.
- `git clone`, `git sparse-checkout init`, `git checkout`, `git rev-parse`, `git diff --cached --quiet`.
- `cat`, `wc`, `sed`, `rg`, `grep`, `head`, `tail`, `cut`.
- `python -c`, `python /dev/shm/p.py`, `python /dev/shm/q.py`, `python /dev/shm/r.py`, `python /dev/shm/u.py`.
- `python -m pip install -q --target /dev/shm/lib narwhals` and the corresponding command for `cloudpickle`, both missing library dependencies.

**Tools used:** shell execution and continuation of that same shell session. No app, connector, browser, `gh`, delegated reviewer, test suite, or study runner was used. All local working files and downloaded dependencies were confined to `/dev/shm`. Nothing was pushed or posted.