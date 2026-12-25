# X340 plan review 1

**Verdict: amend then implement.**

Plan read: rev 1 at cleverly-beta-plans `8b62b0ad13397dceb7d9280959aa999e8e41b19b`. Code: cleverly-tmle `36e56a91`. Date: 2026-12-25.

**Counts: 1 blocker, 4 major, 7 minor, 2 nits.**

The ratio is the right quantity and the cut is derived correctly. Replacing the 5% line is safe against the unclipped fit, by an identity the plan does not state and in every probe here. The gaps are in where the ratio is computed (a route that loses its withholding silently, hazard states that no longer exist when the plan reads them), in derived contrasts, which keep the same gap, and in the study, which never gates a fit near the cut.

`$P` is `/home/user/cleverly-tmle/.venv/bin/python` and `$E` is `rows/X340/evidence`. My scripts and draws were scratch under `/tmp/x340-review`. Laws and settings are given with each number.

## Verified plan claims

| claim | result |
| --- | --- |
| Omitted curve, mean | Holds. With $g$ right, $E[I_te_t(1/g_t-1/g_{b,t})]=E[(I_{t-1}/g_{t-1})(1-g_t/g_{b,t})E(e_t\mid H_t,\text{followed})]$. The sign is stated wrongly (finding 6) |
| Omitted curve, variance | Holds for a correct cell mean: $\sigma^2/g$ against the reported $\sigma^2g/g_b^2$, per row of the cell |
| The cut | Holds. Variance only at .95: .93740; at .94: .93458. Bias only: .3287 SE, coverage .93754 |
| Linear-remainder verdict | Right. The term is linear in the outcome error and does not vanish. At a fixed binding bound its size in SEs grows with $n$, so $R\to0$ and the interval goes |
| `LTMLE` and `SDR` curve = filed steps | In sample and with 5 folds the curve rebuilt from `steps` differs by at most 1.8e-15, and `clever` times the filed bounded cumulative is 1 to 1.1e-16. So the one line of `probe.py` is right for `SDR`: only the products that start at visit 1 enter $\varphi_1$ (`sdr.py`, `partial_weights`) |
| Policies, weights, fold average | Right by reading. `clever` holds the numerator, and `_finish_fold_average` uses the factor $nw/(VW_k)$. `probe.py` measured none of the three |
| Learned rules, `RieszLTMLE` | Both end in `_finish_regimen_fit` (`learned.py:1065`, `riesz/longitudinal.py`), so they inherit the field. The plan does not name them |
| Hazard score term linear in `inverse` | Right for the held, path and policy builders and for `node_panel`: `loss_weight` enters `_score_terms` only as a flag. See finding 3 for the recipe |
| Trimmed fits | The formula is right but does not decide a status: a trim that moves a ratio already gives `trimmed_ratio_plugin` (`estimator.py:5735`) |
| `_policy_estimates`, replay, `with_components` | As the plan says |
| `results.md` against `table.txt`, and the plan against `results.md` | Agree in every cell read. `table.txt` is reproduced by `read.py` on the saved draws, once a stray 8-draw test file is left out. One wrong label (finding 9) |
| Feasibility rerun | `exactp.py OUT F tmle 1 .25 4000 2 1 a0=-.15 sh=0` gives draw 0 equal to the saved one in every digit (contrast .2434000190153791) |
| K1 at its study size | `cellp.py OUT D tmle 1 .37 12000 200 77 p=.2 g1=.7`, `always`: covers .960, unclipped .960, withheld .01 by $R$ and .99 by the 5% line |
| Sizing | Exact binomial at 6,000: .945 passes with .9999, .94 with .978, .935 with .655 |

## Answers to the row checks

**a. Is replacing the 5% line safe?** Yes, relative to the unclipped fit. The targeted score is solved at the bound, so $\hat\psi_b+\bar O$ is exactly the one-step estimate at the raw weights with the same residuals. For `SDR` the same holds exactly by construction. So $R\ge.95$ forces the shown centre within .329 of its own SE of that estimate, and its SE to at least .95 of the raw one. A shown interval can miss much more often only where the raw fit misses too. The search found no counterexample:

| where the 5% line fires and $R\ge.95$ | fits | clipped covers | unclipped, same draws |
| --- | --- | --- | --- |
| the plan's pool (`pool.py`) | 788 | .951 | .956 |
| G, sl .1, q .6, bound .15, binary | 43 | .930 | .907 |
| same, bound .16, continuous outcome | 37 | .973 | .973 |
| G, sl .2, q .5, bound .13, continuous | 17 | 1.000 | 1.000 |

