# X332: independent review of the support label

**Verdict: merge after fixes.** The code is right. The fixes are text. No second review is needed if they are made as written.

Diff: `git diff ecca747f..7daac5b5`, without `test_support_scope_sources.py` and its line in `tests/tiers.py`. Plan rev 6, section 2b, option (a).

| blocker | major | minor | nit |
| ---: | ---: | ---: | ---: |
| 0 | 1 | 4 | 5 |

## Verified, no finding

- **Plan conformance.** I loaded the registry at both commits. 27 rows are gone and every one is family `P11`. No row is added, and the other 432 are equal, field by field. `P12` keeps its 7 rows, `T48` and `T40.*` stay, and the learned regimens (`G47`) are unchanged. `docs/conf.py` (heading depth 4) is outside the plan but the links to the new heading need it.
- **No route reads `supported`.** Small fits: fold-evaluated, stacked, in sample (parametric and tree), 3 splits, strata, natural course, known regimes, supplied treatment probabilities, `fold_covariance=False`, a frozen rule, and a comparator or a rule that takes the other's stem as its name. For each I read the estimates, and where they exist the pooled and fold-evaluated reports, `contrast()`, `ratio()` and the strata band. All read `experimental`.
- **Retargets.** A retarget of an optimal-rule fit to `ey_learned_rule`, alone or beside `ey_optimal_rule`, is refused, and so is the reverse. So the new use of `optimal_rule_requested` in `_point_families` cannot give a learned value the `P12` label.
- **Nothing else lost its label.** With known probabilities, `ey_optimal_rule`, `ate_optimal_rule` and the known regime beside them read `supported` (`T57.known_regimes`), also when retargeted alone.
- **Nuisances.** The label reads the key's family, the row and the estimate's name. It does not read the learner, the estimate or the sample. An in-sample tree fit has the same first sentence and adds its own condition.
- **Tests.** 1,162 passed: the `test_support_*` modules without `test_support_scope_sources.py`, plus the fold-covariance readers and design. A further 36 targeted tests passed. The control that puts `T24` back changes the label. The rewritten `submodel_alpha` test reads the recorded key and requires at least one, so it is not empty.
- **Sizes.** The settings of `CELL_REPLICATES` add to 432,000, as `study-brief.md` says (72,000 a shard, 16,000 EP fits). The design test holds the joint chance to pass at .90 or more.
- **Docs impact.** The tool passes with the draft body. The waivers are true, except for the wording in nit 2.
- **Compatibility.** No migration code, alias or old-format test.

## Major

### 1. Seven sentences still say that learned-rule fits read `supported`, or cite a withdrawn row as current

They contradict the label that this stage ships. `docs/roadmap.md:960` says that every fit in the parts below reads experimental, and four later passages say the opposite.

| place | text now | fix |
| --- | --- | --- |
| `docs/roadmap.md:1094` | split mean: "so an unweighted fit with pooled targeting reads supported" | end the sentence after "measures it" for that fit. Next sentence: "was not measured" |
| `docs/roadmap.md:1112-1113` | rule learners: "so an unweighted fit ... reads supported" | drop the clause. Same for the next sentence |
| `docs/roadmap.md:1123-1124` | strata: "so such a fit ... reads supported" | drop the clause |
| `docs/roadmap.md:1200` | "whose rows `T41` cover the plug-in rule" | "which measures the plug-in rule" |
| `docs/technical-reference/evidence.md:246` | "a fit of the `T24` configuration keeps its row" | "keeps its key and reads experimental" |
| `docs/technical-reference/evidence.md:248` | a level, a `Static` and a known `Rule` "read `T44`"; a `Stochastic` reads "`T58.stochastic`" | name the qualifiers, as the rewritten test does |
| `docs/technical-reference/evidence.md:253` | "(rows `T47` and `T48`)" | "(row `T48` for the known rule)" |

Why they were missed: the roadmap sentences wrap over two lines, so a search by line does not find them. Search by paragraph after the fix.

## Minor

### 2. Two notebooks give wrong reasons for a learned rule's label

- `docs/examples/treatment-rules.ipynb`, cell 21 (index from 0): "`cleverly` reads this pipeline as flexible, warns, and marks that fit experimental unless you mark the pipeline as fixed-terms." All three parts are false. The page's pipeline reads `donsker`, the in-sample fit gives no warning (checked at 2,000 rows), and no marking changes the label. Fix: "The page's pipeline qualifies. That fit reads experimental too, as every learned rule's value does."
- The same notebook, cell 40: the limits are descriptive because the studies "measured fits with more outcomes of each kind in each arm". That cannot be the whole reason now: the estimate's own label withholds the license at any size. Fix: use the sentence of `learned-rules.md`, that a limit cannot be trusted further than its estimate.
- `docs/examples/conditional-effects.ipynb`, cell 33: "No study covers ... the learned rule on a net outcome ... which is why those read experimental." Cell 44 gives the right reason. Fix: take the learned rule out of that list.

