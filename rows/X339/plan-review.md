# X339 plan rev 1: review 1

**Verdict: amend then implement.** Plans commit read: `e1be5261` (the commit that added rev 1).
Code read at cleverly-tmle `45645f68`.

Counts: **0 blockers, 5 majors, 8 minors, 1 nit.**

The rule itself is sound: it moves labels and no number. The amendments close one route where the
rule leaves a wrong entry, correct what the plan says about check D, and repair three tests that would
fail as written, cannot run, or pass for the wrong reason. No major needs a new design.

Scripts cited below were scratch and are not kept; each finding gives its numbers. They import `evidence/hard.py`.

## Verified plan claims

| claim | verdict |
| --- | --- |
| `_kinds:309`, `:315` read link and term count, no arm count | true. `evidence/arms.py`: three arms read 30, `influence_curve`, for the logit model and the projection |
| A continuous dose reads the entry | true of a real fit, not only of the classifier (`dose2.py`, `density_bins=4`, under 1 s: `msm[a]` floor 30, `influence_curve`). `evidence/arms.py`'s own dose case did not finish: I stopped the script at 100 s |
| `_lkinds:215`, `:216`, `:261`, `:339` are the pattern | true |
| `nuisance.msm` and `nuisance.effect_modification` hold evaluated arrays at `tmle.py:9927` | true, also with a missing outcome and a missing treatment (`routes2.py`) |
| a dose stores a row-constant `(K, p)` design (`msm.py:1196`) | true only without modifiers. `MSM.linear(modifiers=["W"])` stores `(320, 96, 4)` with weights `(96,)`. A first is still right |
| `point_estimand_kind` has two callers, `tmle.py:9927` and the study's `:769` | true. `AdaptiveIPTW` uses `point_arms_read` only |
| `CTMLE`, `RieszTMLE`, `EP`, `repeats=`, `DRTMLE` with an estimated mechanism have no family | true (`_support.py:2605`, `_inference_status.point_floor_family`) |
| fold-evaluated `TMLE` refuses both models | true, `CapabilityError` for `msm` and `cate_projection` (`routes.py`) |
| strata read 40 for both models | **false** for a model of one term (finding 1) |
| two-phase and case-control reach the call | **false** (finding 5) |
| the 1st percentile of the share is .652 at 9 clusters and under 1% fall below .65 | true. `s9.py`, 4,000 draws: q01 .678 and .652, share below .65 .0058 and .0088 (`equal10`, `unequal_informative`) |
| D is a cost on good intervals; C and D hide no known failure | **false** for a skewed covariate (finding 2) |
| B on rows of positive weight moves one `LTMLE` label | true. `lt.py`: weight 5 on one row of observation weight 0 reads 40; without it the same fit reads 8 |
| the status changes no number | true (check 2) |
| no other branch edits `_kinds`, `_lkinds` or `test_estimand_floors.py` | true for all five |

## Findings

### 1. Major. A one-term model with three strata keeps the entry of a four-term model

The term test counts reported names that start with `msm[`, so stratum names count too. One term and
three strata give 1 + 3 = 4 names.

`strata1.py`, 32 clusters, in sample, logit, design of a constant, `strata=["S3"]`:

```
('msm[1]', 'influence_curve', 30, None)
('msm[1][S3=0]', 'unmeasured_estimand_plugin', 40, 'no floor study')   (and S3=1, S3=2)
```

The marginal coefficient reads a floor that no study measured, which is the defect of this row. Checks A
to D all pass on it (two arms, equal weights, no between-cluster term, a share near 1). So section 2a's
strata row ("40 already, for both models and every stratum") is wrong, and `evidence/strata.py` tried only
the four-term model. A two-term model whose names add to four, when a stratum is not reported, is the same case.

**Remediation.** Test `len(model.terms)` against `KIND_RANGES` and keep the name count beside it. Keep
both: `len(model.terms)` alone would give the marginal coefficients of a four-term stratified fit an entry
that they do not have today. Correct the strata row. Add the case to test 1 or 2; it fails without the
new comparison.

