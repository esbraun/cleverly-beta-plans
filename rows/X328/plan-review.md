# X328 plan review (rev 1)

**Verdict: amend then implement.** The caps are right in direction, scope and size, and nothing found makes a row wrongly licensed that was not before. Two statements about the tilt must be corrected before they reach the code comment and the docs.

Reviewed: plans commit `b9de5aae0`, library `eccc61e2`. Counts: **0 blockers, 2 majors, 8 minors, 1 nit.**

No library file was edited. Runs used one process while another job of the row held the machine. "Mine" marks a number I computed; its command and output are in the last section.

## Verified claims

| check | claim | result |
| --- | --- | --- |
| 1 code | 36 rows get a cap: 8 `_lr_rows`, 5 `_sg_rows`, 17 tilt, 2 `censored_pit`, 4 `path_pit` | true, counted in `VERDICT_EVIDENCE` (87 rows) |
| 1 code | the tilt rows bound neither p nor p/n; the others hold the p/n caps stated | true |
| 1 code | `covariates_per_row` is adjustment columns over all rows; no affected row admits clusters | true (only `plasmode` sets `clusters_min`) |
| 1 code | `cap_tilt` at 3954, `_tilt_rows` at 3454, `_censored_pit_rows` at 2386, `T46` at 1820, `_design_width._TOLERANCE` = 1e-9 | true. Four other citations are off: finding 10 |
| 2 theory | ends: sigma^2 high, nu^2 low, opposite signs, factor 1/2 | true: d(sigma nu) = nu d(sigma^2)/(2 sigma) + sigma d(nu^2)/(2 nu) |
| 2 theory | regret: one sign, order of the squared blip error at margin exponent 1 | true, and it is C8 of the point-treatment page |
| 2 theory | PIT noncentrality of order d/sqrt(n) | true: E[e^2] enters through the curvature |
| 2 theory | tilt remainder | order right, **sign wrong**: finding 2 |
| 2 theory | linear remainder does not arise | true: no reduced regression on an estimated index, and no status changes |
| 3 scope | caps equal p^2/n of the cells | true: `ovb_limit_coverage/cells.csv` records .001 at n = 2,000 on every O cell; laws have 2, 3, 2, 3, 7 and 3 columns |
| 3 scope | the new cap implies the p/n cap for n >= n_min; the table of allowed covariates | true |
| 3 scope | `msm_bound_limit`, `evalue_limit`, `placebo`, `negative_control_outcome`, `subset`, `reassignment`, exact rows stay | reasons hold. I tried to break the "product of errors" reason with a wrong outcome model and it held: mean t of an ATE -.029 (error .038) with 45 covariates at n = 2,000, against -.027 with 2 |
| 4 probes | influence curves of the three drift scripts, truths by quadrature, noise columns independent of the law | correct. Drift is what the plan says, the error less the mean of the exact curve |
| 4 probes | numbers of findings 1, 3, 4, 6, 7, 9 and of sections 2a and 9 | match `drift.csv` and `pit.csv`. Exceptions in findings 3 and 4 |
| 6 no study | no committed verdict reads a cap | true with the slack. Without it one would: see check 10 |
| 9 nuisance | no key reads a learner | no finding |
| 10 floating point | the slack 1e-9 is enough | true: over all fits exactly on each cap up to n = 10^8, none is refused with it, and it admits no p + 1 and no n - 1. Without it 41 to 105 fits a cap are refused, the cells with 3 covariates at 2,000, 4,000 and 8,000 rows among them |

## Findings

### 1. Major. At the cap, the tilt's drift is not that of its cells, with the learner its cells ran

Section 2 says "The drift at the cap is then that of the cells", and 2a question 1 supports it with the optimal rule and the learned rule only. No tilt fit was run at the cap, though 17 of the 36 rows are tilts.
The study's own outcome learner has all pairwise products, (p + 1)(p + 2)/2 columns, so at a fixed p^2/n its columns over sqrt(n) grow like sqrt(n). Mine, `tilt_drift.py` with `PAIRS=1`, gamma 2, all licensed under the proposed cap:

| n | p | p^2/n | columns / sqrt(n) | drift, SE | error | draws |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1,000 (the cell) | 2 | .0040 | .19 | .027 | .008 | 299 |
| 8,000 | 5 | .0031 | .24 | .044 | .005 | 171 |
| 20,000 | 8 | .0032 | .32 | .059 | .008 | 65 |
| 50,000 | 14 | .0039 | .54 | .111 | .009 | 39 |

