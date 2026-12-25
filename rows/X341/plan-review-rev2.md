# X341 plan review of rev 2

**Verdict: amend then implement.** The rule, the choice of models for each row and the numbers of the table are right. One instruction for the docs would put a false limit on a different tool. The other findings are small.

Read: plan.md rev 2 at plans commit `352fcaaf`; code at cleverly-tmle `d17551ff`. `interp`, `width` and `vm` as in the plan and the first review.

| blocker | major | minor | nit |
| ---: | ---: | ---: | ---: |
| 0 | 1 | 7 | 0 |

## The ten findings of the first review

| # | severity then | resolved in the plan's text? |
| --- | --- | --- |
| 1 | blocker | Yes. Finding 5 and section 1 claim the bias and no clear shortfall. Coverage .925 and .921 over 517 fits follows from the file. The rerun's `shift` columns have a new error (finding 2 below), which no sentence of the plan uses |
| 2 | major | Yes. `counted_models` per row, with the reason in section 2 and tests of both sides |
| 3 | major | Yes. Section 3, item 6, with a test and a mutation |
| 4 | major | In part. The kinds are now separate and the clause states the fact. The note on a bound still has the antecedent fault for three of the four kinds (finding 3 below) |
| 5 | major | In part. All pages are listed, but one of them is about another tool (finding 1 below) |
| 6 | major | Yes. The table separates the bound from the estimate, and findings 2 and 7 follow it |
| 7 | minor | Yes. `fitted_columns` stays as it is, and a test holds `methods` and `arms` |
| 8 | minor | Yes. Named in section 4 and turned round |
| 9 | minor | Yes. Cells, settings and commit are right |
| 10 | minor | Yes. The step is skipped whole, and the forms are named |

## New findings

### 1. Major. The plan corrects a sentence about the marginal bound, which this change does not touch

Section 7 says of `docs/user-guide/sensitivity.md:519` and `:579` that they "are corrected for the outcome model of a tilt and the treatment model of a bound". Line 519 is not about the omitted-variable bound. It stands under "Which fits the worst-case bounds cover" (`:510`), cites the study `marginal-bound-limit-coverage`, and speaks of `gamma=1.5` and 8,000 rows. That is `msm_bound_limit`. Section 1 keeps those rows, because their drift is outward. An implementer who follows section 7 would tell users that a tree for the treatment model loses a license that it keeps. The first review listed the line under the wrong tool, and rev 2 took it over.

**Fix.** Leave `:519` as it is, and say so in section 7. Correct `:579` for the outcome model of a tilt only. The rule for the treatment model of the omitted-variable bound belongs at `:491-496`, where the plan already puts it. Say in the closing search that a sentence about the marginal bound, the E-value or a refutation test stays.

### 2. Minor. The `shift` of the four rescored learned-rule lines is off by about .18 SE

`rule_probe.py` now builds its reference curve from `w1`, the mean over all ten fold rules at each row. Nine of those ten rules were trained on that row's own outcome, so the residual term of the curve carries their optimism. The fit itself uses only the rule of the row's own fold. Over all 664 raw fits the estimate seems to drift by -.198 SE (error .012). I refitted seeds 0 to 159 with the own-fold rule in the curve and the same target:

| 160 fits, strength .274 | file's curve | own-fold curve |
| --- | ---: | ---: |
| estimate | -.206 (.022) | -.029 (.018) |
| lower end | +.124 (.052) | +.335 (.049) |
| upper end | -.546 (.063) | -.411 (.063) |

(All fits with limits, licensed or not.) The coverages do not use the curve, so .925 and .921 stand. The right curve also supports finding 5 better: both ends move in by about .37 SE. The shipped lines hide that, with -.006 at the lower end and -.389 at the upper.

**Fix.** In `one()`, build `weight`, `inverse`, `phi` and `moment` from the rule of each row's own fold (`treated[test, v]` over `result.nuisance.folds`). Keep the mean over the folds for `lost` and `nu`. Rerun, or leave `shift` empty for these four lines and say why. It must be right before the file ships in `tests/diagnostics/`.

### 3. Minor. The note on a bound fits one of its four causes

`limits_descriptive_crowding` ends "The error of such a model can make these limits too short" after every clause.

