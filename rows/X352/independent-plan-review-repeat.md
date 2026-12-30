# X352 independent plan review, second round

This review ran without the installed library. What it names as `scratch` was not kept: scripts that it does not print in full are not available.

# Verdict — amend

**2 blockers, 4 majors, 0 minors.**

| Round-one blocker | Verdict |
|---|---|
| B2 — empty shared level | **Closed** for the last-node defect |
| B3 — signed slopes | **Not closed** across all callers |

The revised ratio calculation addresses both original defects for ordinary discrete policy ratios. The remaining blockers concern the signed-gradient interface elsewhere and the natural-course record under missingness.

## 1. Round-one blockers

### B2 — no finding

Section 2, `plan.md:56–76, 179, 232`, `ratio_hidden.py:38–65`. **High confidence.**

Consider three nodes, observation weights 1 and 3, prior common follower ratios 2 and .5, final shared probability .8 and signed slopes (5, −10).

The two empty-level masses are

\[
1(2)(.5)(.8)|5-10|=4,\qquad
3(2)(.5)(.8)|5-10|=12.
\]

The second reading retains both units. With no followers, the reach is 16 and its variance credit is zero. A mixed group at another level cannot suppress it.

Moving the empty shared level one node earlier leaves no follower to propagate its mass. Rev 9 explicitly acknowledges this remaining limitation. Clustered estimates bypass the change.

### Blocker — B3 remains inconsistent outside the ratio callers

Sections 3.5 and 4, `plan.md:244, 263`, against `plan.md:56, 232`. **High confidence.**

The principal interface and the ratio reference now agree. At means .2 and .1 and shared probability .8, the mass is correctly 4 rather than 12.

However, the mediation instructions still prescribe slopes 1 and 1 for the indirect difference and the incremental effects. T9 retains the same convention for the X334 fixture.

For positive outcome weights \(H_1=2,H_0=1\), the new signed interface gives

| Passed gradient | Mass |
|---|---:|
| (1, 1) | 3 |
| (1, −1) | 1 |

For a constant group with zero residual credit, the former gives nine times the intended variance.

Today's indirect effect subtracts the two means (`mediation.py:15`). The evidence calculation also subtracts internally when supplied positive magnitudes (`evidence/mediation.py:40`).

This affects every such difference with overlapping positive weights.

**Smallest fix.** Change all three surviving positive-gradient instructions to `(1, -1)`. Retain T9's numeric difference target and test the signed interface directly. The example returns mass 1.

## 2. The second reading of shared rows

### Major — both readings can fall short together

Section 2, `plan.md:65, 199`, `ratio_nodes_search.py:56–68`. **High confidence in the conditional count calculation.**

Taking the maximum avoids adding duplicate uncertainty. Neither reading establishes a coverage bound for the nonlinear log ratio.

I enumerated a two-node, two-stratum law with 1,000 people and fixed treatment counts.

| Stratum | People | First treatment | Second treatment followers | Outcome risk |
|---|---:|---:|---:|---:|
| Shared | 500 | 60 | 3 at the common level | .50 |
| Deciding | 500 | 200 | 100 at level 1 | .10 |
| Deciding | — | — | 100 at level 0 | .80 |

Both policies treat first. They agree in the shared stratum and differ at the second decision in the deciding stratum. Use empirical mechanisms and saturated outcome risks.

Let \(x,y,w\) be the three observed proportions. The estimated ratio is

\[
R=\frac{x+y}{x+w}.
\]

The true ratio is .6/1.3.

When all three shared followers succeed and the other proportions equal .1 and .8, both shared readings give the same linear reach,

\[
(1-.025^{1/3})\left|\frac1{1.1}-\frac1{1.8}\right|
=.250.
\]

The true displacement on the log scale is .281. All three succeed with probability .125.

I enumerated all \(4\times101\times101\) outcome-count combinations, including the baseline-stratum contribution to the curve moments.

| Interval | Coverage | Mean relative log length |
|---|---:|---:|
| Today's Wald calculation | .74951 | 1.00 |
| Rev 9 with flag | .92484 | 3.10 |
| Modified all-success reach | .99987 | 3.54 |

A second law with risks .45, .05 and .80 gave .74186 today and .91056 under rev 9.

These calculations concern a sparse but plausible sequence of treatment decisions. They fall within the plan's acknowledged sparse-path limitation. They do not establish a failure of an otherwise well-populated fitted model.

**Smallest fix tried.** In the all-success shared cell, replace the first-order reach with the actual log-ratio change obtained by moving \(x\) to its binomial lower endpoint. This raises coverage to .99987 in the first law, at a further 14% length cost.

