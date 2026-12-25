# X341 plan review

**Verdict: amend then implement.** The choice stands: narrow the label, no repair, no study. One measured claim is wrong, and five parts of the rule, its words and its docs need a change before the code starts.

Read: plan.md rev 1 at plans commit `c32ef729`; code at cleverly-tmle `d17551ff` (`/home/user/x328`). `interp`, `width` as in the plan; `vm` is `docs/technical-reference/validation-methods.md`.

| blocker | major | minor | nit |
| ---: | ---: | ---: | ---: |
| 1 | 5 | 4 | 0 |

## Verified plan claims

| claim | verdict |
| --- | --- |
| Every cited line of `width`, `interp`, `_summaries.py` and `omitted_variable.py` | holds. `LimitCauses`, `limit_causes`, `_crowding_fault`, `studied_tilts` and `without_columns` do what the plan says |
| `summary.csv` follows from the raw files | holds: `summarize.py /tmp/x341/raw OUT` gives a byte-identical file |
| Main cell, 4,000 fits: ATC .885 and .905, true nuisances .954 and .950 | holds. I recomputed coverage from the raw `error` column with side 1.6449, and all rows agree |
| The table of section 0 | holds, but for two cells of the last column (finding 9) |
| Findings 1 to 4 | hold for the plan's boosting settings. The lowest end at the default strength is .925 (AC10, `ey0`) |
| Finding 5 | the S1 half holds: .945 and .945, shifts .26 and -.15. The X328-law half is **wrong** (finding 1) |
| Finding 6 | holds: 60 fits at `d17551ff` give -.074, -.064, -.042 and -.177, -.140, -.102 |
| Finding 7 | the two-sided .942 holds. The word "mostly" does not (finding 6) |
| Finding 8 | holds: 150 refusals for four estimands, 63 for `ey0`, .483 among the other 87 |
| Finding 9 | holds: .189 and .964 (416 fits), .173 and .967 (92), .407 (16) |
| The replaced binning function changes nothing | holds: largest difference of predictions 0.0 for both classes at n = 800, 1,600, 2,700 and 25,600 with equal weights |
| The probes describe `d17551ff` | they ran on main `467d1647`. Eight draws of C5 repeated at `d17551ff` give the same shifts (largest difference 0.0), all licensed |
| No registered cell loses its row | holds, in a scratch copy with the new count: 644 tests of the registry and count modules pass and 11 fail, 10 of them cases of the count's own test and one in finding 8. A second run of six modules, the plain registry and the refutation gate among them, passes 364 of 364 |
| S5: 21 columns for a span of 10 | holds, with one treatment column: 21 to 10 with the fix, and 76 to 65 before a five-knot cubic spline |
| All rows with the column cap fix `methods={TMLE}` and two arms, and `shift` has no cap | holds, read from `VERDICT_EVIDENCE` |

## Findings

### 1. Blocker. The .897 of finding 5 is an error of the probe, not of the limits

`rule_probe.py` scores every fit against E Q(1, W), because "its learned rule treats everyone". With boosting it does not. X328's own finding 7 records the same fault of this law ("because of the probe and not the estimator").

I refitted all 612 seeds at `d17551ff`, read each fit's fold rules (`nuisance.regimes.fold_rules`), and moved the target by the value that those rules lose. The scale uses the mean over the fold rules.

| 475 licensed fits, strength .274 | plan's target | the fit's own rule |
| --- | ---: | ---: |
| 95% lower limit covers | .9284 | .9242 |
| 95% upper limit covers | **.8968** | **.9242** |
| drift of the estimate, 612 fits, SE | -.107 (.011) | -.019 (.011) |

The rules leave .78% of rows untreated, which costs .083 SE. Both ends cover .924 (error .012), inside the study's band of .92 to .98. So no learned-rule row has shown a clear shortfall. "The learned-rule rows are affected too, on one law of two" is unsupported as a failure of the license.

**Fix.** Score each fit against its own fold rules, as `lr_probe.py` does, and rerun or rescore. Restate finding 5: the ends move in on both laws, coverage is .924 and .945, and there is no measured failure. Give the learned-rule rows the same honest reason as the tilt rows, "the condition is not met". Do not ship the old lines of `summary.csv` in `tests/diagnostics/`.

