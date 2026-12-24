# X326 plan review 2, rev 2

**Verdict: amend then implement.** Read at plans `a28b9090`, code at cleverly-tmle `856bc1a3`, 2026-12-24.

Counts: 0 blockers, 3 majors, 7 minors, 0 nits.

The log-scale limit is algebraically right, and `variants.py` computes it. The majors are one harness that the new rule leaves
undefined, and two places where the adaptive arm decides something that it must not decide. All fixes are changes of text.

## The 15 findings

| finding | does the fix hold? |
| --- | --- |
| 1, rare outcomes | mostly. The rule, the pilot and the false sentence are fixed. The text does not say that the repair can cover less than the shipped rule: finding 19 |
| 2, harness of `ovb-limit-coverage` | yes for that study. The same change leaves two other harnesses undefined: finding 16 |
| 3, nuisance standard | not yet. The cap now rests on the parametric arm in section 1, but section 5 undoes that: findings 17 and 18 |
| 4, draws before claims | yes for the parametric fits. Finding 18 for the others |
| 5, containment test | yes. One of its mutations cannot fail: finding 20 |
| 6, decision rules | yes. The interval of the probe needs one more sentence: finding 24 |
| 7, event floor | yes. I simulated both binary laws at n = 2,000 (6,000 draws each): 5th percentiles 294 and 299, minima 264 and 266. So the floor is 275, as the plan says |
| 8, clip at +1 only | yes. The several-split case has another gap: finding 21 |
| 9, zero strength | partly: finding 22 |
| 10, margin outside the root | yes |
| 11, large in-sample fit | yes. Its red reading leaves an odd row: finding 23 |
| 12, test list | yes |
| 13, docs list | yes |
| 14, plug-in figures | yes. Reproduced: .931 to .955 and .961 to .979; the two 5-fold logistic scenarios .952 to .955 and .975 to .978 |
| 15, `treatment_covariates=` | yes |

## Verified claims

| claim | verdict |
| --- | --- |
| section 2, both ends: c = S cov at the lower end, -S cov at the upper, and the root equals z^2 se(phi_s)^2 at leading order | right (`f.py`) |
| both ends use the upper distance of the bias term | right for the limit on each end's own outer side, the only one the package prints |
| q = z S se(phi_b) + O(1/n); the limit at S = 0 is the estimate's own; the limit does not depend on whether the end lies in (0, 1) | right |
| `variants.py` implements the formula | yes: `expm1`, the sign of c and the floor at 0 all agree. It has no margin and no clip at +1, and needs neither |
| the table of section 2 | matches the minima of `variants.csv` in all 20 entries. On the common law the log and symmetric rules differ by at most .0012 |
| the .874, .911, .939, .968, .940, .972, .916 and .944 of section 0; findings 7 and 8; the .22 to .25 SE and .916 to .919 of section 1 | match `pilot.csv` |
| 210 cells a level, 100 cells in each level control | right |
| the size table and .987 | reproduced with `size.py` |
| about 90 CPU-hours | right: 87 |
| the caps allow 10, 15 and 22 covariates; the boundary cells pass p^2/n <= .05 in floating point | right |
| `moved_logit_control` isolates the defect | yes: the normal and repaired limits cover .946 to .949 on the same end |

## New findings

### Major

**16. Two registered harnesses need a limit that section 2 does not define.** `_learned_rule_ovb_limits_law.py:1021-1057` reads *both* sides
of the interval about each end, and its gated `interval_calibration` rows read that two-sided interval. Its control reads the same
interval with the end's SE times a factor. Study D's primary phase stores the same two-sided interval (`ovb_limit_default_level.py`,
`read_parameter`, `End.interval`). The new rule gives one limit for each end, on its outer side, and takes three standard errors. So
section 3 item 4 ("follow the package") cannot be carried out, and the probe of section 5 has no defined "both rules" for the
learned-rule study. An implementer who used the outer formula on the inner side would get a wrong interval, because the inner side needs
the *other* distance of each part.
*Fix.* Give the inner side in section 2. For the upper limit of the lower end: d_U, q_low = b_hat (1 - exp(-z S se(phi_b) / b_hat)), and the
same r. For the lower limit of the upper end: d_L, q_low, and the same r. Let `moved_mean_limits` take the end and the side as two
arguments. Say that the inflated control multiplies the half-widths by its factor. Say which coverage the probe reads in each study:
two-sided for the learned-rule study, one-sided for study D's families, and both for study D's primaries. Add the inner side to the closed-form test.

