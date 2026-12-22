# X237 plan review 2

**Verdict: amend then implement.** Do not start the unit reader, the learned-rule rule or the study
declaration until findings 1 to 4 are fixed. The formula, the .02 limit, the smallest-arm rule, the
learner widths other than the marked class, the point-kind rule and the replication count hold.

Read: plan rev 2 at plans commit `19b1f2e39fc9fefb8d347d96b082db88632418b7`; code at `4940e26b`.

Counts: **2 blockers, 2 majors, 7 minors, 0 nits.**

## Runs behind this review

Scripts are in [pilot/review2](pilot/review2), run with
`/home/user/cleverly-tmle/.venv/bin/python`, at most two processes, about 2.5 minutes in total.

| command | result |
| --- | --- |
| `mix.py`, 1,500 draws a cell, 100 clusters of 20, cluster-level covariates, `GLM()` for both nuisances | in finding 1 |
| `lr2.py`, 600 draws, `T43`'s own learner class with 5 covariates | in finding 2 |
| `t12.py`, `T12`'s own draw and fit functions, fresh seeds | in finding 3 |
| `misc.py`, exact binomial, normal and hat-matrix calculations | in findings 4, 5 and 9 |
| `lic.py`, 300 draws of each in-sample `T59` cell | in finding 7 |

## Previous findings

| finding | resolved | why |
| --- | --- | --- |
| 1 clusters | **partly** | right when every cluster is treated whole. One mixed cluster turns the rule off (new finding 1), and the studied pair is on the wrong row (new finding 3) |
| 2 treatment products | yes | the smallest arm governs. The new control has power above .9999 at review 1's SE/SD of .852. Cells 10, 13 and 14 need new column counts (new finding 4) |
| 3 learned rules | **partly** | the principle is right, and 19 covariates are refused. The column count of `T43`'s own class is not the 6 the plan states (new finding 2) |
| 4 controls | yes | each control is gated on the width text, on every draw |
| 5 mechanisms | yes | only outcome regressions count, and `AdaptiveIPTW` is left out |
| 6 refit routes | mostly | no direction is stated. The sentence that replaces it is false for `T59.refit` (new finding 7) |
| 7 learner counts | mostly | every class in `nuisance_class` has an entry. The marked class is the gap (new finding 2) |
| 8 loss test | yes | it can fail: with 125 columns on 500 rows the exact ratio is .571, the formula gives .563 and the control .763. The weighted case needs a different target (new finding 9) |
| 9 "larger loss" | yes | the sentence is gone, the assumptions are stated and a cell gates the case |
| 10 docs | yes | all pages are listed |
| 11 eligibility | **partly** | it is in the joint probability, but four cells cannot meet it as written (new finding 4) |
| 12 recorded label | yes | stated and tested |
| 13 bias theorem | yes | stated as outside the theorem, resting on measured sizes |
| 14 transform count | yes | `n_output_features_` after `fit` |

## Blockers

**1. One mixed cluster restores the false support that finding 1 of review 1 found.** Section 2 uses
clusters only when treatment is "constant within every cluster", and rows when it "varies within some
cluster". The planned test of "one mixed cluster" would pin that. `mix.py`:

| cell | ratio on rows | coverage (MCSE) | SE/SD | coverage of supported intervals |
| --- | --- | --- | --- | --- |
| all 100 clusters whole, 20 covariates | .0105 | .929 (.007) | .953 | .914 of 950 |
| 99 whole, 1 mixed, 20 covariates | .0105 | .923 (.007) | .955 | **.907** of 933 |
| 99 whole, 1 mixed, 30 covariates | .0155 | .917 (.007) | .877 | **.885** of 391 |
| 5% of rows switched at random, 20 covariates | .0105 | .951 (.006) | 1.017 | .934 of 727 |

Rows 2 and 3 are `T12`, inside .02 on the row count, so they stay supported under the plan. A few
crossovers are ordinary in a cluster trial. The pilots that show no loss randomized each row
independently. They do not cover treatment that is mostly shared within a cluster.
*Fix:* replace the all-or-none test by a graded unit. One candidate is
`m = n_eff / (1 + (b - 1) * rho)`, with `b` the mean cluster size and `rho` the intraclass correlation of
the treatment. It gives the cluster count when `rho` is 1 and the row count when it is 0. A second is
the library's own gate, `_arms_vary_by_cluster` (`inference/cluster.py:1130`, level .001), with the
cluster count whenever it rejects. Pilot the chosen rule at one mixed cluster, 5% and 20% switched rows
and independent rows. Make the one-mixed-cluster test expect the condition, and add the mutation
"constant within every cluster".

