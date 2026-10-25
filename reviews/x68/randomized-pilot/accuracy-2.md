# X68 N2 randomized-pilot: accuracy review, round 2

Reviewer: accuracy reviewer (Opus, repository access). Branch `claude/project-thread-036g1e` at
895ce67e. Read: the reader's view (regenerated), `key.md`, `accuracy-1.md`, `persona-1.md`,
`randomized-pilot.report.md`, `git log -p fa202b44..HEAD`, `src/cleverly/datasets/pilot.py`, the
callback, `point-treatment-tmle.md` "Known treatment mechanism" (including "Bounds"),
`dr-tmle/index.md`, `adaptive-iptw.md` "What this solves" and "The estimator", the
`AdaptiveIPTWMethod` docstring, `TMLE._refuse_moved_known_values` (`src/cleverly/estimators/tmle.py`
around line 1972), `known-treatment-mechanism.md` `variance_direction` rows, and the two linked
examples (`cross-fitting.ipynb`, `point-treatment-tmle.ipynb`).

Checks I ran (scratch, not committed):

- The page's main fit, `assess().report("nuisance_models")`: the report lists `propensity` (the
  declared chances, AUC 0.80) and `outcome`, so "`cleverly` calls the outcome and treatment models
  nuisance models ... their checks found no problem" is accurate for a declared mechanism.
- 60 draws (seeds 1000 to 1059, n = 3,000) with the risk group added to the adjustment set, same
  logistic outcome model: declared chances gave SD 0.0189, mean SE 0.0206; a correctly specified
  fitted logistic treatment model gave SD 0.0191, mean SE 0.0206. The fitted SE was below the
  declared SE on 31 of 60 draws. With the registered `variance_direction` rows (SE ratio 1.025
  declared, 1.037 parametric; spread ratio 0.989), this drives M2.
- Round-1 adaptive IPTW output is unchanged after the code change (0.144, 0.103 to 0.186,
  `supported`), as expected: the reduced learner was the same logistic regression before.

## Part A: round-1 findings

| finding | status |
| --- | --- |
| B1 (outcome-model condition) | Resolved on the page: estimate-reading, the estimate cell comment, the Details, and the deletion of the assessment-reading and comparison-reading sentences. The reference now carries the condition; see m3 for precision. Key Q4 and Q7 carry it. |
| M1 (adaptive IPTW and the outcome model) | Resolved in prose and code (`models=ModelSpec()`, `reduced_outcome_learner=LogisticRegression(...)`). Ledger row not updated (m6). |
| m1 "exactly" | Resolved ("without estimating each patient's chance of the offer"). |
| m2 correction step needs either model | Resolved ("The estimate stays on target in large samples when either ..."). |
| m3 step-bound motivation | Resolved: the unsourced overshoot motivation is gone; the use is now "match a `tmle3` analysis". New general sentence, see m4. |
| m4 benchmark for 186 | Resolved ("should contain it on about 190"). |
| m5 independence | Resolved in interpret, with a link to the grouped-patients example, which does cover shared teams. |
| m6 generator symbols | Resolved ($S$, $P$ in `pilot.py`); ledger source now "the design". |
| m7 callback gaps | Resolved: both interval ends asserted (5e-5), nuisance verdict asserted from the stored output. |
| m8 ledger | Partly: (a) not done, the assessment-reading row still cites the unprinted "treatment mechanism known (declared)" line; (b) the B1 row is added, the M1 and m3 rows are not. See m6. |
| m9 "not always narrowest" in a dropdown | Moved to the main path, but the wording is now inaccurate (M2). |
| m10 "name before a fit" | Resolved ("in every situation an analyst can identify in advance"; "valid, or too wide, whenever DR-TMLE's is valid" matches `dr-tmle/index.md`). |

## Part B: findings

### Major

**M1. plan.** Quoted: "The other three characteristics only predict success, and adjusting for
them makes the estimate more precise."

What is wrong: two of the three do not predict success at all. In the law only
`prior_utilization` enters the success equation; `medication_burden` and `age` are drawn and never
used, so adjusting for them buys no precision (it costs a little).

Evidence: `pilot.py` module docstring, ":math:`M`, :math:`G` ``medication_burden`` and ``age``,
standard normal, unused by the law"; `_success_probability(offer, risk, utilization)` takes no other
covariate.

Fix (same length): "The other three were measured before the offer, so the offer cannot have
changed them. Adjusting for those that predict success, such as prior utilization, makes the
estimate more precise." Add a ledger row citing `pilot.py`.

**M2. estimate-reading (main path) and the first sentence of the second Details paragraph.**
Quoted: "The recorded chances do not always give the narrowest interval: with a wrong outcome
model, a correctly specified fitted treatment model can give a less variable estimate."

What is wrong: the second clause is true; the first is not what the evidence says. With a correct
parametric treatment model fitted by maximum likelihood, the estimate's true spread can be smaller,
but the reported influence-curve standard error converges to the same $\operatorname{Var}
D^*(\bar Q_\infty, g_0)$ as with the declared chances and is therefore conservative. The reported
interval is not narrower; only the estimate is less variable. A reader told "not always the
narrowest interval" will expect the fitted fit to print a narrower interval, which it does not.