### 2. Major. Section 2a says that D labels good intervals. For a skewed covariate it labels bad ones

The plan tried V normal, clustered, held in few clusters and t with 3 df. It did not try a lognormal V, which is a
common covariate (cost, viral load). `logn.py`, binary outcome, V by row without effect, 40 rows a cluster,
coverage among the intervals that carry no label today, by the share D reads (Monte Carlo SE in brackets):

| fit | clusters | share below .5 | .5 to .65 | .65 to .75 | above .75 |
| --- | --- | --- | --- | --- | --- |
| in-sample CATE, lognormal | 30 | .799 (.030), n=184 | .895 (.015), n=408 | .954 (.012), n=306 | .920 (.029), n=87 |
| stacked logit `msm[V]`, lognormal | 15 | .886 (.038), n=70 | .869 (.034), n=99 | .946 (.020), n=130 | .924 (.022), n=144 |
| in-sample log CRR, lognormal | 15 | .875 (.052), n=40 | .866 (.042), n=67 | .906 (.030), n=96 | .946 (.019), n=148 |
| in-sample CATE, t with 3 df | 30 | .941 (.029), n=68 | .903 (.028), n=113 | .906 (.022), n=181 | .953 (.010), n=448 |

Commands: `logn.py in_sample cate 30 logn/40 2000`, `logn.py stacked logit 15 logn/40 2000`,
`logn.py in_sample crr 15 logn/40 2000`, `logn.py in_sample cate 30 t3/40 1000`. The rows condition on the
present status, which the sparse-arm rule also sets. Over all shown intervals the same cells cover .933, .965, .970
and .941, so the shortfall sits in the unlabelled ones.

This supports D and its bound, and it contradicts three statements: "they do not hide a known failure",
"the cost of D is a label on good intervals", and "the one measured shortfall that stays without a label is at 40
clusters and above". It also changes the reason in open question 1.

**Remediation.** Put a lognormal V in `evidence/hard.py` and `results.md`, by share, and rewrite question 3
and open question 1 from it. Add a lognormal covariate to test 3 as the second witness for D. Do not present the
table as a registered result.

### 3. Major. Test 3's indicator in 2 of 32 clusters cannot show the status that the plan compares

The interval is already withheld. `t3.py`, both 10 and 40 rows a cluster, in sample and stacked:

```
msm[V]  few_deciding_units_plugin floor 30 None share 0.07
msm[aV] few_deciding_units_plugin floor 30 None share 0.07
```

The floor and reason stay readable, so those two asserts work. The status assert fails, because the withheld
status wins over `unmeasured_estimand_plugin`. An indicator held in 3 clusters still mixes `sparse_arm_plugin` in. Held in
4, 5, 6 or 8 of 32 clusters, 40 rows each, `msm[V]` and `msm[aV]` read `influence_curve` today with a share of .14,
.18, .22 and .31, and `msm[1]` and `msm[a]` have .94 to .96 (`more.py`).

**Remediation.** Hold the indicator in 6 clusters. State the row count: with 10 or 20 rows a cluster an
in-sample fit reads `sparse_arm_plugin` on every coefficient, which also hides the status (`t3.py`, `routes2.py`).

### 4. Major. Test 2 can pass with check C removed

With a site-level V, check D alone already takes V off its entry. `mut.py`, 200 draws with C returned false: the V
coefficient is below .65 on 100% of draws at 20 and at 32 clusters, and the intercept on 9% and 2.5%. In
the combined case the shares are .40 for the site term, .76 for W, .97 for the intercept and 1.0 for `a` (`t3.py`). So
an assert on V's coefficient holds under the mutation "C returns false", and the acceptance criterion "a test for each condition
fails without it" is not met.

**Remediation.** Assert that every coefficient of the model reads 40, the intercept and `a` included, as
`TestTheWorkingModelScope.reads` does for `LTMLE`. Fix a seed at which the intercept's own share is above .65, and assert that
share in the test, so the control stays able to fail.

