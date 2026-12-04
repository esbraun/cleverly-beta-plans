# X130 Part C plan review C1 (Opus, independent)

**Verdict: amend then implement.** Plans commit read: `7e51d2c6` (`rows/X130/plan-C.md` rev C1).
Code: cleverly-tmle `ba0dfeb9`, read in a temporary worktree that was deleted afterwards. Counts:
5 major, 13 minor, 6 nits (S1 to S5, from `sources-C.md`, are included in these counts). The scope, the refusal list, the unit-thinning design and the laws are
sound. Three things have to change before code starts. The two tested readings have their level
gated only where cross-fitting makes them very conservative. The Monte Carlo resolution of the
history test cannot meet the Bonferroni threshold on longer panels. And the pseudo-learner wrap
crashes one class of hazard fit. The first-hand source reads add two more. Section 2.1's
remainder and 2.3's slope readings must follow the per-estimator forms (LTMLE total error, SDR
regression-only error, IPSI Kennedy). And IPSI at `delta = 1` needs a rule. None of these needs a
redesign.

Probes are in `rows/X130/c-review1/` (`lc.py`, `hist.py`, `slope.py`, `hill.py`, `results.txt`).
Each ran in under 3 CPU-minutes.

## Verified claims

| claim | verdict |
| --- | --- |
| `assessment_family = "longitudinal"` at `estimator.py:2390`; `LTMLE` :10640, `SDR` :11146, `IPSI` :11470; `SurvivalCTMLE` `collaborative.py:1617`, `SurvivalDRTMLE` `drift.py:1524`, `RieszLTMLE` `riesz/longitudinal.py:764` | correct |
| `_LATER_PARTS["longitudinal"] = "C"`; `_fitted_method` reads `config.estimator` for this family | correct (`_learner_refusals.py:44-62`) |
| `Mechanism` stores out-of-fold `treatment_observed`, `censoring_observed`, `competing_observed`, `densities`, `policy_numerators` | correct (`sequential.py:309-446`). Per-node factors are unbounded; `g_bounds` acts on the cumulative product only |
| The longitudinal report scores `regression_target`; sequential rows get `_continuous_report` with no `folds` | correct (`validation/longitudinal.py:1525-1590`; `nuisance.py:1525-1531`) |
| `fit_learner(..., units=)` exists, and `_TrainingShare` thins by `default_rng(seed)` keys on units or cluster codes | correct (`_fitting.py:488-520`, `_training_share.py:147-200`) |
| One global `K` across roles | holds: `_shared_estimator` gives every role the same `seed` (`_learner_assessment.py:425-474`), so the keys are shared |
| `replicates` on `LongitudinalData` | correct (`data.py:594`) |
| `refit` (:9775), `refuse_learned_regimen_result` (:9841), `_refuse_unbounded_cross_fitted_scale` (:10515, reached at :7881) | correct |
| `SurvivalCTMLE` reports points with `plugin_std_error` as a diagnostic | correct (`collaborative.py:46-49`, `:1626`) |
| IPSI node factor bounded by the deltas | correct (`IPSINodeRow`, `validation/longitudinal.py:189-218`). But see m4: the censoring factor is not |
| LC truths 2.18 / 0.20 / 1.98 | correct (MC 2.1815 / 0.2008, `lc.py`) |
| LM truth 1.54 (`E[Y] = 0.19`, shift effect 1.35) | correct (recomputed by hand: `E[A1] = 0.2`, `E[L2] = 0.08`, `E[A2] = -0.05`) |
| GLM recursion and mechanisms correctly specified on LC | correct. Censoring depends on `(L_t, A_t)` only, so conditioning on retention leaves the law of `L_{t+1}` linear |
| LC positivity and follower counts | adequate. Node 3: 155 uncensored `always` followers (min 122), 201 `never` (min 168). The smallest cumulative `g` is about `1e-4`, so `g_bounds` binds (see m6) |
| G-gate binomials: 0.9965 (≤ 69/1000 at 0.05), 0.997 (≤ 19/200 at 0.05), product 0.961 | arithmetic correct (`binom.cdf`); see M2 and m10 for whether the rates are the right ones |
| G2 at a P-gdrop rate of 0.90 gives 0.97 | correct (0.973) |

