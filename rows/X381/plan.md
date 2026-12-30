# X381 plan: the calibration of a score in any unit and at any level

Rev 1, 2026-12-30

Code is cited at cleverly-tmle `3e2fe8ff`, and `EC` is `src/cleverly/effect_curves.py`. Probes are in [probes/third](probes/third/README.md), with commands. They ran on a [trial patch](probes/third/prototype.patch) of the whole path, not on copied functions.

## 0. Sources

No external source supplies a premise. The influence curves are those of `docs/technical-reference/conditional-effects.md:389-411`. What was read here: the [scope](scope.md), the [decision](decision.md) with its two corrections, and the two earlier attempts ([findings](findings.md), [second attempt](second-attempt.md)).

## 1. Scope

**The defect.** `assess_score` builds the calibration design $(1, s)$ in the units of the data. A rank rule (`_pooled_targeting.py:62`, $10^{-10}$ relative) and raw normal equations (`EC:2521-2523`, `EC:2089-2101`, `EC:2561`) then lose the contrast of the score. The result is a wrong slope and interval that read `supported`. It needs no exotic unit: a time stamp in nanoseconds with a spread of one hour gives .0032 (SE .0005) where the slope is .1077 (.0553) in the same coding, `supported`.

**What ships**

1. The calibration is solved in a centred and scaled coordinate on both scales, and converted back exactly.
2. On the log-ratio scale the columns of the risk are centred and scaled too, so no unit makes them vanish into the constant.
3. A row of weight 0 no longer takes part in the span.
4. A score that is constant up to rounding is refused, and so is one outside $10^{-30}$ to $10^{30}$.
5. Three sentences of the documentation that promise too much are corrected.

**What is refused**, both as `DataError`, for the score and for `compare=`:

| input | text | today |
| --- | --- | --- |
| values on the rows of positive weight within 16 roundings of each other | `the score 'S' takes one value, up to rounding, so it has no calibration slope` | `LinAlgError` when exactly constant, a `supported` slope of about 0 when nearly |
| a value above 1e30 in size, or a largest deviation from the mean below 1e-30 | `the score 'S' has values or a spread outside 1e-30 to 1e30, where the arithmetic of its interval leaves the range of a double; put it in other units` | wrong up to about 1e150, then `ValueError` or `OverflowError` |

**Out of scope:** working models that refuse a covariate in extreme units ([X388](../X388/scope.md)), and the Jacobian of the log-ratio interval ([X392](../X392/scope.md)). No estimand, option, label rule, stopping rule or tolerance changes.

## 2. Theory

**Coordinates.** Let $\bar s$ and $d$ be the weighted mean and standard deviation of the score over the rows of positive weight, and $z = (s-\bar s)/d$. With $\varphi_s=(1,s)^\top$ and $\varphi_z=(1,z)^\top$, $\varphi_s^\top\beta = \varphi_z^\top b$ for
$$\beta = Tb,\qquad T=\begin{pmatrix}1&-\bar s/d\\0&1/d\end{pmatrix}.$$
The equations $P_n\varphi_z r = 0$ and $P_n\varphi_s r=0$ are the same two equations. If $J_z$ is the Jacobian in $b$, the curve of $\beta$ is $T J_z^{-1}\varphi_z r = J_s^{-1}\varphi_s r$, an identity in the sample. So $\bar s$ and $d$ are not estimated nuisances. They choose coordinates, and no term is added for them. The same $T$ maps the point, the first-order curve, the corrected curve, the score offset, and the coefficient vector that says which rows decide an estimate.

**Difference scale.** The span of $\{1,s_1,s_2\}$ equals that of $\{1,z_1,z_2\}$. The targeted fit, both calibrations and their intervals are therefore equivariant: results in two units agree exactly, up to rounding.

**Log-ratio scale, the risk columns.** The pair of a score's risk is $(\ell_t(s),\ell_r(s))$ with $\ell_t(\theta)=\log(1+e^{-\theta})$ and $\ell_r(\theta)=\log(1+e^{\theta})$. The span already holds the arm constants $(1,0)$ and $(0,1)$. So
$$\Big(\frac{\ell_t(s)-\ell_t(\bar s)}{d},\ \frac{\ell_r(s)-\ell_r(\bar s)}{d}\Big)$$
gives the same span, at every unit and for every sample. For a score $us$ it tends to $(-z,z)/2$ as $u\to0$, and to the centred and scaled $((-s)_+,(s)_+)$ as $u\to\infty$. The raw pair tends to $(\log2,\log2)$, which is an arm constant, and at a large level to $(0,1)\cdot$ constant. That is why it lost a direction. The difference of two softplus values is computed as $\log\{1+\operatorname{expit}(\bar s)(e^{h}-1)\}$ with $h=s-\bar s$ when $|h|<1$, which keeps its digits.

