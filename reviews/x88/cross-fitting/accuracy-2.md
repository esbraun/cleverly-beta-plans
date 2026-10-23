# X88 wave B: accuracy review 2 of the cross-fitting rewrite

Branch `claude/project-thread-ejbx32`, HEAD `07f6115` (round 1 reviewed `e8e9559`). The reviewer
read `CLAUDE.md`, the accuracy-review section of `docs/development/writing-for-readers.md`,
round 1 (`accuracy-1.md`), the amended key, the reader's view (`render/r3`, identical to a fresh
render of HEAD), `git diff e8e9559..07f6115`, the callback and `EXPECTED_REFIT_CELLS`, and checked
the changed claims against `src/cleverly`, the technical reference, the stored outputs, the probe
logs and the point-treatment example. Working tree clean; no tracked file was edited.

**Verdict: REVISE.** No fit, seed or draw changed, and 14 of round 1's 16 findings are fixed.
Two new problems need fixing. CI lint fails on the notebook (finding 1), and a new Go-deeper
sentence about the shuffled-offer check is false (finding 2). Three smaller fixes restore claims
or conditions the persona edits lost. Every main-path fix below is budget-neutral: the net change
is −1 word (1,994 → 1,993 of 2,000 by `scripts/render_for_reader_review.py`; rerun it after the
edit).

## Round 1 findings

| # | status | current text / note |
| --- | --- | --- |
| 1 team-count rule | fixed | "with 3 to 9, that wider one marked experimental; with fewer than 3, a point estimate only" (`_inference_status.py`: 40, 10, 3) |
| 2 "both strengths that large" | fixed | "a confounder with both strengths below that cannot erase the effect"; callback asserts `tipping < robustness["rva"]` (0.208 < 0.398) |
| 3 plasmode and team dependence | fixed | heading "though here only for teammates whose outcomes are independent"; reading "the simulated outcomes have no team effect at all ... The clustered simulation study above tests the dependence shown earlier" |
| 4 withheld SE ratio condition | fixed | "The simulated effect differs from patient to patient, and the refits keep the same patients ..." |
| 5 single-split silence | fixed | sentence and both vacuous assertions removed. Nit: the comment "The median-rule fit prints the limit line, and the single-fit bound does not." in `_check_refutation` is now half stale |
| 6 unbounded-outcome advice | fixed | estimate code comment now says fit in sample "and use models that cannot memorize their rows" |
| 7 verdict reason | fixed | "no simulation study backs `random_common_cause` for any fit, or `subset` for boosted models and 5 refits"; callback comment corrected |
| 8 "about twice" | fixed | "at least about twice ... to pull the interval's lower limit to zero" |
| 9 E-value reading | fixed | "If both links were equally strong, each would need ..."; ends "Neither the E-value nor the robustness value shows whether such a confounder exists." |
| 10 gain | fixed | "rises by 145% (a gain of 1.4480)" |
| 11 team variance | fixed | "$m/n^2$ times the sample variance, with divisor $m-1$, of the $m$ team totals" matches `inference.md` Clusters |
| 12 "removes the dependence" | partly | reading fixed ("A repeated fit costs one fit per split"), but the new heading says "so the result does not hang on one split" (finding 6, nit) |
| 13 "only because" | partly | the sentence was deleted, not fixed, so the in-sample ESS lines are still printed with no reading (finding 3) |
| 14 benchmark witness | fixed | each bound's `(cf_y, cf_d)` equals its record's, bias recomputed to 1e-9, four distinct biases |
| 15 RV checks in fast tier | fixed | `sensitivity` (no refit) and `sensitivity-benchmarks` (refit); `_check_robustness` is called from `check`; `EXPECTED_REFIT_CELLS` updated |
| 16 exact float equality | fixed | `np.isclose(..., rtol=1e-12)` committed; no callback line exceeds 100 columns |

## Outputs: no fit, seed or draw changed

I compared every code cell's source and stored output between `e8e9559` and `07f6115` (script in
the reviewer's scratchpad, `acc2/cells.py`). The only output changes are three:

- The estimate cell's provenance timestamp.
- The `team-clusters` label "ID of the team study description (new, since the outcome changed):
  7df34d840b4e8d1a". The old two lines with the same fingerprint were replaced, and the table is
  unchanged after the column renames.