## Findings

### M1 (major). The level of both new tested readings is gated only where cross-fitting makes them very conservative. G3 and G4 cannot fail, and no pipeline measures the false-flag rate users will meet

**Failure.**

- *History test.* The exactness argument in 2.4 holds for a `g_hat` fixed independently of the
  labels. A cross-fitted parametric fit is not. The training score equations of the
  other folds make the stitched residuals nearly orthogonal to the model's own regressors, as
  an in-sample fit's are. The observed `S` loses about `dim(model)` of its `dim(B)` chi-square
  components, while the redraws `S*` keep all of them.
  - Probe (`hist.py`, law E node 2, 11 basis columns, 100 data sets): mean `nS / nS*` is **0.50**
    for the correct out-of-fold logistic and 0.99 for the oracle. That matches `(11 - 5)/11`.
  - So P-ok's history rate is about 0 (rev C1's own probe read 0 of 200). G3 (≤ 19 of 200)
    cannot fail.
- *Sequential-regression slopes.* The same mechanism acts on the out-of-fold slope with fold
  intercepts.
  - Probe (`slope.py`, correct linear model, `p = 6`, 5 folds): at 155 rows (LC's node-3
    followers) the slope's empirical SD is **0.028** against a mean sandwich SE of **0.085**,
    and `|z| > 1.96` in 0.0005. At 1000 rows the figures are 0.0037 against 0.033.
  - 2.3's "a correct parametric recursion is calibrated by construction, so the test's level is
    read on one" is wrong twice. The out-of-fold slope is attenuated (mean 0.944 at 155 rows),
    and its sandwich SE is three to nine times too wide. G4 on P-ok cannot fail either.
- *No adaptive mechanism witness.* P-ok-SL's mechanism is "GLM, full history", the same as
  P-ok's. Its history-test rate (C1, printed) is the same `g_hat` on the same folds, so it
  measures nothing new. Yet 5.3 and 6.1 quote it as "the false-flag rate a valid adaptive
  pipeline reads". 2.4 says that at large `n` almost any learned mechanism is flagged. That is
  exactly the rate the docs owe users under the "confident fail or nothing" decision, and no
  pipeline measures it.

**Fix.**

1. State the cross-fitting effect in 2.3 and 2.4 and in `validation-methods.md`. Exactness holds
   for a mechanism fixed apart from the labels. A cross-fitted parametric fit reads
   conservatively, and loses power in the directions its model spans. A slower-rate learner's
   estimation error adds to `S` and pushes the flag rate up with `n`.
2. Add **P-gSL**: LC, `LTMLE`, outcome as P-ok, and an adaptive treatment and censoring learner
   declared before the pilot (for example the degree-2 logistic plus a shallow regularized
   booster, per `guide/studies.md` design rules). It joins C1 and C2. It adds 200 fits and no
   refits, about 0.3 CPU-h. Print its history-test and mechanism-slope rates, with a
   direct-simulation entry so that its validity is known.
3. Make the meaningful level gates the adaptive ones: P-gSL in C1 and P-ok-SL's slope count in
   C2. Each is a capped false-flag gate whose cap and declared rate come from the pilot's
   Jeffreys predictive, as A3 did (see m10), or a printed rate if the pilot cannot support a
   cap. Keep G3 and G4 as declared "conservative corner" readings, or drop them. They must not
   enter the family product as if they carried evidence.
4. Withdraw "P-ok-SL's history-test rate" from 5.3 and 6.1.

### M2 (major). With `M = 199`, Bonferroni over the nodes makes the history test unable to flag on panels with more than 10 node models, and it skews G1 and the pilot stop rule

**Failure.** The tie-broken Monte Carlo p-value has a floor of `1/(M + 1) = 0.005`. The family
flags when `k p ≤ 0.05`.