I would describe the maximum as a heuristic and include the stress case in the evidence. The calculation provides no justification for adding the two duplicate readings.

## 3. X334's flag

### Major — the .004 loss does not generalize

Section 2a.1, `plan.md:123`, `ratio_hidden.py:81–83`, `nodes.txt:10–11`. **High confidence.**

Rev 9's own fitted-record evidence already gives a larger loss.

| `empty_shared`, 4,000 fits | Coverage |
|---|---:|
| Today | .9123 |
| T on every fit | .9785 |
| T with the flag | .9715 |

That is **28 lost covers, or .007**.

I also changed the two deciding risks in the preceding exact enumeration to .40 and .60.

| Rule | Coverage |
|---|---:|
| Wald | .90412 |
| T on every fit | .94810 |
| Flag at 1.3 | .93862 |

The lost coverage is .00949. Always adding T increases mean relative length from 1.256 to 1.272.

The issue arises in an ordinary situation where a small shared subgroup has a constant observed outcome and the deciding arms have moderate risks.

Comparing the lowest coverages across a search does not bound the largest paired coverage loss at a particular law.

**Smallest fix.** Retain the accepted threshold if consistency with X334 is required. Report the paired loss by law and remove any general .004 assurance. The existing fitted pilot suffices to establish the need for this change.

## 4. Separable effects and natural course

### Separable effects — no finding

Section 2, `plan.md:78`, `ratio_hidden.py:7–22`, `_hidden.py:253–311`. **High confidence.**

For a common hazard factor with numerators .6 and .4, and ratio slopes 5 and −10, the signed numerator is

\[
5(.6)-10(.4)=-1.
\]

At denominator .4 and residual .8, its signed contribution is −2. At difference slopes the numerator returns to .2, exactly X334's calculation.

The reference separates different levels, retains the appropriate survival product, excludes competing events from the second factor, and accumulates residuals within person before credit. The checked-in package comparison reports zero discrepancy at difference slopes.

### Blocker — natural-course residuals and tilted records remain underspecified

Sections 2 and 3, `plan.md:82–86, 235, 242, 265`, `ratio_hidden.py:38–47`, `paf.py:20`.

Relevant implementation locations are `base.py:612–635`, `tmle.py:12702–12723, 12839–12850` and `_tilt_targeting.py:124–143, 377–391, 705–712`.

**High confidence.**

The natural-course reference combines the two loads and multiplies by one policy's residual. That works only when the residuals actually agree.

Today's missing-outcome estimator has a separate natural-course fluctuation. Consider an observed success with

- arm probability .8;
- response probability .5;
- targeted arm prediction .2;
- natural-course prediction .4.

For `par`, the correct signed contribution is

\[
-\frac{.8}{.8(.5)}+\frac{.6}{.5}=-.8.
\]

Combining the response-adjusted loads first and using the arm residual instead gives −.4. The squared credit differs fourfold.

For `paf` with means .2 and .25, its slopes are −4 and 3.2. The corresponding contributions are −4.16 and −2.88.

There is a second problem. The reference constructs the natural policy from `node.raw`. In this example the stored raw probabilities sum to .5, because the implementation has already multiplied them by response probabilities. They cannot represent the required treatment distribution.

These differences arise whenever missing-outcome fits use distinct arm and natural-course fluctuations.

**Tilt calculation.** With response probability .5 and an initial prediction .2 tilted to .5, today's `residual_block` gives

\[
\kappa=.5+.5\frac{.5(.5)}{.2(.8)}=1.28125.
\]

It returns 1.90 for an observed success and .15 for a missing outcome. A simple observed residual with inverse-response weight does not reproduce this calculation.

Rev 9 requires recomputation, but `finish` currently receives the resulting means and curves without both underlying solves. The reference does not specify how the additional tilted residual terms enter credit.

**Smallest fix.**

1. Retain the unmultiplied treatment probabilities separately.
2. Construct the two signed residual contributions separately before squaring their sum.
3. Preserve rows whose mass cancels while their actual residual load does not.
4. Pass both fitted solves into the tilted record construction and specify its credit calculation.
5. Extend T12 with unequal fluctuations and missing outcomes.

The direct `par` calculation then returns −.8 and the `paf` calculation −4.16.

## 5. Repeated fits

### Major — scalar order is correct, but covariance and nested contrasts need explicit treatment

