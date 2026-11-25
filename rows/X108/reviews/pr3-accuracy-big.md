# X108 PR3 accuracy review: discharge-to-readmission, treatment-rules, weekly-outcomes, schedules-and-intensity, population-impact

Commit reviewed: 9e439343 (parent 6a67283a), worktree `/tmp/claude-0/wt/pr3`. I compared the markdown cells
by cell id, read every rewritten cell against its stored output, the claim ledgers, and the
technical reference, and ran the documentation tests that do not execute notebooks:

```
pytest tests/unit/test_documentation_links.py tests/unit/test_documentation_runtime.py \
  -k "narrated or reader_measures or link or anchor or callback or cell_id"   # 5403 passed
scripts/render_for_reader_review.py: discharge 1975, treatment-rules 1974, weekly 1972,
  schedules 1961, population 1973 main-path words of 2000 (all PASS)
```

Links and anchors resolve, every narrated decimal reads an output in its own section, and the
headings are coherent: one H1, one `## Go deeper` after `interpret`, and the moved sections demoted
to H3. Code-cell order is unchanged on every page, so each moved reading still sits directly after
the output it reads.

Severity: **high** means a rendering or factual error a reader sees. **Medium** means a claim made less
accurate, or a summary that lost its evidence. **Low** means wording or a process note.

---

## population-impact

### P1 (high): `estimate-heading` bullet list collapsed into one paragraph

Quoted source:

```
- `outcome_learner`: a logistic regression on the offer, the characteristics, and their pairwise
products, so the offer's effect can differ between patients. - `treatment_learner`,
`missingness_learner`: logistic regressions, which have the true form here. With real data a
flexible classifier, such as `HistGradientBoostingClassifier`, is safer. -
`CrossFitting(n_folds=10)`: each patient's predictions come from models trained without them, like
out-of-fold predictions.
```

What is wrong: the rewrap ran three bullets together. The page renders one bullet with stray
" - " separators, and the dangling "-" at the end of a line reads as text. The prose tools cannot
see this, because they count the words, not the structure.

Fix: restore three list items, one per line, with two-space continuation indents:

```
- `outcome_learner`: a logistic regression on the offer, the characteristics, and their pairwise
  products, so the offer's effect can differ between patients.
- `treatment_learner`, `missingness_learner`: logistic regressions, which have the true form here.
  With real data a flexible classifier, such as `HistGradientBoostingClassifier`, is safer.
- `CrossFitting(n_folds=10)`: each patient's predictions come from models trained without them,
  like out-of-fold predictions.
```

### P2 (medium): `interpret`: the 7-day-visit claim lost its finding

Quoted: "A guaranteed 7-day visit would not replace the offer."

What is wrong: the old text continued "...which still helps with every visit set to yes." Without
that clause, the conclusion asserts a policy reading (the visit "would not replace" the offer) with
no number behind it. The At a glance also dropped the controlled-direct-effect sentence, so the main
path's summaries no longer say what was measured. The ledger's reason for the title drop is fine,
but the interpret drop leaves the claim bare. Evidence: `direct-reading` gives 0.1153 (0.0592 to
0.1724), and the claim needs the condition "every visit set to yes".

Fix: "With every patient's 7-day visit set to yes, the offer still raises the rate by about 0.115
(0.059 to 0.172), so a guaranteed visit would not replace it." (+12 words)

### P3 (low): `title`: "The first is more fragile"

The old text read "the more fragile on this page's checks". Without the qualifier, it reads as a
general truth. The comparison rests on the two sensitivity readings of this sample (tilt 6.77 vs
the 0.016 weight-side strength). Fix: "The first is more fragile on this page's checks."

### P4 (low): `assessment-reading`: "Otherwise, fix the models or data first."

"Otherwise" has no clear antecedent. It follows a sentence about `PASS`. Fix: "A `FAIL`, or a
check that needs attention, means fixing the models or data first."

### P5 (low): `tilt-reading` dropped the judgment sentence

"Whether the survey could miss that strongly is a judgment about this program." is gone. Its
counterpart for confounding ("Only program staff can judge...") stays in `sensitivity-reading`.
`interpret` still says that the assumptions cannot be checked, so this is acceptable. It is
noted only because the two sensitivity readings are no longer parallel.

### Moved section (ratios): acceptable

`ratios-heading`/`ratios`/`ratios-reading` now sit after Go deeper as an H3 lesson, before
`evalue`, which reads the ratio. This is a true side lesson (the decision quantity is the PAR gain).
The main-path reference in `tilt-reading` ("an odds ratio of about 2 for the offer itself (under Go
deeper)") is accurate (OR 2.1379). The dropped "Like the ATE, both compare everyone with no one"
is covered by the heading. Sensitivity stays on the main path, and refutation was already after
Go deeper before this commit.