- The old `sensitivity` output split in two. `sensitivity` keeps the RV, RVa and $\nu^2$ lines
  under the new label, and `sensitivity-benchmarks` holds the benchmark table and the 0.208,
  byte-identical to the old lines.

The refutation cells now run after the benchmarks, and `fold-check`, `repeated-*`,
`bounded-truth`, `team-plasmode`, `evalue` and `team-surface` print the same bytes, so the move
changed no draw. The other source edits are comments, a docstring, the column names, and one
print re-wrap.

Tests: the fast tier passes (`-k cross-fitting`, 5 passed, run by this reviewer). The slow-tier log
`scratchpad/exec/slow3.log` (written 14:08, after the 14:06 commit, clean tree) shows
`1 passed in 146.78s`.

## Findings

### 1. CI lint fails on the notebook (blocking)

- Cells: `team-clusters` (line 61) and `bounded-truth` (line 17).
- `ruff check .` reports E501 on both lines (102 and 101 columns), and `ruff format --check .`
  reports the notebook would be reformatted. The commit hand-unwrapped `print(f"  {bias.name} ...")`,
  which `e8e9559` had in ruff's wrapped form, and added the long `print("ID of the team study
  description (new, since the outcome changed):", ...)`. CI runs both commands
  (`.github/workflows/ci.yml` lines 22 and 23).
- Fix: `ruff format docs/examples/cross-fitting.ipynb`. I checked on a copy that this clears both
  E501 errors. Only code layout changes, and no output does.

### 2. The shuffled-offer check does not need a second outcome (should fix, Go deeper)

- Cell: `bounded-reading`.
- Text: "The point-treatment example also runs a shuffled-offer check, which needs a second outcome
  that the offer cannot affect. These data hold only the score, so this page skips it."
- Wrong: this merges two checks. The shuffled-offer check (`placebo`) permutes the offer and needs
  no extra outcome. The check that needs an outcome the offer cannot affect is the negative
  control. The base page said both separately.
