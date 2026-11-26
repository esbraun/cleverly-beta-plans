# X117 PR 3 implementation review (independent, adversarial)

Branch `claude/x117-learner` (commits `24eae057e`, `720b2b75d`) on `claude/project-thread-p970c8`.
Reviewed against the code at the branch head, the cited tests and study pages, plan rev 2 (PR 3) and
the plan review. Nothing was edited or committed.

## Verdict

**Fix, then merge.** The page is well organized, its citations resolve, and most construction
claims match the code. One roadmap blocker: the commit marks X117 delivered when part (d) does not
exist and parts (a) to (c) are not merged. Six majors: four statements are false as written, and
two state an oracle or evidence claim more strongly than its source supports. All are text fixes.
No code change is needed.

## Checks run

| check | result |
| --- | --- |
| `ruff check .`, `ruff format --check .` | pass (2,746 files formatted) |
| `python -m tests.prose` | no finding on the new page in the judged list. The page has 8 sentences over 30 words (longest 37, line 41), which is advisory |
| Sphinx `-W --keep-going -b html docs /tmp/claude-0/docsrev3` | build succeeded, 0 warnings |
| `pytest tests/unit/test_documentation_links.py test_docs_map.py test_documentation_capability_map.py test_roadmap_layout.py test_documentation_prose.py` | 5,576 passed (see the end of this file) |
| every cited test module and class (14 modules; `TestLibrary`, `TestSuperLearner`, `TestTheSimplexLeastSquaresMetaLearner`, `TestARefitReplacesTheEarlierFit`, `TestTheInnerSplitDoesNotReadHeldOutRows`) | all exist |
| every linked heading (`#learned-rules` and its three level-4 subsections, `#contract`, `#few-clusters`, `#nuisance-model-quality`, `#the-density-route`, `#the-ep-learner`, `#hazard-learners`) | all exist |
| `grep X117 docs/` | only the new delivered row names X117 |

## Blocker

### B1. X117 is marked delivered, but part (d) does not exist and (a) to (c) are unmerged

The delivered row claims "(d) the study pages grouped by method family in the index and the grid,
with a test that places every page once (the family navigation pull request)". The roadmap section
and the table row for X117 are removed. However:

- `git log claude/project-thread-p970c8..claude/x117-nav` is empty, so PR 2 has no commits. No
  family test exists in `tests/unit/test_method_evidence.py`.
- PR #815 (`claude/project-thread-p970c8`, parts a to c) is **open**, not merged (REST
  `pulls/815`: `state=open`, `merged_at=null`). The row cites #815 for (c) only, but #815 carries
  (a), (b) and (c).
- Plan §4 item 4: "PR 3 is the row's last merge". As committed, merging this branch would publish a
  delivered claim for (d), which has not been built.

**Fix:** either (i) hold the roadmap commit until PR 2 merges, then name PR 2's number for (d) and
#815 for (a) to (c); or (ii) in this PR, keep X117 on the roadmap with only (d) open, and move it to
delivered in PR 2. The X94 link and the docs-map entry can stay either way.

## Majors

### M1. "A slot left empty resolves to `SuperLearner(..., clip=(0.0, 1.0), ...)`" is not true of every slot or estimator

The quoted call is what `resolve_learner(None, ...)` returns
(`src/cleverly/learners/super_learner.py:819-826`). Several slots and estimators never reach it:

- **Fallback to another slot.** Missingness and intermediate fall back to `treatment_learner`
  (`estimators/tmle.py:2394-2411`). Censoring falls back to treatment
  (`longitudinal/estimator.py:7197`, `:8064`). The pseudo-outcome learner falls back to outcome
  (`:6186`). The DR-TMLE reduced regressions fall back to outcome or treatment
  (`estimators/drtmle.py:1259-1269`). An empty missingness slot beside a declared
  `LogisticRegression()` treatment learner is therefore a logistic regression, not the default
  ensemble.
- **No clip on a regression.** The structural nested mean model's default ensemble clips only a
  classification (`longitudinal/structural.py:618-626`, `clip=None` for regression). SDR and IPSI
  give their pseudo-outcome learner a default with `clip=None` (`longitudinal/estimator.py:10338`,
  `:10709`).
- **A GLM, not an ensemble.** Sequential g-computation and IPW default every learner to a
  main-terms `GLM` (`_Baseline` docstring, `longitudinal/estimator.py:10722-10723`). The parametric
  g-formula defaults to `GLM()` (`longitudinal/gformula.py:1487`).
- **Another fold count.** A-TMLE passes its own `inner` count (`estimators/atmle_result.py:864`).