### 2. Major. The rule withdraws licenses where the plan's own theory has no squared error

`width:fitted_columns` returns the largest count of any model, so one uncounted model anywhere withdraws the row. Section 2 does not support that in two cases.

- **Tilt, treatment or response model.** The square in section 2 is in the outcome model alone. Exact-law check of the influence curve's mean at gamma 2, with the other models true and an error of size .4, .2, .1 on the logit:

  | error in | .4 | .2 | .1 |
  | --- | ---: | ---: | ---: |
  | response only | 0 | 0 | 0 |
  | treatment only | 0 | 0 | 0 |
  | outcome only | 1.6e-3 | 4.0e-4 | 9.8e-5 |

  What the mechanisms leave is a product of errors. Section 1 says of that product: "No key may read a learner there". Yet section 4 tests that boosting for the response model alone loses the license.
- **Bound, outcome model only.** Section 2 says its error "always pushes them out", and the probe agrees (.963 to .983). Section 1 exempts `msm_bound_limit` for exactly that reason. Section 4 tests that a tree for the outcome alone loses the license. The optimal rule is different: its regret does follow the outcome model.

Point 2 of the nuisance standard admits a learner only through a theory condition of the estimator, so this is a breach where no such condition exists.

**Fix.** Let "uncounted" withdraw a row only for the models whose square the row carries: the outcome model for a tilt and for the optimal rule; the treatment model, and the intermediate or response model where it enters the representer, for a bound. Counted models keep X328's cap. If one count for all models is kept for simplicity, the plan must say that the rule is wider than the theory in these cases, say why that is acceptable under point 2, and put it in the row sentences.

### 3. Major. The new cause reaches the E-value and the marginal bound, with a false reason

`limit_causes` (`interp:4707`) serves `ovb_limit`, `evalue_limit` and `msm_bound_limit`. The last two cap `covariates_per_row`. Setting covariates aside there makes their rows cover a crowded fit, so the cause changes. With twice the capped covariates on a fit of the row:

```
evalue_limit    crowded today: configuration=True | fault: covariates | covers with covariates set aside: True
msm_bound_limit crowded today: configuration=True | fault: covariates | covers with covariates set aside: True
```

An E-value interval would then print "Their bias grows with the error of these models". `interp:3100` says that an E-value row "has no such drift", and X328 found the marginal bound's drift outward. Section 1 lists both as rows that do not change. For the marginal bound at an unmeasured level, `_summaries.py:1293` would print the new note too.

**Fix.** Set `crowding` for `ovb_limit` only, or only for a row that has `columns_squared_per_row_max` or `covariates_squared_per_row_max`. Add a test that a crowded E-value and marginal bound keep `configuration=True` and today's text, with the unrestricted version as its mutation.

### 4. Major. The new clause says more than was measured, and is wrong for models that do have columns

`CROWDING_CLAUSES["uncounted"]` is shared by tilts and bounds, and by every infinite count.

- "the error of a flexible model can make these limits miss their level" would print on a tilted interval. Section 2 says that the tilt "has shown a drift and no shortfall" and that its text "must say no more than that".
- "has no number of columns to check" is false for a linear model behind a `ColumnTransformer` or `PCA`, or for an undeclared class of the user's own. These are infinite too (`width:_countable`; `PCA(5)` before a linear model reads `inf`). The user who could fix it with `cleverly_design_columns` is no longer told that a count is missing.
- The note's "Their bias grows with the error of these models" has no antecedent after the `covariates` clause.

**Fix.** Keep the shared clause to the fact, for example: "cleverly cannot count the columns of the outcome, treatment or response model, as with a tree, boosting, the default library or a step it does not know, so the study's limit on them cannot be checked". Put the consequence in the note of each instrument: a miss of the level for the bound, a drift for the tilt. Test the text of each clause in each note.

### 5. Major. The page list leaves sentences that the change makes false

Not in section 7:

- `vm:4173`: "another learner is covered under the product-rate condition", about the tilt rows. The table at `vm:4188` and the paragraph after it need the new rule too.
- `vm:2152`: the list of causes that a descriptive limit names. It gains one.
- `docs/user-guide/sensitivity.md:519`: the study "covers yours under the usual condition that they predict well enough", and `:579`: "Other models are covered only when they predict well enough".
- `docs/user-guide/sensitivity.md:491` to `:496`: the user-facing scope of the limits, which names covariates and terms only. The new sentences belong there, not only after `:159`.

