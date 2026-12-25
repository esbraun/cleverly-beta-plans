# X345 plan review

**Verdict: amend then implement.** The defect is real and the rule is right for the routes it reaches. One shipped route with 0 coverage is missing from the plan, a second is left to a later row, and several code lines would not do what the plan says.

Plan read: rev 1, plans commit `186ab03992c0f7c7c0107552fbd7574cc3a3a4b4`. Code: cleverly-tmle `467d1647`, X337 `6d0e6ed6`, X336 `2ad10a22`, and the prototype [prototype.patch](probes/prototype.patch) on a local merge of the two.

| severity | count |
| --- | --- |
| blocker | 1 |
| major | 8 |
| minor | 7 |
| nit | 1 |

Every run used `OMP_NUM_THREADS=1 PYTHONPATH=src X345=1 python <script>`. The scripts and their `.out` files are in [probes/review1/](probes/review1/).

## Verified claims

| claim | verdict |
| --- | --- |
| The check runs for a yes/no outcome only (`tmle.py:11219`). `att` and `atc` record no reads (`builtin.py:1029`) | holds |
| `att[a]` and `atc[a]` read `a` and the reference, with any number of arms | holds. `_conditional` builds one contrast per arm from `att_estimate` and `atc_estimate` |
| A static mediation block `(a, a')` reads arm `a` only, with or without a confounder | holds. `_mediation_targeting.py:677-688`: the outcome and Z terms carry `treatment == treated`; arm `a'` enters through the pseudo-outcome |
| The natural incremental block has the curve `Y - psi` | **false with a confounder** (finding 3) |
| ATMLE: both arms, over the trial rows | acceptable. It can withhold when the selected bias model is empty and the external rows vary, which is on the safe side |
| A direct effect misses an arm that is constant only at the fixed level | holds. `_estimates_for` passes `data.observed`; `targeted_rows` (`direct_effect.py:365`) gives the right mask |
| `constant_nodes` flags only 0 and 1 at the last node | holds. An `LTMLE` and an `SDR` with a constant 5 show an interval with SE 0 (`c.py`) |
| Zero-weight rows at a longitudinal last node | no finding. A zero-weight follower with another value did not remove the status (`b.py`) |
| `BOUNDARY_NODE_OUT_OF_REACH` keeps a continuous outcome from the supplement | holds |
| A jackknife or replicate refit with a constant arm counts as failed | holds through `refit_withheld` (`cluster_jackknife.py`, `replicate.py:1036`) |
| The ordinary bootstrap does the same | **false** (finding 12) |
| `score_verdict_support` skips the score condition of the whole fit | holds |
| "None of 191" | holds (`inference.md:302`, `roadmap.md:2783`) |
| Linear-remainder verdict: not affected | holds. No reduced regression on an estimated index is added |
| X337 refuses a mediation fit whose constant arm is at an end of the range | holds for the default `submodel_alpha` only (finding 13) |
| No registered study moves | **not supported yet** (finding 7) |

`BlipProjection` is a route the plan does not name. It already withholds: 32 of 32 constant-arm draws of a cost read `few_deciding_units_plugin` (`bl.py`). Name it in the scope with that answer.

## Blocker

### 1. `targeting_curve()` is missing, and covers 0 of 45 with the label `supported`

`IdentifiedEffect.targeting_curve()` (`study.py:7758` in the worktree) and `curve.diagnostics.targeting_curve()` (`_curve_assessment.py:988`) both end in `targeting_fit` (`targeting_curves.py:1334`). It builds gains, group effects, AUTOC and Qini, with intervals, a band and p-values, from both arms' outcomes. It uses its own half-sample bootstrap and its own table, so no `ParameterEstimate`, no status and no line of section 3 reaches it. The file has no check for a constant arm.

`cov.py 0 70`: the law of the plan's `other.py`, n = 600, true effect 3. 45 of 70 draws have a constant arm 0.

| quantity | coverage | rows labelled `supported` |
| --- | --- | --- |
| gain at q = .5 and 1 | .000, .000 | 45 of 45 each |
| group effects 3, 4 and 5 of 5 | .022, .000, .000 | 45 of 45 each |
| AUTOC, Qini | .933, .956 | 45 of 45 each |

The script also printed TOC(1), which is 0 by definition, and TOC(.5) at .933. AUTOC and Qini cover here only because the true effect does not vary with the score. A yes/no outcome with an empty arm shows intervals too (`a.py`: last group effect .402, 95% interval .324 to .480, `supported`).

**Fix.** Add the route to sections 1, 2.2, 3, 4, 6 and 7. When either arm holds one scored value, every row loses its standard error, interval, band and p-value, and its reason says why. A paired difference of two scores does too. Decide the group effects by the rows of the group: an arm that is constant inside one group has the same defect there. State how a half-sample whose arm is constant is counted. Test a cost and a yes/no outcome, both entry points, and the plot. The mutation is to remove the check.

