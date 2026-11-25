# X108 PR3 accuracy review, round 2

Commit reviewed: e4fc29e8 (parent 9602004d), worktree `/tmp/claude-0/wt/pr3`, read only. HEAD is
3e16fa08, a merge whose notebooks match e4fc29e8. The working tree has an uncommitted re-execution
of `population-impact.ipynb`: its markdown and code are identical to HEAD, and only execution
timestamps differ.

Method: I diffed markdown and code cells by id (9602004d to e4fc29e8). I read each new or reworded
sentence against the stored outputs of the page, the claim ledgers, and `docs/technical-reference/`.
For the few-teams claim I also ran a 12-team refit, described under D1. I ran
`pytest tests/unit/test_documentation_runtime.py tests/unit/test_documentation_links.py -k "gated_reader
or narrated or link or anchor or callback or cell_id"` and got 5403 passed, so every page is within
its budget, every narrated literal resolves and every link resolves.

Severity follows round 1. **High** means a factual or rendering error. **Medium** means a claim made
less accurate, or a condition or finding dropped from a summary. **Low** means wording or
consistency.

## Summary of open findings

| page | cell | sev | finding |
| --- | --- | --- | --- |
| discharge | `failure-reading` | medium | "below 20 `cleverly` labels it experimental" is false for this page's own team fit. Its floor is 4 teams, and a 12-team refit reads `supported` |
| discharge | `assessment-reading` | medium | the dropdown holds a main-path explanation (what a warning sign looks like), which the team reading needs for 58.2 |
| treatment-rules | `interpret` | medium | "the four conditions listed with the question" counts the three bullets plus the clear best rule. Overlap, which both answers need, falls out of the conclusion |
| population | `interpret` | medium | the cut dropped the missing-confounder finding ("one that predicts the outcome well could erase the gain"). The conclusion now quantifies only the assumption that At a glance calls the less fragile one |
| example-notebooks.md | new paragraph | medium | treatment-rules and survey-nonresponse (and, outside this PR, cross-fitting, interventions, longitudinal-survival and msm-projections) keep refutation under Go deeper, but their `interpret` does not say what it found, so they do not meet the new "one condition" |
| discharge | `interpret` | low | the E-value sentence drops the condition that the factor does not change who leaves follow-up. "no such bound" has an unclear antecedent. The made-up confounder lesson has no summary |
| treatment-rules | `rule-reading` | low | "When the ten draw nearly the same line ...: here its true value is 0.7175" implies the fold lines agree here. The fold shares range from 0.345 to 0.545 |
| treatment-rules | `interpret` | low | "above about 0.1" is accurate for the learned rules, but the reader is not told that the best rule here starts at -0.1 |
| schedules | `interpret` | low | "which no check on this page can test" was replaced. The new paragraph rule asks for that statement |
| weekly | `interpret` | low | "every effect" covers only `always` and `win_back`. The drop-one refits do not touch the doubled-odds fit |
| collaborative | `sensitivity-reading` | low | "Staffing's benchmark row, -0.204, overstates its weight-side strength" reads -0.204 as a strength. It is a lower limit |
| separable / weekly | `assessment-reading` | low | the warning-sign guidance was cut outright, so how the pages treat it no longer matches discharge or treatment-rules (see question 3) |
| weekly | `failure-mode-heading` | low (optional, W3) | not taken. The page still does not say what each per-week fit adjusts for. Still optional |

Resolved in round 2: P1, P2, P3, P4 and P5 (accepted in round 1); D2, D3, D4, D5 and D6 (accepted in
round 1); T1, T2 and T3; W1 and W2; S1 and S2. All eight small-page findings are resolved:
collaborative 6 and 7, point-treatment 1 and 2, separable 3, conditional 8, survey 5 and sequential 4.
D1 was reworded but is still wrong, as described below.

---

## discharge-to-readmission

### Round-1 findings

