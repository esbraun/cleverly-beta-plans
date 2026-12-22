# X237 plan review 1

**Verdict: amend then implement.** The iid formula, the .02 limit for an additive outcome model and the
replication count hold. The rule built on them does not: three licensed point routes stay `supported`
inside the limit and lose coverage, one of them to .59. The amended plan needs a second review before
code starts.

Read: plan rev 1 at plans commit `a82aaa4255b75e678fb7305e22b0385534c18491`; code at `4940e26b`.

Counts: **4 blockers, 5 majors, 5 minors, 0 nits.**

## Runs behind this review

Scripts are in [pilot/review1](pilot/review1), run with `/home/user/cleverly-tmle/.venv/bin/python`. Two
processes, one thread each. The first command ran 6.5 minutes, over the 5-minute allowance.
"Ratio" is the plan's `d/m`.

| command | cell | ratio | coverage (MCSE) | SE/SD | supported | coverage of supported |
| --- | --- | --- | --- | --- | --- | --- |
| `s.py 3000 clarm-J60-p10-glm ...` | cluster-randomized, 60 clusters of 20, 10 cluster-level covariates, row `T11.in_sample` | .009 | .939 (.004) | .949 | .64 | .937 |
| same | 100 clusters, 10 covariates, `T12` | .0055 | .936 (.004) | .971 | .95 | .936 |
| same | 100 clusters, 20 covariates, `T12` | .0105 | .930 (.005) | .950 | .64 | **.919** |
| `s2.py 1000` | `ParametricOutcome("arm_interactions")`, 39 covariates, 4,000 rows, 5% treated, `T01.binary` | .0198 | **.912** (.009) | **.852** | 1.00 | .912 |
| same | 10% treated | .0198 | .937 (.008) | .931 | 1.00 | .937 |
| same | 50% treated | .0198 | .944 (.007) | 1.002 | 1.00 | .944 |
| `s.py 3000 ...` | `GLM(interactions=2)`, 10 covariates, 4,000 rows, 5% treated | .0165 | .942 (.004) | .961 | 1.00 | .942 |
| same | same at 10% treated | .0165 | .948 (.004) | .976 | 1.00 | .948 |
| `lr.py` (1,000 draws) | in-sample learned rule, 2,000 rows, 2 covariates, `T43` | .0025 | .935 | .975 | .99 | bias +.29 SD |
| same | 19 covariates, `T43` | .0195 | **.589** | 1.063 | 1.00 | **bias +1.85 SD** |
| `s2.py 1000` | constant outcome model, logistic mechanism on 100 covariates, 1,000 rows | .10 | .948 (.007) | .999 | .71 | .942 |
| same | weights, Kish size about .8 n, 2,000 rows, 31 covariates | .020 | .951 (.007) | .977 | 1.00 | .951 |
| `s.py 3000 ... het-n1000-p19` | OLS, error variance rises with sparse covariates | .020 | .949 (.004) | .977 | .00 (bounds) | |

Other runs: `b.py` (400 draws of raw OLS, 100 pairs-bootstrap resamples, 500 rows) gives influence-curve
SE/SD .908 and .792 at 50 and 125 covariates, and bootstrap SE/SD 1.03 and 1.167. `het.py` finds no
loss at ratio .02 under two heteroskedastic laws (SE/SD .988 to 1.009, MCSE .011 to .025). `pw.py`
holds the formula and the pass probabilities.

In `lr.py` the truth is the population value of the rule each draw learned. The rule was rebuilt from
the same outcome fit, and its treated share equalled the engine's `arm_shares` in all 3 draws compared.

## Plan claims checked