**What a unit may move on the log-ratio scale.** The fit also targets the risk of the raw score, and $us$ has another risk than $s$. So the span depends on $u$, and the slope can differ between units. With $F(b,m)$ the calibration equation at targeted regressions $m$, the slope has the same limit in every unit whenever either nuisance is right. The gap between two units is
$$-J^{-1}(P_n-P)\{F(b,m_u)-F(b,m_1)\}\;-\;J^{-1}P\,x\sum_a c_a(1-g_a/h_a)(m_{u,a}-m_{1,a})+o_P(n^{-1/2}),$$
with $h$ the fitted treatment probabilities. The first term vanishes against the standard error when the regressions converge. The second needs $h$ to converge as well. Both hold at the product rate, the documented condition of the interval. The [decision](decision.md) has the numbers for each case. The dependence is the one that `compare=` already has, since a second score also widens the span.

**Remainder.** Unchanged: the product of the two nuisance errors. The coordinates and the risk columns are known functions of the fixed score. No regression on an estimated index is involved, so it is not of the linear-remainder form.

## 2a. Early challenge

### 2a.1 Can it work at all?

**Point and interval on the exact law** ([risk_columns.py](probes/third/risk_columns.py)): six cells, known treatment probabilities, deliberately wrong outcome regressions, log-ratio scale, true slope -.6329. "Reported / true" is the spread that the interval reports over the true sampling spread.

| unit | slope today | slope, new | rank with raw risk columns | reported / true | rank with centred ones | reported / true |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | -.6329 | -.6329 | 5 | 1.003 | 5 | 1.003 |
| 10 | not run | -.6329 | 5 | 1.027 | 5 | 1.027 |
| 1e12 | 3.5670 | -.6329 | 5 | 1.000 | 5 | 1.000 |
| 1e-6 | not run | -.6329 | 5 | 1.002 | 5 | 1.002 |
| 1e-8 | not run | -.6329 | 4 | .896 | 5 | 1.002 |
| 1e-12 | -.3561 | -.6329 | 4 | .896 | 5 | 1.002 |

The middle columns are the second attempt's form: calibration centred, risk columns raw. They show where its poor coverage at $10^{-12}$ came from. The fit lost a direction, moved to other regressions, and the reported spread fell to .896 of the true one. **This settles the first added point of the decision: the fit should not drop to one column. The centred columns keep the direction at every unit, and no rule or label is needed for small units.**

**Coverage** ([sixcell.py](probes/third/sixcell.py), [coverage3.py](probes/third/coverage3.py)), 4,000 draws each, simulation error .0035. The gap is the root mean square difference from unit 1 over the spread.

| law and nuisances | rows | coverage at 1e-12 | 1 | 10 | 1e12 | gap at 1e-12 | 10 | 1e12 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| second attempt's law, wrong Q, known g | 4,800 | .952 | .952 | .958 | .951 | .0013 | .0480 | .0057 |
| the same | 38,400 | .952 | .953 | .957 | .951 | .0013 | .0464 | .0055 |
| own law, both fitted and right, not saturated | 1,000 | .951 | .951 | .951 | .951 | .0007 | .0036 | .0044 |
| the same | 4,000 | .948 | .948 | .948 | .949 | .0001 | .0017 | .0020 |
| own law, wrong Q, known g | 1,000 | .952 | .951 | .950 | .950 | .0008 | .0108 | .0143 |
| the same | 4,000 | .949 | .949 | .948 | .948 | .0004 | .0077 | .0101 |

The second attempt had .900 and .920 at $10^{-12}$ on the first law. Bias is at most .07 of the spread and equal in all units. With both nuisances right the gap falls faster than the spread. With wrong Q on the first law it stays, as the theory says.

### 2a.2 Which routes reach the code?