**Fix:** "A slot left empty takes its fallback slot's learner where it has one (missingness,
intermediate and censoring take the treatment learner; the pseudo-outcome learner takes the
outcome learner). Otherwise `resolve_learner` returns `SuperLearner(...)`. The exceptions are the
sequential baselines and the parametric g-formula, which default to a main-terms `GLM`, and the
SDR, IPSI and structural regressions, whose default ensemble is unclipped." Link the method pages
for the details rather than listing every case.

### M2. "Any other unclustered fit keeps its support row's label whatever learner it uses" is false

A `SupportRow` can pin learner classes, and `matches` requires them
(`_support.py:1632`: `all(learners.get(role) is cls ...)`). Two families of rows do this:

- `G29.*`, the parametric g-formula, pins `GLM` for outcome, treatment and censoring
  (`_support_rows.py:5700-5754`).
- `G56.*`, ratio trimming on LTMLE and SDR, pins `LinearRegression` for outcome and pseudo
  (`_support_rows.py:7154-7171`).

So a g-formula fit or a `ratio_trim` fit with any other learner matches no row and reads
experimental, at any cluster count. The sentence also says "unclustered" where it means every fit
off the `t` tier, which includes clustered fits from 40 clusters up and fits below the floor.

**Fix:** "Two more row families pin the learner class: the parametric g-formula rows require `GLM`,
and the ratio-trim rows require `LinearRegression`. Every other fit off the $t$ tier keeps its
row's label whatever learner it uses, so the rate and Donsker conditions are the analyst's to
judge."

### M3. The L1 path is listed among "parametric learners with a stacked score", but it has none

The section opens with "Three learners are parametric fits whose score an estimator can stack with
its own". `_l1_logistic.py` fits a penalized path for the `strategy="lasso"` candidates of
`CTMLE` (module docstring, lines 1-6). No estimator stacks its score, and the page's own "used by"
cell names candidates, not an interval. A penalized fit at a selected penalty is not a fixed
parametric model in the sense the section uses for `GLM` and `ParametricOutcome`.

**Fix:** move the L1 path to "Other learners", or retitle the section "Parametric and penalized
logistic learners" and say that only `GLM`, `ParametricOutcome` and `ParametricMechanism` give a
stacked score. In the checks table, also cite the `glmnet` parity rows in
`tests/unit/test_ctmle_sequence_witness.py`: that is external evidence for the L1 path, and the
page currently cites only the frozen-solver comparison.

### M4. The oracle paragraph drops conditions, and its log-likelihood claim rests on a source nobody read

- `docs/references.md` records that Polley (2010) Theorem 1 "assumes bounded data, squared-error
  loss, and **a finite grid of metalearner values**". The page states the result for "the weights
  that minimize the cross-validated risk over the simplex". Those weights are what SLSQP returns
  on the continuous simplex (`_solve_cc_ls`, `_solve_nnloglik`), not a finite grid. The page also
  omits the usual condition on the number of candidates, and the comparison with the oracle
  trained on $n(V-1)/V$ rows. As written, "covers `"cc_ls"`" is stronger than Theorem 1.
- The log-likelihood statement, "the bounded-loss form applies", is the only support for
  `"nnloglik"` and for the classification `"discrete"` selector, which is the default on every
  binary nuisance. It is cited to van der Laan, Polley and Hubbard (2007), and the new references
  entry says that source "was not read first-hand". Elsewhere references.md does not build a claim
  on an unread source: Hayes and Moulton (2009), Newey and McFadden pp. 2111-2112, and Kennedy's
  published locators are each marked unread and used for nothing. The DOI landing page shows only
  the abstract, so this review could not verify the theorem either. Under CLAUDE.md, "missing
  fundamental theory blocks only the claim it affects", so the claim must be marked as unverified.
- Even granting a bounded-loss oracle inequality, its constants depend on the loss bound and on a
  variance bound for the log-likelihood loss. With predictions floored at $10^{-9}$ these are very
  large, and the asymptotic statement says nothing at practical $n$. The page reads "is bounded
  here only because of the clip", which a statistician may take as a usable guarantee.

**Fix:** state Theorem 1's conditions as references.md records them: bounded data, squared-error
loss, folds independent of the data, and a finite grid of weights. Say the package solves on the
continuous simplex, which the theorem covers only through a grid approximation the package does
not state. For `"nnloglik"`, write that the package applies the bounded-loss oracle inequality
attributed to van der Laan, Polley and Hubbard (2007), that the project has not read that source,
and that the bound the clip gives has constants large enough to make the statement asymptotic
only. Better still, read and cite the source of the general bounded-loss inequality (van der Laan
and Dudoit 2003; van der Laan, Dudoit and van der Vaart 2006). The `SuperLearner` docstring has
the same gap. Note it in this PR, and leave the code unchanged.

### M5. The checks table claims tests that do not exist (default-library settings)