### 5. Major. Test 7 plans a two-phase fit that the package refuses

`two_phase.py:1057-1070` returns `OPTION_REFUSAL` when `estimator.msm` or `estimator.effect_modification` is set, for
two-phase and case-control data alike. `:1044` also refuses `cluster=` except on a matched
case-control sample. No fit of this kind exists, so the test cannot be written and the route row "reach the same call through
`retarget_design`" is untrue.

The jackknife is narrower than the plan says too. `routes.py` and `routes2.py`: refused for an in-sample `TMLE`, refused for
a stacked `cate_projection`, and run for a stacked `msm`.

**Remediation.** Mark two-phase and case-control "refused" in section 2a and drop them from test 7. Name the jackknife case as
stacked `msm`. Put the missing-outcome and missing-treatment fits in their place: both run and hold the full
`(n, 2, 4)` design.

### 6. Minor. The dose case of test 4 does not isolate A

With A dropped, a dose reaches B with weights of shape `(96,)`, which are the unequal quadrature masses. B then says
"unequal" or raises on the row mask, so the case does not show that A works. The three-arm cases do separate.
**Remediation.** Keep the dose as a route case and name three arms as A's mutation control. Use `density_bins=4` and a GLM
treatment learner, which fits in under 1 s.

### 7. Minor. Section 3 gives two meanings to `model`

Item 2 says that `model` is the evaluated set, and then that a frozen record built once per fit is "passed as `model`".
The study call and the stubs need to know which. **Remediation.** Choose the record, name its builder
(for example `point_model_scope(nuisance, data)`), and let `tmle.py`, the study and the stubs call it. Say that A to D run
only when `family` is not `None` and the data have clusters.

### 8. Minor. The observation-weight statement was tried only where it must hold

"With `exp(W)` no draw at 15 clusters was without a label" was tested at the entry itself, where any loss of
effective clusters gives a label. `ow.py`, 1,000 draws of the weights, share of draws whose effective count
still reaches the stacked logit entry of 15: 0 at 15 clusters, .46 at 20, .87 at 30, .91 at 39. In fits at 30
clusters 6% of `msm[V]` and 19% of `msm[aV]` have no label, covering .932 (n=59) and .957 (n=188) (`cov.py`). The exclusion stands, because it is X54's
rule for every kind. **Remediation.** Give these numbers instead, and say that the study ran no weights.

### 9. Minor. The page list misses text that the change makes incomplete

- `docs/technical-reference/inference.md:2155-2159` lists what puts an estimate at 40, and names only the magnitude tables.
- `docs/technical-reference/msm-projections.md:294` is in the section on cross-fitted `LTMLE`. The sentence belongs with
  the point working model.
- `method-evidence/few-cluster-point-estimands.md:412`, "Measured magnitudes", says that a model with more terms reads 40. Change that
  bullet instead of adding a second one that disagrees.
- Texts in code: the module docstring of `_kinds` (`:3-10`), the comment on `KIND_RANGES` (`_inference_status.py:525-528`), and the
  status reason at `_inference_status.py:1751` ("whose magnitude or follow share lies outside").

`docs/roadmap.md:2618`, `docs/user-guide/inference.md` and `evidence.md` stay true.

### 10. Minor. The section 8 table leaves out shared files

From `git diff 45645f68...origin/<branch>`:

- X336 also edits `msm-projections.md`, `conditional-effects.md`, `tests/docs_map.py` and `_msm_estimates`.
- X337 also edits `conditional-effects.md`, `tests/docs_map.py` and `_msm_estimates`, and `tmle.py` in many places outside `:9646`.
- X340 also edits `_inference_status.py` and `inference.md`.
- X332 also edits `tmle.py` below the call (from `:11055`).

The orders in the table still hold. **Remediation.** Add the files, and rerun the docs-map test after each merge.

### 11. Minor. The test module strips the point entries