## Major

### 2. A longitudinal regimen that mixes levels is left out, with 0 coverage

Section 1 and question 2 leave it to a new row. It is the same defect. `ip.py`: one node, n = 600, `IPSI` with odds factors 2 and .25, draws in which one level's outcome is constant.

| outcome | draws | `up` covered | `down` covered |
| --- | --- | --- | --- |
| cost | 51 | 2 | 0 |
| yes/no | 23 | 21 | 15 |

All intervals are shown. The project rule is that a defect is fixed in the row that finds it (`guide/science.md`).

T14 also claims to cover `IPSI`: "the regimen with one outcome value". An IPSI regimen trains its last node on every level, so that happens only when the whole outcome is constant. The test would pass and say nothing.

**Fix.** At the last node, take the rows whose clever weight is nonzero, split them by the received level, and flag the node when one level holds one value. A static regimen reads one level, so this contains line 12. For an `LTMLE` of a yes/no outcome inside the supplement's reach, withhold the mixed case rather than build a supplement per level. A continuous dose has no levels: say so. Add `IPSI`, a stochastic regimen and a shifted categorical treatment to T14, with "read only the pooled rows" as the mutation.

### 3. The natural incremental mediation block reads both arms when there is a confounder

Table 2.2 says that its curve is `Y - psi` and that it reads no arm. In `_mediation_targeting.py:1286-1305` the outcome residual carries `ratio = q_obs / r_level`, which is 1 only without a confounder. `cust.py`, arm 0 constant at 5:

```
conf None natural psi 4.9574 mean Y 4.9574 max|IC-(Y-psi)| 3.55e-15 influence_curve
conf Z    natural psi 4.9556 mean Y 4.9574 max|IC-(Y-psi)| 5.35     influence_curve
```

**Fix.** The natural block reads none without a confounder and both arms with one. Split the T11 case the same way. The mutation is "natural always reads none".

### 4. Line 8 loses the status of every stratum of `AdaptiveIPTW`

The plan puts the check in `_targets`, "per stratum". `_assemble` (`iptw.py:2013`) then rebuilds each stratum estimate with `make_estimate` and passes no `inference=`, so the status is dropped. `strat.py` stamps every estimate inside `_targets`, by a patch:

```
'ate': 'constant_arm_cell_plugin', 'ate[V=0]': 'influence_curve', 'ate[V=1]': 'influence_curve', ...
```

T10 has arms and regimes but no strata, so it would pass.

**Fix.** Pass `inference=estimate.inference` in the rebuild. Add a stratum case to T10, with that argument dropped as the mutation.

### 5. The label rule of 2.4 cannot be read from `score_check()`

The rule speaks of the column of an equation. `score_check()` has no column rows. It has one `fluctuation` row per target group, holding the largest score over the columns (`validation/score.py`, `score_norm`), and separate rows for the mechanism, the reduced equation, the corrections, the sampling tilt and each estimate.

- **It can be built** from `result.repeats[r].fluctuations[group]`, which holds `names` and one `score` per column. Under a declared rule the bars are in `thresholds`. A pooled fold-targeted fit can hold no per-column bars.
- **The map from estimate to column is missing.** `_column_weights` knows arm means, `att` and `atc`, and returns `None` for regimes, tilts, policies and working models. `TargetContext.reads` is not kept on the result.
- **The usual failing row is not a column at all.** In `lab.py` every constant-arm fit solves its group row. The one row that fails is the constant arm's own estimate row, for example `('ey0', 'influence curve', 8.3e-13, 1.4e-18)`, because its standard error is near 0. The plan has no rule for it. Under "if the check cannot tell the columns apart, the condition applies", `ey1` of a yes/no outcome would lose the `supported` that it has today.
- `score_reason` prints the largest ratio over the failed rows, so a kept equation would be reported with the constant arm's number.
- T16 stubs the score check. A stub of the check alone does not reach code that reads the fluctuation, so the test can pass without testing the rule.

**Fix.** Write the rule per kind of row. An estimate row is left out when that estimate is withheld with the constant-arm status. A `fluctuation` row is judged again by column. A `(mechanism)` row never reads an outcome, so it always counts. `(reduced)` and correction rows go by arm. Keep the reads on the result, or state which groups cannot be split, and what label a yes/no fit of such a group gets before and after. Build the sentence from the equations that are kept. In T16 set the score vector of a real fit. Add an unstubbed control: a yes/no fit with a constant arm keeps `ey1` `supported`. Add the marginal mean over strata, which reads the column of a constant stratum and is itself shown.

### 6. Line 13 and T14 are wrong for the parametric g-formula

