# X97 implementation review 2 (remediation, score-assessment study, registration, docs)

**Verdict: merge after fixes.** No finding needs another full review. B1 and M2 are wording
fixes against artifacts already committed. M1 is a small code change with tests that the
implementer can check alone. A short re-read of the M1 diff is enough.

Counts: 1 blocker, 2 majors, 3 minors, 2 nits.

Scope: `git diff 3f586f8...2f77398` on `claude/project-thread-guuuq5` (bf434dc, 3c00484, 8fb90bd,
a0b8b3d, 804cfea, e958204, b05e00a via 6f59118, 41afebd, 2cc4bd8, 2f77398). No file came from
main. Criteria: plan rev 2.2, the six reviews, `progress.md`, the repo's CLAUDE.md and
`writing-for-readers.md`. I made no edits in cleverly-tmle. For one mutation I changed
`src/cleverly/effect_curves.py` after copying it to scratch with its sha256, restored it, and
checked it (`sha256sum -c`: OK). `git status` is clean in both repos, and scratch is deleted.

**Conditional-projection rerun.** It can be queued at 2f77398. No finding changes a result the
study computes. B1, M2 and every minor are docs or comments. M1 edits `heterogeneity_test` in
`effect_curves.py`, a module the study imports. But only clustered fits reach the changed branch.
The study's only caller of `heterogeneity_test` is `null_2k`/`power_4k` (`hetero_trial`, no
cluster role), and it keeps the chi-square path byte for byte. I still recommend landing M1
first. It is cheap, and then the run's commit is the code that merges.

## Verified, no finding

- **Plan conformance (check 1).** Every remediation item of `impl-review.md` is built (F1 to F4
  and the three nits). The study files, oracle, pilot, design test, regenerate docstring and red
  route follow rev 2.2 (S1 to S4, B1, B2, N1), and so do the registration, descriptions and
  `EXEMPT_STUDIES` edits under Eric's OK. The conditional-projection fresh declaration follows
  5.2 steps 1 to 3: the pilot diff touches only CSV lines 32 to 34, and the design test pins
  0.9617, 0.7792 and the three ratios. The docs table of plan section 6 is done, apart from
  items that are deferred on purpose: the conditional-projection page and its grid wording wait
  for the rerun. The plan's roadmap X97 section was not added. The reason given is that
  `test_roadmap_layout.py` holds open items only, and I accept it. Nothing outside the plan
  changed.
- **Remediation code (check 2), traced.**
  - `check_targeting_settings`. On route 1, `targeting_curve(..., targeting_scheme="fold" |
    cv_evaluation=True | n_bootstrap=20)` reaches `TMLE(**kwargs)` and then the refusal, before
    `fit`. Route 2 calls the same helper through `_ate_kwargs`. `_check_score_settings` already
    covers the same five settings for `assess_score`.
  - Support routing. A single `configuration` dict feeds both `score_assessment_codes` and
    `score_assessment_support`, with `reduced_span` read from `span["reduced"]`. The paired codes
    are a superset of the single codes, so a reduced fit makes every row experimental.
  - Log-ratio retry. A fit that settles on the full span leaves the loop unchanged. The retry
    starts from the best round, and the `solve` closure reads the current `dropped`. A fit is
    accepted only when shift <= `_UNSOLVED`, `out_of_span` <= 1e-3, and every original numerator
    passes `rule_ratio_at(..., "scaled_var") <= 1`. That ratio is invariant to column scale, and
    it uses cluster units and normalised weights. The loop breaks after the first success.
    Otherwise the `DataError` fires. T17's "after 3 rounds" is 1 full round plus 2 reduced
    rounds.
  - The cluster rank guard `q > J - 1` matches the rank of a centred cluster-sum covariance.
    The reference, though, is wrong (M1).