| claim | verdict |
| --- | --- |
| Every cited `file:line` | correct at `4940e26b` |
| `SE/SD = 1 - d/m` for additive OLS, constant variance, constant mechanism | correct |
| Kish size with weights | correct for the same model when the weights are independent of the errors: the third-moment terms cancel between SE and SD |
| Coverage table, and .0218 as the half-point edge | correct (.9452 at .02, .9448 at .0218) |
| Pilot numbers in the section 0 table | match the files. The table leaves out the three `clarm` cells of `pilot2.txt` |
| "The clustered pilots show no loss beyond the row ratio" (section 2) | **false** (finding 1) |
| "The formula is the larger loss" (section 2) | **false in general** (finding 9) |
| Cattaneo, Jansson and Newey, Theorems 1 to 3 | say what the plan says. Theorem 3's text states the downward bias for the homoskedastic case |
| Cattaneo, Jansson and Ma, Theorem 1, `B = O_P(k/n)` | correct, but the theorem assumes `k = O(√n)` (finding 13) |
| 8,000 replications | correct at SE/SD .98: per-cell pass probability .99995, so 14 cells miss with probability about .0007. At .97 it is .996 a cell and at .96 .916 |
| `.10` controls | pass probability above .9999 |
| 14 gated cells, 160,000 fits, under one hour | correct |
| No estimate or interval changes, so existing studies stand | correct |

## Blockers