The row "the default library | the three named candidates **with the declared settings**" cites
`TestLibrary`. `TestLibrary` asserts the three names, `isinstance` of the regression classes
(`HistGradientBoostingRegressor`, `RandomForestRegressor`, `Pipeline`), name disambiguation, and
refusals (`tests/unit/test_learners.py:797-843`). No test asserts 200 iterations, learning rate
0.05, 15 leaves, 300 trees, the `Cs` grid, `saga`, or the classification classes. A grep of
`tests/unit` for `max_leaf_nodes`, `n_estimators.*300` and `logspace(-3` finds nothing.

**Fix:** "the three named candidates and their regression classes, and the library's naming and
refusal rules". The settings paragraph should cite `default_library` in `library.py`, which it
already names, as the source.

### M6. "Data-adaptive learner" is used as the package defines it, but the page never says how

The label paragraph turns on whether a learner is "adaptive". The code decides this by exact class,
and a statistician would not guess the result:

- `learner_family` counts as parametric only an exact `LogisticRegression`, `LinearRegression` or
  `GLM`, or a class with the `cleverly_learner_family = "parametric"` marker. `Ridge(alpha=1)`,
  `LogisticRegressionCV`, any subclass and any unknown class are adaptive
  (`_support.py:596-621`).
- On the $t$ tier, `nuisance_family` also counts as parametric a `SuperLearner` whose candidates
  are all parametric, and a `Pipeline` of `PolynomialFeatures`/`StandardScaler` before a parametric
  step (`_support.py:713-735`). The AdaptiveIPTW and in-sample learned-rule keys use
  `learner_family`, which treats both of those as adaptive (`_support.py:864`, `:901-913`).
- The page says those two families "read the learner family in their own support key". It never
  says the consequence: an adaptive learner matches no row, so the fit reads experimental (the
  AdaptiveIPTW rows need `parametric`/`fixed_basis`, and T43 needs both families `parametric`,
  `_support_rows.py:1137-1146`, `:3305-3325`).

**Fix:** add two sentences: the package's test for "parametric" (exact classes, the marker, and on
the $t$ tier the all-parametric Super Learner and the fixed-basis pipeline), and that an adaptive
learner in AdaptiveIPTW or the in-sample learned rule matches no row and so reads experimental.
Link `learner_family` and `nuisance_family`.

## Minors

1. **Inner-split check misdescribed.** Row "the inner split | flipping a held-out outcome moves no
   inner split". The test flips a held-out row's **treatment**, the recorded learner's target. Its
   docstring says a `Y` flip would be vacuous (`test_fold_policy_rules.py:440-452`). Fix: "flipping
   a held-out row's target moves no inner split of the fold that holds it out, and does move the
   others".
2. **Fallback chain.** The `"nnloglik"` row says it falls back to `"cc_ls"`, and `"cc_ls"` can in
   turn fall back to the discrete selector (`_solve_nnloglik` calls `_solve_cc_ls`). Fix: write
   "`"cc_ls"`, and through it the discrete selector".
3. **Fold count and splitter.** `resolve_n_folds` caps the inner folds at the rarer class count
   and at the cluster count (`crossfit.py:1175-1180`). A regression with clusters uses the grouped
   `random_partition`, not `StratifiedGroupKFold`. The parenthetical in step 1 reads as if every
   grouped split were stratified. Fix: say both.
4. **Clusters inside a candidate.** "So no candidate is scored on a row of a cluster it trained on"
   holds for the ensemble's scoring. The lasso candidates choose their penalty by their own 5-fold
   CV, which never receives `groups`. `_cross_validate` passes none, and `accepts_groups` is
   `False` for all three default candidates (checked under scikit-learn 1.9.1). Add one sentence.
   The few-cluster study measured this behaviour, so no label changes.
5. **Weights.** A learner whose `fit` takes `**kwargs` also receives the weights. A learner that
   takes none is fitted unweighted, with a `UserWarning` outside the ensemble and silently inside
   its cross-validation (`_fitting.py:268-280`; `warn_unweighted=False` at
   `super_learner.py:484`). `groups` reaches only a `fit` that names it. State the unweighted
   fallback, which matters for the weighted-population claim in the checks table.
6. **Odds guard.** "Truncates no finite ratio the package reports": reading $\hat u$ below
   $1 - 10^{-12}$ caps every ratio at about $10^{12}$, so it does truncate finite ratios above
   that. The phrase comes from the module docstring. Fix: "caps the ratio near $10^{12}$, far above
   any ratio a fit that passes the positivity checks reports". "Two of its rules are stated only
   here" is also unclear: the docstring states both. Write "stated on no other page".
