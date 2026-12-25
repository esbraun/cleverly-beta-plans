**Verdict: replan.** Keep the extension, but the plan's own stop rule has already fired, and the supported region it draws holds fits that cover .87 to .91.

Plan read: rev 1, plans commit `152df72de`. Code read at cleverly-tmle `8edc2e2b` (PR 1315). `influence` is `src/cleverly/inference/influence.py`.

Counts: 1 blocker, 6 major, 7 minor, 1 nit.

The finding is real, its cause is right, and the extension beats today's interval on every law tried here. What fails is the claim about where the result may read `supported`, and several code steps that would give a wrong number as written.

## Verified claims

| claim | result |
| --- | --- |
| Findings 1 to 4 and 6, the tables of sections 0 and 2a, against `regret.csv` | match, except the nit. The .853 is in X328's `drift.csv` |
| Feasibility: 20 covariates, n = 2,000, 10 folds, 3,360 fresh draws (command A) | reproduced: regret .765, estimate .650, today .848, extended .949, learned value .933 |
| Jackknife factor (`jackknife_check.py`) | reproduced: true variance .01104, estimate .01119. The algebra is right: (V-1)/V for the full-sample variance, times V/(V-1) for one fold's rule |
| The numpy copy equals the package (`check_against_package.py`) | reproduced to 1.2e-7 on three samples |
| Integral f(0) s^2 / 2 | right to first order when the blip density is flat over a few s. Otherwise wrong (finding 5) |
| Containment: the new interval contains the old one, so its coverage is never lower | correct, for any learner |
| Both sqrt(n) claims, and the side rule for linear contrasts | correct |
| p-value as the largest over nulls in [null - above, null + below] | correct inversion; see finding 9 for the domain |
| Linear remainder | the verdict passes: no regression is fitted on an estimated index |
| `point-treatment-tmle.md:2742-2765`, licence and C3f, C7, C8 | says what the plan says |
| `_nuisance.py:2703`, `_rule_learners.py:236`, `influence:1945`, `:2811`, `:4750`, `multiplier.py:1657`, `tmle.py:5446`, `:12246`, `_strata.py:930`, `learned-rules.md:181` | right place (some off by 1 to 4 lines) |
| `delta.py:783` is a builder that must carry the field | **false**, finding 10 |
| `refute` is unchanged, it compares point estimates | **false** for one test, finding 8 |
| Percentile and BCa intervals of this target are `experimental` | **false**: `scope-and-refusals.md` lists the full-refit bootstrap of a learned-rule fit as refused, finding 10 |
| A gated study has negative controls that miss by far more than the allowance | true: they sit 2 to 8 SE away, and the allowance there is about .1 SE |
| N1 fails its ceiling with certainty; P4 passes at .94 and .935 with >.999 and .997 | recomputed: 1.000; >.9999 and .995 |

## Findings

### 1. Blocker. The plan's stop rule (b) is already met, by its own evidence

Section 2a.4(b) drops the extension if a correct parametric fit, at a law that meets C3f, C7 and C8, with an estimated regret at most .8 SE and at least 5 folds, covers less than .92 over at least 3,000 draws. The plan calls its weak-effect line "close to (b), at .918". It meets (b): 3,776 draws, 10 folds, estimate .28 SE, coverage .9176. The blip .15 W1 is zero with probability zero and has a bounded density, so all three conditions hold.

| law (2 covariates, n = 2,000, 10 folds) | draws | true, estimated regret | today | extended | learned value |
| --- | ---: | --- | ---: | ---: | ---: |
| weak effect, fresh seeds (command B) | 13,328 | .335, .283 | .880 | **.914** | .900 |
| weak effect, the package itself (script D) | 3,712 | | .881 | **.911** | |
| constant effect, blip .15 on the logit scale (script C) | 8,000 | .406, .257 | .867 | **.903** | .915 |
| the same, second seed stream | 7,200 | .409, .257 | .867 | **.901** | .917 |