- **Tests (check 3).** I ran `test_score_assessment_tmle`, `_design`,
  `test_conditional_projection_design` and `test_targeting_curves`: 239 passed. I ran
  `test_conditional_contrast`, `test_support_rows` and `test_study_provenance`: 674 passed.
  `python -m tests.prose` exits 0. Mutation: I hard-coded `"reduced_span": False` in
  `score_assessment`, and T18 failed (`experimental` != `supported`). The implementer's T7(c)
  and T18 mutations are built into the tests, and each fails when the claimed component is
  wrong.
- **Registered numbers (check 4).**
  - Every `sha256` and `study_module_sha256` in `manifest.json` verifies on the 2f77398 tree.
    The run log's commit is 804cfea with a clean tree. Since then the only `src` changes are
    the `ScoreAssessment` docstring (2f77398) and the `EXEMPT_STUDIES` entry, and neither can
    change a result.
  - These quoted numbers match `properties.csv`, `comparison.csv`, `summary.csv`, the oracle
    CSV, `theory_bias()` and `n_rule()` exactly at the printed precision:
    - the 32 calibration rows' SE ratios (0.989 to 1.017) and coverage (0.948 to 0.953);
    - the test's size and power (0.050 and 0.896), the DR rows within 0.11 SD, and the plug-in
      at 4.0 to 49 SD;
    - the control ratios 3.03, 4.38 and 0.263, and every reduced-span count and coverage
      (27/15,200, 49/15,200 and 155/2,000; 0.857 to 1.000);
    - the theory biases 0.118, 0.118, 0.084 and 0.051, with measured 0.111, 0.127, 0.088 and
      0.051;
    - the pilot 1.047 against the oracle 1.026, and the family 0.920 at the cap;
    - the accuracy table and the Measured values table.
  - The exceptions are B1 and minor 2.
- **Reduced-span fits reported as experimental (check 5).** The method page, the External
  scores section, the natural-extension row (au) and `SCORE_REASONS["reduced_span"]` all present
  them as experimental, outside the supported evidence. None of them cites the reduced-span
  coverages as support. See minor 3 for what the page should add.
- **N1.** It is accurate. On law H, $\tau = 1 + W_1$ lies in span$(1, S)$ for
  `paired_cont_2k`'s and `equal_cont_2k`'s $S$, so the plug-in part
  $\varphi(\tau - \varphi^\top\beta)$ is identically 0 there, and the binary groups see it.
- **Other statistical claims.** These are accurate and state their conditions:
  - in conditional-effects.md, Remainders, External scores (estimands, IC, TMLE, the bound
    $\ge -\operatorname{Var}_n(\tau^*)$, the in-sample and out-of-fold limits, selection),
    Weights/clusters, Refusals and Status and evidence, apart from B1 and minors 1 and 2;
  - the conditions of natural-extension row (au);
  - the index row and the user guide. The user guide's paired reading, sign, external-only
    condition, selection caveat and link to the status page are correct, with plain words.
- **Docs rules (check 6).**
  - Every new paragraph has at most six sentences, and I found no em dash or page narration.
  - Links point at headings that stay.
  - The status facts link their owning page.
  - numpydoc uses `name : type`. `HeterogeneityTest.reference_df` is under `Parameters`.
  - The prose ledger is current.
- **Project rules (check 7).** I found no compatibility code. No recorded hash was rewritten,
  and no provenance revision is needed. The pins are against committed CSVs or exact formulas,
  not library rounding. I found no syntax newer than 3.11.

## Findings

### B1. blocker: the R1 paragraph misstates the run and the sizing

`docs/technical-reference/method-evidence/score-assessment.md:84-90`, with the same attribution
at `:50-55`, `:258` and `docs/technical-reference/conditional-effects.md:617-619`.