- **More than 10 node models.** For `k ≥ 11` (for example `T = 6` with censoring, or a
  three-level categorical node counted per level on a shorter panel), no data set can flag. The
  check would then report "no finding" by construction.
- **LC (`k = 6`).** A node flags only when `S` beats all 199 redraws. The oracle's family rate is
  then `1 - 0.995^6 = 0.030`, not 0.05.
  - G1 (≤ 69 of 1,000) passes with probability about 1 even if a defect doubled the per-node
    size, so it is nearly vacuous as a control (see also m9).
  - The pilot stop rule "oracle outside `[8, 33]` of 400" was written for 0.05. At 0.030 it
    stops a correct implementation with probability **0.093** (`binom.cdf(7, 400, 0.0296)`).
- **Power.** On law E, P-gdrop reached `p = 1/200` in 0.97 of data sets (`hist.py`), against
  0.99 at 5%. Power holds at node 2 there, but it is thinner on a weaker drop.
- **Coverage per node (2.5).** Part B's coverage test is the same `M = 199` p-value, so the
  per-node coverage family has the same ceiling.

**Fix.** Scale the redraws with the family: `M + 1 = max(200, ceil(20 k / 0.05))`, so the
smallest adjusted p-value is at most `0.05 / 20`. A redraw costs one projection, which is cheap
next to the fit. Declare it for both the history and the per-node coverage families. Then
recompute G1, G6 and the pilot ranges at the resulting family rate, which the design test
derives from `k` and `M`. Add a unit test that a 20-node family can flag.

### M3 (major). Resolving and wrapping the pseudo-learner fallback crashes hazard fits without time-varying covariates