**2. The learned-rule limit is counted in a unit that `T43`'s own learner does not have.** The plan
licenses "6 columns (every pairwise product of `A, W1, W2`)". `T43` fits `InteractionLogistic`, a class
that declares `cleverly_learner_family = "parametric"` (`tests/studies/_learned_rule_in_sample_law.py:115`
to `:125`). The section 3 table counts a marked class by its input columns, which is 3. `T57.in_sample`
uses the same class (`_learned_rule_optimal_compositions_law.py:492`). Either reading fails:

- With the pair at 6, a marked class passes on 6 *inputs*. `lr2.py` fits this same class to 5 covariates
  and 2,000 rows: 6 inputs, 21 fitted columns, **coverage .892, bias +.65 SD**, `T43`, supported in 99.5%
  of draws. The plan keeps it supported, for the interval and the point, and no reason tells the user
  that only inputs were counted.
- With the pair recomputed from the cells, as the plan's test does, it is 3. The same model written as
  `Pipeline(PolynomialFeatures, LogisticRegression)` then counts 6 and loses support.

*Fix:* give the study's marked classes `cleverly_design_columns`, so the pair reads 6. A marked class
that does not declare its width must not pass a learned-rule limit or a studied pair: its count is a
lower bound, so the condition says that the width is unknown. For ordinary fits keep the input count
under .02, and state the gap in the row's limits, not only in a reason that a supported fit never shows.
Add the 5-covariate case as a test and as a mutation ("inputs for declared columns").

## Major

**3. The `T12` pair sits on a row that its own design does not reach, so a licensed design loses
support.** The current fit reads the effective arm count. `t12.py`, 25 draws a count from the study's
cluster-randomized law:

| clusters | row read | smallest Kish size | 3 columns over it |
| --- | --- | --- | --- |
| 40 | `T11.in_sample` 25 of 25 | 31.1 | .097 |
| 60 | `T11.in_sample` 25 of 25 | 45.8 | .066 |
| 100 | `T11.in_sample` 23, `T12` 2 | 77.4 | .039 |

`T11`'s own cells treat by row, so a pair recomputed from them holds rows, not whole clusters. All these
fits turn experimental, including the 100-cluster cell, and the planned test "`T12` at 3 columns and its
fewest clusters is supported" cannot pass. Pilot 5 already shows it: `clarm-J40-p2` reads
`T11.in_sample`. Also, the study gated the calibration band at 100 clusters only. At 40 and 60 it is
"reported only" (`clustered_in_sample_properties.py:43` to `:47`), so those cells did not pass this test.
*Fix:* key the pairs by unit kind as well as row, let `T11.in_sample` carry the whole-cluster pair, and
name its evidence. Use the 100-cluster cell, or gate a 3-column, 40-cluster cell in the new study (pilot 5
reads .964, SE/SD 1.024). Take each pair from one cell, never the most columns of one and the fewest units
of another. Build the test on the study's own draws.

**4. Four gated cells cannot meet the 99% eligibility gate as written.** "Limit" is a fixed column
count, but the units are random in cells 11 to 14. `misc.py`:

| cell | columns at the expected units | share of draws at or inside .02 | columns that work |
| --- | --- | --- | --- |
| 12, 60% of 2,000 observed | 24 | .51 | leave a margin |
| 13, by arm, 2,000 rows, half treated | 20 | .02 | 18 (.99999); 19 gives .976 |
| 14, 10% of 4,000 treated | 8 within an arm | .51 | 7 (.9966) |

Cell 11 has the same problem through its weights. Cell 10 fails outright if it uses a basis pipeline. The
outcome design holds `A`, so `PolynomialFeatures(2)` on `A` and 7 covariates makes 44 columns with
treatment products: 44/2,000 = .022, and 35 within-arm columns over about 1,000 rows = .035. The planned 36
is right only if the squares are built outside the learner, and then the cell does not test the basis
count.
*Fix:* define "limit" as the most columns for which at least 99.5% of draws stay inside .02, computed in
the design test. For cell 10, use the pipeline with fewer covariates or more rows, and compute the smallest
arm's count.

## Minor