In the other direction, the "Limitations" of `learned-rule-ovb-limits.md` and `ovb-limit-default-level.md` do not say that another learner is covered. They need an addition, not a correction.

**Fix.** Add these to section 7. Add a search for "another learner" and "predict well enough" beside each instrument, and the docs impact check, as the closing step.

### 6. Major. Forests, and boosting in large samples, do not show the bias that the plan repairs

The "shift" column adds the end's own bias to the error of the estimate. Their paired difference, in SE (error of the two end columns at most .014):

| C5 | estimate, ATC | lower less estimate | upper less estimate |
| --- | ---: | ---: | ---: |
| boosting, 2,000 | +.03 | **+.386** | **-.389** |
| boosting, 8,000 | +.23 | +.082 | -.103 |
| boosting, 32,000 | +.54 | -.035 | -.015 |
| forest, 2,000 | +.48 | -.089 | +.043 |
| forest, 8,000 | +.44 | +.022 | -.062 |

On the ATE the ends move *outward* for forests at both sizes and for boosting at 8,000 and 32,000. With the forest at 2,000 the ATC's own one-sided lower limit covers .882, below the bound's .890. So the forest's .890 is not "mostly" but wholly the estimate's product error, which section 1 leaves to the user. In this evidence the inward bias is that of boosting at 2,000 rows, on three laws, and it fades with n.

This does not change the decision, because the row still cannot check its condition. It changes what may be claimed: a docs table of the present "shift" would teach that forests make the limits fail through this mechanism.

**Fix.** Report the end less the estimate beside the shift of the *same* estimand (the last column now gives the ATE beside ATC ends). Reword finding 7 and the summary paragraph. Give the docs table both columns, and say that the shortfall of the ends shrank with n for this booster.

### 7. Minor. `None` has more than two meanings

Section 3, item 3 allows "two cases and no third": no arms, and a count set aside. Only the point-treatment branch sets the field (`interp:543`). Longitudinal, structural and continuous-survival fits also record `None`, with arms. No capped row covers them, because each fixes `methods={TMLE}`.

**Fix.** Keep the words "a fit other than a point treatment with arms" in the docstring. Let the test assert that every capped row fixes both `arms` and `methods`.

### 8. Minor. An existing witness is reversed and the plan does not name it

`test_learned_rule_ovb_limits_registry.py:394`, `test_a_fresh_fit_with_a_forest_intermediate_is_covered`, holds a decision of X129 PR 4. It fails with the new count (`squared fitted columns per row inf`). Section 4 says that such tests are "changed to a linear model", which would drop the only fitted intermediate case.

**Fix.** Turn it round: the forest intermediate is descriptive with the column axis as the only mismatch. Say in the plan that this supersedes the X129 decision for these rows. The intermediate model enters the representer, so the reason holds under finding 2.

### 9. Minor. Two table cells and two labels are off

- Last column: "forest, 8,000" is +.41, not +.38, and AC10 "forest" is -.03, not -.04. The plan's values are the lower end at the default strength (.3821, -.0416), not the estimate (.4116, -.0318).
- Finding 4 says "boosting" without its settings. With scikit-learn's own settings the `ey0` ends at the default strength cover .851.
- The evidence does not record that the probes ran on `467d1647`. The numbers carry over (table above).

**Fix.** Correct the cells, name the settings, and write the commit into the header of the shipped diagnostic.

### 10. Minor. The identity step is not fully specified

`width:708` sets `transformed, indicators = True, False` in one line. Section 3, item 4 speaks of `transformed` only. A step that returns its input leaves the treatment indicators as they are, so `indicators` must stay too, or a following `GLM(interactions=2)` is counted by the wrong branch. `degree` may also be a pair such as `(1, 1)`.

**Fix.** Say that the step is skipped whole, as `StandardScaler` is, and name the accepted forms of `degree`. Add a case with `GLM(interactions=2)` behind it.

## Checks

