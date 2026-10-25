# X68 N2 randomized-pilot: accuracy review, round 3

Reviewer: accuracy reviewer (Opus, repository access). Branch `claude/project-thread-036g1e` at
a46e5b37. Read: the reader's view (it matches the notebook text after a46e5b37), `key.md` (amended),
`accuracy-2.md`, `persona-2.md`, `git show a46e5b37`, `point-treatment-tmle.md` "Known treatment
mechanism", `dr-tmle/index.md` (situation table, the randomized-pilot paragraph, "The algorithm as
implemented"), the `DRTMLEMethod` docstring, `TMLE._refuse_moved_known_values`
(`src/cleverly/estimators/tmle.py:1970`) and `moved_known_values_refusal`
(`src/cleverly/data/known_mechanism.py:125`), `Targeting.g_bounds` (`src/cleverly/methods.py:729`).

Check I ran (scratch, not committed): the page's DR-TMLE fit with the reduced-learner slots left at
`None` raises `CapabilityError` ("reduced_outcome_learner=None takes outcome_learner=, which is a
classifier. The reduced regression Q_r has a signed target, so it needs a regressor"). With the
page's three learners it reproduces 0.151 (0.109, 0.192), `supported`. This drives m1.

## Part A: round-2 findings

| finding | status |
| --- | --- |
| M1 plan, extra covariates | Resolved. "The other three were measured before the offer, so it cannot have changed them. Adjusting for those that predict success, such as prior utilization, makes the estimate more precise." True to `pilot.py` (only `prior_utilization` enters the success law). Ledger row added. |
| M2 "narrowest interval" | Resolved in estimate-reading ("do not always give the least variable estimate ... can vary less, though its printed interval does not show the gain"; the added "(unlike the one in the next section)" is right, since the failure-mode model is main-terms logistic on the four characteristics and cannot represent the step) and in the Details (duplicate sentence removed; the remaining paragraph says smaller true spread, conservative SE). Key Q7 reworded. |
| M3 weight cap | Resolved. "caps fitted chances ... It never moves a recorded chance: if one falls outside the cap, the fit stops and asks for a wider cap (`g_bounds=`)" matches `_refuse_moved_known_values`, which checks every bound pair the fit uses, and the refusal's alternative "Pass g_bounds=(lower, upper) that contains every known probability". `g_bounds` lives on `Targeting`; "(`g_bounds=`)" is the refusal's own wording, so acceptable. Ledger row added. |
| m1 "not conservative ... provided" | Resolved ("valid and not conservative"). |
| m2 overfitting | Resolved ("can overfit, which biases the estimate and makes the interval too narrow"). |
| m3 reference precision | Resolved: both suggested texts adopted verbatim at `point-treatment-tmle.md:1053` and the mechanism table row 1. The optional citation of the page's own cross-fitting statement for the out-of-fold half was not added; not required. |
| m4 step-bound generality | Resolved ("Here the cap changes only the path"). |
| m5 reduced regression per option | Resolved ("a small regression of success on the chance, among the patients who got each option"), matching `adaptive-iptw.md` step 1. |
| m6 ledger and label probe | Resolved for every listed row: comparison-heading, assessment-reading (now cites `most_extreme == 0.2`, ESS, the nuisance report), step-bound-heading, the adaptive-IPTW label-probe row, and new rows for plan, assessment-heading, protocol-heading, failure-reading, both interpret links. Two new gaps from a46e5b37, see m3. |

## Part B: sentences changed in a46e5b37

Checked and correct:

- **title** "compared with offering it to no one": matches the ATE and plan. "If your data have no
  recorded chances, start with the one treatment, one outcome example instead": that example fits
  the treatment model from observational data (its where-next description and failure-reading).
  "the answer leans on the pilot having used the recorded chances; if staff overrode the draw, it
  fails": acceptable. An override makes the declared $g$ differ from the actual mechanism, so the
  guarantee is lost; "it can be wrong" would be the more exact phrase, optional.
- **plan**: see M1. Removing "A computer made the draw" loses nothing claimed elsewhere.
- **data-reading**: definitions of `ey1`, `ey0`, `ate` match the output.
- **association-reading**: the shortened opening restates nothing false.
- **protocol-heading** "how deaths before day 30 count": matches the protocol output
  ("counts death before day 30 as an unsuccessful transition").
- **protocol-reading** "The output's 'consistency' is the 'well-defined treatment' condition of the
  next step": correct. The identify output's "well-defined treatment" row states the consistency
  assumption itself ("Each unit's observed outcome is the outcome it would have had under the
  treatment it actually received"), and the protocol rationale's "support consistency" refers to it.
- **estimate-reading** and its Details: see M2, m1, m2.
- **failure-heading** "The refit keeps the same outcome model, so only the treatment model differs":
  matches the code (`replace(recorded, models=ModelSpec(outcome_learner=..., treatment_learner=...))`).
- **failure-reading** "its chances spread far from 0.2 and 0.8 in both groups": output ranges 0.004
  to 0.539 and 0.441 to 0.989.
- **assessment-heading**: see M3.
- **assessment-reading** "That is no problem here: with recorded chances the outcome model need not
  be good, and a better one would only narrow the interval": true under the condition the
  estimate-reading states three cells earlier (simple model or out of fold, which holds for this
  fit). With $g=g_0$ the estimate is consistent for any limit of $\bar Q$ and the influence-curve
  variance $\operatorname{Var} D^*(\bar Q_\infty, g_0)$ is smallest at $\bar Q_0$, so "only narrow"
  is right asymptotically. Ledger row present.
- **interpret** "For the program's owner": wording only. The draw condition stays in paragraph 1.
- **comparison-heading**: see m5; removing "The code fits each beside TMLE" loses nothing.
- **comparison** code comment, the three regressions: "the outcome residual on the chance, the
  offer on the predicted success, and the weighting error on the predicted success" matches
  $Q_r$, $g_{r1}$, $g_{r2}$ in `dr-tmle/index.md` "The algorithm as implemented" ($Y-\hat Q$ on
  $\hat g$ within $A=a$; $1_a$ on $\hat Q$; $(1_a-\hat g)/\hat g$ on $\hat Q$). "Weighting error" is
  a fair plain name for $(1_a-\hat g)/\hat g$. The last sentence is m1.
- **comparison-reading** "With recorded chances, use TMLE: the DR-TMLE page shows that, in every
  situation an analyst can name in advance, TMLE's interval is valid or too wide whenever DR-TMLE's
  is valid": matches `dr-tmle/index.md` ("In every case that an analyst can name before a fit, the
  ordinary TMLE interval is valid or conservative whenever the DR-TMLE interval is"), which points to
  the theorem's case table, so "shows" is fair. The recommendation follows from it and from the
  situation table ("both nuisances are consistent: nothing you need"; "you want a narrower interval:
  this is not that").
- **step-bound-reading**: see m4.
- **point-treatment-tmle.md**: see m3 (round 2). The new table text ("the empirical-process term is
  not $o_P(n^{-1/2})$, which biases the estimate, and the in-sample residuals understate the
  influence-curve variance") is correct.

## Part C: findings

### Minor

**m1. comparison (code comment).** Quoted: "Simple linear and logistic fits keep them stable."

What is wrong: the comment gives a reason that is not the one that applies. The slots are set
because the defaults do not run: with `reduced_outcome_learner=None` the slot takes the logistic
`outcome_learner`, and the fit refuses, since $Q_r$ (and $g_{r2}$) have signed targets and need a
regressor. The explicit learners are also the configuration the label probe records for the
`supported` row D06.qg. "Stability" has no source on the page or in the reference.

Evidence: my scratch fit above (the `CapabilityError` text); `dr-tmle/index.md` line 180 (a `None`
slot uses `outcome_learner=`); `key.md` label probe, D06.qg row.

Fix (same length): "Two of the targets are signed, so they need regressors such as
`LinearRegression`; this is the setup the simulation study checked." Add a ledger row for the
comment.

**m2. identify-reading.** Quoted: "'No hidden confounding' holds here by design. Among patients
with the same risk score, the draw alone decided who got the offer, so no unrecorded factor could
drive it."

What is wrong: a46e5b37 deleted the condition "That holds only if the pilot followed its own draw,
which the program's records should confirm" (persona-2 flagged the caveat as repeated). The
sentence is now stated unconditionally in the cell that lists the conditions. At a glance and
interpret still carry the draw condition, so the page as a whole is not wrong, but the identify
cell is the one a reader adapting the analysis copies from. The key also now cites text that is
gone: Q4's "(the data cannot check it; the pilot's records must)", the identify-reading ledger row
("if the pilot followed its draw"), and the "Sensitivity choice" paragraph's description of the
interpret sentence that named the open threat.

Evidence: `git show a46e5b37` (identify-reading and interpret hunks); `key.md` Q4, ledger row
"identify-reading", "Sensitivity choice".

Fix: either add four words, "holds here by design, if the pilot followed its draw.", or keep the
page and amend the key (drop the records parenthetical from Q4; ledger row cites At a glance and
interpret for the condition).

**m3. Claim ledger (key.md).** Covers the page except two items introduced in a46e5b37: the DR-TMLE
code comment's description of the three reduced regressions (source: `dr-tmle/index.md` "The
algorithm as implemented"; see m1 for the last sentence), and the At a glance pointer to the
observational example (source: `point-treatment-tmle.ipynb`). The comparison-reading row should add
the "use TMLE" recommendation with `dr-tmle/index.md`'s situation table as its source. See m2 for
the stale identify-reading row.

## Part D: persona-2 quiz grades (against the amended key)

Persona-2 answered the round-2 page; differences from the round-3 page are noted.

| question | grade | notes |
| --- | --- | --- |
| Q1 | correct | Everyone against no one, the ATE; adds the decision framing (title, plan). |
| Q2 | correct | About 15 points, 11 to 19, sampling variation only, draw condition (title, estimate output, estimate-reading, interpret). |
| Q3 | correct | 80% against 20%, 0.422 against 0.588, -0.006 mixes the effect with the group difference, confounder (association, association-reading, plan). Omits the truth 0.142 and the explicit "unequal-chance randomization does not remove it", both implied. |
| Q4 | mostly correct | Draw followed and records (from the round-2 identify-reading, now deleted, see m2), well-defined treatment, no interference, no hidden confounding and overlap by design, independence (identify output, identify-reading, interpret). Misses the outcome-model condition (simple or out of fold; estimate-reading), which the key requires. The persona states it in Q7, so the gap is in where it looked, not on the page. |
| Q5 | correct | Data line and `truth`, covariates, protocol, identify names and chance columns, outcome learner and `CrossFitting(n_folds=5)`; the observational adaptation is right (data, protocol, identify, estimate, failure-reading). |
| Q6 | mostly correct | Completing the calls, other hospitals, an overridden draw, the sensitivity question not asked, one simulated sample. Misses "the refutation checks give no pass or fail" (refutation-reading: `descriptive`), as persona-1 did. The DR-TMLE item is optional. |
| Q7 | mostly correct | Answered the old "narrowest interval" wording. (c) earned under the key's grading note: the answer says "a less variable estimate, although its reported standard error is then too large, so its interval is conservative", with the correct-specification condition and the risk-group example (estimate-reading Details). (b) implicit: "with the same wrong outcome model, its estimate fell to 0.095" signals that the failure needs both models wrong but never says so; failure-reading states it ("with both wrong the estimate is biased"). (a) absent from this answer: the draw condition appears in the persona's Q2, Q4 and Q6 but not in Q7. Two of three points, with (b) partial. |

## Part E: dropdowns and coverage

The main path is 1,985 of 2,000 words (`randomized-pilot.report.md`). The estimate Details holds the
remainder derivation, the citations, the conservative-SE explanation of a point the main path states
("its printed interval does not show the gain"), and the sweep numbers. The failure Details holds
sweep numbers and their reading. Nothing a main-path claim needs sits only in a dropdown, and
a46e5b37 moved nothing into one: the budget was met by cutting repetition (the identify-reading and
interpret caveats, the restated failure ranges, narration), one cut of which is m2. With m3 done,
the ledger covers every scientific claim on the page.

Verdict: APPROVE WITH CHANGES