- `:88-90` says the run's log-ratio SE ratios "read SE ratios of 1.004, 1.017 and 1.006, at or
  below the oracle's 1.015, 1.013 and 1.004". Two of the three are above:
  `paired_crr_4k_S_risk_difference` reads 1.0170 against the oracle's 1.0133, and
  `paired_crr_4k_SB_risk_difference` reads 1.0061 against 1.0042
  (`score_assessment_oracle.csv`). The conclusion survives: the run's excess over the oracle is
  -0.011, +0.004 and +0.002, against the pilot's +0.015 to +0.034. The sentence as written is
  false.
- `:87-88` says "the gap was recorded rather than priced". Plan rev 2.2 (B2 row) and
  `progress.md` (R1, 804cfea entry) both say the sizing reads the pilot, so `R_CAL` prices the
  excess. The page contradicts the declaration.
- `:52-53` ("because the best-constant term below still inflates the SE ratio at that size"),
  `:258` ("at 2,000 rows the log-ratio intervals did not meet the calibration rule") and
  conditional-effects.md `:619` ("where the best-constant term ... no longer breaks the
  calibration rule") credit the move to 4,000 to the term alone. But the sizing read the pilot's
  1.047, of which the oracle's term accounts for 1.026. By the page's own R1 paragraph, the
  other ~0.021 is not the term. Also, nothing measured the intervals at 2,000. The sizing
  predicted that no R up to 50,000 would pass the family-wise rule (0.920 at the cap).

Smallest fix:

- "In the run the three rows read 1.004, 1.017 and 1.006 against the oracle's 1.015, 1.013 and
  1.004, within about 0.01 of it, so the run does not reproduce the pilot's 0.02 excess."
- "The sizing read the pilot, so `R_CAL` prices the excess."
- Reword the n move as "the pilot's SE ratio of 1.047 (the oracle's term 1.026 plus the R1
  excess) predicted that no R up to 50,000 meets the family-wise rule", in all three places.

Docs only. It does not touch conditional-projection inputs.

### M1. major: the few-cluster heterogeneity test's F(q, J - 2) reference is anticonservative for q > 1

`src/cleverly/effect_curves.py:173-204` (`heterogeneity_test`, bf434dc). The statistic is
$J\bar u^\top S^{-1}\bar u$ on cluster sums, a Hotelling $T^2$, and it is referred to
$F(q, J-2)$ after dividing by $q$. Under the idealised law (iid normal cluster totals), the
exact law is $T^2(\nu-q+1)/(\nu q)\sim F(q,\nu-q+1)$. The library already uses that law in
`longitudinal/structural.py:1185-1198` (`_wald_pvalue`). The shipped rule is exact only at
q = 1.

- Size at nominal 0.05 under that law, computed exactly with $\nu = J - 1$: J = 5, q = 2:
  0.072; J = 5, q = 3: 0.182; J = 5, q = 4: 0.456. The rank guard allows q = 4 at J = 5. J = 20,
  q = 5: 0.110; J = 39, q = 10: 0.156.
- My simulation through `influence_covariance` (20,000 draws) agrees: J = 5, q = 3 gives 0.181;
  J = 20, q = 5 gives 0.112.
- `progress.md`'s reasoning ("Hotelling-type ..., so `stat / q` is referred to `F(q, J - 2)`")
  does not follow from Hotelling. The Stata convention it cites is known to be liberal as q
  approaches J.
- The tests (`test_conditional_contrast.py:418-466`) pin the formula, not the size.
- The docs still say chi-square: `conditional-effects.md:15` and `:149-150`, and the user guide
  `:90-91`. Neither page mentions the F reference or the new rank refusal.

Smallest fix:

- Reuse `_wald_pvalue`'s Hotelling form with $\nu = J - 2$, which gives $t^2(J-2)$ at q = 1 and
  so keeps duality with the coefficients' intervals. Refuse when $q > \nu$.
- Add a test of the reference at 5 and 20 clusters with q >= 2, and a small size test on normal
  cluster totals.
- Update the two docs pages.

It touches `effect_curves.py`, which the conditional-projection study imports, but only the
clustered branch. That study's heterogeneity groups are unclustered, so no result moves.

