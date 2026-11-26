# X122 part (c) implementation review and accuracy review (code `9a71dceb`)

**Verdict: merge-ready after fixes.**

Counts: 1 blocker, 1 major, 8 minor, 6 nits.

Scope: `git diff origin/main...HEAD` (13 files), the rendered reader view
`scratchpad/rr/sampling-weights.reader.md`, plan rev 1 + rev 2, plan-review-c.md, reader-key-c.md.
Scratch scripts are in
`/tmp/claude-0/-home-user/f6ad05f8-6a26-5685-ab49-71323fec49ab/scratchpad/implreview/`, each run
with `cd /home/user/cleverly-tmle && .venv/bin/python <script>`.

- `run_nb.py two-decisions [refutation]` execs the notebook's code cells in order (skipping the
  named cells) and prints support rows, the tipping strength on both bound sides and the benchmark
  internals.
- `ref.py` refutes the page fit and two cross-fitted variants and prints the verdict evidence.

## Plan-review findings: remediation status

| finding | status | evidence |
| --- | --- | --- |
| F1 support labels | remediated | `plain_method = replace(method, targeting=Targeting())`; `run_nb.py`: `weighted supported T07`, `unweighted supported T01.continuous`, all six strata rows `experimental` ("Nearest row: T07 ... (strata)" / "T01.continuous ... (strata)"), `patchy_fit experimental ... differing on missing`. Callback lines 171-172, 187-189, 201, 217 assert every printed label |
| F2 interval statement | remediated (nit N1) | estimate Details: treatment model right, IC interval valid or slightly wide, rate condition for flexible learners, probe SD/SE 0.993 |
| F3 page lists | remediated | diff adds `point-treatment-tmle.md` (tutorial list and weights section), `sensitivity.md`, `refutation.md`, index "twenty-third", `docs/README.md` count; composite study linked by file. `ls docs/examples/*.ipynb \| wc -l` gives 23 = 22 simulated + TWINS, matching README and index |
| F4 bound limits on a weighted fit | partly (M1, m8) | rv read as point bound, `rva` and one-sided limits called descriptive, `cf_y = 1` clip explained; the tipping strength is a confidence-limit value read without that status |
| F5 missing-offer models | partly (m2) | reading says neither offer nor record model has the true form and quotes 481/500; it does not say the outcome model is wrong too |
| F6 exact targets | remediated | grid in the `data` cell, independent `scipy.integrate.quad` in the callback (lines 69-83, 112-125); `summary.log`: "interviewed-population ATE 1.486560, groups high 2.088817, low 0.253574" |
| F7 two-decision size | remediated (m7) | `n=8_000`, 4,755 rows; misses backed by probe (55 and 29 of 500 covered); the rename mapping was not added |
| F8 full cohort | partly (m1) | plan cell says only interviewed records reach the program; where-next points to `survey-nonresponse.ipynb`; the graph legend still says "Y is seen only when S = 1" |
| F9 callback details | remediated | refit assertions in `check_refits`; gap witness divides by `np.hypot(se_w, se_u)`; no calibration slope printed |
| F10 age standardized | remediated | `data-reading`, `protocol-reading`, record-rule comment |

## Checks with no finding

- Refit-bound names only in `check_refits`: `check` reads `truth, frame, true_effect, density,
  interviewed, risk, protocol, weighted, method, study, unweighted, plain_method, comparison_fig,
  fits, assessment, support, weights_report, patchy, patchy_fit, plans_frame, plan_rows`; none is
  bound by `sensitivity` or `refutation`. `REFIT_CELLS = ("sensitivity", "refutation")`. No finding.
- Witnesses that can fail: law arrows (lines 99-103), grid vs quadrature, weights-gap > 5 joint SE
  (fails if weights stop entering; sweep minimum gap 0.423), coverage pairs with their negations,
  `psi_u > psi_w` per group (holds on 500/500 draws), probe counts recomputed from `sweep.csv`.
  No finding beyond m5.