Sections 2a.2 and 3, `plan.md:172, 176, 234, 245`, `results.py:1186–1203, 1266–1279, 1825–1829`, `influence.py:5775–5790, 6140`.

**High confidence.**

Consider split ratios .8, 1 and 1.2, with reported-scale curve variance .01 and supplement .02 in each split. Let `paf` equal \(1-R\).

The complete split calculation gives

| Functional | Median-adjusted variance |
|---|---:|
| Log ratio | \(.03/1.44+\log(1.2)^2=.05407\) |
| `paf` | \(.03+.04=.07\) |
| \(R-\mathrm{paf}=2R-1\) | .28 |

The scalar order is sound. The between-split displacement enters once.

However, today's single-name median covariance path passes `part.variance` directly to `_median_adjusted_variance`. The supplement is stored separately. Changing only `median_estimates` leaves that covariance at .05 while the reported `paf` variance becomes .07.

A contrast of the two derived inputs also falls outside the explicit two-level-input rule. Today's curve-only calculation for \(R-\mathrm{paf}\) gives .20. Adding the marginal hidden variances independently would also miss their dependence.

This affects users composing corrected summaries or requesting covariance after repeated fitting.

**Smallest fix.** Use one complete-variance helper in both scalar median routes. For derived functions of the same underlying means, collapse the gradient within each split before computing T. The example then gives .28. Alternatively, exclude nested contrasts explicitly and disclose the limitation.

## 6. New cells, gates and sizes

### Major — the study can pass a wrong median implementation, and its joint assurance is overstated

Sections 2a.4 and 5, `plan.md:219–224, 297–316`, `size.py:18–38`, `size.txt:37`.

**High confidence.**

| Cell | Evidence | Assessment |
|---|---|---|
| `empty_shared` | Below-tail misses .0300 pooled and .0010 chosen | The paired control distinguishes the missing reading. |
| `separable_ratio` | .8417 today and .9817 chosen before counting three withheld fits | Adequate separation. Counting all three withheld gives at least .9767. |
| `paf_hidden` | .8608 and .8620 today, .9995 for both chosen reads | Detects omission of T. T12 must distinguish the active-bound weights. |
| `paf_median` | .878 today, 1.000 complete, 1.000 first split alone | Cannot distinguish the median rule from reporting the first split. |

The last comparison is in `paf_median.txt:1`. It is a direct mutation which would pass every coverage and tail gate at that pilot law.

The first-split substitution affects any repeated fit, even though this particular null law does not expose it.

**Smallest fix.** Require T5 to kill the first-split substitution on deliberately unequal splits, alongside its existing mutations. Describe the study cell as testing inclusion of the supplement in repeated fits.

### Recalculated tightest gates

I reran `size.py` and independently evaluated the following probabilities.

| Gate | Calculation | Pass probability |
|---|---|---:|
| `part_first` upper tail | Beta-binomial CDF at 193, study size 4,000, posterior parameters 469.5 and 11531.5 | .994118 |
| `paf_rare` paired `paf` upper tail | Pilot gain .0385, required margin .02, paired normal approximation including pilot uncertainty | .993408 |

For the second calculation, with \(s=\sqrt{.0385(1-.0385)}\),

\[
\Phi\left(
\frac{.0385-.02-2.575829s/\sqrt{4000}}
{s\sqrt{2/4000}}
\right)=.993408.
\]

A direct beta-binomial predictive calculation using the corresponding Wald rejection count of 107 instead gives .998647. The plan's approximation is conservative here.

The individual calculations reproduce the amended sizing evidence.

The joint assurance does not. The script prints **.979** and omits `par` at `paf_median`. The text says at least .98. Rounding the former upward cannot establish the latter, particularly with another required read absent.

**Smallest fix.** Include the missing read and describe the joint quantity as an approximate forecast. If a minimum .98 assurance is required, resize and recompute before making that claim.

There is also a specification inconsistency at `plan.md:297, 303`. The `empty_shared` model without interactions cannot be correctly specified for all its stated risks. Its first two treatment odds ratios are 1 and 196. Mark this cell as deliberately misspecified.

The amended stopping table itself is sound. It now gives consequences for the additional supported reads, control failures and registered-study failures.

## 7. Declined part of M5

**No finding.**

Sections 2a.1 and 4, `plan.md:125, 196, 263`, `ratio_nodes_package.txt:2–4`. **High confidence.**

At the intended law, credit alone and the sum of standard errors both cover .9992 before flagging. At law 639 the respective coverages are .9965 and .9988.

Neither comparison distinguishes the coverage floor.