[routes3.py](probes/third/routes3.py) runs each route at eight units from $10^{-12}$ to $10^{12}$ and at four levels up to 1.7e18, after a pickle round trip. It compares the slope, its standard error, the line at the score's centre and its error, a contrast of intercept and slope, the offset, the status, the label and both degrees of freedom. "Moves" are in standard errors of the slope.

| route | difference scale, units | log-ratio, units | labels and statuses |
| --- | ---: | ---: | --- |
| independent rows, one binary score | 3e-15 | 1e-14 | equal |
| two scores in reciprocal units, three folds | 4e-15 | .068 | equal |
| weights, some 0 | 2e-15 | 4e-14 | equal |
| 40 clusters, two scores, three folds | 4e-15 | .061 | equal; the degrees of freedom differ by up to .15 of 37 on the log scale |
| replicate weights (JK1) | 4e-15 | 1e-9 | equal |
| missing outcomes | 4e-15 | 1e-14 | equal |
| a constant cell, a cost | 1e-14 | stops at unit 1 too | equal, withheld |
| an empty cell | 1e-14 | stops at unit 1 too | equal, slope withheld |
| few deciding rows with one outcome value | 1e-14 | stops at unit 1 too | equal, slope withheld |

A binary score spans the same space in every unit, so its log-ratio results agree too. A shift of the level moves the difference scale by at most .0014, and only because the shifted numbers themselves are rounded (1 + 1e-12 s). On the log-ratio scale it changes the risk as a unit does, and two scores moved by .034.

- **Repeats, bootstrap, refit variances, declared stopping, target weights:** refused before this code (`study.py:5924-5942`), unchanged.
- **Direct calls** of `score_assessment` take the same path.
- **Targeting curves** read ranks of the score and do not change (first attempt, 22 readings equal). They share `span_basis`, which is not edited.
- **Saved results.** `ScoreAssessment` keeps its fields. `dumps` refuses it, today and after. A pickle of the same version returns the same numbers.

### 2a.3 Which input would break the rule?

- **Ordinary results** ([ordinary3.py](probes/third/ordinary3.py)). 2,288 fits on both versions: 1,600 of 240 rows, 640 of 800 rows and 48 of the registered study, one and two scores, both scales. No supported interval is lost and no label or status changes. The largest move is 3e-11 of a standard error, apart from nine fits that settle only after dropping a direction. They read `experimental`, today and after, and move by at most .015. One fit of 240 rows that stops today now settles that way and reads `experimental`.
- **A form that keeps ordinary results bit for bit** exists only as a switch on the size of the score: today's code inside a band, the new one outside. It is rejected. It would leave two estimators and a jump at the band, to save moves in the eleventh digit.
- **Small samples in other units** ([small_units.py](probes/third/small_units.py)): 300 two-score log-ratio fits, `S` times $u$ and `Z` over $u$, ten settings each. Of 3,000, one fit fails and four lose `supported`, all at 240 rows and at units .01 to 100. Two of the four drop a direction. In the other two only a risk row loses its label, because fewer than 40 rows decide the risk of the rescaled score. It goes the other way as often: four fits that drop a direction at unit 1 keep it in other units. At $10^{-12}$ and $10^{12}$ none fails and none loses its label. The slope moves by .001 to .07 of a standard error in the median and .42 at most.
- **Seed 4 at 240 rows**, which a separate calibration fit lost, keeps its seven intervals.
- **Narrow spread and high level** ([limits3.py](probes/third/limits3.py)): $1+10^{-8}B$, $1+10^{-12}B$, a stamp in nanoseconds with a spread of an hour or of .1 ms, and $1+32$ roundings of $B$ all give the slope of the plain score, .1077 (.0553), within .1%.
- **Rows of weight 0.** The first form of the trial put such rows at the centre. For a binary score that is a third value, it added a direction, and an ordinary weighted log-ratio fit stopped as singular. They now repeat the first weighted value. Today a zero-weight score of .5 or 1e18 stops the fit, although it should have no part. Now both give the result of the other rows.
- **The two limits** ([range.py](probes/third/range.py)): from 1e-29 to 9e29, with rows, clusters and replicate weights, slope and error agree with unit 1 to 1e-9. The bound of 30 comes from the degrees of freedom, which use the eighth power of a score.

### 2a.4 What ends the row?