The autouse fixture `mechanism_tables` (`test_estimand_floors.py:103`) replaces `POINT_ESTIMAND_FLOORS` with the arm means. Without
`ship_point`, every coefficient there reads 40 with "no floor study". **Remediation.** Say in section 4 that each test ships its entry, and
assert the reason `"outside the measured magnitudes"` each time, so that a missing entry cannot pass for a check.

### 12. Minor. Test 8 and section 6 should name the fit-level status

When every coefficient leaves its entry, `result.inference_status` changes from `influence_curve` to
`unmeasured_estimand_plugin`, because `reported_status` (`results.py:302`) falls back to the parameter statuses. No reader I traced changes
a number on it, and `msm_identity` fits already read a labelled fit status between 9 and 39 clusters. **Remediation.** State it in section 6. In
test 8 compare for equality, not to `1e-12`, and add the p-value, a contrast and a truncation curve.

### 13. Minor. The axes that stay unread should be on the page

Checks A to D do not read the form of the four terms, the treatment levels or the outcome type (row check c). **Remediation.** One
sentence in the limitations of the study page: the study ran `(1, a, W, aW)` with levels 0 and 1, a normal covariate and a binary outcome, and the entry
is applied to any four-term model that passes the four conditions.

### 14. Nit. "The fit's effective clusters" is not the count that the floor compares

`_cluster_shares` divides by the Kish count of the clusters' summed squared weights, and the floor reads
`effective_clusters`. `LTMLE` has the same wording. One clause in the docstring of the moved function is enough.

## The numbered checks

1. **Code claims.** See the table. Two are wrong (findings 1 and 5).
2. **Theory.** No finding on the numbers. `ell = (X'WX)^{-1} w h x` and the ratio of Kish counts are what `_loadings` and `_cluster_shares`
   compute, and for equal weights the slopes of the four-term model have the share of the two-term projection.
   Trace of the status:
   - `stamp_inference` (`influence.py:1352`) reads only `supplies_inference` and `is_labelled`, and gives the same reference to
     `influence_curve` and to a shown status.
   - `replicate.py:115`, `:967` and `cluster_jackknife.py:651` treat the two floor statuses as one set.
   - `derived_floor` (`results.py:382`) already gives every contrast below 40 clusters the unmeasured status.
   - Bootstrap summaries change `below_floor`, `cluster_floor` and the support label only (`results.py:2641`).
   - `sensitivity/marginal.py:605` refuses a labelled estimate, but its targets are arm means and their contrasts, never a coefficient.
   - `validation/_interpretation.py` licenses some verdicts for `influence_curve` only. The rows that admit clusters are the plasmode ones
     (`:3927`, `:4115`, `:4130`), and plasmode takes only `ate`, `att` and `atc` (`refute.py:953`).
   - `more.py` forces the status on a 32-cluster logit fit by removing its entry. The numeric columns of `to_frame`, a contrast (value, SE, interval,
     p-value, df) and the truncation curve are identical. Only the statuses differ.
3. (Not asked.)
4. **Scope.** No finding. "Why not a study instead" is right: a study would cover one more weight function and leave the claim open.
5. **Tests.** Findings 3 to 6, 11 and 12. Tests 1, 5, 6, 9 and 10 separate what they claim. Test 9 has room: at .75, 7% to 8% of the 9-cluster
   draws leave the entry against a limit of 2% (`shares2.py`).
6. (Not asked.)
7. **Plots and assessment.** Complete apart from finding 12.
8. **Docs.** Finding 9.
9. **Open questions.** (1) Keep D, for the reason in finding 2 and not only for consistency with `LTMLE`. (2) Keep B exact. A tolerance would need
   a study, and a weight within `1e-12` of equal is rounding.