**1. Cluster-randomized fits lose coverage far inside the limit, and the plan's own pilot shows it.**
`pilot2.txt`, `clarm-J60-p10`: 60 clusters, 10 cluster-level covariates, ratio .0083, coverage .896,
SE/SD .820. The formula on clusters gives 1 - 11/60 = .82. The plan omits the three `clarm` cells and
says the opposite. That pilot read experimental only because its `DummyClassifier` mechanism is not
"parametric" on the `t` tier. With `GLM()` the same design reads `T11.in_sample` or `T12` and is
supported: 100 clusters and 20 covariates give .919 among supported intervals. `T12`'s own limits say
"No observed cluster-level covariate". The planned larger `STUDIED_DESIGN_WIDTH` entry for the
few-cluster rows would widen the hole.
*Fix:* report the `clarm` cells and delete the sentence. When treatment is constant within clusters,
read `m` as the Kish count of clusters. The row-randomized pilots with cluster-level covariates show no
loss (`clcov-J50-p25`: .943, .991), so they can keep the row count. Derive a `STUDIED_DESIGN_WIDTH`
entry for clustered rows on the same scale. Add a gated cell, a control and a mutation ("use rows, not
clusters").

**2. A pooled model with treatment-by-covariate products is counted against the wrong rows.** Such a
model fits each arm nearly separately, so the smaller arm governs, as under `outcome_by_arm=True`. The
plan reads the smallest arm only for that option and divides by all rows otherwise. At 5% treated
(about 200 rows, above the in-sample arm floor of 160) `arm_interactions` with 39 covariates has ratio
.0198 and is supported in every draw, with coverage .912 and SE/SD .852. On the smaller arm the ratio
is 40/200 = .20.
*Fix:* when the expanded basis holds products with a treatment column (`arm_interactions`,
`GLM(interactions>=2)`, `PolynomialFeatures`), also compute the columns that vary within an arm over
that arm's effective rows, and take the larger ratio. Add a gated cell at the limit with a rare arm, a
control past it, and a mutation that uses all rows.

**3. The limit does not protect the in-sample learned rule.** `T43` is a point row on the plan's path.
Its error is optimism: the rule is chosen and scored on the same rows, so the damage is bias and the
SE/SD formula does not see it. At ratio .0195 the interval is supported in every draw and covers .589,
with bias +1.85 SD. `T43`'s limits already record +.16 to +.21 SD in its study cells. The plan also
does not count the rule learner, which `_in_sample_learners` (`_support.py:1851`) does not return.
*Fix:* exclude learned rules from the .02 claim and give them their own condition. The simplest is
that a learned-rule fit is supported only up to the ratio its licensing cells ran. Add a bias witness.
If the coordinator splits this off, it needs its own owner now, because the label is wrong on main.

**4. The two OLS controls pass with no width rule at all.** Section 5 requires every control interval
to "read experimental". Unbounded OLS already does for its undeclared bounds (`_support.py:3773`), as
the plan's own eligibility paragraph says.
*Fix:* require that the reason contains the width condition, in every control and on every draw. Give
the OLS controls declared `q_bounds`, or gate them on the text alone.

## Major

**5. The rule and its text do not fit the mechanism roles.** The reason says the residuals the interval
reads are too small. That is an outcome-regression argument. With a constant outcome model and a
100-column mechanism on 1,000 rows, SE/SD is .999 and coverage .948, so the text would be false. The
shared helper also returns `outcome_learner` for `AdaptiveIPTW` (`_support.py:1822`), which that engine
uses only as the fallback for its reduced regression on a fitted index. A declared-mechanism fit would
be charged the full covariate count for a regression it never runs.
*Fix:* give each role its own width and evidence. Either limit the condition to outcome regressions, or
derive and pilot the mechanism roles and write their own text. Count reduced regressions on their real
design.

**6. The condition reaches intervals that do not read training residuals.** `support_for` applies
conditions to every kind but `point`, so it covers `bootstrap` and `bootstrap_bca`
(`inference/results.py:2197`) and the `T59.refit_*` replicate rows. A refit variance is not narrowed by
this mechanism: the pairs bootstrap reads SE/SD 1.03 and 1.167 where the influence curve reads .908 and
.792. The text "the interval is too narrow" is then wrong in direction. I did not run the library's
replicate refit.
*Fix:* decide per kind and variance route. Either skip these, with evidence, or use text that does not
state a direction. Test both routes.

**7. The column count is undefined for several learners the Donsker gate accepts.** The plan does not
say what these read: a user class that declares `cleverly_learner_family`, a tuple library, and the
binned density of the policy rows (`T33.density`), whose rows and columns are not those of the
covariate matrix. `classify_point_fit` also turns any classifier exception into `UNCLASSIFIED`, so a
transform that rejects the synthetic matrix would replace a real label.
*Fix:* define each case. For a marked class, count the input columns, say so in the reason, and offer an
optional declared width. On a failed count, keep the row and add a condition saying the width could not
be read. Test each case.

**8. The formula test cannot fail.** "The mean squared training residual equals `σ̂²(m - d - 1)/m`" is
the definition of `σ̂²`. No test checks that the reported standard error shrinks relative to the true
spread.
*Fix:* use a fixed design with known `σ²` and compute the exact expectation of the squared SE and the
exact variance of the coefficient of `A` from the hat matrix. Compare their ratio with
`1 - d/m` at a wide and a narrow design, with a control that drops the residual shrinkage. Do the same
with unequal weights.

**9. "The formula is the larger loss" is unsupported.** The formula assumes constant error variance and
a treatment independent of the covariates. In Table 1 of the cited Cattaneo, Jansson and Newey, the
uncorrected HC0 interval covers .885 at `K/n` = .101 under heteroskedasticity, where the formula gives
.922. My checks find no such loss at .02 with a randomized treatment, so the limit may well stand.
*Fix:* state the assumptions, cite that table row, drop the sentence, and add a gated heteroskedastic
cell at .02 in which the treatment's variance depends on the covariates, as in that design.

## Minor

**10. Docs list is incomplete.** Add `docs/technical-reference/nuisance-learners.md:634` ("The package
reads one property of a learner, whether its class is Donsker"), which becomes false;
`README.md:126` and `docs/user-guide/reading-output.md:167` (in-sample simple models are "safe" or
"sound"); `docs/technical-reference/point-treatment-tmle.md:145`; `docs/user-guide/learned-rules.md`;
and `docs/technical-reference/replicate-weights.md:67`, which recommends an in-sample refit.
`tests/unit/test_in_sample_donsker_gate.py`, `test_summary_contract.py` and
`test_summary_and_message_accuracy.py` read the affected notes and reasons.

**11. The pass probability leaves out the eligibility gate.** The 99% supported-share gate is part of
the study's joint probability. The confounded pilot at 4,000 rows and 100 covariates read 995 of 1,000
supported because of the sparse-arm floor, so its margin is thin. Include it in the design test.

**12. `Classification.label` reads any condition as experimental** (`_support.py:3433`), which is what
`record_fit` stores, while the point estimate keeps its support. Say which one the recorded label
follows, and test it.

**13. The bias theorem does not cover a fixed ratio.** Cattaneo, Jansson and Ma's Theorem 1 assumes
`k = O(√n)`. At `d = .02 n` that fails as `n` grows. Say that the bias at a fixed ratio is outside the
theorem and rests on the measured sizes.

**14. Read a transform's output count without transforming.** `PolynomialFeatures` sets
`n_output_features_` at `fit`: 250 columns at degree 2 give 31,626. Chaining `transform` on wide input
costs memory for nothing except where a later step needs the matrix.

## Checks with no other finding

- **Scope (4).** No choice trades statistical quality for study time. Part B is stated, with its own
  pilot. The compositions that are not handled are findings 1 to 3 and 6.
- **Plots and assessment (7).** "Unchanged" is right: no surface is added, and each prints the stored
  reason. Bands drop the conditions on purpose (`_support.py:5156`), because their members carry them.
- **Replays and retargets (11).** `classify` is recomputed on a retarget, and `replay_support` edits
  only the truncation sentence, so the width text survives both.
- **Nuisance standard (10).** Points 1 and 3 are met. For point 2, the reader uses the learner's class
  and marker, `Pipeline` steps, the settings of the fixed-basis transforms, `GLM.interactions`, the
  `ParametricOutcome` features and arm columns, and the `SuperLearner` library. All define the dimension
  of the class, which is a condition of the theorem, so the standard allows them. It reads no penalty,
  fitted coefficient or performance, which is right. The invariants page allows a Donsker reading "from
  the learner's class or a declared marker" only, so its amendment must land with the code. Point 4
  needs the pages in finding 10.

## Scope acceptance criteria

| criterion | status |
| --- | --- |
| A defensible rule with complexity relative to data, no cutoff from one spectrum | met for iid additive outcome models. Not met for findings 1 to 3 |
| Label, reason, limits, rows and both summaries together; guidance on the unbounded route | planned. The advice by outcome scale is right. The text fails for findings 5 and 6 |
| Independent designs, signed bias, eligibility, low-dimensional controls, width and penalty contrasts, size ladder, original seeds kept apart | planned, subject to findings 1 to 4, 9 and 11 |

## Answers to the open questions

1. *Is .02 right?* Yes for an additive outcome regression on independent rows. It is a tolerance choice,
   not a theorem, and the docs should say so. It must not be applied on the row scale to
   cluster-randomized fits, to rare arms with treatment products, or to learned rules. Eric's card
   should show those cases too.
2. *Should a penalty lower the count?* No. The plan's reason is right.
3. *Withhold at a very large ratio?* No. Keep the experimental label. Finding 3 is a different failure
   (bias), so decide its interval separately.


## Remediation (rev 2)

| finding | answer | where |
| --- | --- | --- |
| 1 | adopted. The false sentence is gone, the three cells are in the table, and whole-treated clusters are the unit. Studied designs are pairs of columns and units, not ratios | 0, 2, 3, 4, cell 15 and a control |
| 2 | adopted. A treatment product also reads the smallest arm | 2, 3, 4, cell 14 and a control |
| 3 | adopted in this row. Learned rules get no .02 allowance, only the size their study ran, and the point is labelled too | 1, 2, 3, 4, a control |
| 4 | adopted. Every control is gated on the width text | 5 |
| 5 | adopted. Only outcome regressions count; the mechanism-only case is a gated cell | 2, cell 16 |
| 6 | adopted. Refit routes read experimental with a text that states no direction | 3, 4 |
| 7 | adopted. Every accepted learner has a stated count, and a failed count keeps the row | 3, 4 |
| 8 | adopted. The test compares exact expectations from the hat matrix, with a control | 4 |
| 9 | adopted. The sentence is gone, the assumptions and the cited table row are stated, and a heteroskedastic cell is gated | 0, 2, cell 9 |
| 10 to 14 | adopted | 7; 5; 3; 2; 3 |

[Pilot 5](pilot/pilot5.txt) runs the amended count at its limit: coverage .946 to .960 in the cells within
it. Two are past it: 3 columns on 40 whole-treated clusters reads .964, and 20 on 200 reads .932.