Any of these stops the build with no change: a supported interval of an ordinary fit is lost; an ordinary difference-scale result moves by more than 1e-6 of its standard error; an ordinary log-ratio fit on the full span does; or a gated verdict of `score_assessment` moves in the probe of section 5.

## 3. Code

1. **`EC`, new `_Axis` and `_axis(name, score, weights)`**, beside `_difference_columns` (`EC:2051`). It holds the raw score, $z$, $\bar s$, $d$ and $T$. It subtracts the first weighted value before it takes the mean, so a level far above the spread costs no digit, and divides by the largest deviation before it squares. It makes the two refusals of section 1. Rows of weight 0 take the first weighted value, in the raw score and in $z$. The refusal of a score with a missing or infinite value (`EC:2491`) and of two equal scores (`EC:2492`) come first, unchanged.
2. **`_log_ratio_numerators` (`EC:2056`)** takes axes, uses $z$ in the calibration columns and the centred, scaled pair for the risk, with one helper `_softplus_change(centre, step)`.
3. **`_target_scores` (`EC:2129`) and `_alternate_log_ratio` (`EC:2177`)** take axes. The designs of the stopping rule (`EC:2212`) and the projections read $z$. Its value is that of the fitted line and does not change. Every tolerance stays.
4. **`score_assessment` (`EC:2421`)** builds the axes before `EC:2497` and uses $\varphi_z$ at `EC:2520` and `EC:2559`. The two calls of `_score_block` (`EC:2527`, `EC:2565`) get $Tb$ and the curve times $T^\top$. The risk rows, their loadings and the paired row read the raw score and do not change.
5. **The corrected record (`EC:2595`).** `Corrected` (`inference/_projection_leverage.py:1249`) gets a method that maps its coefficients: it returns the record with `curve @ R.T`, and `coefficient` then gives the row of $R$ in place of the unit vector (`:1297`). `keeping` (`:1263`) carries the map. $R$ is the identity for the risks and $T$ for each calibration. `design` stays as it is, so all rules on deciding rows read the same record.
6. **`_SilentScores.calibration` (`EC:3026`)** builds its design from the raw score. In $z$ the intercept would read both cells of a binary score, and lose its interval when only the other cell is constant. X345 deletes the two lines just above; keep its deletion.
7. **`_one_step_estimates` (`EC:2309`)**, the study's auxiliary, solves in $z$ and maps back.

`_pooled_targeting.py`, the support tables and `_SilentScores.risk` are not edited. The trial patch has a switch `RISK` for the older risk columns and local aliases; neither goes into the change.

## 4. Tests

[test_score_units.py](probes/third/test_score_units.py) is a draft of T1 to T6. All 24 cases pass on the trial, and each mutant below fails at least one ([mutants.sh](probes/third/mutants.sh)). The build moves them into `tests/unit/test_score_assessment_tmle.py` and `test_score_silent_cells.py`.

| test | asks for | fails when |
| --- | --- | --- |
| T1 | the exact six-cell law with wrong outcome regressions: intercept and slope at six units from 1e-12 to 1e12, both scales | the spread, the centre or the intercept's row of $T$ is left out |
| T2 | difference scale, three values, rows and clusters: slope, error, curve, degrees of freedom, label, line at the centre, deciding vector, at six units, two levels and a nanosecond stamp | the corrected curve or the deciding vector is not mapped, or the anchor is dropped |
| T3 | log-ratio, exact law: rank 5 and one standard error, within .1%, at 1e-12, 1e-9, 1e-6 and 1e-2 | the risk columns are raw, or the softplus difference is taken by subtraction |
| T4 | rows of weight 0 with a score of .5 or 1e18 change nothing, both scales | such rows are put at the centre |
| T5 | the two refusals and their edges | either check is missing |
| T6 | two scores in reciprocal units | the two maps are swapped |
| T7 | `test_the_unit_of_a_score_moves_no_label_of_its_calibration` (`test_score_silent_cells.py:260`) made strict: equal statuses at every unit | today's code, at 5e-11 and 1e10 |
| T8 | the substitution equals the one-step at the targeted fit (existing T8), also at 1e-10 and 1e10 | item 7 is left out |
| T9 | ordinary results: the first committed draw of each group of `score_assessment` gives its committed estimates to 1e-9 of a standard error | anything moves an ordinary fit |