- Evidence: `docs/examples/point-treatment-tmle.ipynb` `refutation-heading`: "`placebo` shuffles
  the offer, so the estimate should be about zero". `refute.py` `DEFAULT_TESTS` includes
  `"placebo"`. `_interpretation.py` `_POINT_READINGS` has separate `placebo` and
  `negative_control_outcome` rows. The ledger rows `affef4ed` ("placebo left to the point-treatment
  tutorial"; "negative control needs an unaffected measure") list them as two claims.
- Fix (no budget): "The point-treatment example runs the shuffled-offer check (`placebo`), so this
  page leaves it out. A check on an outcome the offer cannot affect needs such a second outcome,
  and these data hold only the score."

### 3. The in-sample effective sample sizes are printed with no reading (should fix, main path)

- Cell: `assessment` output, the last two lines ("in-sample fit, effective sample size, treated:
  1235 of 1379 (0.90)" and the control line), and `assessment-reading`.
- Wrong: round 1's finding 13 sentence was deleted, so the main path prints higher in-sample
  ratios (0.90/0.92 against 0.83/0.90) and never says why. A reader can take them as better
  overlap. The ledger row "in-sample more even; ...; no reason to prefer: kept (main) and Details"
  is no longer true of the main path. The Details sentence ("higher than the out-of-fold one on
  all 200 draws") gives the probe number without the reason.
- Fix (+16 words): add to the first paragraph of `assessment-reading`: "The in-sample fit's larger
  effective sample sizes come from overfit probabilities near each patient's actual offer." Cut
  `estimate-reading`'s "The team section below shows what changes when patients share teams."
  (−11; the next heading but one is that section, and the sentence before already gives the
  condition). The alternative is to delete the in-sample print loop and put the sentence in the
  Details. That needs a re-execution, and it leaves the main path silent on why the in-sample fit
  should not be preferred on this check.

### 4. The plan no longer says that declaring teams does not fix team-level confounding (should fix)

- Cells: `plan` (before: "if it also swayed the offer, declaring teams would not remove that
  bias"; now dropped) and `surface-heading`.
- Wrong: the ledger row (title, "with U→A no cluster declaration removes the bias") and note 1
  ("The plan cell keeps both halves") say it is kept. It is not on the page. The interpret cell
  now tells the reader "Where patients share teams, declare the team column on the same fit". On
  its own, that can read as the remedy for team effects of every kind.
- Fix (no budget, Go deeper): `surface-heading`, after "What if team practice did sway who got
  the offer?", add "Then the team would be a confounder, and declaring the team column would not
  remove that bias." Update the ledger row and note 1 to "moved to Go deeper (surface-heading)".

### 5. "The outcome model misses that team pattern on purpose" (minor, main path)

- Cell: `team-clusters-heading`; also its Details.
- Text: "The outcome model misses that team pattern on purpose, and the estimate stays right
  because the correction step leans on the treatment model, which matches how the data assign
  offers."
- The second half is right: the treatment model is the true one, `expit(0.3 W1 + 0.6 W2)`
  (`clustered_dgp`), so the targeted estimate is consistent with a wrong outcome model. The first
  half is misleading. The team factor is not recorded, so no model of the offer and the two
  characteristics can capture the team-by-team pattern. The ATE does not need it to, because its
  outcome regression is $E[Y\mid A,W]$, averaged over teams. The outcome model is wrong for a
  different reason. The logit has $0.6u + 8.0\,a u$, so averaging over the team factor flattens
  the characteristics' slopes far more in the offered arm than in the other. Then $E[Y\mid A,W]$ is
  not a main-terms logistic model. The Details sentence ("enters ... through an interaction with
  the offer, which the main-terms logistic outcome model cannot represent") has the same gap.
- Fix (−3 words): "The outcome model is deliberately too simple, and the estimate stays right because
  ...". Details (no budget): "The unrecorded team factor enters the true outcome through an
  interaction with the offer, so, averaged over teams, the characteristics move the outcome
  differently in the two arms, which a main-terms logistic outcome model cannot represent."

### 6. Smaller accuracy fixes (minor)

All are budget-neutral or outside the budget; together with findings 3 and 5 the main path changes
by −1 word.

a. `identify-reading`: "That needs two helper models (`required nuisances`)". The averaging
   formula just stated needs only the outcome model. `required_nuisances` lists "which nuisance
   estimates enter the influence function" (`targets/base.py`), so it is the estimate that needs
   both. Fix (+1): "The estimate uses two helper models ...".

b. `identify-reading`: "consistency: the observed score is the potential outcome under the option
   the patient got, so an offer means one thing". The order of cause is reversed. Consistency needs
   one meaning of the offer and does not imply it. Fix (+1): "..., so an offer must mean one
   thing".

c. `interpret`: "where patients not offered averaged 0.39." This is the unadjusted mean of a
   lower-risk group (data cell: `discharge_risk` −0.231 against 0.198), and the page's own
   data-reading shows that such means are confounded. Beside the causal effect it invites "0.39 +
   0.16"; the population's mean with no offer is 0.404 (`truth["ey0"]`). Fix (−6): delete the
   clause. Otherwise qualify it ("..., a lower-risk group, averaged 0.39", +3).

d. `title` (At a glance): "give a standard error 0.73 of its proper size". The 0.73 is the ratio to
   this sample's out-of-fold SE, which is itself 0.93 of the true spread over repeats (Details
   table). Fix (0): "give a standard error 0.73 times the out-of-fold one".

e. `sensitivity-reading` Details: "The bound scales with $\nu^2$". The bias bound is
   $\sqrt{c_y c_d/(1-c_d)}\cdot\sqrt{\sigma^2\nu^2}$ (`omitted_variable.py`, and the callback's own
   recomputation), so it scales with $\sqrt{\nu^2}$. Fix: "The bound scales with $\sqrt{\nu^2}$,
   where $\nu^2$ is the expected squared weight, ...".

f. `plasmode-reading`: "`L2`, the level that gives a verdict". `L3` also gives one
   (`_interpretation.py`: "A verdict needs "L2" or "L3""). Fix: "a level that gives a verdict".

g. `repeated-folds-heading`: "so the result does not hang on one split". Round 1's finding 12 was
   about this same overstatement: the median still depends on which three splits were drawn. Fix
   (Go deeper): "so the result depends less on any one split".

h. Callback nit: the stale half of the `_check_refutation` comment (round 1 finding 5).

## Changed claims checked and correct

- identify-reading: $Y^a$ as the score under option $a$. The plain readings of no interference,
  no unmeasured confounding ("among patients with the same characteristics, who got the offer is
  as good as random") and positivity are accurate. So is "Only positivity ... can be partly
  checked".
- estimate-heading:
  - The weights "one over each patient's probability of the option they got" are the magnitude
    of the clever covariate.
  - The q_bounds sentence matches the refusal in `TMLE._outcome_scale_refusal`: "each fold's
    nuisance is fitted on a scale the rows it predicts helped set". The logistic fluctuation
    rescales to `q_bounds` (summary: "fluctuation: logistic").
  - "Extreme probabilities make extreme weights" is right.
- team-clusters-heading: 200 teams of 15. The 46% is the law's P(u < −0.1) = 0.4602 (`truth.log`).
  The treatment model is the true propensity, so "stays right" holds (but see finding 5).
- assessment-reading: the `PASS` line is the `score.py` verdict "solved the estimated efficient
  score equation", and the interval relies on it. "83% ... 90%" and "0.6%" are right, and the
  slope 0.96 is near 1.
- sensitivity-heading: `cf_y` as the share of the remaining score variation, `cf_d` as the
  confounder's share of the weights' variation (second moment), and the RV as the smallest equal
  strength (`robustness_value`) are all accurate. "`discharge_risk` reaches the cap of 1 ... only
  0.0449 on the weight side", "at most 0.0621", 0.208 and "about twice ... 0.1058" (ratio 1.97)
  match the outputs.
- refutation-reading (now Go deeper): "steady across the five refits" matches a mean about four
  of its standard errors from zero (callback). The ratio `rho` 0.9859 is right.
- repeated-bounds-reading: the RV does not depend on the queried strengths, and 0.4134 against
  0.419 is correct.
- bounded-heading: the Beta mean on a logistic link, so `effect` is on the log-odds scale
  (`BoundedAdjustmentOutcome`: "Arm term ... on the scale of m's link"). The `adjustment_scale`
  comment ("multiplier on the covariate term") is right.
- plasmode heading and reading: correct after round 1. 400 boosted refits at about 5 s each is
  "over half an hour" (probe: 2,071 s).
- evalue-reading: correct. The "no cutoff" sentence is a fair reading.
- surface-reading: correct.
- method-evidence: 52% (0.5225) and 94.5% (0.945) match the asserted properties rows. "Backs the
  pass or fail that `subset` gives for simpler fits" is a fair reading of the `subset` calibration
  row.
- interpret: everything is correct apart from finding 6c.
- Dropdowns: six. Each holds formulas, exact conditions, or probe numbers. The team Details is
  now the formal version of a main-path sentence, not a substitute for it.

## Key and ledger

The quiz answers are right against the page. Q7 (amended) matches the main path, which now says
"missed 47 times; ... 12" and "84% ... 95%". Amend these:

- Q5: the benchmark covariates are in the `sensitivity-benchmarks` cell.
- Q6 / refutation rows: `refutation-heading` and `refutation-reading` now sit under Go deeper,
  and the refutation Details dropdown is gone. Record that "five refits estimate both spreads
  imprecisely" was dropped and that "about four SEs from zero" was simplified to "steady across the
  five refits".
- title U→A row and note 1: see finding 4.
- estimate-heading "five folds keep the page fast; default ten: kept". Both are gone. Restore them
  in the estimate code comment ("Five folds keep this page fast; the default is ten.", no budget),
  or record them as dropped with a reason.
- estimate-heading "default HGB classifier below 10,000 rows: the consequence stated". The page now
  gives only the general reason ("Extreme probabilities make extreme weights"). Restore it in the
  `shallow_booster` docstring ("The default classifier gives too extreme probabilities below about
  10,000 rows"), or record the simplification.
- estimate-reading "psi is the estimate": moved to the estimate code comment.
- assessment-reading in-sample rows: see finding 3. "calibration slope 0.9611: kept (0.96)" is now
  "near 1" in prose, with 0.96 printed.
- team-clusters-heading "Q misspecified ...; estimate relies on correct propensity: moved to
  Details". It is now on the main path, with the Details as the formal version (finding 5).
- team-clusters-heading "new fingerprint printed". It is now kept as the print label "(new, since
  the outcome changed)" plus the code comment.
- affef4ed rows: see finding 2. "no plasmode on the boosted fit" moved to `plasmode-heading`.
- team-clusters-reading "both cover 0.104" is now only in the output's `covers truth` column.
  That is fine, but record it.

With these amendments the key is complete. No other claim of the old page is lost without a
reason.