All are at 4,000 rows with the outcome model wrong at both visits. With pruned trees and five folds (bound .12, q .4, 80 draws) $R$ withholds every fit, because raw tree weights are noisy. Boosted learners did not finish in the time limit, so they are not measured.

**b. Selection near the cut.** Small against the unclipped fit. From the plan's draws, by the share of fits that the rule shows in a cell:

| share shown | cells | shown fits | clipped covers | unclipped, same draws |
| --- | --- | --- | --- | --- |
| under .10 | 7 | 24 | .833 | .875 |
| .10 to .35 | 11 | 425 | .944 | .946 |
| .35 to .65 | 4 | 264 | .939 | .936 |
| .65 to .95 | 8 | 1,674 | .952 | .953 |

Law D at 16,000 rows is the weak case: the 43 shown fits cover .651 and the unclipped fit covers .651 on the same draws (.917 on the others). So the plan's comparison of .65 with .86 in section 2a is not like with like. The rule there selects draws on which no fit works.

**c. The curve as coded.** Right for the routes that `probe.py` ran. The hazard recipe is not right as written (finding 3), one builder is missing (finding 1), and tuned caps are left out (finding 7).

**d. The X338 claim.** Right for the first trigger, blip retention included. `blip.py:_read_node` builds a curve linear in $\kappa$ and in the cell residuals, and the pre-visit stage divides by the same retention, so the raw curve minus the shown one covers sources 2 and 3. It is not complete for the second trigger (finding 8).

**e. Numbers.** They match. See finding 9 for the label.

**f. `cumulative-bound-rate` "stands".** Right. No probe projects a failed verdict: `law5p.py` on `law5_nv auto` withholds 15 of 15 draws at 8,000 rows, and the plan's 35 of 35 at 32,000. The sentence that the new study takes over the claim is not supported (finding 10).

**Open question.** Accept showing the intervals that the 5% line withholds today. Check (a) supports it. It holds only with findings 1 to 5 fixed.

## Findings

### 1. Blocker. `Separable` fits lose their withholding without a word

`separable.py:1511` builds its own `RegimenFit` through its own `SeparableInputs`, `influence` and walk. It is in neither the code table nor the route table. These fits have the mode of `LTMLE` and take the status today: the fit of `test_separable_effects_law.py` with `g_bounds=(.35, 1.)` reports `truncated_cumulative_plugin` on every `sep` level and contrast. Under the plan the new field stays `None` there, `bound_ratio` returns 1, and every such interval is shown however much is clipped.

The cause is general: `None` means both "nothing was clipped" and "this builder never filed it".

**Remediation.** Add the separable builder to sections 1, 3 and 4, with a direct-sum test and a control. Make the two meanings differ: when the mode is not `"off"`, a scored row is clipped and the field is `None`, raise an `AssertionError`, as `boundary_cells` does. Add a test that walks every `RegimenFit(` constructor that an `LTMLE`, `SDR`, `RieszLTMLE` twin or `SurvivalDRTMLE(guard=())` fit reaches. Name learned rules and the Riesz twin in the route table.

### 2. Major. Derived contrasts, ratios and restricted means are shown under a ratio that their own contrast fails

The plan lists `result.contrast()` as "read the status, unchanged". `contrast`, `ratio` and the restricted means go through `smooth_contrast` and `linear_functional`, which inherit the statuses of their inputs. A baseline covariate that drives both levels cancels in the difference, so both levels can have $R\ge.95$ while the difference does not.

Measured (law D with p .2, g .12, a fair binary covariate with effect 24 on a continuous outcome of SD 1, bound .04, 16,000 rows, 100 draws): median $R$ is .965 for `always`, 1 for `never` and .681 for the contrast. Both levels pass in .88 of the draws. On those draws `result.contrast()` of the two levels covers **.818**, and the unclipped fit .955. Its status is `influence_curve` today and would stay so. The plan would then withhold `ate_regimen[always vs never]` and show the same number through `result.contrast()`, and `ratio()` and any contrast without the reference plan have the same gap.

**Remediation.** Carry the omitted curve on the estimate and combine it by the gradient wherever the influence curve is combined, so a derived estimate reads its own $R$. If that is too much for this row, restrict section 1 and the docs to reported estimates, open a row, and say in the status docs that a derived contrast is not checked. Test: the law above, with a control that drops the derived omitted curve. Add the derived operations to section 6.

### 3. Major. The hazard recipe cannot be followed on the default route

