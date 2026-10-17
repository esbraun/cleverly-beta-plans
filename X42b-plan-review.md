# Review of the X42b plan (sequential pricing tutorial, rev 1)

Reviewer: Opus, 2026-10-16. Base: cleverly-tmle main c1b2ce12. This is a review only. Neither repo
was edited. Probe scripts and logs are in the session scratchpad
`/tmp/claude-0/-home-claude/b19c6515-2433-5bb0-b6ba-b1a6fccade7c/scratchpad/x42b/`:
`qmc_truth.py`, `decomp.py`, `drop_probe.py`, `drop_1000.log`, `curve.py`, `ident.py`,
`sweep_drop.py`, `sweep_drop200.csv` and `summ.py`.

**Assumption.** D1 resolves to DROP. The page uses complete data (`censoring=False`). The renewal
fit stands on G39.ltmle.tau3 and the revenue fit on G39.ltmle.tau3_revenue.

**Verdict.** The lesson, the law, the exact truths and most of the design are sound. The plan needs
revision before implementation. Six findings block: B1 to B6. Every prototype number in sections
4 to 7 comes from the censored law, so all of them must be re-derived (B4).

## Summary of findings

| id | grade | finding | fix in one line |
| --- | --- | --- | --- |
| B1 | blocking | the reader's question describes a cap and a floor, but the plans hold the engine's price | reword the question, 4.2 and the reading to "raise by 12% where the raised price stays in the band, otherwise keep the engine's price" |
| B2 | blocking | the failure mode names one blocked path. Half of the gap comes from a second path: engine persistence, A_t to A_{t+1} | name both paths, and test the decomposition against exact values |
| B3 | blocking | the DAG and its arrow table omit L_{t-1} to A_t, and they misstate how engagement enters Y | add the arrow, and state the coefficients the law actually has |
| B4 | blocking | under DROP every seed-1000 number, sweep number, callback check and the Step 9 comparison changes | apply the table in section B4 and re-run the probe on complete data |
| B5 | blocking | the method-evidence gaps miss what the registered cells actually measure. The `supported` label reads a configuration key, not this estimand, learner or factor | add the gap sentences in section B5, and explain the label's scope in the Step 8 reading |
| B6 | blocking | the notebook deletion is split from the index and toctree edits, which go to another thread. Alone, either PR fails `nox -s docs -W` and the link test | land the deletion and those edits in one PR, or merge in a fixed order |
| O1 | optional | the "population limits" come from one draw of 400,000 | use the exact values from the decomposition QMC |
| O2 | optional | the saturation gate is ad hoc | gate on the ratio ate[up_25] / ate[up_6] against 25/6 |
| O3 | optional | `docs/api/object-index.rst` is missing from the file table | add the new dataset names there. `test_documentation_api` checks that it agrees with `datasets.md` |
| O4 | optional | the support reading does not name the fitted model or say what it cannot see | name the poly-2 classifier, drop the `share_assigned_1` column, and optionally print the exact-ratio effective n beside it |
| O5 | optional | the plan cites "X22(d)" for ratio truncation, but the roadmap has no X22 | cite X33(d), "ratio trim" (`docs/roadmap.md:673`) |
| O6 | optional | the plan has no `validation-heading` between implementation and validation | add one before Step 11, as `sequential-offers.ipynb` does |
| O7 | optional | the X68 note about cluster-robust longitudinal variance never reaches the roadmap | add one sentence to X68, or record that the owner accepts the loss |
| O8 | optional | price rounding could put a down-scaled price at the floor minus one ulp | state in the generator docstring that prices are not rounded |

## 1. Scientific correctness

### 1.1 The law and its exact truths: correct

I transcribed the plan's law table independently. The script imports nothing from `tests/`. I
integrated it with a different rule: scrambled Sobol QMC over (W, u_A1, u_A2, u_A3), with an exact
sum over the 8 engagement paths, 2^20 points and 8 scrambles (`qmc_truth.py`).

