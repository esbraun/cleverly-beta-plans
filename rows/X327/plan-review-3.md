# X327 plan review 3 (narrow review of rev 3)

**Verdict: amend, then implement.** The two-part rule works on every law it was built on, and the 10% cut is right. Two statements about it are wrong. The third miss is described as a large-group case with a formula that leaves out its main term. The effect of the rule on weighted binary fits was never measured, and it is large. Both are text, test and table changes. The rule itself can stay. No further plan review is needed if findings 1 and 2 are done as written.

- Plan: rev 3 at plans commit `245cb886210d770858213495b55b10ef0238dd1c`, compared with rev 2 at `3cff4f0167b4e475f846867f4d3bd1bda9b24fae`. Only the changes were reviewed.
- Code: cleverly-tmle `36e56a91`, read only.
- Counts: **0 blockers, 2 majors, 4 minors, 1 nit.**
- Scripts ran in `/tmp/x327/review3` with the plan's `rv.py` (new root, d, share, events) on the path. Their laws are described so that they can be rebuilt. "Shown" and "withheld" use s > .10, e < 1/2 or d < 2.

## Do the fixes of review 2 hold?

| # | holds? | check |
| --- | --- | --- |
| 1 silent rule | **yes on the laws of the finding**, with new seeds too: 292 of 292 constant dose fits withheld in 1,000, no other fit withheld. The list of misses is wrong in one entry | finding 1 |
| 2 the 1% cut | **yes** | no finding |
| 3 one gated target | **yes.** 200 of 200, no mismatch, in `output.txt` | no finding |
| 4, 5 `uncorrected`, probe of 2,000 | **yes** | no finding |
| 6 rounding in `contrast()` | **yes**, with a test | no finding |
| 7 `weighted34` | **yes.** d is 35 at 50 rare rows, so about 24 at 34 | no finding |
| 8 model check | **yes.** The cell is stated as an accepted exception | no finding |
| 9, 10 | **yes** | no finding |

## Majors

### 1. Miss (c) also hits small groups, and its formula leaves out the main term

2.4 says that the miss needs a constant group "that holds many rows", and that the events elsewhere add about K²p / N. So a reader, and the docs, would take a group of 12 as safe. It is not.

For a dose, a row outside the group has the residual design a − mean(a). Its square is about (K/N)² **plus the spread of the low doses**. The plan's term is the first part only. The sum is e ≈ p (K² / N + N · var(low doses)), for high doses near 1. The second part does not depend on K.

| K, low doses, risk elsewhere p | e from the design | K²p / N | with the spread |
| --- | --- | --- | --- |
| 60, 0 to .02, .3 | .591 | .540 | .565 |
| 12, 0 to .1, .3 | **.795** | **.022** | .648 |
| 12, 0 to .1, .2 | .530 | .014 | .432 |
| 12, 0 to .1, .05 (the plan's law) | .133 | .004 | .108 |

The plan's own second dose law, with a base risk of .3 in place of .05 and a risk of .1 at dose 1, then falls through (`python d.py K spread p risk_at_1 no draws`; a.py's law and learners, n = 2,000):

| law | fits | constant | constant and withheld | new coverage on the constant fits | new coverage of all shown fits |
| --- | --- | --- | --- | --- | --- |
| K = 12, others 0 to .1, risk .3 to .1 | 1,000 | 289 | **0** (e from .65 to .93) | **.640** | **.894** |
| K = 60, others 0 to .02, risk .3 to .03 | 500 | 71 | 0 (e from .54 to .73) | .296 | .898 |
| K = 12, others exactly 0, risk .3 to .1 | 300 | 83 | 83, by part 2 | | .995 |

This does not block. The class is named, and the loss is smaller than in the cases the rule catches. A dose that lowers a common risk is a realistic input, though, so the text must describe it correctly.

**Remediation.** Rewrite (c): a constant group of any size, when other rows read the estimate weakly and events are common among them. Give the formula with the spread term, and the coverage of both laws above. Add the K = 12 law to the test that pins the misses, beside K = 60. Make the same correction in 2a answer 3 ("in a large group"). In the docs, say that a continuous dose with few high doses and no event among them can still show an interval that is too short. Do not move the cut: varying fits start at e = .78, so a cut above .93 has no margin.

### 2. Part 1 withholds a quarter to a third of weighted binary fits, and the plan does not say so

Every law behind 2.4's third table is unweighted. Under unequal weights the shares v_i are uneven, so an estimate can have many raw events and e < 1/2. The first line below is the law of the second row of 2.6 (`wlow_K20`: 20 rare treated rows, weights with log SD 1; `python w.py 20 base scale 1 draws`).

| law, target | fits | constant | withheld | today's coverage, withheld | new coverage, shown |
| --- | --- | --- | --- | --- | --- |
| base .1, scale .3, modifier | 638 | 4 | **.368** | .613 | .983 |
| the same, contrast | 638 | 4 | **.404** | .616 | .992 |
| base .1, scale .5, modifier | 366 | 0 | .238 | .644 | .975 |
| base .3, scale 1 (the default law), modifier | 366 | 1 | .175 | .688 | .957 |
| base .3, scale 1, contrast | 366 | 1 | .249 | .703 | .978 |

On the first law, 228 varying fits are withheld by e for the modifier. They hold 1 to 9 rows of the rarer value among the 20, most often 4.

The decision is good: those intervals cover .61 to .70 today and .71 to .90 with the new curve and d. The plan is wrong about it in four places.