The drift at 50,000 is four times the cell's. It is about .2 SE per unit of columns/sqrt(n), the same rate as the plan's fits past the cap (.45 at 2.1, .74 at 3.7). Extrapolated, it is about .4 SE at a million rows with 63 covariates.
This does not undo the cap: .11 SE costs a two-sided interval little, and the uncapped rows are far worse. But the plan presents the growth as a matter of "a rich learner on a few covariates", when it is the cells' own configuration, and question 4 stops the row only for "a learner with columns proportional to p", which leaves this case out.

**Remediation.** (a) In section 2, limit the sentence to nuisances whose columns are proportional to p, and say that with the studies' own pairwise learners the drift at the cap grows with sqrt(n). (b) Add an at-cap tilt fit to section 2a question 1 and to `drift.csv`: at least n = 50,000 with 14 covariates, `PAIRS=1`, with enough draws for an error near .01. (c) Extend question 4 to the studied learner and name the drift that would stop the row. (d) Put the measured size in the docs sentence of section 7. (e) No key on the learner, and no `n_max`, is needed for this.

### 2. Major. The tilt remainder has the wrong sign

Section 2 says the remainder "holds (1 - pi) h''(Q) (Q_hat - Q)^2 / 2". The estimator's error from this term is **minus** that. The influence curve corrects the plug-in by h'(Q_hat)(Q - Q_hat), so what is left is h(Q_hat) + h'(Q_hat)(Q - Q_hat) - h(Q) = -h''(Q - Q_hat)^2 / 2.
For gamma > 0, h is concave in Q, so h'' < 0 and the plan's formula predicts a negative cross-fitted drift. The plan's own evidence is positive (+.35 and +.74 at gamma 1 and 2, -.26 at -1).
Mine, a first-order evaluation on the study law with pairwise columns: with the minus sign -.25, +.49, +.86 at n = 4,000, p = 20 (measured -.26, +.35, +.74), and -.13, +.26, +.46 at n = 1,000, p = 10 (measured -.16, +.21, +.45). The theory therefore explains the finding once the sign is right.
It is major because section 3 item 6 and section 7 copy this remainder into the comment at `_TILT_THEORY` and into `validation-methods.md`.

**Remediation.** Write -(1 - pi) h''(Q)(Q_hat - Q)^2 / 2, and state the direction: upward for gamma > 0 and downward for gamma < 0 when cross-fitted. Say that in sample the optimism of the fit turns it round (measured -.58 at gamma 2, n = 4,000, p = 20).

### 3. Minor. Three quoted ranges do not match `drift.csv`

- Section 2, Tilt: ".23, .35 and .75 at -1, 1 and 2". The cross-fitted fit has -.260, .350 and .742. The .23 is the *in-sample* value at -1 (.2258).
- Finding 5: "by .17 to .25 of p/sqrt(n) at moderate overlap". The four unlicensed fits give .14 to .27.
- Finding 2: "covers .912". The file has .9106, so .911.

**Remediation.** Requote from the committed file, with signs.

### 4. Minor. One line of `drift.csv` contradicts finding 7 and is not explained

Fit `rule`, pairwise products, n = 2,000, p = 10, multiplier 0 drifts by -.148 SE (error .011). Finding 7 says the estimate has no drift, "with main terms", and is silent on this line.
The cause is the probe's target and not the estimator. The script takes the value of treating everyone as the truth, but here the learned rule leaves some people untreated, and `ey_learned_rule` targets the value of the rule it learned. Mine: 1.5% untreated, whose regret is -.150 SE.
So the exemption of the plain-estimate rows stands, but a reader of the file would think it fails.

**Remediation.** Say so in finding 7 and in the docstring of `ovb_drift.py`, or compute the target at the realised fold rules. Drop the ends of that fit from any reading of finding 5.

### 5. Minor. `check_scope_containment` protects 6 of the 36 rows, not all

Section 2 says that function refuses a p/n above the cells' and that X326 adds the same for p^2/n. It needs a size and a power cell. The 13 `ovb_limit` and 17 tilt rows are coverage rows with neither, and X326 plan section 3 item 5 says their containment "is a test of its own".
The plan's test "the cap equals the cells" does cover them, so this is wording, but that test is then the only guard.

**Remediation.** Correct the sentence, and mark that test as required for the 30 coverage rows.

### 6. Minor. The end-to-end tilt test cannot see the p^2/n cap

At n = 4,000 with 20 covariates p/n is .005, past the new p/n cap .002 as well. The fit stays descriptive when the p^2/n axis is missing or ignored, and the listed mutation drops both caps.

**Remediation.** Use a fit that passes p/n and fails p^2/n, such as n = 10,000 with 20 covariates (.002 and .04), or n = 5,000 with 10 (.002 and .02), and drop the p^2/n cap alone as the mutation.

### 7. Minor. The rounding example is wrong, and the slack matters more than stated