**17. The red reading of the adaptive arm is a coin toss.** A red adaptive cell removes a level only "when the measured product of nuisance
errors is at most the pilot's". The study and the pilot share the law, the learner and n. Both means estimate the same number, so the
study's mean is above the pilot's about half the time, by noise alone. Half of all red adaptive cells would then be excused as a learner
miss, with no evidence. It is also a gate on a learner's measured behavior (nuisance standard, point 3). The product is also not
the only driver: section 2 says that the two *squared* errors move the ends.
*Fix.* Drop the comparison with the pilot. Say: a red adaptive cell is a defect suspect. The diagnosis refits its draws with the true
nuisances, or with a correctly specified parametric fit on the same law. If the cell stays red there, the estimator is at fault and the
level goes. If it turns green, the cell is published red, the row stays, and its sentence and `limits` state the measured
shortfall and the nuisance errors. Declare the draws of that diagnosis now.

**18. The pre-declaration cut lets the adaptive learner set the caps, and does nothing for two other fits.** Section 1 says that all caps come
from the correctly specified arm alone. Section 5 cuts a claim when the pilot puts "a cell's" coverage too low, and does not exempt the
adaptive cells. The worst adaptive cell of the pilot covers .921 on 520 draws, so this can happen. The remedy would halve the
covariates of the parametric fits, which cannot change an adaptive fit with 3 covariates, and then lower the strength cap because of a
learner. The remedy also names only the two cross-fitted rows, so a short in-sample or "large" fit has none.
*Fix.* Say that only parametric cells can cut a claim. For an adaptive cell with a predicted shortfall, choose another learner before the
declaration, on its nuisance errors alone, never on coverage. If the shortfall remains with small nuisance errors, treat it as an estimator
defect. Add the remedy for the other two: halve the covariates of the in-sample row; and for a "large" fit, lower the cap on p^2/n, or set `n_max`.

### Minor

**19. Section 2 hides where the repair loses to the shipped rule.** The table compares minima, and those fall in different cells. In the
same cell, the lower limit at .95 covers:

| law | multiplier | shipped | normal | log rule |
| --- | ---: | ---: | ---: | ---: |
| n = 1,000, 6 events, `ey1` | .2739 | .938 | .937 | .905 |
| n = 1,000, 6 events, `ey0` | .1054 | .965 | .978 | .925 |
| n = 2,000, 37 events, `ey0` | .2739 | .965 | .964 | .947 |

The first two are real losses. The third is a move toward .95. The choice of rule still stands: the shipped rule falls to .848 elsewhere.
Also, "the estimate's own multiples ... are the worst here" is true only for the rarest law. In the other three the shipped rule is the worst.
*Fix.* State the first two rows in section 2 and in the docs, and correct the sentence.

**20. The cap on p/n can never act, so its tests cannot fail.** With n >= 2,000, p^2/n <= .05 implies p/n <= sqrt(.05/n) <= .005. I checked every n
from 2,000 to 200,000 (`adv.py`). No fit in the rows' range fails p/n alone. "Each covariate cap on its own", and the mutations "drop the
axis" and "widen each axis one step", have no witness for p/n.
*Fix.* Drop the p/n cap from the three `plain` rows and say that p^2/n implies it. Or keep it as information, and test it only on a direct
`CalibrationScope` with a smaller `n_min`.

**21. With several splits the end is not psi_hat -/+ b_hat.** The end is the median over splits of psi_k -/+ S scale_k (`ovb:3909-3920`). That differs from
the median psi minus the median bias. Section 2 writes the limit from psi_hat - b_hat, and the declared signature of `moved_mean_limits` has no
argument for the end. Built literally, a `repeats` fit gets a limit that does not start at the reported bound.
*Fix.* Return the half-width, and let `_clamped_limit` add it to the median end it already has. Test that end minus limit equals the half-width
on five splits.