7. **Covariate screen row.** "Each part of the screen, each with a mutation control that fails" is
   overstated. Determinism, floor, reporting and refusal tests have no mutation control. Fix: "each
   component of the screen (partialling, interactions, spline basis, floor) with a mutation control
   that fails".
8. **Hazard learners.** "Selected by cross-validated partial likelihood": a library of more than
   one member holds `CoxHazard` only, and a `StratifiedNelsonAalen` can only be a one-member
   library (`continuous-time-survival.md:62-63`). Fix: "Cox models, selected by cross-validated
   partial likelihood, and stratified Nelson-Aalen estimators as a one-member library".
9. **Rate statement.** "The product of the outcome and treatment errors is $o_P(n^{-1/2})$": say
   the product of their $L_2(P_0)$ norms. Over time, and with missingness or censoring, the
   condition covers the other mechanisms too. Cross-fitting removes the Donsker condition but
   still needs $L_2$ consistency. Cross-fitting is the default for TMLE, LTMLE and survival, not
   for every estimator: `CTMLE` selection has its own folds, and the baselines fit in sample.
10. **Fit count.** "Trains each library candidate fifty times on the inner folds": add "and ten
    more times on each outer training set", or write "sixty times".
11. **Delivered-row wording.** "(the family navigation pull request)" is not a locator. Give a
    number once one exists (see B1). The rest of the row's wording is in line with the X112 and X113
    rows.
12. **References entry.** The bibliographic data agree with the publisher's landing page:
    *Statistical Applications in Genetics and Molecular Biology* 6(1), 2007, DOI
    10.2202/1544-6115.1309, authors van der Laan, Polley, Hubbard. "Article 25" is the usual
    citation, but the landing page does not show it. The "not read first-hand" marking fits the
    file's convention ("This project did not read ..."). The finding is in M4: the page relies on
    the entry anyway. Consider "This project has not read this source" for consistency with the
    Hayes and Moulton entry.

## Capability map, matrix row, docs map

- **Capability map.** The row "How do I use my own scikit-learn models?" gains a theory link, and
  `MAP_ROWS` maps "Nuisance learners" to it. No other family uses that question, so the uniqueness
  check holds. The question is a reasonable reader entry to the page. Fine.
- **Matrix row.** The theory cell cites Polley (2010) Theorem 1 and van der Laan, Polley and
  Hubbard (2007) "for the Super Learner oracle result"; apply M4 here too ("bounded-loss form, not
  read"). The "external provenance" cell lists R analogues. None of them is run as a parity
  fixture except `glmnet` (`test_ctmle_sequence_witness.py`) and `prescreenW.g` (read from source,
  references.md:878). That is acceptable for a provenance column. Consider "analogue" for the
  `SuperLearner` meta-learners so that no reader takes them for comparators. The evidence cell's
  study labels (reporting, gated) match the study pages.
- **docs_map / README / notebooks.** `TR + "nuisance-learners.md"` joins the "nuisance learners"
  area. The `docs/README.md` row and the twins notebook row are accurate: the notebook builds two
  `SuperLearner` objects.

## Claims checked and found accurate

Learner contract and string refusal (`_validate_learner`; contract test slots); seeding
(`seed_unset`, two-global-seed test, SAGA probe); default-library members and settings (against
`library.py`); the five Super Learner steps; the risks and the $10^{-9}$ clip (`_risk`); the
meta-learner table (`_combine`, `_solve_*`), including the `"cc_ls"` risk-exceeds fallback;
one-vs-rest normalization and the uniform row; the `cv_risk` loss following the task; the `"nnls"`
witness; the `GLM` families and aliasing; the `ParametricOutcome` Newton and conditioning
refusals; the L1 objective and the KKT $10^{-10}$ acceptance; the binned-density construction and
its attribution (Díaz Muñoz and van der Laan 2011, Section 2; the polygon reading as the
package's own); classifier-ratio unit splitting and grouped inner folds; the covariate screen with
the treatment held fixed; the $t$-tier rule (`_adaptive_qualifiers`,
`adaptive_nuisance_shortfall`, `ADAPTIVE_LEARNER_CELLS` = T11.stacked, G07); the four study
descriptions (`few-cluster-adaptive-learners` reporting, `mtp-density-tails` gated with an oracle
hazard, `learned-weighted-point-treatment-tmle` gated with the unweighted plug-in control,
`learned-rule-learners` gated with blip and weighted classification).

## Test run

`pytest -q -n 8 tests/unit/test_documentation_links.py tests/unit/test_docs_map.py
tests/unit/test_documentation_capability_map.py tests/unit/test_roadmap_layout.py
tests/unit/test_documentation_prose.py`: 5,576 passed in 36 s. `test_method_evidence.py` was not
run to completion here: a combined run hit this session's time limit. PR 3 does not touch the
study pages.
