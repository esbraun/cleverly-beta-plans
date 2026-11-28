# X122 part (e): accuracy review 1 of `docs/examples/learner-choice.ipynb`

Reviewed against the stored outputs, `src/cleverly`, `docs/technical-reference/`, the probe
(`reviews/notebook-review/probes/learner-choice/`), the callback
(`tests/unit/tutorial_semantics/learner_choice.py`) and the three linked study pages. One refit
was run to settle a refutation claim (script `/tmp/claude-0/x122e/acc/ref.py`, deleted after the review;
reproduce from finding B1).

## Key verdict: changes

Q7 is page-specific (only this page has the screen-drops-a-confounder experiment) and not too easy:
it needs the heading's "straight-line lasso", the reading's "boosted outcome model follows the
curves", and the validity sentence combined. Q1 to Q6 are right and supported by the cells named.
But the Q7 answer copies two page claims this review asks to change (M2 and M3: "mean shift
0.0003" and "the interval needs the outcome model to be accurate on its own"), so the key must
follow the fixed page. The ledger has wrong evidence on three rows and misses claims (m4).

## Counts

| severity | count |
| --- | --- |
| blocker | 1 |
| major | 3 |
| minor | 4 |
| nit | 3 |

## Verified, no finding

- (a) Screen: `screen_by_outcome` / `OutcomeScreen` regress the score and each column (and its
  product with the offer) on the offer basis, then run `LassoCV` at `lambda.min`: "predict the score
  with the offer held fixed, using a lasso, which is a straight-line model" holds. `min_retain` is the
  floor; below it columns are added by lasso-path entry, then residual correlation (`_entry_order`),
  so "in the order they entered the lasso" holds. `default_min_retain(24, 1000, [525, 475])` =
  min(ceil(1000/20), 24) = 24, as printed. "Screens each training set" matches `ScreenedLearner` /
  `OutcomeScreen.support(rows)` and point-treatment-tmle.md#covariate-screening ("each training set;
  the reported set is the whole-sample support"). Generator check: `medication_burden` (W3) reaches the
  score only through `tanh(W3 W4)`, `age` (W4) through that and `tanh(|W4|)`; both enter the
  propensity (`W2 W3`, `1(W4 > 0)`), so "two real confounders ... only along curves and through an
  interaction" is right.
- (b) Default library (`learners/library.py`): booster `max_leaf_nodes=15`, `max_iter=200`,
  `early_stopping=False`. Super Learner: `cc_ls` (regression) and `nnloglik` (classification) solve on
  the simplex, so "zero or more, add up to one, chosen to give the smallest cross-validated error"
  holds. "A zero weight means the candidate added nothing once the others were in the blend" is a
  fair reading of a simplex optimum.
- (c) planned_fits: default `learner_folds=5`, so 2 models x 5 outer folds = 10 fits, each 3 x (5+1)
  = 18 candidate fits: 180, 60 per candidate (forests 60), lasso "own CV folds 5" (`LassoCV(cv=5)`,
  `LogisticRegressionCV(cv=5)`). Declared 3 x (3+1) x 10 = 120. Callback asserts both.
- (d) Link target: point-treatment-tmle.md itself sends "a valid interval needs a product rate" to
  cv-tmle.md#what-this-solves, whose table lists the conditions. Right page.
- (e) Assessment: 0.1488, cap share 0, ESS 439/475 = 0.92 and 501/525 = 0.95, slope 1.00 (SE 0.15),
  R^2 0.66 all match output; arm propensity ranges 0.149 to 0.754 (offered) and 0.199 to 0.742
  (others), so "nearly the same range" holds. Sensitivity: `robustness_value` returns the equal
  `cf_y = cf_d` strength (rho = 1) that moves the estimate (`rv`) or the 95% bound (`rva`) to 0; the
  definition and "weaker on both sides cannot erase" hold. Refutation numbers match output.
- (f) Probe numbers vs summary.log: 147, 162, mean 0.0003, SD 0.0032, median SE ratio 1.018 -> 1.02,
  bias -0.0016 (screened) / -0.0018 (unscreened), coverage 192 screened and 0.965 x 200 = 193
  unscreened, declared coverage 190 of 200. All match (but see M2 on how 0.0003 is worded).
- (g) Table rows: row 1 is the `crossfit_overfitting` cells of the stacked CV-TMLE study
  (`tests/studies/cvtmle_properties.py`: `OVERFIT_N = 500`, fully grown `DecisionTreeRegressor`
  outcome, bounded twin of `nonlinear_dgp`, which is `navigation_data`'s law). Row 2 matches
  few-cluster-adaptive-learners (default library, 10 to 40 clusters). Row 3's study uses 20 refits
  (but see B1 on "so this page's 5 refits get no verdict").
- (h) The dropdown holds only repeated-draw evidence (drop counts, spread, SE ratio, bias, coverage).
  The main path keeps its conclusions; no main-path explanation sits in it.
- Weights, default-fit and discrete numbers match outputs; discrete weights are multiples of 1/5
  (callback).

## Findings

### B1 (blocker): the refutation verdict is withheld for the learners, not for the refit count

- Cells: refutation-reading, method-evidence (row 3).
- Text: "`cleverly` gives a pass or fail only when a simulation study backs the check for this kind
  of fit, and with 5 refits none does" and "other data, with 20 refits, so this page's 5 refits get
  no verdict".
- Wrong: both sentences make the refit count the reason. The verdict registry
  (`validation/_interpretation.py`, `_POINT_CELLS`) licenses verdicts only for fits whose learner
  fingerprints match a calibrated cell (GLMs, or one depth-2 booster); a Super Learner matches none.
  The page's declared fit refuted with `n_replicates=20` still reads `rung L0`, `verdict descriptive`
  for both `placebo` and `subset` (run during this review, 270 s). A reader who raises the count to
  20 to get a verdict will not get one.
- Fix: refutation-reading: "... only when a simulation study backs the check for this kind of fit.
  None covers a fit with these blended models, so judge the numbers yourself." Table row 3: "other
  data and plain regression or one booster as the models, with 20 refits, so this page's blended fit
  gets no verdict". Ledger row for refutation should cite `_POINT_CELLS` / `resolve`.

### M1 (major): "The user guide puts such a default fit at 30 to 120 seconds" is not in the user guide

- Cell: plan-fits-reading.
- Wrong: methods-learners.md#count-the-model-fits-before-a-long-run gives counts, no time. The 30 to
  120 s figure appears only in docs/development (example-notebooks.md, contributing.md),
  technical-reference/adaptive-iptw.md and cross-fitting.ipynb, and there it describes the package
  default of 10 outer x 5 inner folds (360 candidate fits), not this page's 180. The ledger repeats
  the wrong source.
- Fix: drop the time sentence, or say "The [flexible models](cross-fitting.ipynb) page puts a fit
  with the package's default ten folds at 30 to 120 seconds" and keep the link to the user guide for
  the count only.

### M2 (major): "screening moved the estimate by 0.0003 on average" reads as the typical move

- Cell: screening-reading (and the Q7 key).
- Wrong: 0.0003 is the mean signed difference. In sweep.csv the mean absolute difference is 0.0025
  (median 0.0019), about eight times larger; the dropdown states it correctly ("averaged 0.0003 with
  a spread of 0.0032"). The main path invites a reader to think a screen shifts the estimate by
  0.0003.
- Fix: "in 200 simulated repeats screening moved the estimate by 0.0025 on average, in either
  direction, with no systematic shift (mean difference 0.0003)". Add a mean-absolute line to
  summarize.py / summary.log, quote it in `_QUOTED` and `UNPRINTED_DECIMALS`, and update the key.

### M3 (major): the screened-interval condition is weakened

- Cells: screening-reading ("the interval needs that model to be accurate on its own"), interpret
  ("accurate enough on its own"), and the Q7 key.
- Wrong: point-treatment-tmle.md#covariate-screening says that once a confounder is dropped the
  remainder is first order in the outcome-model error, so the interval needs that error to be
  o_P(n^-1/2), "which a data-adaptive regression does not give". The page's wording suggests a good
  enough boosted model restores a valid interval; the reference says no flexible model is known to.
  The probe's 0.96 screened coverage is one law, not a guarantee. CLAUDE.md: a condition a claim
  needs stays, in plain words.
- Fix: "... and the interval then needs the outcome model to be nearly exact, more accurate than a
  flexible model can be counted on to be, so a screened fit's interval has no guarantee
  ([covariate screening](...))." Same in interpret and in the key.

### m1 (minor): the oracle sentence is stated flatly for both models

- Cell: weights-reading, "In large samples the blend does about as well as the best mix of its
  candidates".
- Wrong: the linked section says the result covers squared error (outcome model) only through a grid
  approximation, and that for `nnloglik` (the treatment model's default) the claim "is unverified
  here". The page drops that limit.
- Fix: "For the outcome model, theory says that in large samples ...; the linked section explains
  why the treatment model's version is not established."

### m2 (minor): discrete-reading's "because those two candidates' risks are close"

- Cell: discrete-reading.
- Wrong: fold-averaged risks are splines 0.6756, logistic 0.6845, boosting 0.6855. Logistic is as
  close to splines as boosting and was never picked; boosting has the highest average risk. The pick
  of boosting in one fold reflects fold-to-fold variation among three near-equal risks.
- Fix: "because all three risks are close (0.6756 to 0.6855), so which is smallest changes from fold
  to fold."

### m3 (minor): "a smaller library pays off" / "the page declares smaller ones"

- Cells: plan-fits-reading, text (At a glance), declared-fit-heading.
- Wrong: the declared libraries also have three candidates. The cut from 180 to 120 candidate fits
  comes entirely from 3 inner folds instead of 5 (callback: 3 x 4 vs 3 x 6); the rest of the saving
  is cheaper candidates.
- Fix: "so cheaper candidates and fewer inner folds pay off"; At a glance "so the page declares
  cheaper ones".

### m4 (minor): claim ledger evidence and completeness

- Wrong evidence: "default fit 30 to 120 s | user-guide/methods-learners.md" (M1); "zero weight ...
  | SuperLearner NNLS" (the defaults are `cc_ls` and `nnloglik`; `nnls` is the non-default heuristic);
  "refutation ... all descriptive | callback `check_refits`" does not evidence the stated reason (B1).
- Missing rows: association-reading (staff offered more often to patients who score higher anyway);
  identify-reading conditions; plan-fits-heading Super Learner definition (simplex weights, minimum
  CV risk); declared-fit-heading (additive splines without interactions; shallow booster); weights
  "averages over five outer folds"; assessment "nearly the same range" (figure); interpret claims;
  discrete "because" clause (m2).
- Fix: correct the three evidence cells and add the rows.

### Nits

- n1, default-fit-reading: "whose risk of 0.7301 is the worst in the table" mixes log loss and MSE,
  which weights-reading says not to compare. Say "the worst of the treatment model's candidates, and
  worse than predicting the offer rate for everyone (about 0.69)".
- n2, method-evidence: link text "stacked point-treatment CV-TMLE" uses an undefined term on a
  data-scientist page; e.g. "cross-fitted TMLE with a stacked update".
- n3, text (At a glance): "TMLE" and "real confounders" are used before any plain description (the
  outcome/treatment model description arrives in "The question"). A clause such as "a confounder, a
  factor that drives both the offer and the score" at first use would do.