- After `covariates` ("the fit has more covariates for its rows than the study ran") there is no model to refer to. The first review named this for the tilt's note. Rev 2 mended that note and wrote the fault into the new one.
- After `columns` or `uncounted` the model may be the outcome model alone. By section 2 its square pushes the ends out.
- `CROWDING_CLAUSES["columns"]` and `["uncounted"]` name "the outcome, treatment or response model". A bound can now print them for the intermediate model, which they leave out.
- `"flexible"` says "a model that must be accurate" and does not say which. A user with trees in both slots cannot tell from the note which one to change.

**Fix.** End the note "This can make these limits too short, so read them as descriptive", as the tilt's note now does. Write "a nuisance model" in the two shared clauses, or name the intermediate too. Let the `flexible` clause take the names of the row's `counted_models`, such as "the treatment model". The planned test of each clause in each note then holds the final text.

### 4. Minor. `check_scope_containment` cannot read the new field "as a categorical axis"

That function reports each categorical axis whose value is `None` as "unrestricted" (`interp`, the loop over `axes`). Every row with size and power cells would have `counted_models=None`, so each would become a finding. The field is also not a set of values that a fit takes one of: the rule is that two sets do not meet.

**Fix.** Leave it out of `axes`. If a check is wanted, report a row whose `counted_models` meets the `uncounted_models` of one of its own passing cells. A row with `None` passes. Section 4 already checks this for the 33 rows with the column cap, so leaving it out is enough.

### 5. Minor. Three sentences of the theory are a little wrong, though the choice of models stands

I checked each on an exact discrete law or in closed form.

- **The tilt.** Section 2 says that with the outcome model exact the curve's mean is 0 "for any error of the other two". It is 0 for an error in either one alone. With both wrong it is their product: at gamma 2, 2.8e-5, 1.6e-5 and 4.6e-6 for `ey1`, and -6.0e-4, -1.3e-4 and -3.0e-5 for `att`, at error sizes .4, .2 and .1. The first review tested each alone. This is a product, so the rule does not change.
- **The optimal rule.** Its interval holds more than the regret. nu is read at the learned rule, so a wrong rule moves nu^2 at first order in the outcome error where 1/g differs between the arms. With g = .7 and a blip that is off by .2, .1 and .05, the regret is .010, .0025 and .0006, and nu^2 is off by -.19, -.095 and -.048. This is one more reason to count the outcome model.
- **The plug-in row.** The square in E[alpha_hat^2] - nu^2 has the opposite sign, so it pushes the ends out. The reason to count the treatment model there is the first-order term. So "the models whose squared error the interval carries in a direction that can lose coverage" (section 1) does not describe this row or the second channel of the optimal rule.

**Fix.** Say "for an error in either one alone; both together leave a product". Add nu to the reason for the optimal rule. Say that the plug-in row counts the treatment model for its first-order term. In section 1, write "whose error the interval carries, beyond a product of two errors, in a direction that can lose coverage".

### 6. Minor. Two statements on the default library go beyond the table

Section 7 has the docs say that it "showed none" of the added bias, and section 9 says that it "showed no added bias". The table gives +.09 and -.09 on the ATC, with an error of .012. Finding 8 has it right: no more than a linear model.

**Fix.** Use the words of finding 8 in sections 7 and 9.

### 7. Minor. Two numbers in section 0

- Finding 10: the forest at gamma 2 and 9,000 rows drifts by .3846, so .38 and not .39.
- The errors of coverage reach .018 at 400 draws (boosting for the treatment model only), not .015.

**Fix.** Correct both.

### 8. Minor. Two more tests hold the old reading or go without a mention

- `test_learned_rule_ovb_limits_registry.py:299`, `test_the_rows_pin_the_rule_learner_and_no_nuisance_learner`, says that another "treatment or intermediate learner is covered" and shows it with forest names. It will still pass, because it changes only the recorded names and not the new field. So it would state a rule that is no longer true.
- `test_crowded_fits_registry.py` holds the caps, the witness configurations and the tilt's crowding texts. It is not in the list of section 4, and it is the natural home of the new cause.

**Fix.** Limit the first test's sentence to the models that the row does not count, and give its `other` a matching `uncounted_models`, with the named model as the control. Add the second file to the list.