- Probe matches the notebook's fits: same learners, `CrossFitting(enabled=False)`, linear vs default
  fluctuation split, strata design, record rule with record seed = data seed + 1 (notebook 22/23),
  LTMLE learners, 5 folds, `n=8_000`. Only seeds and column names differ. No finding.
- Docs lists: `grep -rn "survey-nonresponse"` and number-word greps over `docs/`, `tests/`,
  `scripts/`, `src/` find no other list or count of tutorials (the "seventeen notebooks" in
  `example-notebooks.md:254` is a dated CI observation). `python -m tests.docs_impact --base
  origin/main --body-file <empty>` gives "No mapped code changed ... PASS". No finding.
- `tests/docs_map.py`: the three areas (observation weights `see=`, point-treatment `see=`,
  survival and longitudinal laws `see=`, which holds `synthetic.py` and `longitudinal.py`) are the
  right homes. No finding.
- Support labels quoted in prose (estimate bullet, failure heading, strata reading, missing-offer
  reading, two-decision reading) all match `run_nb.py` output above. No finding.
- Method-evidence links and laws: T07 = `learned-weighted-tmle` (`_support_rows.py:407-416`, linear
  fluctuation, continuous outcome selected by a covariate); T06 binary biased sample; stratified
  study binary unweighted; composite study binary unweighted with oracle nuisances; G04
  `weighted-ltmle-crossfit` draws from `make_longitudinal_weighted`
  (`tests/studies/weighted_longitudinal_common.py:14-15,80`), so "the law of this lesson" is right.
  No finding beyond m4.
- Bound on weighted fits: the benchmark bound uses `rho = 1.0`; `discharge_risk` gives
  `sigma2_short / sigma2_long = 3.8649 / 1.3410 = 2.88`, `gain_y = 1.88`, so "more than doubles,
  so its cf_y clips to 1" is right; moments are observation-weighted
  (`sensitivity/_outcome_moments.py:86-92`). No finding beyond M1 and m8.
- Strata and variance statements: "not the design strata a survey uses", "independent draws", "no
  survey design strata or finite-population correction" match `data/weighting.py:254-268`. No
  finding.
- Missing-treatment refusal: "supports the effect over everyone, but not the effects among offered
  or not-offered patients" matches `data-design.md:268-271` and the composite contract
  (`dr-tmle/theorem.md`, "What the data do not identify"). The MAR condition in the reading equals
  "treatment missing at random: Y(a) independent of Delta_A given (A, W)". No finding beyond m2.
- Two-decision claims: weighted covers both (probe 477 and 470 of 500), unweighted below truth
  (500/500 and 499/500 draws), "shifts both chances the same way" (sweep: weighted minus
  unweighted difference of plan means -0.018, SD 0.012, against shifts of about -0.04 per mean),
  `Y` rises with `W1` (`longitudinal.py:143`, `_Y["w1"] = 0.3`, `_L2["w1"] = 0.6`) and the sample
  over-keeps `W1 <= 0` (0.9 vs 0.3), so "overrepresents patients whose outcome is less likely" is
  right. No finding beyond N5.
- One-draw sentence: once, in `interpret`; method-evidence carries the required "does not validate
  the method" sentence. No multiplier on a relation below 90% of draws ("8.2 times" is printed and
  the gap exceeds 5 joint SE on every swept draw). No finding.
- Robustness value read as a floor, both sides named. No finding.
- Main path vs dropdowns: the three Details hold theory, repeated-draw counts and the strengths'
  definitions; the plain explanation of why the weights give the population target is on the main
  path (`estimate-heading`, `identify-reading`). No finding.

## Findings

### B1 (blocker). `refutation-reading` gives the wrong reason the verdict is withheld

The reading says "`cleverly` gives a pass or fail only when a simulation study backs the check for
this kind of fit, and none covers a weighted fit." Weighting is not an axis of
`CalibrationScope.mismatches` (`validation/_interpretation.py:684-737`). The fit is withheld
because it is in sample and uses a penalized logistic learner. A weighted cross-fitted fit gets a
verdict. `ref.py` output:

```text
page passed None {'evidence': '... Where this fit differs, it has no out-of-fold predictions and a learner outside those studied.'}
xf-unpen-weighted passed True {'evidence': 'An exact reference or a simulation study of this kind of fit sets its pass or fail.'}
```

Remediation: say that no study backs these checks for a fit without out-of-fold predictions or
with these learners, as the evidence line says. In `check_refits`, assert that each test's
`evidence` contains "no out-of-fold predictions", so the reading fails if the reason changes.

### M1 (major). The tipping strength 0.13 is a confidence-limit value read without its status

`sensitivity` bisects on `omitted_confounding(cf_y=1.0, cf_d=m).ci_lower`. The reading says "a
weight-side strength of 0.13 would pull the lower limit to zero". `interpret` turns it into the
conclusion ("one with a much larger weight-side strength could [overturn the answer]"). The
descriptive sentence lists only "the 0.316 and the one-sided limits". The point bound, which the
reading treats as derived for the weighted law, tips at another value. `run_nb.py` output:

```text
tipping cf_d on point-bound lower at cf_y=1: 0.1489
tipping cf_d on ci_lower (notebook): 0.1277
```

Remediation: bisect on `.lower` (0.15) and read it as the strength at which the range reaches zero.
Or keep `ci_lower` and name the 0.13 among the descriptive values in the reading and in `interpret`.
Update `check_refits` to match.

### m1 (minor). `plan` graph legend undoes F8

"Y is seen only when S = 1" implies that `W` and `A` are seen for every discharge, which is the
missing-outcome design that `where-next` sends elsewhere. The cell text says only interviewed
records reach the program. Remediation: "only rows with S = 1 reach the analyst".

### m2 (minor). `missing-offer-reading` omits that the outcome model is wrong too, and two limits

"neither the offer model nor the record model has the true form, and the estimate leans on the
outcome model too" reads as if the outcome model rescues the fit. The outcome model is the same
pooled linear regression on the composite view (`composite.py:171-199`), and it misses the
`A x discharge_risk` term, so no model is exactly right. The quoted 481 of 500 draws is the reason
to trust it here. Two conditions or limits are also missing. Composite positivity (each kind of
patient needs a chance of a kept record in each arm) is unstated (`dr-tmle/theorem.md`,
conditions table). The fit is in sample only ("hence `cross_fit=False`"), while the estimate cell
tells readers with flexible learners to use `CrossFitting(n_folds=5)`. Remediation: one clause
saying the outcome model is also an approximation, and one sentence that a missing treatment
needs a fit without out-of-fold predictions. Add the positivity condition in plain words.

### m3 (minor). `failure-reading`: "agree only when" states a necessary condition that is false

The two targets agree exactly when the interview chance and the effect are uncorrelated over the
population. Effect modification by a sampling characteristic can still average out. Remediation:
"The two targets agree when ..., but here discharge risk does both."

### m4 (minor). `method-evidence` table: missing rows and an incomplete gap sentence

The rule (`example-notebooks.md`, "How we know the method works") asks for one row per fit. The
unweighted fit (`T01.continuous`, `canonical-tmle`) and the unweighted plan fit (`G02`,
`canonical-ltmle-crossfit`) print `supported` but have no row. The G04 study uses the generating
treatment and censoring mechanisms (`KnownLongitudinalMechanism`) and quasi-binomial GLMs on 2,000
rows (`weighted_longitudinal_common.py:110-113`). The lesson fits logistic mechanisms on 4,755 rows,
which is a gap of the kind the rule names ("a fitted mechanism"). "with linear and logistic models"
fits the T07 study only, because T06 uses exact nuisances. Remediation: add the two rows, one gap
sentence for the fitted mechanisms, and move the learner clause to the T07 link.

### m5 (minor). Refutation readings without a witness

`check_refits` asserts `passed is None`, `original == psi` and the placebo mean. It does not assert
"the noise column does not move it" or "the 70% refits spread about as much as the standard error
predicts" (stored 0.028 against 0.02971). Remediation: assert
`|rcc mean - psi| < 0.1 * se` and `0.5 < subset sd / expectation < 1.5`, or the bound the reading
implies.