| key | plan (quadrature) | independent QMC (± scramble SE) |
| --- | ---: | ---: |
| E[Y] natural / up / down | 0.730130 / 0.629827 / 0.845040 | 0.730130 / 0.629828 / 0.845040 (≤ 4e-7) |
| E[R] natural / up / down | 5.37654 / 5.06429 / 5.50191 | 5.37654 / 5.06429 / 5.50192 (≤ 7e-6) |
| ate[up] Y / R | -0.100302 / -0.31225 | -0.100302 / -0.31225 |
| ate[down] Y / R | 0.114910 / 0.12537 | 0.114910 / 0.12537 |
| ate[up_6] Y / R | -0.058653 / -0.17009 | -0.058653 / -0.17009 |
| ate[up_25] Y / R | -0.128338 / -0.41303 | -0.128336 (± 1.0e-6) / -0.41303 |

Every truth agrees to the printed digits, within 2 QMC SE. The law table matches
`tests/studies/mtp_pricing_common.py` line by line. Test (c), a fresh Monte Carlo at 4 MC SE, is
adequate. Test (d), the mutation controls, is a good addition.

### 1.2 The "one regression holding engagement fixed": a different estimand, but the mechanism is incomplete (B2)

The plan is right on two points. The logistic model on W1, L1 to L3 and A1 to A3 is correctly
specified, because the true logit is linear in exactly those columns. Its g-computation targets a
different estimand. I checked which one. The QMC in `decomp.py` integrates the law with the plan's
prices, but it draws both engagement *and the engine's later natural prices* from the natural law.
That integral equals the adjust regression's limit.

| quantity, `price_up` (`price_down`) | value |
| --- | ---: |
| truth: engagement and engine respond to the assigned prices | -0.1003 (0.1149) |
| engagement held natural, engine carries the assigned gap | -0.0906 (0.1050) |
| engagement responds, engine natural | -0.0900 (0.1081) |
| both held natural = the adjust regression's estimand | **-0.0804 (0.0973)** |
| adjust regression, n = 400,000, complete data (`p4.py`) | -0.0804 (0.0973) |

So the regression holds two things fixed. It holds engagement at its natural values, which blocks
A_t → L_{t+1} → Y. It also holds the engine's later natural prices at their observed values, which
blocks A_t → A_{t+1}: under the plan, the engine carries 0.3 of the raised gap into the next natural
price, and the plan scales that price again. Each path supplies about half of the 0.020 gap. The
plan names only the first path (section 3 "Reading", section 4.1, `failure-mode`).

**Fix.**

- Describe the estimand as follows. It is the mean renewal under the plan's prices with engagement
  and the engine's next natural prices held at the values they took under the engine's own prices.
  This is the part of the effect that passes through neither path, a natural-direct-effect type of
  quantity.
- Name both paths before the code.
- In the lesson sentence, say "a price changes later engagement and the engine's later prices".
- Add the decomposition rows to `pricing_truth` or to the test of section 6 as exact values. Gate
  each path's share of the gap at no less than 0.005, so that a retune cannot remove either path.

### 1.3 The regression without engagement: correctly confounded through L_t

L_t raises the centre of the price band (c_t = 6 + 2 L_t). It also raises renewal: the logit's
coefficient on L_3 is 0.9 + 0.45 × 2 = 1.8. Without L_t, a high price marks an engaged customer, and
the price coefficient moves toward zero. The limit is -0.0205 (0.0273) against -0.1003 (0.1149).
The named mechanism is correct. The regression also inherits both blocked paths of 1.2, but
confounding dominates. Say "an association, confounded by engagement" and keep the mechanism
sentence.

### 1.4 The DAG (B3)