## Checks

1. **Numbers.** A script compared every cell of the table with `summary.csv`: all 13 lines agree, `beyond` included. `summarize.py` on the raw files gives a byte-identical file. Findings 1 to 10 agree, apart from finding 7 above. The share licensed is 99.2% to 100%, and the coverage among licensed fits differs by .0019 at most.
2. **Models of each row.**
   - *A tree for the outcome of a bound:* no finding. The outcome model enters the bias term through sigma^2 alone, and its square adds to it. What it does to the estimate is a product. For a learned rule it also picks the rule, but the target is the value of that same rule.
   - *Treatment and intermediate:* no finding. The moment of nu^2 falls short by exactly the squared error of the representer, for the ATC and for a contrast at a held intermediate, with either model wrong or both (agreement to 1e-14). An error in the intermediate alone gives the same loss, so it must be counted.
   - *Optimal rule with a known treatment mechanism:* the outcome model is the right one. The reason is incomplete (finding 5).
3. **Can it be built?** Yes at the places cited, but for finding 4. `without_columns` and `studied_tilts` are the only two places that clear `fitted_columns`, and both are named. `interp:_columns_squared_per_row` and the plain-word mismatch are the other readers of the count, and need no change. The readers of a crowding cause are the tilt's summary, `_tipping_qualification` in `assessment.py`, which takes the new kind from the shared clauses, and the two new ones on a bound. The plan does not name `_tipping_qualification`; it needs no code, and one case in its test would hold it.
4. **The identity step.** No finding. Degree 1 and `(1, 1)` with `include_bias=False` return the input. Before a two-knot spline of 10 covariates the count is now 20 (21 for an outcome model), and the rank is 10. Before a five-knot cubic spline it is 70 against 60, and before products it is 65 either way. Before `GLM(interactions=2)` it is 77 against 66. The default `PolynomialFeatures(1)` adds a constant column and still counts 21. The plan leaves it out openly, and the error is on the safe side.
5. **Tests.** Each part that could vanish has a witness and a mutation: the field in the row, the model names, the fallback of the intermediate, the known mechanism, `without_columns`, the restriction to `ovb_limit`, and both halves of the identity step. The gaps are in finding 8.
6. **Claims against evidence.** Findings 5, 6 and 7. No finding on the shortfall, which is claimed for the `plain` rows only.
7. **Nuisance standard.** No finding. The rule asks whether a count exists, for the models that a theory condition names, and treats every learner without one alike.

## What was run

All scratch, deleted after the review, with the library at `d17551ff`.

- A script that reads `summary.csv` against section 0, and `summarize.py` on the raw files.
- The old and the new `rule_probe.py` on seeds 0 to 47. The new one repeats the raw file exactly. Then the own-fold variant on seeds 0 to 159.
- Exact-law checks of the tilt's curve, of the nu^2 moment for the ATC and a held intermediate, and of the optimal rule's regret and nu^2.
- Counts and matrix ranks for the forms of the identity step.

## Not checked

The full test suite, the docs build, the notebooks, the default library on the adaptive law, which is still running, and any code of the change itself, which does not exist yet. The coverages of the learned rule were checked against the file and not repeated for all 664 seeds. The verified claims of the first review were not repeated.

## Remediation in rev 3

| # | finding | answer |
| --- | --- | --- |
| 1 | a sentence about the marginal bound | `:519` stays, `:579` changes for the tilt only, and the closing search leaves other tools alone |
| 2 | the reference curve of the learned-rule probe | `rule_probe.py` reads each row's own-fold rule. Rerun with 1,160 draws; the first 664 give the same coverages as before. Ends in by .22 and .23 SE, estimate -.01, coverage .923 and .930 (874 fits with limits) |
| 3 | the note on a bound | Note and clauses reworded; the cause now names its model |
| 4 | `check_scope_containment` | The field stays out of `axes` |
| 5 | three theory sentences | Corrected in sections 1 and 2 |
| 6 | the default library | "no more than a linear model" in sections 7 and 9 |
| 7 | two numbers | Corrected. The line on a run in progress is gone: that run was stopped without a result |
| 8 | two tests | Both named in section 4 |