**Failure.** 2.2 step 1 (and 2.8's swaps) resolve an unset `pseudo_learner` and set it on the
copy. `LTMLE(survival_model="hazard")` on a design without covariates measured after baseline
refuses an explicit `pseudo_learner` (`hazard.py:5028-5075`, H6). The estimator's own fallback
(`_pseudo_learner`, `estimator.py:6951-6959`) never sets one. So drift, the gap and the swaps
would raise inside their first refit on such a fit, which is the R-B9 defect pattern. T2 lists
"both survival models" but not this design, so the fast tier would miss it.

**Fix.** Wrap the resolved fallback only when the estimator will fit a pseudo regression. Use
the estimator's own predicate (the one `refuse_hazard_design` reads), or let the fallback stay
unset when the outcome learner's wrapped resolution already serves as the regression. Add the
hazard design without time-varying covariates to T2 and T9.

### m1 (minor). The out-of-fold pairing derivation (2.3) omits that each fold's training targets are in-sample predictions

On a fold's training rows, `Z_t^{(j)}` is `Q_hat_{t+1}^{(j)}` evaluated on the rows it was
fitted to (`_untargeted_recursion_in_fold`, `sequential.py:5620-5680`; the IPSI module docstring
says the same). So `Q_hat_t^{(j)}` regresses in-sample values of `Z^{(j)}`, and then it is
scored against out-of-sample values. "`Q_hat_t^{(j)}` estimates `E[Z_t^{(j)}(O) | H_t]`" is
false whenever `Q_hat_{t+1}` interpolates its training rows (extra trees, 1-NN). A node-`t`
slope can then flag because node `t + 1` overfits, with a correct node-`t` learner. **Fix:** say
this in 2.3 and in the reading ("a slope flag at node `t` can come from overfit at a later
node"). Print P-overfit's per-node slopes in an arm where only the last node's learner is 1-NN,
so the docs can quote the carry-over.

### m2 (minor). `markov_order` is not addressed

`LongitudinalData.markov_order` (`data.py:587-590`, `:1398-1440`) restricts every nuisance design
to a window as a declared model restriction. A full-history basis (2.4) and full-history
coverage and balance regressors (2.5) then test the user's declared restriction as much as the
learner. **Fix:** declare a rule. Either the default basis reads the full history and the reading
says that a flag may be the Markov restriction failing, or the default reads the window and says
it tests the learner given the restriction. Add a T5 or T6 case.

### m3 (minor). IPSI has no stated truth

5.1 says truths are exact, but `IPSI` odds ×2 on LC has no closed form (`E[A_t]` under the tilt
integrates logistic functions). P-ok-IPSI's entry and the P-gdrop-IPSI bias both need one.
**Fix:** declare a Monte Carlo truth (seed stream, draws, MC SE below 0.01 of the estimate SD).
The design test recomputes it, and the readings carry its variance as the refuter's plasmode
truth does.

### m4 (minor). R-C7's reason is wrong on a censored IPSI fit

The IPSI weight multiplies `1{C_s = 1}/omega_s` at every node (`ipsi.py:33-40`), and that factor
is not bounded by the deltas. The true reason no tail reading is needed is that `g_bounds`
bounds the non-tilt cumulative product, censoring included, and the tilt factor is bounded by
construction. **Fix:** reword R-C7 to cite both. LC has censoring, so the current text would be
false on the study's own IPSI pipelines.

### m5 (minor). The cumulative-ratio Hill warning's false-warning rate grows with `T`, and T6(c)'s margin is thin

- On the true `Shift(0.5)` cumulative ratio (lognormal, every moment finite; `hill.py`, 4,000
  data sets at `n = 1000`) the warning fires in 0.000, 0.005 and **0.136** of data sets at 1, 2
  and 3 nodes. At 3 nodes `E[C^2]/E[C]^2` is only `e^0.75 = 2.1`. The warning text ("near or
  below 2, where its second moment would be infinite") is then false.
- Part B's fitted density-route ratios warned on 72 of 100 valid fits (`impl-review-B3.md`,
  B1), and a cumulative product of such ratios will warn more.
- T6(c)'s "at most 2 of 200 on the shift" at a rate of 0.005 holds with probability 0.92 for an
  arbitrary seed.

**Fix:** reword the cumulative warning as a reading of the measured tail ("the estimated tail
index is `<a>`; at this panel length a product of ratios with every moment finite reads below 2.5
at a measured rate"). Do not claim an infinite moment. Print C3's fitted cumulative rates and add
the true-ratio rate at `T = 3` to the design test. Set T6(c)'s cap from the declared seeds'
computed value, or at 5 of 200.

### m6 (minor). Drift's log-cumulative-weight entry reads the bounded weight

`SequentialStep.clever` is after `g_bounds`. On LC the smallest cumulative `g` is about `1e-4`,
so the bound binds, and movement inside the truncated region reads 0. **Fix:** read
`cumulative_unbounded` (`sequential.py:902-905`, `Mechanism.cumulative_with_unbounded`), and name
the bound in the reading as 2.5 does for `ratio_trim`.

### m7 (minor). R-C9 contradicts the scalar subset that runs today

The scalar subset already runs on a withheld-status fit, with the plug-in spread as its
reference and the clause from `_plugin_reference_clause` (`refute.py:4665-4676`, used at
`:4939`). R-C9 says the ladder "has no reported standard error to compare its refits against".
That is true of a *reported* SE, but it reads as if the scalar refused too. **Fix:** see Q4.
Either run the ladder with the same clause, or keep the refusal with text that says the scalar
reading runs against the plug-in diagnostic and the ladder's separation reading is defined only
against a reported SE.

### m8 (minor). K3 is tautological

Recalibrating P-overfit's predictions per fold by "their own fitted slope" on the scored rows
makes the slope exactly 1 with fold intercepts, so K3 fails G5 by algebra and shows nothing about
the check. **Fix:** recalibrate with a slope fitted on an independent draw from LC (or on the
fold's training rows through inner cross-fitting). The rate then falls to level only if the
check reads scale.

### m9 (minor). G1 is one-sided at the family level, so it barely controls the library path's null

After M2's fix the family rate is at most 0.05, and a one-sided cap at 69 of 1,000 passes a
per-node size inflated by a factor of about 1.4. **Fix:** gate the oracle's unadjusted per-node
5% count two-sided, as Part B's B1 did (`[33, 69]` of 1,000 at one declared node, or the pooled
6,000 node tests with the binomial range adjusted for their dependence by simulation). Keep the
family cap as a printed check.

### m10 (minor). The per-sample rate: 0.05 is defensible for nominal-level caps, but the family needs a pessimistic column, and the adaptive caps need A3's method

- **Where 0.05 is right.** For a cap on a test's level (G3, G4, G4s, G8), the designed per-sample
  rate is the nominal level, so 0.05 is the right declared rate. A3's 0.02 to 0.03 were assumed
  rates for a reading with no nominal level. A3's review accepted 0.02 only because about 280
  valid samples had shown about 0 fails (`impl-review-A3-2.md`, "Is 2% a defensible design
  rate?"). Copying 0.02 here would understate a nominal 5% test's rate.
- **What is missing.** Sandwich-based level gates run above nominal at these sizes. Part B
  measured a family rate of 0.058 for an earlier moment set. At that rate:
  - G8's pass probability is 0.937;
  - a 19-of-200 cap gives 0.982 at 0.06 and 0.82 at 0.08;
  - the family product falls to about **0.86**, against the declared 0.961.
- **Fix.**
  - Add a pessimistic column (0.06) to the family table, and apply 5.3's demotion rule to the
    pilot-based figure.
  - For the adaptive false-flag gates of M1, set the rate from the pilot's Jeffreys predictive,
    as A3 did. They are the gates where a "false alarm" is the main harm of a fail-only tool.
  - Say whether G4's Bonferroni critical value is over the whole calibration family or over the
    slope rows alone. 5.3 says "restricted to those rows", which is ambiguous.

### m11 (minor). The design test must bind every printed reading to a properties column

Part B's declared run computed readings and then discarded them (`impl-review-B3.md`, B1). 5.6
lists counts, budget, seeds and rules, but not the printed lines of C1 to C5. **Fix:** the
design test enumerates each "Printed:" item of 5.3 and asserts that a properties column carries
it.

### Nits

- **n1.** LM has an unbounded Gaussian `Y` and cross-fitted fits, so it needs a declared
  `q_bounds` (`_refuse_unbounded_cross_fitted_scale`). 5.1 states one for LC only.
- **n2.** P-gdrop's single transformer must find its node from the column count. State that the
  design test also pins the node-1 design, so that node 1 is untouched.
- **n3.** `checks=None` adds the history test to every longitudinal fit. At `n = 10^5` with a
  monthly panel, `M` projections per node (more after M2) are seconds to minutes. `plan_only`
  should print the redraw count.
- **n4.** "One row per cluster" for the history test: say which row (Part B's rule) and that the
  choice is seeded from the check's stream.
- **n5.** 2.2's cost table says drift on a default-library fit takes "about two hours". At 95 s
  and 80 refits it is 2.1 h; fine, but say "on one core at `T = 2`".

## Findings from the first-hand source reads (`rows/X130/sources-C.md`, plans `ed1a1b9c`)

These findings were added after the source reads merged. Each one is a plan claim that conflicts
with, or is now settled by, `sources-C.md`.

### S1 (major). The theory of 2.1 and the meaning of 2.3's slopes must follow the per-estimator remainders the sources give

**Failure.** `sources-C.md`'s closing table, from Luedtke Lemma 1 and Díaz Lemmas 1 and 3 with
Theorems 3 and 4, gives three different remainders.

- **LTMLE.** For each node: node `s`'s treatment error `(1 - pi_s/pihat_s)`, times the **total**
  error `Qhat_s - Q_s` of node `s`'s outcome regression, which carries every later node's
  error. The weight is the product of the *estimated* earlier weights.
  - 2.1's [derivation] instead says "the error of the cumulative weight up to that node times the
    error of that node's sequential regression". It concludes that "a mechanism error at an
    early node is carried by every later node's weight".
  - In the source's form, an earlier node enters a later term only through its estimated weight,
    not its error. What propagates is the outcome side: a late regression error is carried in
    every earlier node's total error.
- **SDR.** Díaz Theorem 4, p. 854, and Lemma 3: the outcome factor is the node regression's own
  error against the conditional expectation of the *estimated* pseudo-outcome. It is not the
  total error. Section 2.1 applies "Theorem 3" to SDR. Theorem 3 is the TMLE's, and SDR's is
  Theorem 4, which repeats the bounded-ratio condition.
- **IPSI.** Kennedy Lemmas 5 and 6 and Theorem 3, assumption 4. IPSI is outside Díaz's
  Theorems 2 to 4, because its policy depends on `P` (Díaz p. 850).

**Consequence for 2.3.** Every slope 2.3 adds reads one regression step against its fold's own
target: a regression-only error. For SDR that is the error Theorem 4 multiplies. For LTMLE it is
*not* the total error Lemma 1 multiplies, because that also contains the later nodes' errors
carried through the target. One label, "pseudo_outcome slope", on both fits would tell an LTMLE
user that the slope reads the outcome factor of the remainder, which it does not.

**Fix.**

- Rewrite 2.1 from Luedtke Lemma 1 (LTMLE), Díaz Lemma 3 and Theorem 4 (SDR) and Kennedy
  Lemmas 5 and 6 (IPSI), with the per-node quantities `sources-C.md` lists.
- Drop "the error of the cumulative weight", and recheck "this is why every check reports per
  node" against the corrected form.
- In 2.3, the reading and `validation-methods.md`:
  - the LTMLE slope reads node `t`'s regression step only, not the total node error that enters
    the remainder;
  - the SDR slope reads the regression error that Theorem 4 multiplies;
  - give the two different `what` texts and labels.
- Cite SDR's bounded-ratio condition as Theorem 4 in 2.6 and in the Hill warning, and LTMLE's as
  Theorem 3.

### S2 (major). IPSI needs a `delta = 1` rule, and its theory should now be cited from Kennedy

**Failure.** At `delta = 1`, `W_t = 1` and `V_t = 0`, so the uncentred influence function is
`Y` for any `pihat` and `mhat`, and the remainder is exactly zero (`sources-C.md` sec. 4,
[derivation]; the reviewer checked the algebra from Kennedy's Theorem 2 as transcribed there).

- Every learner check on such a fit reads a nuisance that cannot move the estimate. Drift, the
  gap and the swaps read exactly 0. The history test and the slopes can flag a nuisance that is
  irrelevant to this estimate.
- The plan has no rule for this, and 1.2 runs every check on IPSI. A finding there would be a
  confident fail with no bearing on the estimate, so this is a composition the plan should
  answer explicitly.
- Separately, 2.1's IPSI paragraph, 0 item 4 and 6.1 rest on the code audit "until Kennedy is
  read". It has now been read.
  - Kennedy Theorem 3, assumption 4, needs `||pihat_s - pi_s|| ||pihat_t - pi_t|| = o_P(n^-1/2)`
    for `s <= t`, so each `pihat_t` must converge faster than `n^-1/4`.
  - Lemma 6 shows the squared term `delta(delta - 1)(2a_t - 1)(pibar_t - pi_t)^2 / {...}`.

**Fix.**

- **Rule at `delta = 1`.** On a fit whose every tilt has `delta = 1`:
  - refuse the refit checks with the reason ("the incremental estimate at `delta = 1` is the mean
    of `Y`: its influence function reads no nuisance");
  - mark the mechanism readings as not bearing on the estimate;
  - add a T1 case.
- **Citations.** Rewrite the IPSI paragraph from Kennedy (Theorem 3, assumption 4; Lemmas 5 and 6,
  arXiv v3 appendix pp. 7-10, numbering confirmed against the JASA supplement). Unblock 6.1's
  mechanism sentence. Say that the history test reads the nuisance whose own rate assumption 4
  constrains.
- **Text.** R-C7 (with m4) can cite Kennedy's bound `W_t <= max(delta, 1/delta)` for the tilt
  factor.

### S3 (minor). DWHS is now read in its published form, so the plan's arXiv-only citations and the "unverified numbering" caveats should go

`sources-C.md` sec. 7 confirms that the published numbering and Theorem 3's bounded-ratio
condition match arXiv v4. The published locators are:

- Lemma 1, eqs. (5)-(6), JASA p. 851;
- Theorem 3, p. 853;
- Lemma 2, p. 853;
- Lemma 3 and Theorem 4, p. 854.

`guide/science.md` asks for the published version. **Fix:** update section 0's DWHS row, delete
item 7 of "Sources to read locally", and change 6.2's "arXiv v4 numbering, stated" to the JASA
locators.

### S4 (minor). van der Laan and Gruber, and Bang and Robins, cannot carry the claims section 0 assigns them

- **van der Laan and Gruber.** They state no second-order remainder and no rate condition
  (`sources-C.md` sec. 1). Section 0 item 1 says a read "would let the docs cite" them for the
  static-regime remainder. That is now known to be false.
- **Bang and Robins.** They give double robustness over a union of parametric working models
  only, with no remainder or product-rate condition (sec. 2). Item 2's "and its double
  robustness" must say "parametric".

**Fix:**

- cite Luedtke Lemma 1 (and Díaz Lemma 1) for the static-regime remainder, which then stops
  being a bare [derivation];
- cite van der Laan and Gruber only for the LTMLE algorithm and Theorem 1's influence curve;
- cite Bang and Robins for the recursion only;
- note Luedtke's printing slips (the `SP.t` "`= 0`", and the eq. (2) sum index) where the docs
  quote them.

### S5 (nit). Petersen and Jackson support readings, not tests

`sources-C.md` secs. 5 and 6 bear this out.

- **Petersen.** Sec. 7 says the longitudinal positivity bootstrap needs further work. Section
  2.6's choice of readings with no flag is consistent with that, and no positivity flag should
  be added.
- **Jackson.** Jackson gives balance-over-time tables with no threshold, variance or test.
  Section 0 item 6 suggests citing it "beside the history test if it supports that use". It does
  not support the test's null or p-value. Cite it only for what to tabulate (history-conditioned
  balance, the cumulative weights), not as prior art for a tested balance or the history test.

## Open questions

- **Q1. Agree with (a): Part C ships the history test.** The blind spot is measured, the test is
  exact for a fixed mechanism and cheap, and it is the Bernoulli case of the coverage test X130
  owns. One addition: X132 Part B's "tested balance" at a node, `P_n[(1{A = a}/pi_hat - 1)
  h(H)]`, is the inverse-weighted form of the same moments, `(A - pi_hat) h(H) / pi_hat`, under
  the same null. The remediation should record in `rows/X132/scope.md` that X132 Part B's
  per-node balance reuses Part C's basis and family (or drops the per-node unweighted case), so
  that two families do not test one null.
- **Q2. Agree with (a).** A longitudinal plasmode waits for A3's registration. None of Part C's
  checks depends on it.
- **Q3. Agree with (a), the adaptive P-ok-SL.** 22 CPU-h buys the rate users with flexible
  outcome learners see, and Part B measured half its projection. P-ok-SL is adaptive in the
  regressions only, so the docs' ladder sentence must say "with a GLM mechanism".
- **Q4. Agree with (a) for drift, the gap and the swaps** in plug-in SE units. Part A's machinery
  already reads `plugin_std_error` (`_learner_assessment.py:581-592`). For the ladder, I lean to
  running it with the existing plug-in clause, as the scalar subset does today, and with no
  separation claim. If the thread keeps the refusal, R-C9's text must change (m7).

## Budget

The 47 CPU-h estimate checks out from the stated rates: C4 is 24 + 2.7 + 0.3 h, C5 is about
7.7 h, and the direct simulations about 10.5 h. M1 adds P-gSL (about 0.3 CPU-h of fits, plus 2.5
CPU-h of direct simulation at `R = 2000` if its fit is about 4.5 s). M2 adds redraw time, which
is negligible. The cloud placement with four shards stands.