1. **Code claims.** Findings 3, 7, 8 and 10. Repeats, weights and in-sample fits: no finding. An in-sample fit with a width fault keeps the width alone, because `read_limits` and the tilt's `reading` set the count aside first. A known mechanism is not counted, and only the optimal-rule row covers one.
2. **Theory.** Both identities, their signs and their size are right for cross-fitted fits. The claim of no repair is fair: the remaining term is a quadratic functional of the nuisance error, and finding 6 of the plan reproduces. The tilt's remainder is stated rightly and applied too widely (finding 2).
3. **Scope.** Every cross-fitted row with the cap is in. The difference between a measured shortfall and an unmet condition is stated honestly for the tilt in section 2, but not in the clause that prints (finding 4), and wrongly for the learned rule (finding 1).
4. **Evidence.** Findings 1, 6 and 9. Pairing, one-sided direction, the other targets and the binning function: no finding.
5. **Tests.** Every vanishing part of the count has a control. The gaps are in findings 3, 4 and 8.
6. **No study.** Right. No interval or number changes, a cell would certify a learner (point 3), and no declared cell loses its row.
7. **Plots, assessment, docs.** Finding 5. Plots and assessment: no finding. The notebook list holds every page that calls these tools and names a tree or a network. I did not check the other pages for the default library, so the implementer should rerun each page that prints a bound.
8. **Nuisance standard.**
   - Point 1, no learner code without a need: met. The change deletes code.
   - Point 2, no tracking: met where the row's bias holds the square of that model, and breached where it does not (finding 2). The default library has no rule of its own.
   - Point 3, no certification: met. The measurements are information in the docs.
   - Point 4, docs teach the principles: met on the reference page. The two user-guide sentences should also say that the user picks and validates the learner, with the link to the tools.
9. **Clarity.** Beyond findings 2, 4 and 10: no finding.

## Commands

All scratch, run with the venv and `PYTHONPATH` at `d17551ff`, and deleted after the review. Recomputed coverages and paired differences come from `/tmp/x341/raw/*.csv`. The rescoring of finding 1 calls `rule_probe.one(seed)` with `SIGNAL=2 ... rule moderate 3000 2` for seeds 0 to 611 and reads the fold rules of each fit; its uncorrected columns repeat the plan's .9284 and .8968 exactly. The test run replaces the `None` branch of `_countable` by `inf` and skips the identity step, in a copy of the tree: `11 failed, 644 passed` and `364 passed`.

Not checked: the default library and the longer forest tilts, which are still running, the docs build, and the full suite.

## Remediation in rev 2

| # | finding | answer |
| --- | --- | --- |
| 1 | the .897 of the learned rule is a probe error | Confirmed. `rule_probe.py` now scores each fit against the rules it learned and was rerun: .925 and .921 over 517 licensed fits (rev 3 has more draws). Finding 5 and section 1 say that the learned-rule rows show the bias and no clear shortfall. `summary.csv` holds the new lines only |
| 2 | the rule is wider than the theory | Taken in full. A row names the models whose square its interval carries (`counted_models`), and a fit is outside only when one of those has no count. A tree for the outcome of a bound, or for the treatment or response of a tilt, stays licensed. The table of section 1 gives the models, section 2 the reason, and section 4 tests both sides |
| 3 | the cause reaches the E-value and the marginal bound | `limit_causes` sets it for `ovb_limit` only; test and mutation added |
| 4 | the clause says more than was measured, and is wrong for models with columns | A kind of its own, "flexible", states the fact alone; `"uncounted"` keeps X328's words for a model that could not be read. The consequence stands in the note of each instrument, and each clause is tested in each note |
| 5 | pages that the change makes false | All added to section 7, with the closing search and the docs impact check |
| 6 | forests and large samples do not show the bias | The table gives the shift of the estimate, and each end less the estimate of the same estimand. Findings 2 and 7 separate the bias of the bound from that of the estimate. New runs: a forest for the treatment model alone shows the bias (.900 and .887), the default library does not (75 fits) |
| 7 | `None` has more than two meanings | `fitted_columns` is unchanged, so its docstring stays right. A test holds that every capped row fixes `methods` and `arms` |
| 8 | a reversed witness | Named in section 4 and turned round; section 1 says that the rule replaces X129's reading for these rows |
| 9 | cells and labels | The table is rebuilt from `summary.csv`; the booster's settings and the commit of the probes are named |
| 10 | the identity step | Skipped whole; the accepted forms are `degree` 1 or `(1, 1)` with `include_bias=False`; the `GLM(interactions=2)` case is added |