(2/2,000)^2 x 2,000 *is* exactly .002 in floating point. The failing case is 3 covariates: (3/2,000)^2 x 2,000 = .0045000000000000005 > .0045, the strata and censored PIT cells themselves.
Without the slack the S4 cells would leave their own row, and `ovb_limit_default_level.scope_fault`, which `in_scope` of that study reads, would say "configuration". So "no registered result moves" depends on the slack.

**Remediation.** Correct the example. Make the slack a condition on X326 Part B, or a required item here, in `mismatches` and `plain_mismatches` alike, through one shared helper. Test the cells' own (p, n) by name.

### 8. Minor. For the continuous-time `path_pit` rows the cap is not the largest value of the size cell

Section 1 says every row takes "the largest value its own cells ran". The size cell CF1 ran 3 covariates at n = 2,000 (.0045). The caps 9/4,000 and 9/8,000 are those of the power cells CF5d and CF5c. The cap is right, because containment takes the smaller of the two kinds, but the reason differs, and the drift at issue is one of size.
The path rows were also not probed at all: their cap rests on the censored PIT by analogy.

**Remediation.** Say both in section 1.

### 9. Minor. The docs list misses places, and two listed pages need more than a new number

- `docs/technical-reference/continuous-time-longitudinal.md:325` states what the global readings cover, and is not listed.
- `docs/technical-reference/method-evidence/longitudinal-calibration.md:226` joins global and per-step readings in one row with one covariate cap. Only the global one changes, so the row must split. Lines 228 and 229 say "as above" about the caps of the per-step row, which will no longer hold.
- `docs/technical-reference/method-evidence/survival-calibration-continuous.md:228` says "a bound that scales with n: 30 covariates at n = 20000 are covered". That becomes false (the cap allows 9).
- `docs/user-guide/sensitivity.md:566-580` lists what makes a tilted interval descriptive, and `:485-490` lists it for the bounds. Both need the covariate cause; one sentence elsewhere is not enough.
- `docs/technical-reference/validation-methods.md:2057` states the learned-rule caps.

**Remediation.** Add the first page and name these lines in section 7. `survival-calibration-local.md` stays as it is.

### 10. Minor. Four citations point at the wrong line

`_lr_rows` is at 3280 (cited 3264, inside `_LR_DESIGNS`), `_sg_rows` at 2949 (cited 2953), `_path_calibration_rows` at 2696 (cited 2690, a blank line), and the row of condition C8 at `point-treatment-tmle.md:2765` (cited 2756). `interp:3493` is inside the tilt row's scope. **Remediation.** Correct them.

### 11. Nit. The size of the pairwise design at 1,000 rows

Section 1 gives columns/sqrt(n) as .06 at 1,000 rows. That counts p^2/2 = 2 columns where the fit has 6, so it is .19 (and .73, not .6, at 100,000 with 20 covariates).

## Checks with no finding

- **Check 6, no study.** Right. A cap withdraws licenses only, and the studies' fits sit on it.
- **Check 9, nuisance standard.** Point 2 holds: the axis reads n and p. Point 4 holds if the docs sentence keeps "which users check with the validation tools".
- **Check 5, other tests.** Each capped row, the slack and the reasons table have a mutation that can fail. The rows for the optimal rule end to end and the stored fit need none beyond "drop the axis".
- **Check 10, routes.** Folds, repeats, clusters, weights, missing outcomes, refits, stored copies, contrasts and the robustness value are all marked. One reader is not in the list: `tipping_gamma(use_ci=True)`, which asks the same row through `tipping_claim` and reads `studied_tilts`. Section 6 names it, so add it to the table with a test at section 3 item 4.

## Open questions

| question | answer |
| --- | --- |
| Accept that the tilt rows then cover few real analyses? | Yes. The cap is what the study ran, and the interval still prints |
| Widen the rows with a study of 10 to 20 covariates? | Yes, in a row of its own. It must declare the outcome learner's columns, because finding 1 shows that they and not p drive the drift |
| One looser cap for all rows? | No. The optimal rule drifts by .42 SE at .05 |
| `T46`'s label here? | No, X331 |

## Commands and output

Run in `/home/user/cleverly-tmle` with `PYTHONPATH=.` and one process; scratch deleted.