Text only, so no fit runs again.

### 3. Two pages say that the limits of a learned rule are licensed

- `docs/technical-reference/point-treatment-tmle.md:3214`: "study licenses the limits on the fits it measured".
- `docs/technical-reference/method-evidence/learned-rule-stacked.md:293`: "Its limits are licensed by the `learned_rule+stacked_report` row ... on the fit that study measured".

No limit of the learned rule's value is licensed, as `validation-methods.md:2072-2074` says. Fix both: "measured the limits; they print as descriptive, because the estimate reads experimental".

### 4. The coverage tables omit their conditions, and two entries say more than the evidence

`docs/technical-reference/point-treatment-tmle.md:2095-2099` and `docs/user-guide/learned-rules.md`, "Why the result reads experimental". The main ranges agree with plan section 2b and findings 3, 7 and 10.

- **Conditions missing.** The numbers hold for about 2,000 rows, 2 covariates, 5 or 10 folds and a known mechanism, and for effects from 0 to .15 on the logit scale (.2 for BIC). They come from a numpy copy of the fit. The pages say only "the package's simulations". The technical page needs the conditions, the guide a short form.
- **"91% to 93% in one case" is in the wrong column of the guide.** The law with no effect for 60% of units gives .920 for the value, .933 against no one and .913 against everyone. So the value's cell is "92% in one case". The .91 belongs to a contrast that the guide's table does not show.
- **"One case" is not the only one.** Plan section 2a.3 has two more with the same kind of model: a rare arm (.925 / .923 / .938) and poor overlap (.886 / .877 / .869, where a known regime alone covers .861). Fix: "with good overlap" in the row, or name the overlap case.
- **BIC, "about 90%" against no one**, holds at 10 folds (.894, .911). At 5 folds it is .967. "10 folds" in the row settles it.

### 5. The guide says that its studies covered as they should, and its own first table says otherwise

`docs/user-guide/learned-rules.md`: "The studies on this page measured fits whose treatment effect was clear, and their intervals covered as they should." The page's first table has the boundary study at .8938 (no effect) and .8948 (weak effect), and the EP section reports 90% with no effect. Fix: "Where the treatment effect was clear, the studies on this page found intervals that covered about as they should."

## Nit

1. **A test that checks little now.** `tests/unit/test_fold_targeted_support.py`, `test_a_learned_rule_over_splits`. It checked that the pooled report of a supported fit with several splits is relabelled. Both reports are now experimental for the family's reason, so it passes with the relabelling removed. No check is lost: `_patch_row(... "repeated")` in the same file still checks the relabelling over 3 splits. Fix: delete it.
2. **Waiver wording.** `/tmp/y/body.md`, `sensitivity.md`: "the page names no learned-rule limit". Its Details block does speak of a rule learned from the data and its average over splits. The page needs no change. Reword: "its one sentence on learned rules, about the average over splits, is unchanged".
3. **Stale comments in tests** that name withdrawn rows as current: `test_learned_rule_contrast_study.py:22-23`, `test_learned_rule_contrast.py:29-30`, `test_learned_rule_in_sample.py:25`, `test_learned_rule_stacked.py:38`, `_learned_rule_support.py:87`.
4. **Stale text beside the label.** `method-evidence/projection-compositions.md:245` says that the EP rule reads experimental "until" a study is registered; for the learned value no study changes it. `docs/user-guide/reading-output.md:323` gives the reminders `one-sided rule` and `one treatment for all` "for a learned rule"; an experimental estimate prints `experimental`, so only the best rule's value can show them.
5. **"X332 withdrew them"** stands on the method-evidence pages, and the roadmap has no entry of that name. "They were withdrawn", with the link that follows, tells a reader the same.

## Not checked

`test_documentation_*`, `test_measured_target_inventory`, the site build and the notebooks' refit cells: they run elsewhere. The covariance term, the study's design and its declared run.

## Remediation

All ten findings are fixed as written at cleverly-tmle `8fead5c7`. The coverage table of the reference page now has the value and the contrast in their own columns, its conditions, and the overlap row. `test_a_learned_rule_over_splits` is deleted. The docs, prose, link, summary and notebook tests pass, and the site builds with `-W`.