The arithmetic is readily testable with a deterministic mutation. For node variance parts 4 and 9, the prescribed sum gives

\[
(\sqrt4+\sqrt9)^2=25
\]

against 13 for variance addition.

Declining the study cell is justified given the absence of a discriminating law and the withdrawal of a measured-gain claim. Future comparisons should apply the same flag to both variants.

## What I checked and found sound

- The empty last-node level survives the presence of mixed shared followers.
- Signed gradients are correct in the principal ratio reference.
- Unequal observation weights and a third node preserve that last-node calculation.
- Earlier empty shared levels and clustered estimates have explicit scope limitations.
- Separable hazard-factor grouping agrees with X334 at difference slopes.
- The scalar repeated-fit transformation and median order count split displacement once.
- The two tightest individual sizing calculations reproduce the evidence.
- The amended red-gate table disposes of the previously omitted outcomes.
- The decision to use an arithmetic mutation for the sum of standard errors is defensible.

## What I could not check

The pinned library import failed because `narwhals` was unavailable. I installed nothing.

The exact enumerations use the search's curve calculation, conditional treatment counts and saturated cell risks. They do not establish identical results with package targeting, leverage adjustment, random treatment counts or withholding.

The following fitted checks remain **not run**.

| Script | Required extension | Expected result |
|---|---|---|
| `nodes.py` | Add the two-stratum laws above and retain both flag variants | Sparse shared paths can produce substantial undercoverage or a flag loss exceeding .004. |
| `paf.py` | Add missing outcomes, unequal natural and arm fluctuations, and a nonzero tilt | The one-residual reference will disagree with the actual signed residual contribution. |
| `paf_median.py` | Add `par`, unequal split supplements, covariance and first-split substitution | The present null cell will have little ability to distinguish first-split substitution. |
| `size.py` | Include `paf_median`'s `par` read and all corresponding pilot counts | The stated joint assurance will require revision or further sizing. |

## Commands and tools

I used one interactive Bash session throughout, through `exec_command` and `write_stdin`. No browser, connector, installation, push or additional repository was used.

The shell command inventory was as follows. Repository-relative names are used here to avoid local paths.

```bash
bash --noprofile --norc -i
mkdir -p scratch
cd "$REVIEW"
git clone -q --filter=blob:none --no-checkout \
  https://github.com/esbraun/cleverly-beta-plans plans
git -C plans checkout -q d906dc4cdb3f6ab857a1853fb6af969eb7e6259b
git clone -q --filter=blob:none --no-checkout \
  https://github.com/esbraun/cleverly-tmle tmle
git -C tmle sparse-checkout set --no-cone '/*' '!/tests/canonical/'
git -C tmle checkout -q 61b1a14a8c32c4103160033fb8ba3a2fbd89c47b

pwd
ls
stty -echo
export PYTHONPATH=$PWD/tmle/src OPENBLAS_NUM_THREADS=1 GIT_PAGER=cat
git -C plans rev-parse HEAD
git -C tmle rev-parse HEAD
git -C plans diff 92c416e3bd43558fdf9dafdb2c67807914424629 \
  d906dc4cdb3f -- rows/X352/plan.md

python -c 'import numpy; print(numpy.__version__)'
python -c 'import scipy'
python -c 'import cleverly'
python scratch/law.py
python scratch/grid.py
python scratch/check.py
python plans/rows/X352/evidence/size.py
```

Additional shell commands used were `cat`, `grep`, `sed`, `head`, `tail`, `find`, `cut`, `sort`, `history`, variable assignments, redirections and here-documents. These read and traced the following material, constructed the short enumerations, performed the inline gate calculation and recorded the findings.

- X352's amended plan, independent first-round review and its check.
- X334's plan rev 19.
- `ratio_hidden.py`, `ratio_records.py`, `ratio_nodes_search.py`, `ratio_nodes_package.py`, `nodes.py`, `separable_ratio.py`, `separable_package.py`, `paf.py`, `paf_median.py`, `mediation.py`, `mediation_incremental.py`, `size.py` and relevant checked-in outputs.
- `_hidden.py`, `node_variance.py`, `influence.py`, `results.py`, `tmle.py`, `_tilt_targeting.py`, `base.py`, `builtin.py` and the mediation estimator.

The complete shell history was retained alongside the report and the three enumeration scripts.

**Final recommendation — amend before implementation.** Resolve the signed-gradient contradictions and specify the actual natural-course and tilted residual records first. Retain the last-node repair, qualify the coverage claims, and close the repeated-fit and study-verification gaps.