- `PAIRS=1 python tilt_drift.py OUT SECONDS 1 10 N P`, mean of drift/sd (error) at gamma -1, 1, 2: 1,000/2: -.013 (.004), .010 (.006), .027 (.008); 8,000/5: -.007 (.003), .024 (.004), .044 (.005); 20,000/8: -.007 (.005), .031 (.007), .059 (.008); 50,000/14: -.020 (.006), .061 (.008), .111 (.009). Licensed share 1.0 in all.
- Tilt theory: -E[(1 - pi) h'' v]/2 over the standard error, v = columns / (.9 n E[g pi Q(1 - Q)]) x (Q(1 - Q))^2, h'' = -2 e^gamma (e^gamma - 1) / (1 - Q + e^gamma Q)^3, 80-node quadrature on `missingness_tilt_law`. Output: 4,000/20: -.253, .488, .864; 1,000/10: -.134, .259, .459.
- Rounding: `(p/n)**2*n > p0**2/n0` over every integer fit on the cap. Refused without slack / fits: binary `ovb_limit` 67/446, strata and censored PIT 105/223, tilt 88/631, path LD 41/223, path CT 75/158 and 47/111. With slack 0 everywhere. `repr((3/2000)**2*2000)` = 0.0045000000000000005; `(2/2000)**2*2000` = 0.002.
- Wrong outcome model: ATE 0, logit Q quadratic in W1 and fitted linear, 5 folds, n = 2,000. p = 2: mean t -.027 (.038), coverage .956, 659 draws. p = 45: -.029 (.038), .944, 746 draws.
- Regret in `ovb_drift.py`, `rule`, `PAIRS=1`, 2,000/10: the outcome model refitted on 1,800 rows, 222 draws, read on 40,000 fresh rows: share untreated .0152, regret -.00256, standard error .0170, ratio -.150.
- Drift over p/sqrt(n), from `drift.csv`, fit `rule`, main terms, moderate overlap: 2,000/20 .197 and .189; 2,000/45 .268 and .242; 8,000/40 .144 and .155; 8,000/90 .175 and .170.
- Rows: a loop over `VERDICT_EVIDENCE` printed 87 rows; the four affected instruments hold 36.

## Remediation (plan rev 2)

All 11 findings are adopted.

| finding | section changed |
| --- | --- |
| 1 | 2 (what the cap does not hold), 2a questions 1, 3 and 4, 7. The at-cap fits are in `drift.csv` |
| 2 | 2, the tilt |
| 3 | 0 (findings 2 and 5) and 2 |
| 4 | 0 (finding 7) and the docstring of `ovb_drift.py` |
| 5 | 2 and 4 |
| 6 | 4: 5,000 rows with 10 covariates, and the p^2/n cap dropped alone |
| 7 | 2a question 3, 3 item 1, 4 |
| 8 | 1 |
| 9 | 7 |
| 10 | 0, 1 |
| 11 | 1 |
| route `tipping_gamma(use_ci=True)` | 2a question 2 and 4 |

Changed by the author too: the coverage of the licensed optimal-rule limit at n = 20,000 with 20 covariates. The .900 of rev 1 came from 418 draws. A disjoint run of 2,628 draws gives .924, and rev 2 pools the two (.921). The larger fits were rerun on fresh draws for the same reason.

## Repeat review of rev 2

**Verdict: accept. 0 blockers, 0 majors, 2 minors, 3 nits.** The five are wording fixes that change no cap, row, test or
study, so no further repeat is needed. Read: the fix `93e92c08a` only, against library `eccc61e2`.

**The 11 findings.** All are answered, and the new text is correct except as listed below.