**22. q is also 0/0 at S = 0.** Only 2 r d q is defined there. The formula q = b_hat (exp(z S se / b_hat) - 1) gives NaN with a warning when b_hat = 0
(`adv.py`), and the robustness solver starts at zero strength. r is also 0/0 when a bias curve is zero at S > 0.
*Fix.* Write q = S k with k = sigma_hat nu_hat (exp(z se(phi_b) / (sigma_hat nu_hat)) - 1), and set q = 0 when the bias or its error is 0. Use r = 0 when
either standard error is 0. Add a zero bias curve to the test.

**23. A red "large" cell leaves a row for n = 2,000 exactly.** The rows start at n = 2,000, and the red reading sets `n_max` to 2,000. The reading also does not
say what happens when only one level is red.
*Fix.* Say that a red "large" cell removes that level from the row, unless its fit is run again under a lower cap on p^2/n in a
fresh declaration. Or accept the one-point row and say so in its sentence.

**24. The probe's interval ignores its own noise.** "The 99% interval of the sum, at the study's declared size" reads the sum as if it were one
committed coverage. The paired change has its own error: with 1% of draws changing, 1,000 draws give -/+ .008 at 99%, and -/+ .014 with 3%. That is
about the error of the committed coverage. Also, "the repair is the same limit to first order" is no reason to expect small moves: the learned-rule study
runs multiplier .707, where the two rules differ by up to .067 on a common outcome in `pilot.csv`.
*Fix.* Form the interval from both variances. When it straddles the band's edge, extend the probe to more committed draws before deciding.
Replace the sentence with the measured differences: at most .012 at .274, and up to .067 at .707.

**25. Some nuisance figures cannot be checked, or read better than the draws.** The .75 and .35 for the parametric fits are not in `pilot.csv`,
whose error columns are empty for that arm. The "up to .69 ... against .32 for this one, over 40 draws" does not match it either: there .69 is the
first learner's *mean* error at n = 2,000 with 3 covariates, and the declared learner's mean is .22. In the stored pilot draws the declared learner
also reaches 1.05 in one draw of 520, so its rare large errors are fewer, not gone.
*Fix.* Rerun the parametric fits with the errors stored, add the maximum to `read_pilot.py`, and rewrite the sentence from the CSV.

## Runs

Scratch scripts are in `/tmp/x326rev2` on the review machine (`ev.py`, `f.py`, `adv.py`). `size.py` ran as committed. I fitted no new estimator draws: the coverage
figures above come from the committed CSV files, and the maximum in finding 25 from the pilot's local draws.

## Remediation (rev 3, 2026-12-24)

Every finding is adopted.

| finding | what changed | where |
| --- | --- | --- |
| 16 | the inner side of each end is defined; the two-sided harnesses and the inflated control read it; the probe names the coverage it reads in each study | sections 2, 3 (items 1, 4), 4, 5 |
| 17 | the comparison with the pilot is gone. A red adaptive cell is diagnosed by refitting all of its draws with correctly specified nuisances | section 5, red cells |
| 18 | only a parametric cell cuts a claim, with a remedy for each fit; an adaptive shortfall leads to another learner or to the diagnosis | section 5, size |
| 19 | the losses to the shipped rule in the same cell are stated; the sentence on the carried multiples is corrected | section 2 |
| 20 | the cap on p/n is dropped, since p^2/n <= .05 implies it at n >= 2,000 | sections 1, 2, 4, 7 |
| 21 | the function returns a half-width, added to the reported end; tested on five splits | sections 2, 3, 4 |
| 22 | q and r are defined at zero strength and for a zero bias curve; tested | sections 2, 4 |
| 23 | a red "large" cell removes its level from the row; a lower cap needs a fresh declaration | section 5 |
| 24 | the interval of the probe uses both variances, and the probe grows when it crosses an edge; the measured differences replace the sentence | section 5 |
| 25 | the parametric runs are repeated with the errors stored, the maximum is in the CSV, and the sentence is rewritten from it. The sentence on the first learner now gives the mean and the maximum | section 5; `evidence/read_pilot.py`, `pilot.csv` |