---

## discharge-to-readmission

### D1 (medium, pre-existing claim inside a rewritten cell): `failure-reading`, few-cluster rule is wrong

Quoted: "With 20 to 39 teams the interval widens for the few teams, and below 20 `cleverly` reports
none."

What is wrong: the technical reference says a clustered fit with 3 ≤ J < 40 reports its interval
on a Student t reference with J−2 df, and that an `LTMLE` below 20 clusters carries the
`experimental` label with its interval shown. The interval is not withheld.
Evidence: `docs/technical-reference/inference.md` "Few clusters" (lines 523-526), and
`docs/technical-reference/longitudinal-tmle.md` lines 2561-2563 and 2572 ("each such t interval
is shown under the `experimental` label"). The widening applies to every count below 40, not only
20 to 39.

Fix: "With fewer than 40 teams the interval widens to allow for few teams, and below 20 `cleverly`
labels it experimental." (same length)

### D2 (medium): At a glance and `interpret` cite a finding that now sits only after Go deeper

Quoted (`title`): "The team answer rests mostly on one risk score." Quoted (`interpret`): "the team
answer leans on `discharge_risk` (see "Go deeper")."

What is wrong: the only evidence (leaving out `discharge_risk` moves the team estimate 4.1 SE, from
-0.1319 to -0.0279) is in `sensitivity-reading`, now after Go deeper. On the main path the claim is
unexplained, and "leans on" does not say how far. The E-value finding (2.15 / 1.87), the
fit-specific sensitivity analysis that example-notebooks.md's table requires for a time-to-event
fit, appears nowhere before Go deeper. The structural section below gives the fix.

### D3 (low): `curve-reading` no longer reads the figure

The figure `risk_fig` (two risk curves with at-risk counts) has no reading now. The ledger drops
the sentence as a repeat of the 515, but that sentence also said the curves pull apart over time.
Fix: drop the `result.plot` line from the code cell, or keep a single clause: "In the figure the
two plans' risks pull apart over time."

### D4 (low): `plan`: "It includes readmissions after a patient leaves."

The target is the risk had every patient stayed in follow-up. The new sentence can be read as
counting observed readmissions after dropout, which the data do not have. The old wording was
more exact. Fix: "It counts the readmissions that patients who left would have had, which the data
hide."

### D5 (low, process): output readings moved into a dropdown

`estimate-reading` moved the p-value reading, the simultaneous-band reading, and note [1] into
"Details: reading the intervals". writing-for-readers.md says a dropdown holds "only formulas, exact
conditions, derivations, and probe numbers". The p-value and band sentences explain printed output.
They are secondary, and nothing the conclusion uses is lost, so I accept this, but it is a
budget-driven move. The same pattern appears in treatment-rules `estimate-reading`, weekly-outcomes
`ltmle-reading` (note [1]), and schedules-and-intensity `dose-identify-reading`. All are
acceptable for the same reason. None hides a condition that a main-path claim needs.

### D6 (low): heading nesting under Go deeper

"A made-up confounder" was an H3 under the H2 sensitivity section. Both are now H3 siblings. It
reads acceptably ("Another check plants..."), but `simulated-confounding-heading` could open with
"For the first fit," to anchor it. The refutation intro's reference to `contrast_fit` from the
made-up confounder cell is still in order.

Other rewritten claims checked and correct: title numbers (-17.5, -22.1 to -12.8; -13.2, -18.1 to
-8.2; truths -15.4, -13.0), association (-0.1433 vs -0.1539; 400-sample -0.1294), weights (4.3,
91.6%, 58.2, 64.3%, no truncation), SE ratio 0.72, coverage 95%/83%, `team-identify-reading`
mechanics. The ledger accounts for every dropped claim with a valid reason.

---

## treatment-rules

### T1 (medium): At a glance presents the estimand as one rule's value

Quoted: "The rule learned from these records offers navigation mainly above a need score of 0, and
under it 71.7% of patients would stay home for 30 days (95% confidence interval 69.0% to 74.3%)."

What is wrong: 71.7% is the average value of ten fold rules, each learned on nine tenths of the
patients. It is the guide to a deployed rule only when the fold rules settle on one rule. The old
At a glance said so. The ledger drops it as a repeat of `interpret`, but the At a glance is the
summary readers quote, and it now names a different estimand (a single rule's value). Evidence:
`identify-reading` ("the average value of the rules learned with each tenth...held out"), and
`rule-reading` (true value of the fold rules 0.7174 vs 0.7175 for the all-patient rule).

Fix: "...and under the rules it learns, 71.7% of patients would stay home for 30 days (95% CI 69.0%
to 74.3%), averaged over ten versions each learned on nine tenths of the patients." (about +12 words)

### T2 (low): `interpret` bound sentence lost its condition

Quoted: "A missing confounder weaker than 0.079 on both sides could not lower the rule's value by 5
per 100."

The bound holds the ten learned rules fixed, and it says nothing about how the rules were learned.
The condition is on the main path in `rule-sensitivity-reading`, so the claim is not false, but
the conclusion should carry it. Fix: append "with the ten learned rules held fixed" (+7 words).

### T3 (low): `identify-reading` moved overlap and the clear-best-rule condition into a dropdown

Both conditions are still present ("Details: the further conditions"). Overlap appears in plain
words in `assessment-heading`, and the clear-best-rule failure appears in `interpret` ("can be too
narrow if the offer has no effect for a share of patients"). This is acceptable. The main path
says "The data cannot check any of the three conditions". That is true of the three listed
conditions, and it no longer implies that overlap is uncheckable.

Other rewritten claims checked and correct: failure table (0.7303/0.7175, 0.7746/0.6979; "outranks
the better rule's"), 400-sample bias 0.0871/0.0036, lottery 0.668/0.694, gain 2.6 (1.1 to 4.2) vs
true 3.3, robustness values 0.076/0.040/0.079, shift 0.0185 to [0.6989, 0.7359]. The heading quoted in
`interpret` ("Name the columns, the question and its conditions") exists. The `lottery-heading`
phrase "roughly half of them" is ambiguous but true under either reading.

---

## weekly-outcomes

### W1 (medium): `ltmle-reading`: "each answer assumes nobody stopped being tracked"

What is wrong: customers did stop being tracked, and the fit uses them. The phrase in the output
means that the target is the order share had nobody stopped (the hypothetical strategy). "Assumes"
suggests an assumption about the data. The old text was correct ("each answer is the order share
had nobody stopped being tracked"). Fix: restore it (same length).

### W2 (medium): main path no longer says anything about missing confounders

Refutation and sensitivity moved after Go deeper. `interpret` lists the untestable conditions, but
the main path no longer says that `cleverly` has no bound for a repeated outcome, or that leaving
out engagement moves every effect down by 0.69 to 2.28 SE. The At a glance caveat is therefore the
reader's only cue. The structural section below gives the fix.

### W3 (low): `failure-mode-heading` no longer says what "answers each week separately" means

The old text gave the specification (week 1's order on week 1's code, week 2's order on the first
two codes...). The output table makes it recoverable, and the reading is still correct. Optional
fix: "...answers each week separately, fitting each week's order on the codes so far, adjusting
for...".

Other rewritten claims checked and correct: title numbers (0.168, 0.151 to 0.185; 0.076, 0.030 to
0.121; totals 0.355/0.228; IPSI 0.0248/0.0114), truths and misses (0.091, 0.28), 0.668 vs 0.337,
weights about 45, ESS 55% to 60%, AUCs 0.69/0.61, refutation t -0.10 and rho 0.80, and the
sensitivity moves. Extending the double-robustness condition to `win_back` in `interpret` is
correct, because it is the same LTMLE fit.

---

## schedules-and-intensity

### S1 (low): At a glance lost the caveat on the "help each other" claim

Quoted: "In these data the two services help each other, so that is more than the two raises give
apart."

The dropped clause said that the size of the extra is checked only by the page's repeated draws,
not by a simulation study. `failure-reading` keeps the substance (the difference reads
`experimental`), so the ledger reason holds. But the At a glance and `interpret` ("more than the
two raises apart, so plan them together") now state an experimental contrast without the label.
Fix: "...more than the two raises give apart, an estimate no validation study yet covers." (+7 words)

### S2 (medium): main path no longer reports the checks or the missing bound

`interpret` adds "which no check on this page can test", which is true. But the main path no longer
says that `cleverly`'s missing-confounder bound does not apply to either answer, or that the one
sensitivity reading (a 10% high/low swap moves the high-odds estimate 4.6 SE but leaves it
positive) bears on the reported size. The structural section below gives the fix.

Other rewritten claims checked and correct: 0.021 (0.019 to 0.023), 0.0146, 0.075 (0.062 to
0.087), the 0.0175 interaction (0.0135 to 0.0214), ESS 2,788/2,712 and 1,780 of 3,000, weights 0.5 to 2, the
graph legend (W/A/Y are defined in the `text` block, so the prose drop is fine), and the
refutation numbers.

---

## Structural question: refutation and sensitivity after Go deeper

### What the docs say

- `example-notebooks.md` "The page outline" lists "Try to break the result" and "What if a
  confounder is missing?" as main-path landmarks before `interpret`. "Which checks a page runs"
  says every tutorial runs the refutation checks and the table's sensitivity analysis, "each with a
  short reading, because its conclusion needs them".
- This commit adds to both guides that "new material goes after Go deeper unless it is the point
  of the page". Required refutation and sensitivity are not new material, so the new sentence does
  not license the move. As written, the outline still forbids it.
- Practice already diverges for refutation: 9 of 22 notebooks (cross-fitting, interventions,
  longitudinal-survival, msm-projections, population-impact, survey-nonresponse, treatment-rules,
  and now weekly-outcomes and schedules-and-intensity) put refutation after Go deeper. Discharge
  already did before this commit. **Sensitivity** after Go deeper is new, and only these three
  pages do it.

### Is `interpret` accurate and complete about the moved checks?

`interpret` is accurate on all three pages: it states nothing false about the checks. It is not
complete:

| page | what the moved checks found | in `interpret`? |
| --- | --- | --- |
| discharge | E-value 2.15 (1.87 for the CI limit) for the first fit; leaving out `discharge_risk` moves the team estimate 4.1 SE (-13.2 to -2.8 per 100); no bound exists for the team fit; the made-up confounder surface plants no real confounder | only "leans on `discharge_risk` (see Go deeper)", with no size, no E-value, and no statement that the team fit has no bound |
| weekly | no bound exists for a repeated outcome; leaving out engagement moves effects 0.69 to 2.28 SE down; refutation clean (t -0.10, rho 0.80) | no |
| schedules | no bound applies to either answer; a 10% schedule swap moves the high-odds estimate 4.6 SE but keeps it positive; dose noise 0.2 SE; refutation clean | partly ("no check on this page can test") |

Before the move, a reader passed these sections on the way to the conclusion. Now a reader who
stops at "What we can and can't conclude" never learns how sensitive the answer is. On discharge
this is sharpest, because the At a glance caveat ("rests mostly on one risk score") has no
evidence on the main path.

### Recommendation

**Keep the move, and make `interpret` carry the findings in two or three sentences. Then fix the
outline so that the docs agree.** Moving the sections back would cost 125 to 340 words per page
on pages already at 1,961 to 1,975, and it would force cuts to core teaching (the
time-varying-confounding explanation, the cluster lesson, the dose-interaction lesson). The
conclusion is where the reader needs the result of the checks. A compact summary there serves
the reader better than the full sections. Refutation after Go deeper already has broad precedent.

Sentences to add (each may quote any cell, because `interpret` is exempt from the own-section rule):

- **discharge-to-readmission** (`interpret`, replacing "the team answer leans on `discharge_risk`
  (see "Go deeper")"): "...treatment and censoring models. Leaving out `discharge_risk` moves the
  team estimate from -13.2 to -2.8 per 100, so a missing confounder that strong could erase most
  of it, and `cleverly` has no bound for the team fit. For the first program, a missing factor
  would need a risk ratio of 2.15 with both the offer and readmission to explain the day-90 effect
  away (see "Go deeper")." (about +50 words; cut, for example, the title's "treating patients as
  independent gives too narrow an interval", which the failure section shows, and the second-program
  paragraph of `plan`, which `teams-heading` repeats)
- **weekly-outcomes** (`interpret`, after the conditions sentence): "Leaving out the engagement
  score moves every effect down by up to 2.3 standard errors, so a hidden cause that strong could
  move them as far; `cleverly` has no bound on a missing confounder for a repeated outcome (see
  "Go deeper")." (about +40 words; cut, for example, the rationale-glossary sentence of
  `protocol-reading`)
- **schedules-and-intensity** (`interpret`, after "which no check on this page can test"):
  "`cleverly` has no bound on a missing confounder for either answer. Mislabeling high and low for
  a tenth of patients moves the high-odds estimate by 4.6 standard errors but leaves it positive
  (see "Go deeper")." (about +35 words; cut, for example, the "arm shares"/bands sentence of
  `estimate-reading`)
- A refutation clause is optional on all three pages ("Refits with shuffled treatments, a noise
  column and 70% subsets raised no concern, though none can detect a missing confounder."). The
  checks found nothing, and they cannot speak to the main caveat.

Doc fix (in the same PR): in `example-notebooks.md` "The page outline", mark the two check
landmarks as follows. They may open "Go deeper" as level-three lessons when the main path is at
budget, provided `interpret` states each finding that bears on the conclusion and says which
conditions no check covers. Also amend "Which checks a page runs" ("because its conclusion needs
them") to match. Without this, the outline and the new budget sentence contradict each other, and
the next reviewer will flag the same pages.

One related note, outside the trim: on discharge the made-up confounder surface (365-word reading)
plants no real confounder (association ≤ 0.0207). The checks rule says such a surface qualifies
only when it is "the only sensitivity output that reads the page's own fit", and here it is not.
Removing it from the page would be a separate change.