- **D1, open (medium).** Cell `failure-reading`: "With fewer than 40 teams the interval widens to
  allow for few teams, and below 20 `cleverly` labels it experimental."
  - Problem: the first half is right, because $3 \le J < 40$ uses $t_{J-2}$. The second half is
    false for this page's fit. The team fit is a cross-fitted `LTMLE` on two binary nodes with
    censoring, reading always-against-never. That is exactly the contrast that
    `few-cluster-floor-cross-fitted-ltmle` measures, and its floor is 4.
  - Evidence: `_inference_status.py` sets `CLUSTER_INTERVAL_FLOORS["ltmle_cross_fitted"] = 4`.
    `MEASURED_CONTRASTS` names "the always-treat versus never-treat contrast of two binary nodes
    with censoring". `longitudinal-tmle.md` (around lines 2572 and 2606) says that below 20 only
    the other estimates take `"few_cluster_estimand_plugin"`. I refit the team design with
    `make_team_readmission(n_teams=12, seed=23)` and the page's learners and `CrossFitting(n_folds=5)`.
    It reads `supported`, with `reference_df` 10 (30 teams also read `supported`, df 28).
    `inference.md` "Few clusters" (line 525: "$J$ below 10 ($20$ for `LTMLE`)") is stale against the
    code. Round 1 cited that line, which is how the wrong rule got in. It is worth a separate fix.
  - Fix: "With fewer than 40 teams the interval widens to allow for few teams; with very few teams
    `cleverly` labels it experimental (the [clusters rules](../technical-reference/inference.md#few-clusters)
    give the counts)." Or state the fit's own floor: "...and below 4 teams `cleverly` labels this
    contrast experimental." Update the ledger row at `claims/discharge-to-readmission.md:105` to
    match.
- **D2, resolved.** `title` now reads "a missing confounder as strong as that score could erase most
  of the team effect". `interpret` gives the E-value (2.15), the 4.1-SE move for `discharge_risk`,
  says no bound exists for the team fit, gives the refutation outcome, and names the conditions
  that no check covers. Each number matches `evalue`, `sensitivity` (4.1160) and `refute`.
- **D3, resolved.** `curve-reading`: "In the figure the two plans' risks pull apart over time." This
  is true. The gap grows from 0.094 to 0.136 to 0.175 (curve output).
- **D4, resolved.** `plan`: "It counts the readmissions that patients who left would have had, which
  the data hide."
- **D5 and D6.** Accepted in round 1 and unchanged.

### New and reworded sentences

- `title`: "would change readmission by day 90 by -17.5 per 100". Correct. Dropping "treating
  patients as independent gives too narrow an interval" is fine, because the failure section shows
  it.
- `teams-heading`: "Each patient belongs to one of the 100 teams of 40 patients." Correct. The cut
  dropped the statement that the team makes both decisions. `plan` ("through 100 navigator teams")
  and the `team-data` comment carry that, so nothing false results.
- `failure-reading`: "it reads only the declared setup and cannot know that teams exist". Correct.
- **Low, open.** Cell `interpret`: "For the first program, an unrecorded factor would need a risk
  ratio of 2.15 with both the offer and readmission to explain the day-90 effect away".
  - Problem: the E-value assumes that the factor does not affect censoring, as note [3] of `evalue`
    and `evalue-reading` ("The bound assumes the factor does not change who leaves follow-up")
    state. R7 keeps a needed condition in the sentence.
  - Fix: add "...away, if it does not change who leaves follow-up (see "Go deeper")" (+8 words).
  - In the same paragraph, "`cleverly` has no such bound for the team fit" follows a sentence about
    refits, so "such" has no clear antecedent. Write "has no E-value or other bound for the team
    fit".
  - The moved "A made-up confounder" lesson is not summarized. It planted no real confounder
    (association ≤ 0.0207), so its finding does not bear on the conclusion. Under the new
    paragraph's "each moved check" wording, though, it is a moved check with no summary. Either
    accept this with a reason or add a clause. Round 1 already suggested removing the surface in a
    separate change.

### Question 3: the "warning signs in the weights" dropdown

Moved text: "`cleverly` flags the fit when more than 5% of any group sit at the floor at a check.
Other warning signs are a few huge weights or an effective sample far below the group size."

**Verdict: split.**
- The first sentence is an exact threshold and is allowed in a dropdown.
- The second sentence is a main-path explanation. It tells the reader how to read the
  `max_weight` and `effective_n` columns the cell prints, on this fit and on their own.
  `team-estimate-reading` depends on it: it reports a largest weight of 58.2 and 64.3%, and the
  persona asked whether 58 is worrying. With the yardstick in a collapsed block, the main path
  gives that number no frame.
- `writing-for-readers.md` lines 173 and 259 say a dropdown holds "only formulas, exact conditions,
  derivations, and probe numbers, and no main-path explanation". Line 259 also asks the reviewer
  to confirm that no main-path explanation sits in a dropdown to meet the budget.
- Treatment-rules (`assessment-reading`) and point-treatment keep the same sentence on the main
  path.

Fix: move "Warning signs are a few huge weights or an effective sample far below the group size"
back into `assessment-reading`, right after the 91.6% sentence (about 16 words), and keep the 5%
rule in the dropdown. The words could come from `curve-reading`'s first sentence, which can shorten
to "`result.contrast(...)` gives each day's difference and its standard error."

---

## treatment-rules

### Round-1 findings

- **T1, resolved.** `title`: "averaged over ten versions of the rule, each learned on nine tenths of
  the patients."
- **T2, resolved.** `interpret` ends "with the ten learned rules held fixed."
- **T3, resolved.** The clear-best-rule condition now sits in plain words on the main path in
  `identify-reading`.
- Persona blocking "conclusion never says who should get the offer": resolved by the new first
  sentence of `interpret`.
- Persona "limits of the gain or the shift": resolved. The sensitivity Details dropdown says "the
  gain's one-sided 95% limits".

### New and reworded sentences

- **"Who to offer to" sentence, correct.** `interpret`: "The learned rules point to offering
  navigation to patients with a need score above about 0.1, to all of those above 0.2, and to
  almost no one below 0."
  - Every part matches the `rule` output: -1 to -0.1 is 0.000, -0.1 to 0 is 0.009, 0 to 0.1 is
    0.300, 0.1 to 0.2 is 0.744, and 0.2 to 1 is 1.000.
  - **Low, open.** A manager reading only the conclusion would deploy at about 0.1. `rule-reading`
    says the best rule offers above -0.1 and that the rules miss patients between -0.1 and 0.2.
    "Neither answer says what the best possible rule achieves" does not tell the reader the miss is
    in a known direction. Optional fix: "...below 0, though in these data navigation also helps a
    little between -0.1 and 0.1, where the rules seldom offer it."
- **Plain "clear best rule" condition, correct.** `identify-reading`: "The interval also needs a
  clear best rule: the offer helps or harms almost every patient at least a little. The data cannot
  check that either."
  - This matches the `rule` Details ("fails when the offer has no effect for a share of patients")
    and the learned-rule entry in `point-treatment-tmle.md`. It is correctly attached to the
    interval, not the estimate.
  - The dropdown "Details: the further conditions" still restates it. That repetition is harmless
    and could be trimmed.
- **Medium, open.** Cell `interpret`: "Both answers hold ... if the four conditions listed with the
  question hold and the models are good enough."
  - Problem: under "Name the columns, the question and its conditions" the reader finds three
    bullets ("The data cannot check any of the three conditions") plus the new clear-best-rule
    paragraph, which makes four. Overlap is only in that cell's dropdown, so the conclusion no longer
    names it. Both answers need overlap: the `rule` Details ("every patient had a real chance of
    either option"), and the random offer, which needs a chance of an offer among patients with
    need above 0. The clear best rule, which is now in the four, does not apply to the random offer.
    The old text pointed at the whole heading, dropdown included.
  - Fix: "...if the three conditions listed with the question hold, every patient had a real chance
    of either option, and the models are good enough." The clear-best-rule caveat is already the
    next paragraph's second sentence.
- **Deploy paragraph, low, open.** `rule-reading`: "The estimate is the value of the ten fold rules,
  not of that one rule. When the ten draw nearly the same line, the deployed rule draws it too and
  is worth about the same: here its true value is 0.7175."
  - The conditional is fair. Under the clear-best-rule condition the fold rules and the
    all-patient rule converge to the same rule, and the dropdown sends readers to
    `CrossFitting(enabled=False)` for that rule's own interval.
  - But the colon reads as if this sample meets the condition. The fold shares run from 0.345 to
    0.545 (`rule` output), and the Details say the lines differ between -0.1 and 0.2. The values
    agree (0.7174 against 0.7175) because navigation helps little where the lines differ.
  - Fix: "...is worth about the same. Here the lines differ only between -0.1 and 0.2, where
    navigation helps little, and the deployed rule's true value is 0.7175 (the in-sample table's
    logistic row, below)."
- `lottery-heading`: the cut "fixed before anyone looks at an outcome" is acceptable. The
  `density_kind="known"` sentence still says the program set the chances.
- `estimate-heading`: "an outcome model on the other nine, whose rule offers navigation where the
  model predicts the offer helps". "whose" grammatically attaches to "the other nine" (low wording).
  This raw line is also not rewrapped.
- The other edits (`association-reading`, `failure-reading`, `gains-reading`,
  `rule-sensitivity-reading`, `sensitivity-reading`) are rewordings and check against the outputs.

---

## weekly-outcomes

### Round-1 findings

- **W1, resolved.** `ltmle-reading`: "each answer is the order share had nobody stopped being
  tracked".
- **W2, resolved.** `interpret` now says that `cleverly` has no bound for a repeated outcome, that
  leaving out engagement moves every effect down (largest -2.28), and what refutation found (t
  -0.10, rho 0.80, shift 0.0026).
- **W3, open (optional, low).** Not taken.
- Persona "At a glance IPSI interval has no caveat": resolved ("though with this page's rough outcome
  models these intervals carry no theoretical guarantee"). This matches the `ipsi` Details.

### New and reworded sentences

- **Low, open.** Cell `interpret`: "Leaving out engagement moves every effect down, the largest by
  over two standard errors".
  - Problem: the `sensitivity` refits cover `always` and `win_back` only, not the doubled odds.
  - Fix: "moves every `always` and `win_back` effect down".
- `interpret`: "70% subsamples spread about as predicted". `refutation-reading` says "a little less
  than predicted (`rho` 0.80)". This is acceptable as a summary.
- `interpret`: "three conditions that no check on this page can test". Correct, and it meets the
  new paragraph.
- `assessment-reading`: the cut "On your own data, watch for many customers at the cap or an
  effective sample size of a few percent" is acceptable. The reading keeps "a healthy 55% to 60%"
  as its yardstick and "none reaches the cap". See the cross-page note under question 3.
- `ipsi-reading`: "though the page's own simulation supports them (Details)". This matches the
  Details (384 to 389 of 400).
- The `protocol-reading` cut of the rationale glossary was round 1's suggested cut and is fine.
  `ipsi-heading` drops the IPSI acronym, `plan` and `data-heading` are trimmed, and none of these
  loses a claim.

---

## schedules-and-intensity

### Round-1 findings

- **S1, resolved.** `title`: "an extra that no validation study yet covers". This matches
  `failure-mode` ("validation status of that difference: experimental").
- **S2, resolved.** `interpret` says the bound does not apply to either answer, reports the 4.6-SE
  swap with the estimate still positive, and reports that refutation showed no problem.

### New and reworded sentences

- `interpret`: "Swapping high and low in the records of about 7% of patients moved the schedule
  estimate by 4.6 standard errors but left it positive, so its direction is firmer than its size."
  Correct (`sensitivity` output: +0.0165, -4.6; the code comment says about 7%).
- `interpret`: "The checks ... that shuffle the treatment, add a noise column, and refit on 70%
  samples showed no problem". Correct (`refutation`: t -0.17 and -0.07, rho 1.26 and 0.80).
- **Low, open.** Cell `interpret`: "Both answers rest on the three conditions that need judgment,
  and `cleverly`'s bound ... does not apply to either answer."
  - Problem: the round-1 text "which no check on this page can test" was replaced. The new outline
    paragraph asks `interpret` to say which conditions no check covers. "Need judgment" implies it
    but does not say it.
  - Fix: "...the three conditions that need judgment, which no check on this page can test, and..."
    (+7 words).
- The dose-noise move (0.2 SE) is not summarized. It does not bear on the conclusion, so this is
  acceptable.
- `estimate-reading` no longer reads "arm shares" and the bands. Round 1 suggested this cut, and
  nothing false results.

---

## population-impact

### Round-1 findings

- **P1, resolved.** `estimate-heading` has three list items with continuation indents.
- **P2, resolved.** `interpret`: "which still raises the rate by 0.115 (0.059 to 0.172) with every
  visit set to yes". This matches `direct-reading` (0.1153, 0.0592 to 0.1724).
- **P3, resolved.** "The first is the more fragile on this page's checks".
- **P4, resolved.** "Any attention flag or `FAIL` would mean fixing the models or data first."
- Persona "refutation tests the ATE, not the gain, and the main path does not say so": resolved
  ("The refit checks under Go deeper behave as expected but test the ATE, not the gain.").
- Persona "E-value reading never says what 2.09 means": resolved. `evalue-reading` now states it,
  matching the `evalue` output (2.09, 1.89, risk ratio 1.374).

### New and reworded sentences

- **Medium, open.** Cell `interpret`. Removed: "No unrecorded factor may drive both ... the direct
  effect, and one that predicts the outcome well could erase the gain."
  - Problem: this was the conclusion's only statement of the missing-confounder finding (0.016
    weight-side strength at cf_y = 1, below `discharge_risk`'s 0.047; `sensitivity` output). The
    conclusion still quantifies the missing-at-random sensitivity (6.77), while At a glance says
    the confounding assumption is "the more fragile". The ledger
    (`claims/population-impact.md:98`) records the drop as a repeat of the title and of
    `sensitivity-reading`. But `interpret` is the summary the outline asks to carry the limits, and
    the round-2 rule for the other pages asks for exactly this kind of finding there.
  - Fix: restore "...for the direct effect, and one that predicts the outcome well and sways the
    offer could erase the gain." (+13 words). Pay for it, for example, from `tilt-reading`'s "(under
    Go deeper)" parenthetical or `protocol-reading`.
- `protocol-reading` and `assessment-heading` rewordings: correct.

---

## collaborative-tmle

- **Finding 6, resolved.** The staffing reading is back on the main path: 0.48, 0.027 and 0.0073
  match the `sensitivity` output.
- **Finding 7, resolved.** The ATT/ATC sentence is deleted. "Note [1] says the interval is built
  from each group's interval on the log-odds scale" matches note [1].
- **Low, open.** Cell `sensitivity-reading`: "Staffing's benchmark row, -0.204, overstates its
  weight-side strength (Details)."
  - Problem: -0.204 is the row's lower limit, not a strength. The sentence reads as if the number
    were the strength.
  - Fix: "Staffing's benchmark row overstates its weight-side strength, which is why its lower
    limit is -0.204 (Details)."
- The `identify-reading`, `association-reading` and `refutation-reading` cuts are fine.

## conditional-effects

- **Finding 8, resolved.** `data-reading` opens "Each row is one customer."

## separable-effects

- **Finding 3, resolved.** `title` now names both groups of conditions:
  - "Age and prior admissions must capture every common cause of the dose, leaving follow-up and
    the events."
  - "The supplement numbers also need each part of the pill to reach the other event only through
    its own, the supplement to block only the potassium part, and no unrecorded factor, such as
    frailty, to affect both events; only a trial giving the parts separately could test these."

  Each clause maps onto `identify-reading`'s three supplement bullets and its closing sentence
  ("only a trial that gave the two parts apart could test the last three"), and onto `interpret`
  ("blocks the potassium part and nothing else"). The isolation conditions are now attached to the
  supplement numbers, and the frailty condition is no longer ranked above them. Well-defined
  treatment, no interference and overlap are not named, but the sentence does not claim to be
  exhaustive, and the identify cell lists all seven. Accepted.
- `data-reading`: the row-0 example was dropped, and its test assertion was removed from
  `tests/unit/tutorial_semantics/separable_effects.py` in the same commit. Consistent.
- **Low.** `assessment-reading`: the warning-sign sentence was dropped outright, with the ledger
  reason "not a reading of this output". The reading reports a largest weight of 15.2 with no
  yardstick. This is acceptable, because the effective-sample statement (80.3%) carries the
  judgment. It is listed for consistency with question 3.

## point-treatment-tmle

- **Finding 1, resolved.** `assessment-reading` ends "...thin edges, though here even the true
  probabilities stay above 0.05". Only the probe numbers remain in the dropdown.
- **Finding 2, resolved.** `sensitivity-reading`: "the bold line, which ignores sampling error,
  crosses a little to its right at the top edge". This is correct: the point-estimate line needs a
  larger `cf_d` than the lower limit's 0.24.
- The other edits are rewordings. `assessment-heading` still says the figure reads the treatment
  model's predicted probabilities.

## survey-nonresponse

- **Finding 5, resolved.** "The two chance conditions, of each option and of a recorded score, are
  partly checked".

## sequential-offers

- **Finding 4, resolved.** "and returns the true values".

---

## Question 4: the outline paragraph in example-notebooks.md

The added text reads: "When trimming is not enough, "Try to break the result" and "What if a
confounder is missing?" may move under "Go deeper" as lessons, on one condition: the conclusion
(`interpret`) says in plain words what each moved check found and which conditions no check on the
page covers."

What the pages do:

| page | moved | `interpret` states the findings | states which conditions no check covers |
| --- | --- | --- | --- |
| discharge | sensitivity, made-up confounder, refutation | yes for E-value, drop-one and refutation; no for the made-up confounder (low, above) | yes |
| weekly | refutation, sensitivity | yes | yes |
| schedules | refutation, records check | yes | implied only (low, above) |
| population | refutation (E-value and ratios as lessons) | yes for refutation ("test the ATE, not the gain") | yes ("assumptions the data cannot check") |
| treatment-rules | refutation | **no** | yes |
| survey-nonresponse | refutation (E-value as lesson) | **no** | yes |
| cross-fitting, interventions, longitudinal-survival, msm-projections (outside this PR) | refutation | **no** | yes |

**Medium, open.** The paragraph matches the four pages it was written for. But six notebooks with
refutation under "Go deeper" do not meet its "one condition", two of them in this PR's set
(treatment-rules and survey-nonresponse). Those pages moved refutation before this rule existed,
but the rule now applies to them. Two fixes are possible:
- (a) Add one clause to each of those `interpret` cells, for example "Refits with shuffled offers, a
  noise column and 70% subsets behaved as expected (see "Go deeper"), though none can detect a
  missing confounder." The treatment-rules numbers are in `refute` (t 0.86 and -0.10; rho 0.94 and
  0.91).
- (b) Narrow the paragraph so that it asks only for a sensitivity finding, and let refutation move
  with a one-clause mention.

Option (a) is cheaper to keep consistent.

Two smaller mismatches:
- The outline table (lines 109-110) still lists both landmarks on the main path with no pointer to
  the new exception. Add "(may open Go deeper; see below)" to the two rows.
- "Which checks a page runs" (line 321) still says each check gets a reading "because its
  conclusion needs them". Round 1 asked for this to be amended. It is not false, since the
  readings still exist under Go deeper, but it should name the exception.