At a true coverage of .92 the chance of the fresh weak-effect count or lower is .009. For the constant effect it is 6e-9. That law meets the margin condition for every exponent, because the blip never comes near 0. Every constant-effect estimate is under .8 SE (largest .57), so the label never acts.

The answer to question 9.1 fails on the constant effect. The plan says that the shortfall left is the learned value's own. There the extended interval covers less than the learned value does (.903 against .915), because the estimate is 37% low.

**Remediation.** Choose one and record it as made after these numbers were seen, with the approval the row needs for a changed stop rule:
- apply (b) as written and move to fallback A; or
- keep the extension, which is the better product, and restate both the rule and the claim. For example: the extended interval must cover at least today's coverage plus a declared share of what the true regret would restore. The `limits` then say that a weak or small effect covers about .90 to .91 at 2,000 rows although the label reads `supported`.

Either way add the constant effect as a declared diagnostic cell beside D1. I recommend the second.

### 2. Major. A supported contrast covers .87 inside the limit, and no cell looks

`T57.known_regimes` gets "the same" treatment, and C3 runs only the strong law. On the weak-effect law the package's own `ate_optimal_rule[learned rule vs always 1]` (script D, 3,712 draws) covers .800 today and .844 extended. Among the 96.5% of draws that are `supported` with an estimate at most .8 SE it covers .829 and **.869**. The numpy copy agrees on neighbouring designs: .876 at blip .3 W1, .889 at n = 8,000, .871 with 5 folds. The contrast's SE shrinks as the learned rule nears the known regime while the regret does not.

**Remediation.** Add diagnostic cells for the contrast on the weak-effect law, against both static regimes. State the result in the `T57.known_regimes` limits, or make that row's contrasts `experimental` under a declared condition. Add this input to section 2a.3.

### 3. Major. The omitted-variable limits would count the allowance twice

Section 3.4 moves the ends in `_interval_limits`, "one place" that serves `interval_reference`, and also moves the limit in `_clamped_limit`. But `_clamped_limit` gets its limit from `bound_limits` and `moved_mean_half_width`, and both call `interval_reference`, which copies the estimate with `replace` and calls `_interval_limits` (`influence:3978-4005`). `moved_mean_half_width` also forms `carried = own * end_std_error / std_error`, so it multiplies the allowance by a ratio of standard errors. The MOVER branch at `influence:3997` does the same.

Check: `_interval_limits` patched to add .010 to the upper end of a bounded mean, then `moved_mean_half_width`. The half-width moves by .010 at zero strength and by .0198 at an end SE of twice the estimate's. With the second addition the zero-strength limit moves by .020, not .010, so it is no longer the interval's end.

**Remediation.** Apply the allowance once. Have the bound code read the estimate with `target_gap=(0, 0)` and add the gap in `_clamped_limit` only. Test the exact added amount at zero **and** at nonzero strength, for a value and for a MOVER contrast, with a mutation that restores the second addition. The planned zero-strength test cannot see the scaling.

### 4. Major. Stamping in `_composition_labelled` comes too late for repeats, the marginal of strata and the fold reports

`_with_leverage` stamps `result.estimates` only, and its docstring says that the draws keep their own numbers. `result.contrast` on a repeated fit reads `repeat.estimates` through `_draws_of` (`estimators/base.py:1103-1128`) and combines them in `median_derived`. A field set on `result.estimates` of a 3-repeat fit was absent from all three draws `_draws_of` returned. So the contrast loses its allowance silently, and "the median over repeats carries it" reads zeros at `influence:4750`. The marginal estimate (`_strata.py:930`) is likewise built before the stamp, and `extra["cv_tmle"]` holds unstamped copies.

**Remediation.** Compute the pair per draw, before the median, the marginal and the fold reports are built, or stamp the draws and those copies in `_carry_support`, which already walks them. Test `contrast()` on a repeated fit, and the marginal of a stratified fit, against hand values.

### 5. Major. The estimate's main test would fail, and the claim behind it is too strong