Evidence: `point-treatment-tmle.md`, the mechanism table row 2 ("a smaller true variance when
$\bar Q$ is wrong. The reported standard error is then conservative"); `known-treatment-mechanism.md`
`variance_direction` rows (SE ratio 1.025 declared against 1.037 parametric, spread ratio 0.989);
my 60-draw check above (mean SE 0.0206 in both fits).

Fix (main path, about the same length): "The recorded chances do not always give the least
variable estimate: with a wrong outcome model, a correctly specified fitted treatment model can
vary less, though its reported interval does not show the gain." In the Details, change "do not
always give the narrowest interval" to "do not always give the least variable estimate". In the
key, Q7's question says "narrowest interval"; reword it to "the least variable estimate", or grade
(c) as "no, its estimate can vary less, though its reported interval is not narrower".

**M3. assessment-heading.** Quoted: "Small chances give large weights, so `cleverly` caps each
chance away from 0 and 1 (the weight cap)."

What is wrong: the sentence follows "The overlap check reads the chances the fit divides by, here
the recorded ones", so it says `cleverly` caps recorded chances. It never does. With a declared
mechanism the fit checks every declared value against each bound pair it uses and refuses the fit
if a bound would move one ("Truncating a known design mechanism moves the estimate with no variance
reason"). A reader whose recorded chances include 0.01 will expect a capped fit and get an error.

Evidence: `TMLE._refuse_moved_known_values`, `src/cleverly/estimators/tmle.py` around line 1972;
`point-treatment-tmle.md` "Known treatment mechanism", paragraph "Bounds";
`tests/unit/test_known_treatment_mechanism.py` pins the refusal.

Fix: "Small chances give large weights, so `cleverly` caps fitted chances away from 0 and 1 (the
weight cap). It never moves a recorded chance: if one falls outside the cap, the fit stops and asks
for a wider cap (`g_bounds=`)." The assessment-reading ("none reaches the cap") then stays true.
This adds about 20 words to a main path at 1,989 of 2,000; the assessment-reading sentence "Here the
check describes the pilot's design itself." and the protocol-heading's "so a reader of the result
can tell which question it answers" are candidates to cut. Add a ledger row.

### Minor

**m1. estimate-reading Details.** Quoted: "its interval is not conservative (too wide, covering the
truth more often than 95%), provided the outcome model is fitted out of fold or has a fixed form".
The proviso grammatically conditions "not conservative", which suggests that without it the
interval would be too wide. The failure without it is the opposite: bias and an interval too
narrow. Fix: "its interval is valid and not conservative (...), provided ...".

**m2. estimate-reading.** Quoted: "a flexible model trained and used on the same rows can overfit
and make the interval too narrow." Overfitting also biases the estimate (round-1 probe: in-sample
random forest mean error -0.034 against SD 0.0147; the reference row now says "biases the estimate
and shrinks the standard error"). Fix: "can overfit, which biases the estimate and makes the
interval too narrow."

**m3. point-treatment-tmle.md, "Known treatment mechanism" (the PR's edit).** Correct, with two
precision points for a statistician.

(i) "The estimate is then consistent for any limit $\bar Q_\infty$ of the outcome regression,
provided the regression is fitted out of fold or lies in a Donsker class. Its influence curve is
exactly $D^*(\bar Q_\infty,g_0)$." The proviso is attached to consistency, which needs less (a
Glivenko-Cantelli-type condition and $L^2$ convergence to $\bar Q_\infty$), and the sentence that
needs it, asymptotic linearity with that influence curve, is left unconditioned. Suggest: "The
estimate is then consistent for any limit $\bar Q_\infty$ of the outcome regression. When the
regression is fitted out of fold, or lies in a Donsker class, the estimate is asymptotically linear
with influence curve exactly $D^*(\bar Q_\infty,g_0)$." Moore and van der Laan (2009) treat a fixed
working model, so the out-of-fold half rests on this page's own cross-fitting statement (line 178),
which could be cited.