- **State.** The plan computes the omitted curve "once, after the last walk", and files it in `_cell_fits`. The default `targeting="iterative"` is the `per_horizon` algorithm, which solves a separate state for each horizon and deletes it (`hazard.py:4790-4791`). `_cell_fits` receives levels and curves, not states. Reading the last state gives a wrong curve for every earlier horizon.
- **Formula.** "$1/g-1/g_b$" is the excess for the held and path builders only. At `:2307` `inverse` holds the policy ratio, so the excess is the numerator times that difference. In `hazard_backward:715` it is the excess clever weight on sub-node 0 and that weight times `rho` on the later ones.
- **Raw zero.** `_score_block` multiplies by `q` after the sums. With one arm-0 row of raw probability 0 (its excess set to infinity in the `hz.py` fit, held design), the omitted curve is `nan` for both regimens, `always` included, although that row does not follow `always`. Every estimate of the fit then gets $R=0$. Test 8 covers only a clipped follower.

**Remediation.** Compute the omitted terms beside each `influence` call and keep them in `_Report`. Write the excess of each builder in the table. Set the excess to 0 where `q` or the numerator is 0, before the sums. Extend test 3 to `targeting="iterative"` with at least two horizons (control: the last state for all), to the backward pass with two treatment nodes, and to a raw zero on a row that does not follow the plan.

### 4. Major. No gated cell sits near the cut

Every C cell is withheld in all pilot draws and every K cell is meant to be shown in at least .95. So the gates never test the claim "where the ratio is .95 or more, the interval covers as the unclipped fit does" where an estimated $R$ selects among draws. That is the one place where this rule can fail and a fixed rule cannot. Law F at .12 is exactly that cell (withheld .69) and is only reported. The study could pass in full while shown minorities miss.

**Remediation.** Gate one or two borderline cells, for example law F at .12 (contrast) and a biased one from law G or a wrong-model version of law F. Gate on the **shown** draws: at most .015 under the unclipped fit on the same draws, by the paired 99% limit, and the .925 line where the unclipped fit meets it on those draws. It is affordable: at .31 shown, 6,000 draws give about 1,860 pairs, and discordance at $R$ of .95 to .98 is .010 in the plan's draws, so the paired SE is about .0023. Declare the red reading: the rule selects bad draws, and the plan reopens.

### 5. Major. The replaced frames and messages are incomplete, and one test would pin the wrong text

The plan replaces only the frames of `TestClippedShare`. These also read the 5% rule or its sentence:

- `test_longitudinal_repeats.py:1605` asserts "take the 'truncated_cumulative_plugin' status" in the warning whose sentence the plan deletes, and a status from one draw above 5%.
- `test_survival_guard_support.py:242`, `:420` and `:540` fit a clipping bound and expect the status on every estimate.
- `test_riesz_longitudinal.py:178` relies on a clustered panel that "clips more than 5%". If its $R$ is above the cut, the branch stops running and the test still passes.
- `test_longitudinal_bounds.py:597-641` holds statuses of clipped fits beside the T2 frames, so "its tests pass as they are" (test 9) is not established.
- `canonical_parametric_gformula.py` and `parametric_gformula_properties.py:710-729` count withheld `LTMLE` replicates by this status.

**Remediation.** List them in section 4 with the expected status of each under the new rule, assert that the Riesz case still withholds, and put the g-formula study by name in the census.

### 6. Minor. The mean has the opposite sign of the status text

Section 2 says that $E[O]$ is "the term $(1-g/g_b)(Q^*-Q_0)$ of the status text, with its sign". $E(e_t\mid H_t)=Q_0-Q^*$, so $E[O]$ is minus that term, and $\bar O$ estimates minus the bias. $R$ squares it, so no number changes, but the docs would copy the error. **Remediation:** correct the sentence, and state the identity of check (a), $\hat\psi_b+\bar O$ is the one-step estimate at the raw weights, since it is the main argument for the rule.

### 7. Minor. Tuned caps are not decided

On a population-target tuned plan the curve also holds `tuning_term`, whose derivative reads the clever covariate of the visit before (`sequential.py`, `prefix`). At raw weights that prefix changes. The omitted curve leaves the change out, so test 2's "equals the curve rebuilt by hand at the raw weights" is false there. A tuner at the first visit has the prefix 1 and is not affected. **Remediation:** say in section 3 that the tuning term is held at the bound, state it as a limit in the docs, and pin it in test 2.

### 8. Minor. X338 still needs its read rows for the second trigger