### m6 (minor). Forest truth contradicts the plotting contract

`plotting.forest(..., truth=truth["ate"])` passes one number, which "needs rows that all estimate
one quantity" (`plotting/_forest.py:246-253`). The unweighted row then shows a "True value"
cross at 1.0, though the page says its target is 1.487. Remediation: pass a mapping by row label,
`{"weighted": 1.0, "unweighted": true_effect(interviewed)}`, and adjust "the cross in the figure".
Or draw the cross on the weighted row only.

### m7 (minor). Two-decision lesson keeps generic column names

The data-step rule asks for `frame.rename(columns=...)` with another generator's mapping, and F7
asked for the mapping. The lesson keeps `A1, A2, W1, ...` and describes them in a comment.
Remediation: rename to program names, or record the deviation and its reason in the plan.

### m8 (minor). Sensitivity reading: incomplete reason, and F4's scale clause missing

"no simulation study checks them on a weighted fit". Every `ovb_limit` row also requires a binary
outcome (plan review F4, `validation-methods.md:1268-1272`), so the limits are uncovered for the
continuous score too. F4 also asked for one clause that `cf_y` is relative to the fitted outcome
model's remaining variation. The fitted model omits `A x W1`, so the bound at a given `cf_y` is
wider than under the true regression. Remediation: "on a weighted fit or a continuous outcome", and
"left after the fitted outcome model" in the Details definition.

### Nits

- N1 `estimate` Details: "fitted by maximum likelihood". `LogisticRegression(max_iter=1000)` is
  L2-penalized (`.venv/bin/python -c "...LogisticRegression().get_params()['C']"` gives `1.0` on
  sklearn 1.9.1). Say "lightly penalized maximum likelihood", or say nothing about the fitting
  method.
- N2 Who sets the interview chance changes from cell to cell: "An outside survey firm then picked"
  (`plan`), "which the program set" (`plan` graph reading), "a chance that the program sets"
  (protocol), "the firm never set" (`assessment-reading`), "the firm set it" (`interpret`).
- N3 `assessment-reading`: "Both checks read the fitted treatment model" follows the
  sampling-weight sentence, which reads no model. Name the two checks.
- N4 `title`: "The answer needs two things the data cannot check" reads as a complete list.
  Consistency and no interference are also uncheckable. Use "rests above all on two things".
- N5 `two-decisions-reading`: "both intervals miss" holds on 84.2% of swept draws (sweep:
  `lu both miss 0.842`), and on 89.0% for `always` alone. Add "here" before the probe counts.
- N6 `interpret`: "This is not the effect among patients like those interviewed (1.489)": 1.489
  is the unweighted estimate. The effect is 1.487.

## Commands and outputs for numbers above

```text
$ .venv/bin/python scratchpad/implreview/run_nb.py two-decisions        (all cells < 2 s)
weighted supported T07 | Row T07 covers this configuration.
unweighted supported T01.continuous | Row T01.continuous covers this configuration.
patchy_fit experimental None | ... Nearest row: T07 (learned-weighted-tmle), differing on missing.
strata weighted ate[high_risk=1.0] experimental None | ... Nearest row: T07 ..., differing on qualifiers (strata).
strata unweighted ate[high_risk=1.0] experimental None | ... Nearest row: T01.continuous ..., differing on qualifiers (strata).
tipping cf_d on point-bound lower at cf_y=1: 0.1489
tipping cf_d on ci_lower (notebook): 0.1277
discharge_risk sigma2_long 1.3410 sigma2_short 3.8649 ratio 2.882 gain_y 1.882 gain_d 0.0369 bound rho 1.0
age sigma2_long 1.3410 sigma2_short 1.5515 ratio 1.157 gain_y 0.157 gain_d 0.0246 bound rho 1.0
placebo None descriptive / subset None descriptive / random_common_cause None descriptive

$ .venv/bin/python - (reads probes/sampling-weights/sweep.csv)
truth 0.7804261941408509 0.4188564604920193
u_hi>w_hi 1.0 u_lo>w_lo 1.0 both 1.0
lu always<truth 1.0 never 0.998
lu both miss 0.842
gap/(sqrt2*w_se)>5 approx 1.0 min gap 0.42289026940957175
lw diff - lu diff {'mean': -0.018, 'std': 0.0119}

$ .venv/bin/python scratchpad/implreview/ref.py
page passed None {'evidence': '... it has no out-of-fold predictions and a learner outside those studied.'}
xf-unpen-weighted passed True {'evidence': 'An exact reference or a simulation study of this kind of fit sets its pass or fail.'}
xf-unpen-unweighted passed False {...}
```