Its `_constant_nodes` reads whether the whole outcome model held one class (`gformula.py:2606`), not the followers of a regimen. The model pools every history. `g.py`, n = 1,500, "never" followers constant:

```
yesno 0.0 followers of never constant: ey_regimen[never] influence_curve .042 (SE .0048)
cost  5.0 followers of never constant: ey_regimen[never] influence_curve 5.052 (SE .0343)
cost  5.0 every row constant:          ey_regimen[never] influence_curve 5.0 (SE 0.0)
```

The same condition at any value repairs only the last line. T14 asks that the constant regimen be withheld and the other shown, which this condition cannot do. The plan also leaves pooled working models out of scope, so it contradicts itself.

**Fix.** For the g-formula, flag the node when the whole outcome model's rows hold one value, at any value. Test that alone. State the pooled case as a limit and give it to X343, or withhold by followers and say why. The IPW and g-computation baselines are different: they read followers. Fit them in T14 with learners that show an interval, because with the learners of `c.py` they already read `adaptive_baseline_plugin`, which hides the check.

### 7. "No registered study moves" is a heading without its evidence

Section 5 says that the rule touches a gated interval only when an arm of a **non-binary** outcome is constant. That is not so. The plan also changes yes/no outcomes:

- direct effects at a fixed level (item 3; `canonical_cde_tmle`, `cde_tmle_properties`);
- `AdaptiveIPTW` with a declared mechanism (`canonical_adaptive_iptw` gates calibration on a known mechanism with a binary law);
- yes/no mediation, ATMLE, `targeting-curves` (finding 1) and mixed regimens (finding 2);
- labels, through section 2.4.

It also changes a cell of a saturated working model, and a refit in which an arm turns constant although the full sample varies.

**Fix.** Call the claim open until the list exists. List studies by route, for both kinds of outcome, with the scored rows of that route: strata, the fixed level, arm-by-modifier cells and refits. Count withheld draws and changed labels. Make the list a gate before the code is final, not only an item for the implementation review. The wording "a gated verdict changes" matches the rerun rule. "No new study" is right: the row shows no new interval, and an exact test covers a withholding rule.

### 8. A registered custom target on a cost keeps its interval

`register(Target(...))` is public. A target that records no reads "is taken to read every code" (`targets/base.py:580`). On a cost it has no `bounds`, so the guard at `tmle.py:11255` skips it. Line 2 of the plan says "else every code" but does not say that the guard goes. `ev.py`, a hand-written difference of the two means:

```
cost  {'ate': 'constant_arm_cell_plugin', 'mydiff': 'influence_curve'}
yesno {'ate': 'constant_arm_cell_plugin', 'mydiff': 'separated_score_plugin'}
```

**Fix.** Remove the guard: check every estimate, and let a target that records nothing read every code. The record `ey_obs` has empty reads, so it stays shown. Add a custom target to T1 or T3.

### 9. Section 6 leaves operations without an answer

The table has four lines. It gives no answer for `refute()`, `validate()` and `assess()`, `truncation_curve()`, the missingness tilt, `effect_curve()` with its band and `heterogeneity_test()`, the learner assessments, the ATMLE refits, and the targeting-curve plot. Some are safe for a clear reason: the tilt copies `reported.inference` (`_tilt_targeting.py:756`), and `marginal.py:597` already checks an unreported estimate for every outcome. The plan should say so for each.

**Fix.** One line per operation: refused, withheld by inheritance, or unchanged, and the test that shows it. For a refutation, say what is reported when the original estimate, or a placebo refit, is withheld.

## Minor

10. **A listed mutation survives its test.** T1 lists "drop `outcome_arms`". Once finding 8 is fixed, a two-arm `att` without the record reads every code, which is both arms, and is still withheld. Only T3 fails. Move the mutation to T3.
11. **T18 has no mutation,** and it covers five operations and a save. Give one per operation, or parametrize over the consumers with the status removed.
12. **The ordinary bootstrap does not count a constant refit as failed.** Section 2a says it does. `ev.py`, one varying row in arm 0, 30 replicates: `failed 0`, although about 37% of the draws lose that row. `bootstrap.py` reads no status. Correct the sentence, or add the rule and a case to T9.
13. **The mediation refusal depends on `submodel_alpha`.** The root check runs only for `"auto"` (`_mediation_targeting.py:601`). With .9995 a yes/no fit with an empty arm 0 shows every interval (`m.py`: `ey_med[a=0,m=0]` 0.0, SE 0.0, `influence_curve`; `nte` .440, SE .019). A cost at 0 does the same (`m2.py`). T11 tests only a constant inside the range. Add the end of the range with a set alpha.
14. **Rounding.** The plan says that a tolerance needs a scale that a constant arm does not give. The value itself gives one: spread of at most a few units of machine precision times the largest absolute outcome. `ev.py`, arm 0 holding `.1 + .2` and `.3`: `ey0` and `ate` read `supported`. Sums of prices produce this. A tolerance of that size leaves T2 (1e-9 of the range) unchanged. Use it, or give a better reason.
15. **Docs.** The list misses `sequential-baselines.md:110`, `parametric-gformula.md:204-211`, `hard-stop-review.md:130`, `validation-methods.md:3856`, `user-guide/capabilities.md:179`, and the targeting-curve text of `conditional-effects.md`. In `architecture-invariants.md` the row "`score_check()` and the support label" says that a constant arm leaves the label alone, and sits outside the cited lines. The same sentence is at `point-treatment-tmle.md:1133`, which is cited.
16. **Scope list.** Name `BlipProjection` (already withheld) and `LTMLE(msm=)` with one whole regimen constant inside the range. X343's probe covers a small group, not a whole regimen. I did not run the second.