| problem | the law | fix |
| --- | --- | --- |
| no L_{t-1} → A_t arrow | `price_mean` carries 0.3 (A_{t-1} - 6 - 2 L_{t-1}), so L_{t-1} enters the next price mean with -0.6 | add the arrow, with role "the engine reads the last gap from the last centre" |
| L_t → Y "through L_3 and the gaps" | the logit has +1.8 on L_3 (0.9 direct, +0.9 through the gap centre) and +0.2 on each of L_1 and L_2 (through the lag's centre) | state the coefficients. The callback's `_check_graph` must assert the arrows of the law, so the text must match it |
| L_{t-1} → L_t | the effective coefficient is 0.8 + 0.35 × 2 = 1.5, because the gap is centred on L_{t-1} | state it, or say "through the gap" |

Under DROP, also remove C_t, the U → C absent arrow, the MAR row and every `C_t` arrow.

### 1.5 Support and effective n: what the library reports

`result.diagnostics.support().to_frame()` returns `regimen, time, n_followed, share_assigned_1,
max_weight, effective_n, share_truncated, epsilon, converged`. The plan's columns exist. Under DROP,
at seed 1000, the poly-2 classifier and n = 10,000 give these values (`drop_1000.log`):

| plan, node 3 | held share | estimate (truth) | CI width | max weight | effective n of 10,000 |
| --- | ---: | --- | ---: | ---: | ---: |
| `up_6` | 8.6% | -0.0599 (-0.0587) | 0.0130 | 5.7 | 6577 |
| `price_up` | 19.2% | -0.1026 (-0.1003) | 0.0253 | 13.7 | 3517 |
| `up_25` | 45.0% | -0.1223 (-0.1283) | 0.0390 | 19.7 | 1996 |
| `price_down` | 18.8% | 0.1050 (0.1149) | 0.0309 | 31.5 | 1541 |

The monotone relations of the plan hold. The denominator becomes all 10,000 customers, not 8510
followers. `share_assigned_1` prints about 1.0 at a continuous node. It means nothing there, so leave
it out of the printed columns (O4). The `assess()` summary prints "minimum effective-sample-size
ratio 15.4%", which matches `price_down` node 3.

The support reading must name the model the numbers come from: the cumulative ratio of the poly-2
classifier. It must also say what that model cannot see: an error in the ratio. `example-notebooks.md`
requires both. A cheap witness is optional: the package knows the exact node ratio, so the reading
could print the exact-ratio effective n beside the fitted one.

### 1.6 The policies at the band edges: well posed, but the question misdescribes them (B1)

- `price_up` maps a < u/1.12 to 1.12a < u and holds a ≥ u/1.12. `price_down` holds a < l/0.85 and
  maps a ≥ l/0.85 to 0.85a ≥ l.
- Both stay inside [l_t, u_t], read only L_t (recorded before A_t), and are piecewise smooth and
  invertible. The library accepts them.
- A pure 1.12 scale is refused before the fit (`DataError`, 405 rows outside the support at node 1;
  `ident.py`). A fixed $8 path is refused with `CapabilityError` (regimen.py). Both claims of the
  plan are correct.

The plain-language policy is wrong, though. The question says "raised ... by 12% ..., never above
that month's price band" and "a 15% cut, floored at the band". Section 4.2 says "cap a rise at the
band ceiling", and the mechanism says "a larger factor sends more prices to the ceiling". A pricing
lead reads these as min(1.12a, u_t) and max(0.85a, l_t). The registered plans instead *leave the
engine's price unchanged* for the top 19% (bottom 19%) of the band. A capped map would also be a
different, inadmissible policy: it puts a point mass on u_t, and the map is not invertible there
(Assumption 4).

**Fix.**

- Reword the question: "raise each price by 12% where the raised price stays inside that month's
  band, and otherwise keep the engine's price". Word the cut the same way.
- Add one sentence on why the plan does not cap at the ceiling.
- Write "held share" for "ceiling binds", and "leaves more prices at the engine's value" for "sends
  more prices to the ceiling".
- The library's own refusal text says "Cap the policy at the support boundary, for example ... a
  Piece bound". The reading should therefore say what the piece does.

## 2. Fit to the standard

| requirement | status |
| --- | --- |
| lesson first, with a DAG that does work | yes. Correct it as B3 says |
| only instructive comparisons, each with its mechanism | yes. The kept comparisons (failure mode, factor ladder) each teach one point. The dropped table (4.4) is well argued. Fix the mechanism (B2). Under DROP, remove 4.3 and the complete-case row of 4.4 |
| implementation separate from validation | partial. Add a `validation-heading` before Step 11 (O6). The failure mode can stay before it, as on the offers page |
| a method-evidence cell that links the X40 pages and copies no numbers | structure yes. The gaps are incomplete (B5) |
| an interpret cell | yes. Add the meaning of `supported` (B5) and the held-price wording (B1) |
| scope controlled | yes. Under DROP the page is shorter: no migration, no curve, no label paragraph |

### B5. The method-evidence gaps and the meaning of `supported`

Under DROP every fit prints `supported`, including `up_6` and `up_25` (`drop_1000.log`). The reason
reads "Row G39.ltmle.tau3 covers this configuration." The row key reads only the engine, node count,
splitting, outcome scale, ratio route and `missing`. What the registered cells measure is narrower:

| part of the page | what `mtp-pricing` measures |
| --- | --- |
| renewal contrasts, both plans | the primary cells measure the contrasts with the **exact** ratio, a GLM at the last node and least squares earlier. The page's outcome and pseudo-outcome learners match this |
| learned ratio | only `ey_regimen[price_up]`, with the screened `QuadraticLogistic` (piece indicators included) and a correct outcome model. No cell reads a learned ratio for a contrast or for `price_down` |
| revenue | one cell, `ey_regimen[price_up]` on revenue, with the correct `FinalOutcome`. No contrast, no `price_down`, no linear outcome learner |
| 6% and 25% | no cell |

**Fix.**

- Write one gap sentence each for: the learned ratio on contrasts and on `price_down`; the poly-2
  classifier without piece indicators; the revenue contrasts with a linear outcome learner; and the
  6% and 25% factors.
- In the Step 8 reading, say in one sentence that `supported` means a registered row covers this
  configuration (engine, nodes, splitting, outcome scale, ratio route). It does not mean that a
  study measured this learner, plan or factor.
- Keep row ids out of the method-evidence cell. The printed `.support.reason` may be quoted in the
  Step 8 reading.
- Under DROP, the "law of the study" column reads "this page's law" for all three rows, with no
  qualifier.

## 3. The old notebook's lessons

| lesson of `longitudinal-tmle.ipynb` | where it lives after X42b with DROP | lost? |
| --- | --- | --- |
| treatment-confounder feedback; one regression fails in both directions | this page, Step 10 | no. Fix B2 |
| censoring as a design role, under a hypothetical strategy | `sequential-offers.ipynb` (consent) and `longitudinal-survival.ipynb` (disenrollment, death as a competing event) | no |
| death coded as tracked with outcome 0, which is not censoring | `longitudinal-survival.ipynb`, Step 8 | no |
| cumulative support | this page, Steps 11 and 12 | no |
| truncation curve on a longitudinal fit, as a descriptive estimator change | **nowhere.** Under DROP this page's curve truncates 0 of 60000 cells at every bound (`curve.py`). Point-treatment pages still show curves | yes (see below) |
| dynamic rule against a plan, `result.contrast` | `sequential-offers.ipynb` | no |
| covariate-drop benchmark | `sequential-offers.ipynb`, sensitivity step | no |
| protocol extended with `replace` and `changed_fields` | `longitudinal-survival.ipynb` and others | no |
| learned binary treatment and censoring mechanisms at two nodes | `longitudinal-survival.ipynb` (logistic offer and enrollment models) | no |
| cluster-robust longitudinal variance (`cluster=` on `LongitudinalTreatment`) | nowhere. `cross-fitting.ipynb` shows `cluster=` for point-treatment CV-TMLE only | yes. The plan's claim "no other example shows it" is correct for the longitudinal case. The old page rested it on a probe (362 of 400 draws covered) and said that no registered study covers the in-sample clustered fit. Dropping it is defensible. The implementation matrix does not make clustering its own family, so X68's inventory will not catch the loss (O7) |

**The truncation curve.** The roadmap's X42 text requires that the pricing tutorial "covers
positivity and truncation, and labels a truncation curve as a descriptive estimator change". Under
DROP the curve has nothing to bound. Printing a flat curve teaches one point: `g_bounds` does not
touch a continuous ratio. One sentence carries that point, so the step is not worth a cell.

**Fix (part of B4).** Drop the curve. In the support reading, quote `share_truncated` 0.0. State
that `g_bounds` bounds only censoring and categorical factors, and that ratio trimming is X33(d).
Record in the X42 closing edit that the owner accepts this in place of the curve. Without that
record, the acceptance text is unmet.

## 4. Feasibility

### Runtime

Complete data, seed 1000, one core under load (`drop_probe.py`):

| step | seconds |
| --- | ---: |
| renewal fit | 2.6 |
| revenue fit | 1.9 |
| factor-ladder fit | 3.0 |
| assessment | 1.7 |
| whole script | 9.3 |

The 60 s budget holds with a wide margin. `Runtime(random_state=1)` and `random_state=1000` give
identical estimates, so the prototype's runtime seed does not matter. Keep 1000 as the plan says.

### The probe on complete data

I ran 200 draws (seeds 1000 to 1199, n = 10,000) of the plan's learners on complete data
(`sweep_drop.py`, `sweep_drop200.csv`). Each draw takes 4.6 s for the two fits and the naive
regressions, and 200 draws take about 6 minutes on 3 workers. With the factor-ladder fit added,
allow about 7.5 s per draw and 9 minutes.

| estimand | coverage | bias (MC SE) | mean SE / SD |
| --- | ---: | --- | ---: |
| renewal, `price_up` | 186/200 | -0.0002 (0.0005) | 0.959 |
| renewal, `price_down` | 187/200 | 0.0003 (0.0005) | 1.034 |
| revenue, `price_up` | 185/200 | 0.0092 (0.0040) | 0.960 |
| revenue, `price_down` | 191/200 | 0.0080 (0.0038) | 1.023 |

| relation, renewal | `price_up` | `price_down` |
| --- | --- | --- |
| adjust regression further from the truth than LTMLE | 193/200 | 184/200 |
| adjust regression outside the LTMLE interval | 193/200 | **127/200** |
| omit regression outside the LTMLE interval | 200/200 | 200/200 |
| adjust lies between LTMLE and omit | 200/200 | 199/200 |
| node-3 max weight, mean (SD) | 15.1 (2.1) | 32.4 (5.4) |
| node-3 effective n / n | 0.359 | 0.152 |

Readings:

- **Revenue bias.** The revenue bias of about 0.009 (2.3 MC SE) persists without censoring, so the
  linear outcome learner causes it, not migration. R1 must stay, and the revenue reading names it.
  Revenue `price_up` coverage is 0.925, just above the plan's 0.92 trigger.
- **price_down narration.** At seed 1000 the adjust regression for `price_down` (0.0938) lies
  *inside* the LTMLE interval (0.0896, 0.1205). The reading must not say that it lies outside for
  `price_down`. "Outside" holds for `price_up` only, on this draw (-0.0796 against (-0.1152,
  -0.0899)).
- **SparseInfluenceWarning.** It appeared on 55 of 200 draws, but not at seed 1000. R2 stands.
- **Revenue cut interval.** On seed 1000 it spans zero (0.0740, (-0.0316, 0.1796)). It spans zero
  on 60 of 200 draws. Narrate it as "on this draw" (R3).

### Seed rule

"Data seed 1000, the first of the swept range" is a fixed rule declared before the fits. Under DROP
it keeps seed 1000. State in the plan that the rule was not re-chosen after the complete-data
results.

### Every number asserted against its source

The callback table covers printed numbers and `UNPRINTED_DECIMALS` sweep numbers against
`summary.log`. The section-2 gates rest on the n = 400,000 limits, and the plan calls those "fast
test on the exact truths". They are one sample.

**Fix (O1).** Compute the adjust limit as the exact "both natural" integral of `decomp.py`. That
integral is the regression's estimand, and the QMC agrees with the 400k draw to 1e-4. The omit
limit has no closed form, because a misspecified logistic projection has none. Pin it from a large
draw, with its seed, in `summary.log`, and call it an approximation.

### Links and roadmap edits

`git grep -n "longitudinal-tmle.ipynb\|longitudinal_tmle"` outside `reviews/` hits:

| hit | in the plan? |
| --- | --- |
| `docs/examples/index.md:19`, `:77` | yes (hand-off) |
| toctree entry `docs/examples/index.md:117` (`longitudinal-tmle`, no extension, so the grep misses it) | yes (hand-off) |
| `docs/examples/interventions.ipynb:1606` | yes (hand-off) |
| `docs/examples/msm-projections.ipynb:1496` | yes |
| `docs/examples/sequential-offers.ipynb:1378` | yes |
| `docs/references.md:1793` | yes |
| `docs/technical-reference/longitudinal-tmle.md:38` | yes |
| `tests/unit/tutorial_semantics/longitudinal_tmle.py` | yes (`git rm`) |

The grep list is complete. Change the plan's handoff grep to
`git grep -n "longitudinal-tmle\b"` with `technical-reference/longitudinal-tmle.md` filtered out,
so that it also catches the toctree entry. `docs/README.md:18-30` and the recount (eight health,
two retailer, ten tutorials) are correct. `prose-report.md` holds no `examples/longitudinal-tmle`
rows today, so it has none to drop. `RULE_LABEL` and `make_longitudinal` are still used by studies
and the user guide, so keeping them is correct. **Missing:** `docs/api/object-index.rst` needs the
new dataset names (O3).

**B6 (hand-off ordering).** Rows `index.md` 19, 77 and 117 and `interventions.ipynb:1606` go to the
quickstart thread. X42b `git rm`s the notebook. If X42b merges first, the toctree names a missing
document, and the docs build with `-W` and the link test fail. If the quickstart edit merges first,
it links a pricing notebook that does not exist.

**Fix.** Either X42b makes these four edits itself, coordinated with the quickstart owner, or the
plan states the merge order with a stub. The simplest order: X42b adds the notebook and makes all
link edits in one PR, and the quickstart thread rebases on it.

### Hand-offs named

Quickstart (index and interventions) is named, but see B6. X68 is mentioned in section 8, but the
roadmap table does not edit X68 (O7). Nothing hands off a `mtp-pricing` study change, and nothing
needs one.

## B4. What changes in the plan under DROP

| section | change |
| --- | --- |
| 1, lesson table | censoring row: "not on this page; `sequential-offers` and `longitudinal-survival` teach it". Truncation-curve row: "dropped; one sentence in the support reading; owner amends X42 (section 3)" |
| 2, law | delete the `billed_here_t` row, the migration story, "Rate 14.6%" and "censoring is removed under every plan". Each column then equals `mtp_pricing_common.sample(n, seed, 3)` with no qualifier |
| 2, gates | the adjust limit becomes -0.0804 / 0.0973 (exact, O1) and the omit limit -0.0205 / 0.0273. Add the decomposition gate (B2) |
| 3, DAG | drop C_t and its two rows, add the B3 arrows, and drop "MAR migration" from the assumptions |
| 4.1 | seed 1000: LTMLE -0.1026 (SE 0.0065), adjust -0.0796, omit -0.0202. Sweep: see section 4. "Outside the interval on this draw" holds for `price_up` only |
| 4.2 | the table in section 1.5 of this review, with denominator 10,000. Reword per B1 |
| 4.3 | delete. Replace it with one sentence in the support reading (section 3 of this review) |
| 4.4 | delete the complete-case row |
| 5, `data` | shape (10000, 9) after renaming. No NaN pattern, no migrated count |
| 5, `identify` | no `censoring=`. The history is printed as `ident.py` shows |
| 5, `ltmle` / `revenue` | `supported`. The reading explains its scope (B5). No `censoring_learner`. Revenue on seed 1000 is -0.3130 (truth -0.3122) and 0.0740 (truth 0.1254, quadrature), and the cut spans zero |
| 5, `assessment` | score equations, the support report and the nuisance report. No curve |
| 5, `method-evidence` | "this page's law" in each row, and the B5 gaps. Delete the migration gap |
| 6, test (a) | the generator has no `censoring` keyword, or it defaults to off. With no keyword, the R-a1 flag stays simple |
| 6, sweep | complete data. Re-pin every sweep number from the package generator |
| 7, callbacks | labels: `supported`, with the reason naming `G39.ltmle.tau3` / `G39.ltmle.tau3_revenue`. Keep a guard that fails if the label changes, so the reading is revisited. Delete the curve check. Data: shape (10000, 9) |
| 9 | close D1 and D2. R1 stays (revenue bias, linear learner). R2 stays (55/200 draws). R3 stays |

## Blocking findings, in short

1. **B1.** The question says "cap" and "floor", but the plans hold the engine's price. Reword the
   question and the readings.
2. **B2.** The adjust regression holds the engine's later prices fixed as well as engagement. That
   path supplies half the gap (-0.0906 / -0.0900 / -0.0804 decomposition). Name both paths and gate
   them.
3. **B3.** The DAG lacks L_{t-1} → A_t (-0.6) and misstates engagement's coefficients on Y.
4. **B4.** Every number and check in sections 4 to 7 comes from the censored law. Re-derive them
   under DROP. Drop the curve with an owner record against X42's acceptance text. `price_down`
   "outside the interval" is false on seed 1000.
5. **B5.** The method-evidence cell must name what the registered cells do not measure: learned
   ratio on contrasts and `price_down`, revenue contrasts with a linear learner, and the factors.
   The page must explain that `supported` is a configuration key.
6. **B6.** Deleting the notebook and editing the toctree and index links in different threads breaks
   the docs build. Do them in one PR or fix the merge order.