## Remediation (code `cf6e9d7a`, cleverly-tmle #857)

| finding | fix |
| --- | --- |
| B1 | `refutation-reading` now gives the real reasons: no study covers the noise-column check at all ("No study covers this test."), and the placebo and subset studies do not cover a fit with no out-of-fold predictions and these learners; "an exact reference or a simulation study" (accuracy A3). `check_refits` asserts both evidence strings |
| M1 | bisection on the point bound `.lower`, prints 0.15, read as "the range reaches zero"; `check_refits` brackets +-0.01 on `.lower` and asserts "0.15" |
| m1 | legend "only rows with S = 1 reach the analyst" |
| m2 | outcome model named as an approximation too; positivity of a kept record in each arm; in-sample requirement (`CapabilityError` on cross-fitting) |
| m3 | "agree when ..., but here discharge risk does both" |
| m4 | rows for the unweighted fit (ordinary point-treatment TMLE, T01.continuous) and the unweighted plan fit (cross-fitted end-of-study LTMLE, G02); fitted-vs-true mechanisms gap sentence; learner clause on the T07 link |
| m5 | witnesses: noise-column mean within 0.1 SE of psi; subset SD / expected spread in (0.5, 1.5) |
| m6 | forest truth mapping by row label (1.000 weighted, 1.487 unweighted); "the cross on its row" |
| m7 | deviation recorded in plan-c.md (rev 3): generic columns kept, said on the page |
| m8 | "on a weighted fit or a continuous outcome"; Details define `cf_y` relative to the fitted outcome model and say the bound is wider because that model misses `A x W1` |
| N1-N6 | done ("fitted by maximum likelihood" dropped; survey firm throughout; overlap checks named; "rests above all on two things"; "here" before probe counts; interpret quotes the unweighted estimate only) |

## Reader rounds 2 and 3, accuracy recheck

- Round 2 (fresh persona, Opus medium): Q1-Q7 correct. Blocking flags fixed: optional protocol (skip on a first pass, field names in the comment); `q_bounds` and linear-fluctuation bullets in plain words; the unweighted fit's correction step (estimate identical to three decimals under both steps, asserted in `check`); strata as "a guide" in interpret; R^2 and largest-weight readings; "range" defined; robustness value converse corrected ("one stronger on both sides can"); `pseudo_learner` comment.
- Round 3 (fresh persona): Q1-Q7 correct, one blocking flag (advice to try a flexible outcome model conflicted with the no-range note); fixed: "if your score has a fixed range, compare a flexible outcome model fitted out of fold with `q_bounds`".
- Accuracy recheck (Opus medium, repo access): A1 blocker, the contour used the default grid (0 to 0.15), so it drew no zero line and no benchmark points while the reading described them; fixed with `contour(grid_bounds=(0.4, 1.0))`, and `check_refits` asserts the `cleverly-null-contour` gid and both benchmark labels. A2 and A3 fixed as above. No main-path explanation sits in a dropdown.
- Retained tells (PR body): the "X, not Y" population sentences, which are the lesson; the `Simulated data only` code comments.
- Final: mechanical report PASS 1,993 / 2,000; fast and slow notebook tests, links, prose, freshness, `nox -s docs`, `tests.docs_impact` PASS.