T2 asks whether a scored row **that the coefficient reads** admits a probability under .01 (X338 plan, "The rule"). $R$ does not answer that. Without the exact-zero test on the loading, one stratum's small weights would trigger the other stratum's coefficient. So "That replaces its counts of read rows, its loadings" is right for T1 only. **Remediation:** limit the sentence to T1 and tell X338 to keep the read-row flag for T2.

### 9. Minor. "71 configurations" are 71 estimates of 30 configurations

`pool.py` groups by configuration **and** estimate. The draws hold 71 such cells, 30 distinct configurations and 4,660 draws, with up to three correlated intervals each. **Remediation:** correct finding 3 and results section 1. Record the seeds and commands of the cells in `results.md`; they are recorded nowhere.

### 10. Minor. No gated cell of the new study runs under `g_bounds="auto"`

The plan says that the new study "takes over the claim" of the old status gates. Those gates are the near-violation floor and the trigger under `auto`. The new cells all use fixed bounds, and `law5_nv` is only reported. **Remediation:** gate the share withheld on `law5_nv` under `auto` (at least .90, as the old floor), or say that the shipped rule under `auto` has reported evidence only. In the **Recorded before** note, name the `trigger` gates: in the plan's `law5 old 8000` draws, .30 (`never`) and .26 (contrast) are withheld by $R$ at 5% clipped or less, which that module would call unexplained.

### 11. Minor. The docs list misses pages and docstrings

`docs/technical-reference/riesz-tmle.md:422`, `_inference_status.py:1424`, `:2196` and `:2329`, and the `g_bounds` docstring at `estimator.py:12256`. `blip-projections.md:404` and the `msm=` sentence are correctly left to X338. **Remediation:** add them.

### 12. Minor. A user cannot read $R$ on a result

$R$ appears only in the fit's warning. A loaded result, a replay (which does not warn) and `assess()` show the status without the number. `assess()` still grades support at 5%, so a fit withheld at 2% clipped reads as clean there and one shown at 61% reads as a warning. **Remediation:** report $R$ per estimate in one existing frame or in the truncation curve, and have the status text name the place.

### 13. Nit. Stale line numbers

`_finish_regimen_fit` is at `sequential.py:5271`, not `:5243`. `_cell_fits` is at `hazard.py:4919`, not `:4899`. `_cell_fit` is at `msm.py:1301`, not `:1286`.

### 14. Nit. "$R=1$ exactly when no scored row is clipped"

The converse fails: clipped rows with zero residuals also give 1, and an upper bound below 1 can give more than 1. Write "$R=1$ when no scored row is clipped".

## Checks with no finding

- **Sources.** No locator is claimed that was not read. The plan says that Tango (1998) is still to be checked by the implementer.
- **Scope.** The ratio uses linearity, the delta method and cluster sums only. Nothing trades quality for study time.
- **Nuisance standard.** The rule reads no learner class or setting, and no study cell certifies a learner.
- **Controls and red-cell reading.** Each C control shows a gap far above its gate, and a reading is declared for each gate. C6 and K3 have no pilot yet, which the plan says.
- **Rerun rule.** The three classes and the census follow `method-benchmarking.md`.

## Remediation, plan rev 2

All 14 findings are adopted.

| finding | section changed | what |
| --- | --- | --- |
| 1 | 1, 3, 4 | separable fits, learned rules and `RieszLTMLE` named; an assertion separates "not clipped" from "not filed"; test 3 walks every constructor |
| 2 | 1, 2, 3, 4, 5, 6 | the omitted curve travels on the estimate, and every derived estimate reads its own ratio; test 11, cell D1 |
| 3 | 3, 4 | the curves sit in `_Report`, one per horizon; the excess of each builder; zeros set before the sums; tests 3 and 8 |
| 4 | 5 | gated cells E1 and E2 on the shown draws |
| 5 | 4 | table of the tests that pin the old rule |
| 6, 14 | 2 | sign corrected, the one-step identity stated, "exactly" dropped |
| 7 | 2, 3, 4, 7 | the tuning term is held at the bound, stated and pinned |
| 8 | 8 | X338 keeps its read-row flag for the second trigger |
| 9 | 0, results 1 and 7 | label corrected, seeds and commands recorded |
| 10 | 5 | cell A1 gates `law5_nv` under `"auto"`; the trigger gates are named in the note |
| 11 | 3, 7 | pages and docstrings added |
| 12 | 1, 3, 6 | `bound_ratio` on every estimate, printed by `summary()`; `assess()` says what its line means |
| 13 | 3 | line numbers |