"Whether b or b_bar is plugged in" gives the same answer only after averaging over a blip density that is flat at the scale of s. Row by row it does not. With b_bar normal around b with variance s^2, in units of s (numerical integral):

| b / s | true regret | mean of the plug-in |
| ---: | ---: | ---: |
| 0 | 0 | .117 |
| .5 | .154 | .114 |
| 1 | .159 | .103 |
| 2 | .046 | .062 |
| 3 | .004 | .022 |

A discrete law has a few fixed values of b, so "mean of 200 fits within 25%" on `tests/discrete_law.py` fails unless b / s happens to suit. It is off by 35% at b = s and fivefold at b = 3s. A tuned law would hide the defect that finding 1 shows.

**Remediation.** State the flat-density condition in section 2. Test unbiasedness on a law with a continuous blip, and test the discrete law against the plug-in's own exact expectation, not against the regret.

### 6. Major. `FoldRule.margin` is on two scales

Section 3.2 says the score of `blip` and `ep` "is on the effect scale". For `blip` the pseudo-outcome is built from the outcome scaled to [0, 1] (`_rule_learners.py:109-133`, `:394-399`). For `ep` the curve is on the outcome's own scale (`FoldRule.score`; `:619` divides by `width` to return to the scaled one). The plug-in blip is on the scaled outcome too. One conversion for all three is wrong for a continuous outcome by the factor of the outcome's range. A binary outcome has range 1, so no planned test or study cell can see it.

**Remediation.** Convert per loss. Add a continuous-outcome witness for each of the three losses (multiply Y and its bounds by 10; the allowance must multiply by 10), with a mutation that applies the width to `ep`.

### 7. Major. The red-cell reading is missing for P1, P5, P6, N1, N2 and for a ceiling failure

Section 5 says what a red P2, P3, P4 or composition cell does, and nothing for the others. P5 (500 rows) and P6 (10,000 rows) are the only cells away from 2,000 rows, so a red one has no declared effect on the label. No reading covers a positive cell that fails above .98.

**Remediation.** Declare each before the run. For example: P5 red limits the claim to 2,000 rows or more; P1 or P6 red ends the extension; N1 or N2 not failing voids the run; a ceiling failure keeps the label and states the over-coverage.

### 8. Minor. One refutation test reads the p-value

`refute(tests=["negative_control_outcome"])` reads `_plugin_wald_test` (`validation/refute.py:7612`), and it runs on `ate_optimal_rule` of a known-mechanism fit (checked on 1,000 rows, 5 folds). The allowance raises that p-value. Mark the route changed, with a test, and give the test's `z` clause the same allowance.

### 9. Minor. The p-value search can leave the null's domain

`null - above` or `null + below` can be outside a transform's or a ratio's domain, where `_map_null` raises, and outside `bounds`. The largest p-value is at the point of the range nearest the estimate. Clamp to that one point, keep the caller's null in the `WaldTest` record, and test a transform near its edge.

### 10. Minor. The lists in section 3.4 and section 2a.2 have errors

`delta_method` returns `(value, curve)` and builds no estimate. The constructor that nearly every derived estimate uses, `make_estimate` (`influence:4383`), is not listed. The bootstrap route should read "refused already", which also settles question 9.4.

### 11. Minor. The pass probability of the study leaves out the ceiling of P6 and the composition cells

P6 covers .967 over 976 fresh draws and .970 over the plan's 528. At 8,000 replications a true .9697 passes with probability .9995, .972 with .982 and .975 with .676. C1 to C4 have no pilot. My pilot of the contrast against always-treat on the study law reads .945 (2,368 draws). Pilot P6 and C1 to C4 at 4,000 draws, and compute both ends of the band.

### 12. Minor. The repaired end still misses more than its share

With 20 covariates (3,360 draws) the target lies above the upper end in 4.5% of samples and below the lower end in .6%, against 2.5% each. The two-sided .95 hides that. Report both tails in every cell and on the docs page.

### 13. Minor. Numbers with no evidence file

The coverage inside and outside the label's limit, in the plan's last paragraph, is in no file. I reproduce it (check 13), so add it to the evidence. The blip densities (14 and 2, which I confirm by hand) and the times per fit are also unsourced.