**5. The cluster control does not name its mechanism, and the answer depends on it.** Plan section 2 matches
`1 - 11/60 = .82` to a pilot with a constant mechanism. With `GLM()` review 1 read .949 on the same design,
where the control clears .95 with probability .007 (`misc.py`). At .82 it is 1.0.
*Fix:* declare the constant mechanism, and say in section 2 that the cluster formula was matched under it.

**6. Two numbers are overstated.** The remediation note says that ten pilot 5 cells lie within the limit and one
is past it. `clarm-J40-p2` has 3 columns on 40 clusters, .075, so it is also past it. The "9 covariates and
54 columns" pilot passed `[A, W]` through `PolynomialFeatures`, which makes 65 columns (`misc.py`); 54 is the
covariate-only count. 65 fits the pilot better: `1 - 65/500` is .87, the reported SE/SD.
*Fix:* correct both.

**7. The refit text is false for `T59.refit_*`.** "No study measured this kind of interval above 0.02." The
licensed cell `A15` fits 4 columns per arm, and the smaller arm's Kish size averages 141.8 (`lic.py`), a ratio of
.028. *Fix:* "This row's study ran at most ... columns on ... units", read from the pair.

**8. Replicate-weight designs have no unit.** They carry no cluster labels, so whole-treated PSUs would count
as rows. The in-sample `T59` rows need an unbounded outcome and are experimental already, so only the reason
is lost. *Fix:* take the PSUs from rows with identical replicate multipliers, or say that the unit is unknown.

**9. The weighted loss test has the wrong target at the wide design.** With 125 columns and Kish size 322
the exact ratio is .442 and `(1 - d/m)²` is .374. At 10 columns they agree (.930 and .942).
*Fix:* compare with the exact form at the wide weighted design, or test the formula near the limit only.

**10. The smallest-arm rule is undefined for a continuous treatment.** The policy rows have no arms, and
`PolynomialFeatures` over a dose is a treatment product. *Fix:* state that the pooled count governs there, or
give the unit, and test one dose fit.

**11. One condition text cannot serve two routes as designed.** A `Refusal` holds one text, and `support_for`
copies it for every kind (`_support.py`, the loop over `classification.conditions`). The bootstrap kind is
known only there. *Fix:* say where the neutral text is chosen, and test an influence-curve and a bootstrap
interval from the same fit.

## Checks with no other finding

- **Smallest arm:** correct for two or more discrete arms.
- **Super Learner:** the widest candidate bounds the degrees of freedom of a convex combination. No finding.
- **Point kind:** skipping the condition for an ordinary point estimate fits `support_for`, and the key's family
  identifies a learned rule. `Classification.label` behaves as the plan says.
- **Other controls:** `misc.py` gives .9995 at SE/SD .908 against .95, and above .9999 at .745 and .852 against
  .93. Review 1's bias of 1.85 SD clears .25.
- **Cell 7:** a true supported share of .995 passes the 99% gate with probability above .9999, .992 with .978
  and .991 with .843. The planned pilot of the exact design is the right step.
- **Gates that pass for the wrong reason:** none found in the study. Cell 16 should also require that the width
  text is absent.
- **Quoted numbers:** apart from finding 6, the pilot 5 and review 1 figures match their files.

## Remediation (rev 3)

| finding | answer | where |
| --- | --- | --- |
| 1 | adopted, with the library's gate. [Pilot 6](pilot/pilot6.txt): it fires in every draw with one mixed cluster and with 5% or 20% of rows switched, and coverage at the limit is .943 to .955. The graded unit is not used: at a small treatment correlation and large clusters it understates the between-cluster share of the variance | 2, 3, 4 |
| 2 | adopted. The study classes declare their columns, and an undeclared marked class is a lower bound that meets no pair and no learned-rule limit | 2, 3, 4 |
| 3 | adopted. Pairs name their unit and come from one gated cell. New cell 19 gates 3 columns on 40 clusters | 2, 4, cell 19 |
| 4 | adopted. Every column count is computed at 99.5% of draws; cell 10 is the pipeline itself at 4,000 rows | 5 |
| 5 | adopted | 2, the cluster control |
| 6 | adopted. Two pilot 5 cells are past .02, `clarm-J40-p2` (.964) and `clarm-J200-p19` (.932) | 0, review 1's table |
| 7, 8, 9, 10, 11 | adopted | 3; 2; 4; 2; 3 and 4 |