(ii) Table row 1: "an adaptive learner fitted in sample can overfit, and the empirical-process term
then biases the estimate and shrinks the standard error". The empirical-process term
$(P_n-P_0)\{D^*(\bar Q_n^*,g_0)-D^*(\bar Q_\infty,g_0)\}$ failing to be $o_P(n^{-1/2})$ explains the
bias; the smaller standard error comes from in-sample residuals understating the variance of the
influence curve. Suggest: "... can overfit: the empirical-process term is then not $o_P(n^{-1/2})$,
which biases the estimate, and the in-sample residuals understate the influence-curve variance."
The rest of the row ("not conservative, for any limit of the outcome regression"; "a Donsker class,
such as a fixed parametric model") is correct.

**m4. step-bound-reading.** Quoted: "The cap changes only the path, so the default full step is
enough unless you need to match a `tmle3` analysis." True for this fit: with declared chances the
per-arm clever covariates are fixed, successive logistic steps compose on one submodel, and the
capped walk ends at the same solution up to `tol`. Stated as a general rule it has no source, and
the walk stops within the tolerance rather than at the same point. Fix: "Here the cap changes only
the path, so ...".

**m5. comparison-heading (optional).** Quoted: "a small regression of success on each patient's
chance". The reduced regression is fitted per option, among the patients who got that option, on
their chance of it (`adaptive-iptw.md` "The estimator", step 1, $E(T\mid I=1,g)$). Acceptable as a
simplification; "among the patients who got each option" would make it exact if words allow.

**m6. Claim ledger and label probe (key.md).** Stale: comparison-heading row ("AIPTW fits no outcome
model"); assessment-reading row (cites the unprinted "treatment mechanism known (declared)" line;
use `support.truncated["most_extreme"] == 0.2`, ESS 969 of 1,513, and the nuisance report listing
`propensity`); step-bound-heading row (no source for "Use it to match a `tmle3` analysis" or for the
new definition "until the weighted average of their errors is zero", which is fair for the per-arm
clever covariate, `point-treatment-tmle.md` line 243); label-probe row for adaptive IPTW (record
`models=ModelSpec()`, `reduced_outcome_learner=LogisticRegression`). Missing rows for new claims:
plan extra covariates (M1); assessment-heading weight cap (M3); protocol-heading "every result
stores an ID" (`provenance.protocol_fingerprint`, `src/cleverly/study.py:4886`, correct);
failure-reading "on target when either model is right" and the pointer to flexible models (the
linked example's failure-reading supports it); interpret independence and the shared-teams link
(`cross-fitting.ipynb` "Patients who share a navigator team", correct); interpret's pointer to the
missing-confounder analysis (`point-treatment-tmle.ipynb` "What if a confounder is missing?",
correct).

### Checked and correct (changed since round 1)

At a glance outcome definition (matches the protocol output); confounder definition; association
heading and reading; protocol-heading (the fingerprint exists); protocol-reading; identify-heading
(`reference=0`); estimate bullets; estimate cell comment (`CrossFitting(n_folds=5)` for a flexible
learner); "conservative" defined as too wide, over-covering; the sweep benchmark; failure-reading's
double-robustness sentence (point estimate, large samples); the failure Details; assessment-reading
("nuisance" definition, verified against the report's model list); refutation-reading ("survives
all three checks": placebo 0.0002 with t = 0.05, shift 0.0037 SE, ratio 0.80); interpret
(independence clause, both links resolve to sections that say what the page claims); method-evidence
expansions of DR-TMLE and IPTW; comparison-heading and comparison-reading against `adaptive-iptw.md`
(step 3 tilts the mechanism, so "a chance adjusted by that regression" is right) and
`dr-tmle/index.md` line 99; the step-bound heading's description of the correction step and of
`tmle3`; step-bound-reading's "identical at the printed four decimals".

## Part C: persona-1 quiz grades (against the round-1 page)

| question | grade | notes |
| --- | --- | --- |
| Q1 | correct | Effect on the share of successful transitions, everyone against no one, ATE (title, plan). |
| Q2 | correct | 15 points, 11 to 19, sampling noise only, population, truth 14 inside (title, estimate-reading, interpret). |
| Q3 | correct | 80% against 20%, high-risk succeed less (0.42 against 0.59), -0.006 mixes the effect with the group difference, unequal chances leave confounding (association-reading). Omits the truth 0.142 here but gives it in Q2. |
| Q4 | correct | Draw followed (records, not data), well-defined treatment, no interference, no hidden confounding by design, overlap by design, independence, simple or out-of-fold outcome model (identify output, identify-reading, estimate-reading, interpret). |
| Q5 | correct | Data line and `truth`, covariates, column names, protocol fields, identify names and chance columns, outcome learner with `CrossFitting(n_folds=5)`; the observational note is extra and right (data, association, protocol, identify, estimate). |
| Q6 | mostly correct | Has completing the calls, other hospitals, one simulated sample, an overridden draw, teams. Misses "the refutation checks give no pass or fail" (refutation-reading: `descriptive`). The DR-TMLE item is optional. |
| Q7 | mostly correct | (a) yes, the draw condition and the outcome-model condition; (c) yes, with the condition and "conservative" read as too large. (b) only implicit: the answer says "a fitted treatment model can be wrong" and reports the 0.095 failure but never says the failure needs the outcome model wrong too (failure-reading: "with both wrong the estimate is biased"). Under the round-1 grading rule that is two of three points. After M2, (c) should be read as "less variable estimate", which the persona's "smaller true spread" already matches. |

## Part D: dropdowns and the budget

The main path is 1,989 of 2,000 words. The estimate Details holds the remainder derivation, the
citations, the conservative-SE detail of a point now stated on the main path, and the sweep
numbers; the failure Details holds sweep numbers only. No main-path explanation sits in a dropdown
to meet the budget. M3's fix needs about 20 words cut elsewhere, not moved into a dropdown.

Verdict: APPROVE WITH CHANGES