### 14. Minor. The docs list is short

Add `docs/technical-reference/cv-tmle.md:192` (it says no key holds `n_folds`; fewer than 5 now changes a label), `docs/user-guide/inference.md` and `docs/user-guide/reading-output.md` (interval, label reasons), and `scope-and-refusals.md`. In `treatment-rules.ipynb` the text after the cell says that the numbers are the same as the learned rules' and quotes the interval, so it needs an edit and not only a run.

### 15. Nit

Section 5 gives P4's pilot as .942. The file has .9427.

## Checks that need an answer

**Check 6, gating coverage and not the SE ratio: right.** The interval is not symmetric, and the allowance absorbs a spread the SE does not hold. Say in advance that the reported SE ratio will read low: against the learned value the error SD is 1.074 SE with 20 covariates, a ratio of .93, at the edge of the usual band.

**Check 10, nuisance standard: no breach.** The label reads a number computed from the fit's own fold rules, which is condition C8's term in the estimate's error, not a learner's class or settings (point 2). The study gates the interval under a declared learner, not the learner (point 3). The risk is in the reading: ridge has a true regret of .89 SE, an estimate of .52 and extended coverage .927, and stays `supported`. Keep the sentence that a small number is not a pass, and print it with the estimate.

**Check 11, early challenge.** Questions 1 and 2 are answered; the route list needs findings 4, 8 and 10. Question 3 leaves out a small constant effect and contrasts near a known regime. Question 4 is finding 1. With no downward bias (the plan's exceptional and `constant_rule` lines, not rerun) the interval is longer than needed and covers no more than .961.

**Check 13, the .8 limit: it does not select samples that miss, and it is at a sensible place for the value.** A small estimate goes with a higher coverage:

| fit (script E) | draws | share inside | extended, inside | extended, outside |
| --- | ---: | ---: | ---: | ---: |
| 20 covariates, 10 folds | 2,368 | .98 | .965 | .630 |
| 20 covariates, 5 folds | 4,512 | .91 | .959 | .843 |
| 30 covariates, 10 folds | 1,632 | .24 | .980 | .932 |
| 28 covariates, 5 folds | 3,168 | .32 | .982 | .924 |
| 20 covariates, 5 folds, n = 500 | 8,128 | .51 | .967 | .918 |

Two limits. Only 24% of P3's draws keep the label, so P3 mostly tests fits that will read `experimental`; report the coverage of its labelled draws too. And no cell runs 5 folds near .8 SE; my pilot covers .942 there, so a cell would probably pass. The limit does not help where finding 1 fails, because the estimate is small there.

**Open questions.** 9.1: no as argued, see finding 1; do not gate it, but do not claim it is explained. 9.2: agree, no factor, and say that the estimate is up to 37% low on a small effect. 9.3: agree. 9.4: moot, refused already.

**Extension or a fallback?** The extension. It contains today's interval and gained 1 to 16 points of coverage on the value in every fit with regret that I ran. Fallback A leaves a known-short interval on the page, and B keeps the wrong label.

**No finding:** check 2 beyond finding 5, check 3, and check 4 beyond finding 2.

## Commands

All with `/home/user/cleverly-tmle/.venv/bin/python`, from `rows/X331/evidence`, output to scratch.

- **A.** `regret_pilot.py OUT 50 4 2000 20 non_exceptional main 10 1000000` -> `draws=3360 regret=0.765 hat=0.650 sd_learn=1.074 cov_opt=0.848 cov_learn=0.933 ext=0.949`
- **B.** `regret_pilot.py OUT 45 4 2000 2 weak_blip main 10 1000000` -> `draws=13328 regret=0.335 hat=0.283 cov_opt=0.880 cov_learn=0.900 ext=0.914`
- **P6.** `regret_pilot.py OUT 95 4 10000 40 non_exceptional main 10 1000000` -> `draws=976 regret=0.737 hat=0.692 cov_opt=0.880 ext=0.967`
- **C.** Output `{'z_regret': 0.4059, 'z_hat': 0.2566, 'covers_optimal': 0.867, 'covers_extended': 0.9031, 'covers_learned': 0.9146}`, largest estimate .573:

```python
import sys; sys.path.insert(0, "/home/user/plans/rows/X331/evidence")
import numpy as np, regret_pilot as r
from multiprocessing import Pool
r.BLIPS["small_const"] = lambda w: 0.15 + 0 * w
n, p, law, draws = 2000, 2, "small_const", 8000
test = r.basis(r.covariates(np.random.default_rng([331, n, p]), 40000, p), "main")
truth = r.truth_of(law)
with Pool(4) as pool:
    d = pool.map(r.one, [(s, n, p, law, "main", 10, truth, test) for s in range(2_000_000, 2_000_000 + draws)])
print({k: round(float(np.mean([q[k] for q in d])), 4) for k in ("z_regret", "z_hat", "covers_optimal", "covers_extended", "covers_learned")}, max(q["z_hat"] for q in d))
```

- **D.** The fit of `check_against_package.py` with 2 covariates, law `weak_blip`, `interventions=[Static(1, name="always1")]`, `estimands=["ey_optimal_rule", "ate_optimal_rule"]`, seeds `default_rng([99331, seed, 2000, 2])`, 3,712 draws. It reads the package's `ci` and `support.label`, and the estimated regret from the fit's own folds. Output: `value today 0.8809 ext 0.9108 | supported and hat<=.8 share 0.998 ext 0.9110`; `vs always1 today 0.7998 ext 0.8438 | supported and hat<=.8 share 0.965 today 0.8286 ext 0.8691`.
- **E.** `regret_pilot`'s fit plus the contrast with a targeted always-treat mean (Wald interval), seeds `default_rng([77331, seed, n, p])`, split at an estimate of .8 SE.
- **Pass probabilities.** Exact binomial sum over the counts whose 99% Clopper-Pearson interval lies in [.92, .98], R = 8,000: `.935 -> .99494, .94 -> 1.0, .9697 -> .9995, .972 -> .98233, .975 -> .676`.

Scripts D and E and the patch of finding 3 were scratch and are deleted. C is complete as printed.

## Remediation (rev 2)

| finding | answer | where |
| --- | --- | --- |
| 1 | adopted, second option, with more than a restated claim. A second label condition, the unsettled share U, takes the label from 75% of weak-effect and 52% of small-constant fits; those that keep it cover .929 and .941. The stop rule is restated, and the plan says that it was written after the numbers | 0 (findings 7 and 8), 1, 2, 2a.3, 2a.4, 5 (L1 to L3, D1, D2) |
| 2 | adopted. The allowance is read against the contrast's own SE, U applies to contrasts too, both contrasts have diagnostic readings on the weak and constant laws, and the limits state .88 to .90 | 1, 2a.3, 3.4 to 3.6, 5 |
| 3 | adopted: added once, in `_clamped_limit`, with the exact-amount test at nonzero strength | 3.4, 4 |
| 4 | adopted: set in the target builders, per draw, fold and stratum, with a rule for each combination | 3.5, 4 |
| 5 | adopted: the flat-density condition and the row-by-row values are stated, the test law has a continuous blip | 2, 4 |
| 6 | adopted: converted per source, with a continuous-outcome witness for each loss | 3.2, 4 |
| 7 | adopted: a reading for every cell and for the ceiling | 5 |
| 8, 9, 10 | adopted | 6, 3.4, 3.5, 2a.2 |
| 11 | adopted. P6 loses its ceiling; the C cells are piloted before the declaration | 5 |
| 12, 13, 14, 15 | adopted. Both tails are reported; [labelled.csv](evidence/labelled.csv) holds the coverage inside and outside the label; the docs list is longer; numbers are requoted from the committed files | 0, 5, 7 |

Script C's law is `small_constant` in `regret_pilot.py`, which now also reads U and the contrasts with treating no one and everyone.