## Nit

17. `tmle:1436` is inside `_fit_defaults`. `score_verdict_support` starts a few lines later. X337's line is right.

## Checks with no finding

- **Sources.** Each locator opened says what the plan says.
- **Nuisances.** All four points hold. No learner is added, tracked or certified. The status reads outcomes only.
- **Whole fit or part.** Withholding by block is right. The indirect effect that reads the varying arm must stay shown.

## Section 2a, inputs tried

| input | result |
| --- | --- |
| an arm with one row; an arm constant within one fold | right as planned |
| rounding | missed (finding 14) |
| a mixed regimen; a custom target; a targeting curve | missed (findings 2, 8, 1) |
| natural block with a confounder | missed (finding 3) |
| an arm constant in one stratum | the stratum is withheld and the marginal shown, as for a yes/no outcome. F41 records the limit |
| an arm with a known constant cost | withheld. The advice in 2.3 is right for `ate`. It should also say that the constant must be known by design, not read from the data |

## Open questions

| question | answer |
| --- | --- |
| 1. Declare an outcome as fixed by design? | Agree: not in this row. The advice text is enough |
| 2. Leave mixed regimens to a later row? | No. Fix them here (finding 2) |
| 3. Read an earlier node's constant prediction? | Agree: no. The regression of a carried prediction can be constant without a defect, and T15 guards it |

## Remediation, plan rev 2

Every finding is adopted. Two parts of a suggested fix are not, and the reason is given.

| finding | answer | section of the plan |
| --- | --- | --- |
| 1 | adopted. `targeting_curve()` is in scope for both kinds of outcome. Each row is judged by the rows its quantity averages: the sample, the top fraction or the group. The half-samples keep the scores fixed, so a constant arm in one is an ordinary draw | 1, 2.2, 3 (line 16), 4 (T20), 5, 6, 7 |
| 2 | adopted: fixed here, by received level among rows with a nonzero clever covariate. **Part rejected:** withholding a yes/no `LTMLE` in reach of the supplement. The shipped supplement already takes a cell with its own rows, and the hazard fits already build cells per level, so `boundary_loadings` needs no change. It keeps an interval that covered 132 of 132 in a probe. It reads `experimental`, because no registered study measures it. `IPSI`, `SDR` and every cost are withheld | 2.2a, 2.3, 3 (lines 12, 15), 4 (T14a) |
| 3 | adopted | 2.2, T11 |
| 4 | adopted | 3 (line 8), T10 |
| 5 | adopted. The rule is written per kind of row. **Part not taken:** keeping the reads on the result. Groups with one column per arm are split by the arms that are constant over all scored rows; any other group counts whole unless all its estimates are withheld. The plan states what label such a yes/no fit gets | 2.4, 3 (line 6), T16 |
| 6 | adopted. The pooled g-formula case goes to X343 | 1, 3 (lines 13, 14), T14 |
| 7 | adopted. The claim is open, the list is by route, and it comes first in the order of work | 5, 8 |
| 8 | adopted. The guard goes | 2.2, 3 (line 2), T1 |
| 9 | adopted. One line per operation with its test. `truncation_curve()` and `refute()` were run on the prototype | 6, T8, T18 |
| 10 | adopted | T1, T3 |
| 11 | adopted. One case and one mutation per consumer | T18 |
| 12 | adopted: the sentence is corrected. A bootstrap refit with a constant arm is a valid draw, because the bootstrap reads its estimate and not its status | 2a, T9 |
| 13 | adopted | 1, T11 |
| 14 | adopted: a tolerance of 8 machine precisions times the largest absolute outcome | 2.2, 3 (line 4), T2 |
| 15 | adopted | 7 |
| 16 | adopted. `LTMLE(msm=)` was run: withheld inside the range, refused at its end | 1, [probes](probes/results.md) section 7 |
| 17 | adopted | 2.4, 3 |

The advice of 2.3 now says that the constant must be known by design. Open question 2 is replaced by whether to register a study of the supplement per level.