| check | result |
| --- | --- |
| Sign of the tilt remainder | Right. With pi and g correct, the error left is E[(1 - pi){h(Q_hat) + h'(Q_hat)(Q - Q_hat) - h(Q)}] = -E[(1 - pi) h''(Q)(Q_hat - Q)^2] / 2 to second order. h = e^gamma Q / (1 - Q + e^gamma Q) has h'' = -2 e^gamma (e^gamma - 1) / (1 - Q + e^gamma Q)^3, negative for gamma > 0, so the drift is up there, down for gamma < 0 and zero at 0 |
| Size of the remainder | My own evaluation on the study's law gives -.253, .488, .864 at 4,000 rows with 20 covariates, as quoted. For the cap it gives .033 (1,000 with 2), .045 (4,000 with 4) and .123 (50,000 with 14) at gamma 2; measured .032, .042, .096 |
| What the cap bounds, main terms | Right. (p + 1)/sqrt(n) at a fixed p^2/n does not grow; the tilt formula gives .025 in the cell and .017 at 50,000 and 100,000 rows |
| What it does not bound, pairwise | Right. (p + 1)(p + 2)/2 over sqrt(n) grows like sqrt(n). At 100,000 rows with 20 covariates the formula gives .17 SE at gamma 2, inside the .3 of question 4(b) |
| Optimal rule with its cell's own pairwise learner | The plan's probe uses only products with treatment, but S7 ran all pairwise products. This hides nothing: at the rule's boundary Q(1, W) = Q(0, W), so columns shared by the arms cancel in the blip to first order. Fresh draws with S7's columns: -.087 (error .030, 68 draws) at 50,000 with 10, against -.086 (error .013, 724 draws) at 2,000 with 2 |
| Numbers | Plan, remediation table and X331 match `drift.csv` and `pit.csv`, except findings 3 and 4. The pooled coverage .921 follows from 418 and 2,628 draws |
| Rows and caps | 87 rows, 36 capped: 13 `ovb_limit` (8 + 5), 17 tilt, 2 `censored_pit`, 4 `path_pit`. Each cap equals p^2/n at the cells of section 1, each implies the row's p/n cap from `n_min` on, and the allowed covariates are right |
| Tests of findings 5 to 7 | 10/5,000 passes the tilt's p/n cap and fails p^2/n, so the new mutation can fail. (3/2,000)^2 x 2,000 exceeds .0045 in floating point, so the slack is needed |

### Findings

1. **Minor. Section 2, "Why the cap of the cells", and question 4(a).** "With columns proportional to p, the drift at the
   cap is that of the cells" holds only when the columns per covariate are also no more than the cells ran. The drift is
   about linear in columns over sqrt(n): a spline learner with 10 columns a covariate has about 20 columns at 1,000 rows
   with 2 covariates, where the tilt cell had 6. The cap stops the growth with n and does not fix the level. Section 1
   says this of a learner with many columns, so the plan contradicts itself, though no cap depends on it.
   **Fix:** "With columns proportional to p, the drift at the cap does not grow with n, and it is at most about that of
   the cells when the learner has no more columns per covariate than theirs." In 4(a), compare one learner at the cap
   with the same learner at the cell's n and p.
2. **Minor. Section 0, finding 1 (new in rev 2).** "The registered study measured .933 in the cell" stands beside the
   coverage at the *default* strengths, but .933 is the study's value at the stronger, *measured* ones
   (`ovb_limit_default_level/properties.csv`, `S7_optimal_upper__measured`: .9344 over all fits, .9332 in scope). At
   the default strengths it is .9368, or .9356 in scope (20,000 draws).
   **Fix:** ".937", with "at the default strengths, 20,000 draws".
3. **Nit. Section 2a, question 1.** The learned-rule ends at 20,000 rows with 6 covariates "drift by .01". The file has
   -.0154 and .0118. **Fix:** ".01 to .02".
4. **Nit. Section 0, finding 5.** "Up to .39 at weak overlap" is the drift in SE (.3858) at 8,000 rows with 90. As a
   multiple of p/sqrt(n), which the sentence states, that fit gives .383, and the largest is .397 (50,000 with 50,
   -.0888, error .025). **Fix:** ".40".
5. **Nit. Section 0, finding 5.** The range ".14 to .27" comes from the four unlicensed main-terms fits. The licensed ones
   give .04 to .22 of p/sqrt(n) (20,000 with 20 and 50,000 with 50). **Fix:** add "in the four fits past the p/n cap".

### Commands

Run in the library with `PYTHONPATH=.`, scratch outside both repos.

- Remainder: the formula above over the efficient standard error, with v = columns / (.9 n E[g pi Q(1 - Q)]) x
  (Q(1 - Q))^2, over 2,000,000 draws of `missingness_tilt_law`; columns 1 + p + p(p - 1)/2 or 1 + p within the arm.
- Optimal rule: `optimal_drift.py` with its products replaced by `PolynomialFeatures(2, interaction_only=True)`,
  `FIRST_SEED=900000` and `950000`, 4 processes, 75 and 40 seconds.
- Rows: a loop over `VERDICT_EVIDENCE` printing instrument, rule, `n_min` and `covariates_per_row_max`.

**Remediation.** All five are adopted as written, in plan rev 3.

## Repeat review of rev 4

**Verdict: accept. 0 blockers, 0 majors, 3 minors, 6 nits.** The stopping rule can now be read from the evidence, and
no comparison stops the row. No finding moves a cap, a row or a label. All fixes are wording, one docstring and one guard.
Read: the diff of rev 4 against its parent, its two files of evidence, the raw draws, and the library at `eccc61e2`.

### What was checked

| check | result |
| --- | --- |
| Table of question 4 against the files | All drifts, errors and draws match `drift.csv`, and all rates match `pit.csv`. One rounding: finding 9. `summarize.py` run again on the raw draws gives both files byte for byte |
| Verdicts, on every line at 100,000 rows | 65 readings, also the ends, strengths, gammas and estimands the table leaves out. (a): no excess passes 2 errors, and excess plus 2 errors is at most .041. (b), one-sided: the worst excess is .050 (error .006), the weak-overlap contrast's upper end, which the table shows. (b), two-sided: at most .123 (error .006). (c): at most .042 plus 2 errors, .073. No line left out reads worse, and none is inconclusive |
| Signs | Lower end up and upper end down is inward. "Move outward" and "inward by" are right on every row |
| The rule | Sound. "Holds" under (a) means an excess below .1 SE, about .011 of one-sided coverage; the evidence is tighter, below .045. .3 SE costs .010 of two-sided coverage, as stated. The plan says that the .1 was set after the fits |
| PIT text | 440,000 rows with 670 covariates, 89,000 with 133, 9 instead of 30 and 6 instead of 12 all follow from the caps. The statistic is now described as implemented |
| Regret, orthogonality | f(0) times the mean squared error over 2 is right. The orthogonality reason is right: the outcome error is linear in residuals with mean zero given treatment and covariates |
| CF1 rows | `n_min` 4,000 and 8,000, p/n caps 3/4,000 and 3/8,000; CF1 is named by both rows at 2,000. The exception in the test is right, and containment takes the smaller kind |
| Tilt note | `studied_tilts` returns `None` for any mismatch but gamma and level, `_tilt_of` subsets `readings` and `studied` only, and `_tipping_qualification` prints one generic clause. Tilt rows are in sample or 10 folds, so 5 folds gives the generic note |
| Tipping test, fresh fits | 6 samples of the tilt's law, n = 5,000, null .03 below: a crossing in all 12 fits, all licensed today with 2 and with 10 covariates. With 5 folds no study covers the fit |
| Robustness test, one fresh sample | n = 8,000, 4 and 5 covariates: unlicensed at null 0; licensed today at .5 and at .65 |
| Scripts | They do what their docstrings say, except findings 3 and 7. New seeds overlap no old ones |

### Findings

1. **Minor. Section 2a, question 4, "Not probed, by analogy".** The list is incomplete and partly wrong. "Policy and MSM
   designs of the learned rule" do not exist: `shift` and `msm` are in-sample `_sg_rows`, as are `response` and
   `intermediate`, none of them probed. Of the 17 tilt rows only the level of `ey1`, unweighted, was read: not the
   contrast, ratio, conditional, natural-course, `par`, weighted or `cv_evaluation` rows. The rule contrast and the
   stacked report are missing too. The in-sample regime with main terms at weak overlap, a rule (a) comparison, is
   neither in the table nor in the list. Fresh draws of it do not stop the row (636 in the cell, 92 at 100,000 with 14;
   contrast, lower and upper end at .274): -.011 (.006) and .015 (.005) in the cell, -.008 (.004) and .007 (.004) at the cap.
   **Fix:** name these rows in the list, and say "none of the probed fits stops the row".
2. **Minor. Section 2, "What the cap does not hold", and the docs sentence of section 7.** Both give ".11 SE at 100,000
   rows with 20 covariates" as the size of the drift. The table's in-sample tilt reads -.123 (.006) at the same size, so
   the docs would state less than the evidence shows. The range 300,000 to 900,000 still holds for it (about 600,000).
   **Fix:** ".11 to .12 SE" in both places.
3. **Minor. `summarize.py` and `drift.csv`, optimal rule at 2,000 with 2.** The two upper-end lines give 1,684 draws, but
   their drift comes from the 1,050 new draws only, since the older file has no `updrift`. The coverage uses all 1,684.
   The drift and its error are right. **Fix:** one sentence in the docstring, or a column with the drift's own count.
4. **Nit. Section 2a, question 4.** Only the .1 for (a) is called set after the fits. The "2 Monte Carlo errors" of (a) and
   the whole of (c) are also new in rev 4, after the fits; rev 3 said "beyond Monte Carlo error" and had no PIT
   criterion. Nothing turns on it: .075 is the study's own ceiling. **Fix:** say so in the same sentence.
5. **Nit. The same rule, (a).** "The direction that loses coverage" is undefined for the tilt, whose interval is two-sided.
   **Fix:** "for a two-sided interval, the size of the drift".
6. **Nit. Section 3, item 4.** The field says "the covariates are the only mismatch" but is set whatever the gamma and
   level, so a 99% interval at gamma 3 would be blamed on the covariates alone. **Fix:** define it as "apart from gamma
   and level", and word the note as a cause and not as the only one, or print the other causes beside it.
7. **Nit. `ovb_drift.py`.** With `B[:P]`, a run at P = 2 without `SIGNAL=2` no longer fails: it draws from the two-covariate
   law and reads it against the four-covariate truth. No stored run did this. **Fix:** `assert P >= SIGNAL`. In
   `optimal_drift.py`, `updrift` subtracts the estimate's influence curve and not the end's. That adds noise and no
   first-order bias; one clause in the docstring is enough.
8. **Nit. Section 4, tipping row.** "Both cross near .93" is not general: on the tilt's law the 12 fits cross at .47 to .63.
   The test needs only a crossing off zero. The confidence limit sits about .026 below the estimate there, so a null
   .03 below leaves little room. **Fix:** drop the number, declare the law and seed, and assert a nonzero crossing.
9. **Nit. Typing.** The error of the censoring rate with 20 covariates is .015 and not .016 (7 of 168). Finding 9 of
   section 0 lacks a full stop after "inside the old scope".

### Commands

Run in the library with scratch outside both repos: a loop that pairs each line at 100,000 rows with its cell;
`summarize.py` on a copy; `SIGNAL=2 FIRST_SEED=900000 ovb_drift.py OUT 20 4 regime weak 2000 2` and `OUT 40 4 regime weak
100000 14`; the tipping and robustness fits with main terms and products of the treatment.

**Remediation.** All nine are adopted, in plan rev 5. They are text, one assertion and three docstrings.

## Repeat review of rev 6 (2026-12-25)

**Verdict: amend, then implement. 0 blockers, 2 majors, 4 minors, 0 nits.** The column axis is right, and every cap is the
value of its row's cells. No finding moves a cap. Two statements do not hold as written: that the stopping rule passes, and
that the PIT rows need only a precaution. Read: `git diff 552c892d 45b2360a` for `plan.md` and `evidence/`, against library
`d17551ff`. The branch already holds an implementation, so the amendments touch the plan and a few sentences there.

### What was checked

| check | result |
| --- | --- |
| d, not p, in the theory | Right. The squared error of a correct parametric fit is of order d/n, so the drift is of order d/sqrt(n), and p only stands in for d. A cap on d^2/n stops the growth with n. It does not fix the level (finding 3) |
| Columns of the cells, recounted from declared fits of the study code | O1, O3, O4, S1, S2, S3, S6, S7 and all 17 tilt rows: 5. O2, S4, S5: 9. O5: not counted. With n = 2,000 (tilt 1,000) these give .0125, .0405 and .025, as the table says. No cell gains a "per row" mismatch |
| Rows whose columns cannot be counted | No row loses its license by accident. O5 has no count and no cap, and its cells stay covered. No cell of the 30 coverage rows counts as infinite |
| Covariates and columns allowed | 7 covariates give 35 columns and 8 give 44. 2, 3 and 5 covariates at 2,000, 8,000 and 50,000 rows are right for .0125; 4 at 10,000 is right for the tilt |
| Table "The pairwise learner at both caps" | Every drift, error and number of draws matches `drift-columns.csv`, and `drift.csv` for the cells. The verdict on one line does not follow from the rule it names (finding 1) |
| Shift and PIT rows without a column cap | The reason given (the count is defined for arms) is true. What a wide basis then does is not stated (finding 2) |
| Trees and boosting | As planned: `_countable` gives `None`, so the covariate cap alone applies, and an unknown class counts as infinite. Row X341 covers fewer rows than the plan needs (finding 4) |

### Findings

1. **Major. Section 2a, question 4: `plan.md:127`, `:131`, `:133`, `:152`, `:162`.** The table says it is read by rule (a). Under
   rule (a) a one-sided limit fails when its drift, in the direction that loses coverage, exceeds that of the cell by more
   than 2 Monte Carlo errors. The in-sample regime at weak overlap fails that test four times at strength .274:

   | end | in the cell | at the cap | excess (error) | errors |
   | --- | ---: | ---: | ---: | ---: |
   | contrast, upper | .0093 | -.0096 | .019 (.004) | 4.5 |
   | `ey_regime`, lower | -.0105 | .0097 | .020 (.005) | 4.1 |
   | contrast, lower | -.0113 | .0064 | .018 (.005) | 3.9 |
   | `ey_regime`, upper | .0089 | -.0052 | .014 (.005) | 2.8 |

   (`ey_regime`, lower, at .0305 is at 2.1.) The table passes the line with "under .1", which is the limit of rule (b). It also
   says "inward by .01 at most", which is the position at the cap and not the change of .02. Line 131 names .1 as the
   limit of (a) too, so the rule can be read two ways, and only one of them passes. The excess is harmless: .02 SE costs about
   .002 of one-sided coverage, so the caps stand. But a declared stop must not pass on a reading chosen after the fits.
   **Smallest fix:** write (a) as "exceeds by more than 2 errors and by more than .1 SE". Say that this wording came after the
   fits, that the literal 2-error test fails on these ends, and by how much. In the table give the change (.02).
2. **Major. Sections 1 and 7: `plan.md:61`, `:78`, `:224`; library `_interpretation.py:2459`, `validation-methods.md:2244`.** The plan says
   only that a PIT row "can still hold a model with many columns per covariate", and calls the PIT cap a precaution because
   no failure was seen inside the old scope. There is one, and the new caps leave it in. I refitted size law C at n = 2,000
   with its 3 covariates, and gave the Cox models of the event and of censoring 42 extra bounded columns of those covariates
   (45 in all, main terms included, so the model is correct). In 130 draws the global test rejects .14 (survival, 18) and
   .24 (censoring, 31). The study's ceiling is .075, and the 3-column fit rejects .03. Such a fit sits on the cap
   (3 covariates at 2,000 rows), is licensed, and prints `passed=False`. This is the rate of finding 9 with 45 covariates,
   as the theory of section 2 predicts. Read literally, stop (c) also fires at the cap for this learner.
   The library text does not say it either: the row sentence blames covariates only, the section on the caps in
   `validation-methods.md` does not say that calibration tests count no columns, which section 7 promises, and neither does
   `longitudinal-calibration.md`.
   **Smallest fix:** state the rate in section 1 and withdraw "no failure was seen inside the old scope" for wide models. Limit
   stop (c) to the study's main-terms learner. In the row sentence, in `validation-methods.md` and on both calibration pages, say
   that the columns of the hazard models are not counted, and that a model with many of them can make a correct fit fail. Say the
   same of the shift row: its outcome and density models are not counted, so the drift of its limits is not held. Open a row for
   a column count of hazard and dose models, or add the count here.
3. **Minor. `plan.md:40` and `:97`.** "A cap on d^2/n holds the drift itself, whatever the basis" is too strong. d is the largest
   count of any model, and the cells built 5 columns in the outcome model but 2 in the treatment model. Section 2 says that the two
   parts of a bound's drift have opposite signs, so a wide treatment model beside a main-terms outcome model loses the
   offset. Learned rule, 2 covariates at 3,000 rows, all degree-2 terms in the treatment model (d = 5, inside both caps),
   lower and upper end at .274: .152 (.017) and -.153 (.017) at weak overlap (844 draws), against .052 and -.063 in the
   pairwise cell; .051 and -.040 (.005) at moderate overlap (374 draws), against .007 and -.016. The 95% limits still
   cover .946 to .967, and at 20,000 rows with 14 columns the drift is .02 to .03, so no cap must change.
   **Fix:** "stops the growth of the drift with n; the level still depends on which model holds the columns", with these numbers.
4. **Minor. `plan.md:98`.** Learners with no counted columns are left to X341, but `rows/X341/scope.md` covers only the plain `ovb_limit`
   rows. The cross-fitted tilt and learned-rule rows license a forest or boosting on the covariate cap in the same way, and
   no row owns them. **Fix:** add those rows to the scope of X341, and say so here.
5. **Minor. `plan.md:169`.** The list of fits not probed still names "the optimal rule at 100,000 rows with all pairwise columns".
   The new table has it with 7 covariates (80 draws). **Fix:** say "with 14 covariates", the covariate cap.
6. **Minor. `plan.md:133` and the optimal-rule line of the new table.** "Every number is in the two files" is now three files. The
   optimal rule has 80 draws and errors of .017 and .020, by far the widest; the line holds, since both drifts are smaller than
   in the cell. **Fix:** name the third file.

### Commands

Run with `PYTHONPATH` at the library, 2 processes, scratch outside both repos and deleted.

- Columns: `_fits(row)` of `tests/unit/test_crowded_fits_registry.py` for each of the 30 coverage rows, printing `n`, p and `fitted_columns`.
- Finding 1: each line of `drift-columns.csv` at 100,000 rows paired with its pairwise cell; excess signed toward lost coverage, errors
  added in quadrature. 39 lines, of which these five pass 2 errors.
- Finding 2: `study.estimator("C", seed)` and `study.read_fit` as in `pit_size.py`, with the design of `cleverly.survival.cox` extended by
  `cos(W omega + phase)`, 42 columns, omega normal with scale 12; seeds from 777,000,000 and 777,005,000, 270 seconds each. The
  licensed reading was printed from `diagnostics._readings` on one fit.
- Finding 3: `ovb_drift.py` with `PolynomialFeatures(2, include_bias=False)` in front of the treatment learner, `SIGNAL=2`, fit `rule`,
  at 3,000 rows with 2 covariates and 20,000 with 4.

Not run: a wide basis in the shift row, or in the `path_pit` rows. Those two statements rest on the theory of section 2.

**Remediation, plan rev 7.** All six are adopted.

| finding | answer |
| --- | --- |
| 1 | Rule (a) needs both the 2 errors and the .1 SE. The plan says that this came after the fits, and what the 2-error reading alone would say |
| 2 | Repeated with 387 fits: .15 and .18. Stated in the plan, the row sentences and the docs. Stop (c) is limited to the study's learner. X344 is open for the count. The count is not added here: its cap would take the verdict from the default library, which needs evidence of its own |
| 3 | The theory says that the cap stops the growth and does not fix the level, with the numbers |
| 4 | The thread of X341, whose plan is being written, was told, and the scope of X341 names the learned-rule and tilt rows |
| 5, 6 | Text corrected |