`test_a_constant_cell_of_a_binary_score` already fails when item 6 reads $z$ (tried). Eight existing tests hand raw arrays to `_target_scores` or `_alternate_log_ratio` and are adapted to pass axes: seven in `test_score_assessment_tmle.py` (T7 mutation c, T8 and T9 there) and `test_the_score_loop_stops_on_the_calibrated_scores` in `test_projection_fold_rank.py`. The seven pass unchanged when the trial converts the arrays itself, with the other 141 tests of the two score modules. In the eighth the spy's design has to read $z$. No threshold changes.

## 5. Studies

No study is new, and none reruns. The estimator is the same one in better coordinates, and T1 and T2 pin that.

Replay of the registered draws of `score_assessment` on both versions ([study3.py](probes/third/study3.py)), after today's version was seen to match the committed rows to 2e-13:

| group | draws | full span, largest move in SE | fits that drop a direction | their largest move | coverage changes |
| --- | ---: | ---: | ---: | ---: | ---: |
| `single_crr_4k` | 60 | 3e-13 | 0 | | 0 |
| `paired_crr_4k` | 120 | 4e-13 | 0 | | 0 |
| `paired_crr_dr_4k` | 200 | 5e-10 | 12 | .006 | 1 interval |
| the six difference-scale groups | 8 each | 1e-12 | 0 | | 0 |

| study | class | judgement |
| --- | --- | --- |
| `score_assessment` | stands | Only fits that drop a direction can move: 27 and 49 of 15,200 in the gated coverage groups, and 155 of 2,000 in the bias group. A move of .006 of a standard error in 155 draws shifts a mean by .0005 of its spread, and the bias cells have a margin of .25. If all 49 fits changed coverage, a coverage would move by .003, and the replay shows about one change in 84 intervals. Extend its row in `tests/canonical/recorded-before.md` and its **Recorded before** note |
| `score_assessment_compositions`, `conditional_projection`, `working_model_few_events`, `replicate_thin_projections` | unaffected | difference scale only; moves of 1e-13, by rounding |

Before the pull request the build repeats this replay on its own code: the 200, 120 and 60 draws above and 100 draws of each difference-scale group. Budget: 0.3 CPU-hours.

## 6. Plots and assessment

Nothing is added: no estimator, engine, target, option, result class, support key or label. `ScoreAssessment` has no plot of its own, and its summary and frame print the same fields. The capability sweep and the plot matrix do not change. Refutation, validation and sensitivity operations read no score assessment.

The span record keeps its keys. `rank`, `out_of_span` and `reduced` are now read on the centred and scaled columns.

## 7. Docs

- `docs/technical-reference/conditional-effects.md`
  - "The TMLE" (`:411-427`): the coordinate, the centred risk columns, and that the difference scale is equal in every unit while a log-ratio score in another unit is another score with another risk. An intercept far from the scores is an extrapolation, so its interval is wide.
  - `:446-448`, on `compare=`: the two fits have the same influence curve when both nuisances converge, not always.
  - `:489-490`: with a known mechanism any outcome regression will do for the risks and for the difference scale. The interval of a log-ratio calibration also needs the regressions to converge, because its Jacobian reads them (X392).
  - Refusals (`:1046`): the two rows of section 1.
- The docstrings of `score_assessment` (`EC:2449-2450`, "Raises") and of `assess_score` in `study.py` ("Raises").
- `docs/technical-reference/method-evidence/score-assessment.md`: the **Recorded before** note.
- No roadmap entry exists for this row.

Then `python -m tests.docs_impact --worktree` and `nox -s docs`.

## 8. Order of work

1. After X345 has merged, which edits `_SilentScores`. X334 does not touch these files.
2. The code of section 3 with T1 to T9, then the replay of section 5 and the comparison of 2a.3 on the final code.
3. The docs, the ledger row, the independent review of the finished change, the pull request.

## 9. Open questions

None that holds the build. Two choices a reviewer may attack:

- **16 roundings as the limit of a constant score.** Below it each value may be off by a sixteenth of the whole spread or more. The limit protects against noise from a computation that should give one value. A larger noise passes and gets an honest, very wide interval in units of 1.
- **No label for extreme units on the log-ratio scale.** The study measured scores of ordinary size. The simulations of 2a.1 give .948 to .958 at every unit, so no reason for a label was found.