10. (Not asked.)
11. **Early challenge.** The feasibility check holds on a rerun (`shares2.py`, 1,000 draws a cell): share below .65 is .005, .005, .002, 0, 0, 0 on `equal10`
    and .014, .009, .002, 0, .001, 0 on `unequal_informative`, at 9, 10, 15, 20, 30 and 39 clusters. The .014 at 9 has SE .004 and the 4,000-draw value is
    .0088, so it agrees with "under 1%". All four questions are answered, with the corrections of findings 1, 2 and 5. Routes tried and found covered: string
    treatment levels, missing outcome, missing treatment, stacked jackknife. I did not run a composite missing-data fit or a cross-fitted `DRTMLE`.

## Row checks

**a. The bound .65.** Sound, and D is wanted. In finding 2 coverage below .65 is .80 to .90 in seven of the eight
cells and .94 in the other, and pooled over the four fits it is .93 from .65 to .75 and .94 above .75. So the data give no reason for .75, which would
also take 1% to 8% of the study's own draws off their entry. A bound by count would run from .65 at 9 clusters to about .74 at 30. It
would be closer to the study at the entries of 20 and 30, but the .65 to .75 band shows no clear shortfall there, and it adds a table to maintain. Keep .65
at every count. Say in the comment that it is loose at the higher counts.

The cost is small on ordinary covariates with 40 rows a cluster: at most 1% of draws for an ICC up to .3, an exponential V or a 10% indicator (`shares2.py`). With 10 rows a
cluster the raw share rises (43% to 58% for an exponential V, 62% to 74% for a 10% indicator), but in sample those
draws already carry the sparse-arm label, so D adds none (`extra.py`, `cov.py`). A stacked logit fit at 15 clusters of 10 with an ICC of .5
has 111 of 300 draws without a label, and D labels 34% of those; they cover .895 (n=38).

**b. Check B on rows of positive weight.** Right. Such a row enters neither the Gram matrix, the moment nor the weighted curve, and `_between_cluster_term`
already drops it. It holds in the `LTMLE` path: `LongitudinalData` keeps zero-weight rows, and `lt.py` shows the label that will move.

**c. Three arms and a dose belong here.** They are the same defect in the same branch, and A costs one comparison. Other axes:
- The term count under strata matters (finding 1).
- A skewed covariate matters, and D reads it (finding 2).
- A binary modifier does not: at 30 clusters and a 10% indicator the CATE slope covers .950 of 994 shown (`cov.py`).
- Treatment levels other than 0 and 1 and a shifted covariate are linear changes of the same model. They change which combination the intercept is, and leave the
  slopes' shares as they are. I did not measure their coverage. State it (finding 13).
- A four-term design of another form, such as `(1, a, V1, V2)`, is unread, as for `LTMLE`. C and D bound its worst cases. State it (finding 13).

**d. Section 8.** The orders are right and the shared files are incomplete (finding 10).

## Remediation (rev 2)

All 14 findings are adopted, none rejected. The bound of row check a is changed against the review's advice.

| finding | where in rev 2 |
| --- | --- |
| 1 major | Condition T in section 1, the strata row of 2a, test 1. The case was rerun and confirmed |
| 2 major | Rerun with 4,000 to 6,000 draws a cell ([results](evidence/results.md)). Section 1, question 3 of 2a, open question 1, test 4 |
| 3 major | Test 4 holds the indicator in 6 of 32 clusters, 40 rows each |
| 4 major | Test 3 asserts every coefficient, and the intercept's own share |
| 5 major | Two-phase and case-control are marked refused. Test 9 runs the jackknife on a stacked `msm` alone, and adds missing outcomes and treatments |
| 6 | Test 6 is a route case. Three arms (test 5) are A's control |
| 7 | Section 3: `PointModelScope` and `point_model_scope` |
| 8 | Section 1, out of scope |
| 9, 13 | Section 7 |
| 10 | Section 8 |
| 11 | Section 4, first paragraph |
| 12 | Section 6 and test 10 |
| 14 | Section 2 |
| check a | The review kept .65, because its 1,000 to 2,000 draws showed no clear shortfall from .65 to .75. The larger rerun shows one (.922 against .954 for the t covariate, SE .010 and .005; .904 to .923 for the lognormal), so rev 2 takes `LTMLE`'s .75 |