### M2. major: the comparator sentence is false for DRTester's BLP

`score-assessment.md:12-15`, `validation-grid.md:88`, `technical-reference/index.md:37` and
`evidence.md:581` say EconML's `DRTester` reports no interval and "no published implementation
computes these quantities". I read `econml/validate/drtester.py` in the 0.16.0 sdist from PyPI,
in scratch, now deleted. `evaluate_blp` (`:468-499`) fits
`OLS(dr_val, add_constant(cate_preds_val)).fit(cov_type='HC1')` and returns the slope with
`errs` (its standard error) and `pvals`. That is a single model's calibration slope on the
difference scale, from cross-fitted DR pseudo-outcomes, with inference. Plan section 0 also
lists `evaluate_blp`.

The absence of a comparator still does not block the row (CLAUDE.md). The pages misstate the
landscape, though.

Smallest fix: "EconML's `RScorer` (0.16.0) reports a point score per model. `DRTester`'s BLP
(0.16.0 to 0.17.0) reports one score's calibration slope with an OLS standard error on DR
pseudo-outcomes, a one-step without the TMLE. Neither reports a risk difference or a paired
risk, and no comparison was run." Make the same change in all four places.

Docs only. It does not touch conditional-projection inputs.

### Minor 1: "seven calibration groups" is six

`score-assessment.md:69`, `validation-grid.md:88` ("32 rows over seven groups") and
`evidence.md:581`. `properties.csv` has calibration cells in six groups: `paired_2k`,
`paired_trial_2k`, `paired_cont_2k`, `equal_cont_2k`, `single_crr_4k` and `paired_crr_4k`.
`power_cont_2k` (R = 1,000) has none.

Fix: "six". Docs only.

### Minor 2: the bias ranges quoted for the best-constant term are loose

`conditional-effects.md:134` and `score-assessment.md:259` say "0.09 to 0.13 SD on the
log-ratio rows at n = 4,000 and 0.05 SD on the difference scale at 2,000", and `:259` adds
"with correct nuisances".

- The log-ratio DR row `paired_crr_dr_4k_SB` reads 0.081.
- The difference-scale rd rows read 0.026 to 0.051.
- The spline GLM is not the true model, since the law has $\sin\pi W_3$.

Fix: "0.09 to 0.13 SD on the calibration groups' log-ratio rows (0.08 to 0.10 on the DR rows),
and 0.03 to 0.05 SD on the difference scale", and "consistent" in place of "correct". Docs
only.

### Minor 3: the reduced-span section understates a coverage signal and omits that gated cells include these fits

`score-assessment.md:166-178` and `:261` say "the counts are too small to measure coverage".
The paired row's 42/49 (0.857) has a one-sided binomial p of 0.011 against 0.95, and its 99%
Clopper-Pearson interval is 0.685 to 0.957. The reduced fits are a selected set (hard draws),
so nominal coverage is not expected there. That is the reason they read experimental, and the
page should say so.

The page also does not say that the gated cells include these fits: 27 and 49 of 15,200 in the
supported log-ratio groups, and 155 of 2,000 (7.8%) in `paired_crr_dr_4k`'s gated bias cells.
Dropping the 49 moves `paired_crr_4k` paired coverage from 0.9482 to about 0.9485, so no verdict
depends on them.

Fix: give the 99% interval of the paired row, say it is consistent with under-coverage on this
selected subset, and add one sentence that the gated cells include them, with their shares.
Docs only.

### Nits

1. `src/cleverly/study.py:5353`: `len(compare)` raises a bare `TypeError` for a non-string
   scalar such as `compare=5`, where it used to raise the refusal. Guard with
   `isinstance(compare, Sequence)`. This is in `study.py` on the `assess_score` path, but only
   on an error branch, so no conditional-projection result moves.
2. `conditional-effects.md` Refusals table: the row "`compare=` a sequence of columns" should
   say "of two or more". A one-element list now raises `DataError`.