- 2.6 lists these laws as "new" .905 and .937 to .964, labelled and shown. Those numbers were measured with the 1% rule of rev 2, which withheld .005 of the first law. They do not describe rev 3.
- 2a answer 3 gives ".905" as the input that breaks the rule. It no longer does.
- 2.4 says that "nothing in the data can show the noise" below 1/2. With four events that is not the reason. The reason is that one or two heavy rows of one value carry most of the variance.
- No test and no study cell has weights and a binary outcome with part 1 active.

**Remediation.** Rerun the weighted binary rows of 2.6 with the two-part rule and replace their numbers, with the withheld rate beside each. State the reason for 1/2 as: the variance rests on less than one half of an average deciding row with another value, and coverage below it is poor (.25 on the randomised group, .61 to .70 here). Name the cost in section 1 and in the docs, because a user with four events will ask. Add a test with one heavy row of one value and several light rows of the other (e < 1/2, withheld) and the same rows with equal weights (shown). Add one weighted binary cell to 5.1, reported and not gated, with the withheld rate and the shown coverage.

## Minors

3. **"On every other fit of the first six laws at least 1.03" is false for a dose law.** `output.txt` prints no minimum for the dose laws. On the plan's 400 seeds the smallest e among varying fits is .817 for `dose02` and 1.055 for `dose` (`python s.py dose02 400`). It is .78 in 1,000 other draws. The reason is an event on a row with a dose near .9. Write .78 and print the minimum in `a.py`. The decision gate of `silent_dose` is not at risk: the constant fits have e of at most .018 in 1,000 draws.

4. **The texts of the two statuses do not fit the new cases.** Section 3 adds only "the silent rows" to `few_deciding_units_plugin`. A fit with e < 1/2 and varying outcomes needs its own words. `sparse_arm_plugin` says that the inverse-propensity weights rest on few effective rows (`_inference_status.py:1756`). The new label goes to dense estimates with d near 1,966, for which that is untrue. Section 3 says only "name the SNMM". Give the 1% to 10% label its own note: part of the variance comes from cells with no variation, so the interval can be slightly short. Let a test read both texts.

5. **The stored record needs the coded outcome.** `events(coefficients)` needs it after `save` and `load`, and section 3 adds it to `_ReferenceDesign`. The route table and the `_kept_columns` row count the flags only. Add the outcome codes to both, and to the save and load test: a `contrast()` that part 1 withholds must stay withheld after loading.

6. **Section 1 does not state the cost on dense effects.** Review 2 asked for it. The withheld rate is still 17% and 35% on the two saturated laws. "Some intervals of rare events disappear" does not tell a user that an average effect in 2,000 rows can lose its interval. Add the two numbers there and in the docs list of section 7.

## Nit

7. 2a answer 1 says that kept fits cover at least .94 except in the cases of 2.6. The shown fits of `silent_continuous` cover .925 (800 draws). Name it as a case of skewed noise.

## Answers to the questions, where a check passed

- **Is e well defined?** Yes. One row among K equal rows gives 1. Rows of weight 0 have no share. The own term enters through Σ. With clusters the row shares add up to the cluster's working variance, because the working model has no correlation between rows. A third outcome value is handled by the minimum over y. A split has its own e and one withheld split withholds the estimate.
- **Continuous outcomes.** No finding. The bound .58 is right: the least value at 1 / Σ v² = 2 is (1 − √.5) · 2 = .586. On `weighted12`, 949 fits, no fit with d of at least 2 has e below 1/2 (smallest .669), so the cell is not affected (`python g.py`).
- **The 10% cut.** No finding. √(1 − s) gives .944 at .05 and .937 at .10. On the three-modifier law, 700 draws, the new interval covers .970 at s of at most .01 (297 fits), .949 from .01 to .10 (276) and .913 above .10 (127) (`python s.py sat3 700`). The cut and the label are in scope, code, tests and the `saturated` cell. The gaps are in minors 4 and 6.
- **A contrast of a constant group and a varying group.** Not named in 2.4, and not bad enough to name as a blocker. Dose law with the feature A1 and 24 or 30 high doses over both arms: the modifier's shown fits cover .966 and .973. The withheld decision on each arm's own blip is right.
- **Study cells.** `silent_dose` is computable: one target, 10,000 returned, no refusal in 1,400 fits, about 7,000 shown, shown coverage at least .997. Its control covers about .71 to .75, so it can fail as declared. `saturated` is reported only, which is right. The decision gates of the other silent cells are unchanged by the new cut, because the smallest share of a thin target with a constant cell was .825 (review 2), far above .10.
- **Numbers.** Apart from minor 3 and the 2.6 rows of finding 2, each entry of 2.4's table agrees with `output.txt`, and 2.5 agrees with `results.md`.

## Remediation (plan rev 4)

| # | answer |
| --- | --- |
| 1 | Fixed in 2.4 and 2a: any group size, the spread term, both laws with their coverage, and a test that pins both. The cut does not move. |
| 2 | Fixed. The weighted binary rows of 2.6 are measured again under the rule (`evidence/silent_rule/wbin.py`), with withheld rates. The reason for 1/2 is restated, the cost is in section 1 and the docs list, a test is added, and the two weighted binary cells of 5.1 report the withheld rate. |
| 3 | Fixed: .78. |
| 4 | Fixed in section 3, with a test. |
| 5 | Fixed in 2a, 3 and 4. |
| 6 | Fixed in sections 1 and 7. |
| 7 | Fixed in 2a. |

The review asks for no repeat when findings 1 and 2 are done as written. They are.
