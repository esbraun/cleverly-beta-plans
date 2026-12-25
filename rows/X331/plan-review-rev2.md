**Verdict: amend then implement.** The label condition helps on most laws, but it makes `supported` fits cover less on laws with a very small effect, and three other points need a change first.

Plan read: rev 2, plans commit `1a7f988b1`, against rev 1 (`152df72de`). Code read at cleverly-tmle `8edc2e2b`. A repeat review: only the changed text. Paths are under `src/cleverly/`.

Counts: 0 blocker, 4 major, 6 minor, 1 nit.

"Labelled" means U at most .35, an allowance at most .8 SE and at least 5 folds.

## The 15 findings of the first review

| # | state | note |
| --- | --- | --- |
| 1 stop rule already met | fixed in form | restated, with an honest statement that it came after the numbers. It cannot judge the laws that fail: new finding 1 |
| 2 contrasts | fixed | read against their own SE, reported on the weak and constant laws, and in the limits |
| 3 allowance counted twice | fixed | `regret=None` in `_clamped_limit`, added once, tested at nonzero strength. `_clamped_limit` has two returns (`omitted_variable.py:4058`, `:4059`), and both need the addition |
| 4 field set too late | **partly** | the target builders are the right place, but the combination table names the wrong builder for repeats and leaves out the stratum one: new finding 2 |
| 5 flat density | fixed | |
| 6 two scales | fixed | |
| 7 red-cell readings | **partly** | every cell has one. Several choose a new limit from the draws that failed: new finding 4 |
| 8 `refute` | fixed | |
| 9 p-value domain | fixed | one gap: new finding 6 |
| 10 lists | fixed | `make_estimate` is listed and the bootstrap reads as refused |
| 11 pass probability | **partly** | P6 done. No family probability, and C1, C2 and C4 have no pilot: new finding 5 |
| 12 both tails | fixed | |
| 13 numbers with no file | **partly** | `labelled.csv` added; new finding 8 |
| 14 docs list | fixed | one wrong line: new finding 11 |
| 15 P4's pilot | fixed | .943 |

## New findings

### 1. Major. On very small effects the label selects the fits that miss, and neither the plan nor its stop rule sees it

The plan says that labelled fits cover more than the others on every law "except without an effect", where "no claim is made". The same happens on laws that do meet C3f, C7 and C8, where a claim is made. Main-terms fit, 2 covariates, n = 2,000, 10 folds (command A):

| law | draws | today, all | extended, all | share labelled | **extended, labelled** | extended, not labelled |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| blip .05 W1 | 41,600 | .887 | .912 | .183 | **.860** (7,607; 99% interval .849 to .870) | .923 |
| its contrasts with no one, everyone | | | .879, .879 | .160, .163 | **.852, .845** | |
| constant blip .05 | 21,504 | .882 | .909 | .210 | **.899** (4,513; .887 to .910) | .912 |
| its contrast with no one | | | .844 | .203 | **.872** | |
| blip .15 W1 (the plan's) | 16,000 | .881 | .909 | .248 | .925 (3,974) | .904 |

The blip .05 W1 is zero with probability zero and has a bounded density, so the three conditions hold as they do for .15 W1. A `supported` value there covers .860, less than today's interval over all fits (.887). U is a function of the estimated effects. Where the true effect is small it is low only when the estimates are large by chance, and then the value is too high.

Stop rule (b) cannot fire on these laws, because it asks that "most fits read `supported`" and the condition added in this revision takes the share to about .2. The clause also leaves out contrasts. So the rule is honest about its date but is not a test of the failing laws.

The condition still does good. The share of all fits that are labelled *and* miss falls to .026 on blip .05 W1 (.183 x .140), from .113 today. On my other laws it is .049 (`half_small`), .046 (`half_null`), .034 (`two_point`) and .027 (`const20`).

**Remediation.**
- Add blip .05 W1 to section 2a.3, `labelled.csv` and the reported cells. Correct the last paragraph of 2a.3 and finding 8. The limits must say that with a very small effect a fit that keeps the label covers about .86, and its contrasts .85.
- Keep (b) for laws where most fits are labelled, and say that it does not judge the others. Judge those by the share of all fits that are labelled and miss, with a declared limit. For a fully labelled law .08 equals the floor of .92. State this as a second change made after numbers were seen.

### 2. Major. Section 3.5 gives repeats the wrong builder and rule, and the wrong value would be silent

The table says that the median over repeats (`influence:4750`) takes the largest of the draws. A learned-rule fit does not use the median. `_combine_repeats` (`estimators/tmle.py:6418-6454`) calls `mean_over_splits` (`interventions/learned.py:1649`). On a 3-repeat fit of `ey_optimal_rule` and `ate_optimal_rule` it was called 3 times and `median_estimates` 0 times, and the reported .5756094 is the mean (the median is .5754533) (command C). `mean_over_splits` builds its estimate with `replace(first, ...)`, "every other field is the first split's". So the fit would report the first draw's allowance and U. The planned construction-site test lists `ParameterEstimate` and `make_estimate`, so it does not see a `replace`.

The table also leaves out the stratum embedding (`estimators/tmle.py:11313`), which rebuilds each stratum's estimate with `make_estimate` from named fields. The new field is dropped there for every stratified fit, `T57.strata` included. The planned site test should catch that one.

**Remediation.** Add `mean_over_splits` with the mean of `below`, `above` and U: the reported estimate is the mean of the split estimates, so its gap is the mean regret. Keep the largest for a contrast that goes through `median_derived`. Add the embedding. Let the site test also list each `replace` that changes `psi`. Test a repeated fit's own estimate, not only `contrast()`, on draws with different allowances. Correct the "repeats" line of section 2a.2.

### 3. Major. The EP row gets a label limit and a study that never ran an EP fit, and its fits do not all stay labelled

Section 1 gives `T51.optimal` the same conditions with the "new study cited". No cell of section 5 and no line of the evidence uses `loss="ep"`. Section 5 also says that the fits of the standing studies, `learned-rule-ep` among them, "stay labelled (L3)". L3 is a plug-in cell.

On that study's own law and declared fit (2,000 rows, 2 covariates; command D, 112 fits), U averages .212 and the allowance .343 SE with a spread of .238 between samples; the plug-in fit has .121, .10 and .04. Only 98 of 112 (.875, 99% interval .774 to .943) stay labelled. Coverage looks sound: .920 today, .955 extended, .959 labelled.

**Remediation.** Add an EP cell with the C cells' gate and a reported share, on the standing law. Or leave `T51.optimal` citing its own study and say that the limits on U and the allowance were not measured for EP. Remove "stay labelled" for the two EP studies and state the measured share.

### 4. Major. Four red-cell readings pick a new limit from the failed draws and accept it on the same draws

A red C cell moves its row to "limits at which its own labelled draws pass". A red L1 or L2 drops the limit on U "until they pass". P3 drops the allowance limit to .65 with no second look. A limit found by a search over the draws that judge it passes by construction. A lower limit on U also changes which draws every C cell gates on.

**Remediation.** A red cell of this kind ends the run's claim. The new limit is declared, and the affected cells run again on fresh seeds: the cell itself, L1 to L3 and all C cells. The rerun has one attempt, then the row reads `experimental`. For P4 the 10-fold cells already supply the evidence, so its reading can stay.

### 5. Minor. No family pass probability, and three C cells have no pilot

`guide/studies.md`, "Sizing", asks for at least .90 for all gated cells together. The plan gives only single cells.

| cell | pilot | passes at R = 8,000 |
| --- | --- | --- |
| P1, P2, P3, P4 | .954, .951, .941, .943 | above .9999 each |
| P5 | .9375 | .9998; .966 when the pilot's own error is averaged over |
| P3, the same average | | .993 |
| P6, floor only | .972 | above .9999 |
| C3, 6,166 labelled draws | .959 and .976 | above .9999 |
| L1, L2, L3 | .18, .25, 1.00 | above .9999 |
| product of P1 to P6 | | .9998; about .96 with the pilots' error |

The target is met, so this is only a gap in the text. My package pilots for the other C cells, with 20 covariates (command B):

| cell | fits | mean U | labelled share | labelled coverage |
| --- | ---: | ---: | ---: | ---: |
| C1 weights | 752 | .210 | 1.00 | .972 |
| C2 marginal, stratum 0, stratum 1 | 352 | .32 | .81, .79, .79 | .979, .960, .982 |
| C4 level 0, level 1 | 496 | .331, .288 | .68, .95 | .973, .977 |

**Remediation.** State the family probability, count C2 to C4 per parameter (8 gated C readings in all), extend these pilots, and declare a smallest number of labelled draws for each C cell.

### 6. Minor. The p-value step leaves two things open

`_null_inference_value` refuses a null outside the domain of a transform or a ratio (`influence:2886`, `:2897`, `:2904`). If the range is clipped first, such a null gives a p-value instead. Check the caller's null before the range is formed. Also say which statistic `WaldTest` holds: `refute` prints it as z and withholds the verdict when it is not finite. It should be the statistic at the shifted null, 0 when the range holds the estimate.

### 7. Minor. U is undefined where a fold never uses the treatment

If a fold's fit drops the treatment (a lasso, a shallow tree), its blip is exactly 0. If every fold does so, both b_bar and s are 0. The formula as written gives `nan`; the pilot's floor of 1e-12 gives 1. Section 2a.2 settles only R_hat = 0. Declare U = 1 at such a row and test it. With 0 the least informed fit would read `supported`.

### 8. Minor. Changed numbers with no evidence, or stated too narrowly

- "15% to 20% low when the regret is large": ridge is 42% low (.518 against .888) and 2 folds 35% low (.764 against 1.178), in `regret.csv`.
- ".30 loses two thirds" and ".40 keeps 38%" are in no file. My draws agree (.297 kept, but on 64 draws; and .376 on 16,000).
- "adds .43 SE where .10 is right" is in no file, because `summarize.py` does not write `z_sup`.

### 9. Minor. The labelled coverage is partly selection, and the plan should say so

With a constant blip of .2 the extended interval covers .907 over all 9,984 draws, .959 on the 65% that are labelled and .810 on the rest. The 5-fold and 20-covariate lines of `labelled.csv` have the same split (.973 and .858, .968 and .887). The label has a meaning, since a reader sees only labelled fits. But the coverage of labelled draws is not evidence that the interval works on that law. Print both numbers side by side in the `limits` and on the docs page, for the value and for each contrast.

### 10. Minor. The stop rule and the red-cell table disagree

Section 2a.4(a) ends the row when P2 fails its floor. The table also ends it for P1. Use one list.

### 11. Nit

`cv-tmle.md:43` is a line about the tutorial. The sentence on `n_folds=` is at `:192`.

## Checks that pass

- **U and the nuisance standard.** No breach. U is computed from the fit's own fold rules and reads no learner class or setting. It goes to 0 under C3 and C7, and the factor in s is the one that `jackknife_check.py` supports. It stays near .5, not 1, when nothing has an effect, and the plan's numbers show that.
- **Can the stop rule fire?** Yes in principle. I found no law where it does. With most fits labelled, labelled coverage was .945 (`half_small`), .963 (`two_point`), .943 (`half_null`), .959 (constant .2) and .956 (constant .25, 5 folds).
- **Controls.** N1 fails its floor with probability above .9999. L1 and L2 read the label and cannot pass through the one-sided-rule note, which never sets a label (`_support.py:466`). A lower U fails L1 and L2, and a much higher one fails L3.
- **Standing plug-in fits** with 2 covariates stay labelled: strata (320 fits), weights (464) and both intermediate levels (288), all at 1.00.
- **Code lines** `_nuisance.py:2703`, `_rule_learners.py:109-133`, `:236`, `:394-399`, `:619`, `influence:1945`, `:2811`, `:4383`, `:4750`, `multiplier.py:1656`, `tmle.py:5446`, `:12246`, `_strata.py:930`, `results.py:1050`, `:1268`, `:1939`, `refute.py:7612`: right place, within a few lines. The strata share mixture, the fold mean and the side rule are correct.
- **Numbers.** Findings 1 to 8, the table of 2a.3 and section 5's pilots match `regret.csv` and `labelled.csv`, except finding 8 above. `check_against_package.py` again agrees with the package, to 2e-8.

## Commands

Python is `/home/user/cleverly-tmle/.venv/bin/python`. Scratch scripts are deleted.

- **A.** `regret_pilot.estimate(x, A, y, folds, "main", test)` on data from `q0 = expit(.2 + .5 W1 - .3 W2 + A * blip)`, with the pilot's `covariates` and `g1` and seeds `default_rng([991331, seed, n, p])`. R_hat, U and the contrasts are computed as in `one`, and truths by the trapezoid rule on 20,001 points for each W2. Seeds start at 7,000,000 for the table of finding 1, 8,000,000 for the constant .2 line of finding 9 and the .297 of finding 8, and 5,000,000 otherwise. Blips: `half_small` = W2 + .15 (1 - W2), `half_null` = W2, `two_point` = .3 (2 W2 - 1).

```text
weak05     draws=41600 regret=0.16 hat=0.29 U=0.495 today=0.8871 ext=0.9115 | labelled share=0.183 n=7607 cov=0.8596 out=0.9231
  vs 0: ext=0.8787 labelled 0.160 cov=0.8517   vs 1: ext=0.8790 labelled 0.163 cov=0.8449
const05    draws=21504 regret=0.29 hat=0.28 U=0.482 today=0.8820 ext=0.9091 | labelled share=0.210 n=4513 cov=0.8987 out=0.9119
  vs 0: ext=0.8439 labelled 0.203 cov=0.8722   vs 1: ext=0.9052 labelled 0.151 cov=0.9105
weak_blip  draws=16000 regret=0.34 hat=0.28 U=0.463 today=0.8814 ext=0.9092 | labelled share=0.248 n=3974 cov=0.9253 out=0.9039
half_small draws=6400  regret=0.21 hat=0.13 U=0.187 today=0.9095 ext=0.9220 | labelled share=0.896 n=5733 cov=0.9452 out=0.7226
two_point  draws=7040  regret=0.16 hat=0.18 U=0.166 today=0.9178 ext=0.9332 | labelled share=0.913 n=6426 cov=0.9628 out=0.6238
half_null  draws=6656  regret=0.00 hat=0.15 U=0.250 today=0.9222 ext=0.9306 | labelled share=0.802 n=5338 cov=0.9429 out=0.8809
const20    draws=9984  regret=0.34 hat=0.24 U=0.299 today=0.8750 ext=0.9065 | labelled share=0.648 n=6469 cov=0.9590 out=0.8097
const25 V=5 draws=8192 regret=0.29 hat=0.23 U=0.235 today=0.8805 ext=0.9116 | labelled share=0.787 n=6446 cov=0.9559 out=0.7480
```

- **B.** The package fits of `tests/studies/_learned_rule_optimal_compositions_law.py`, 2,000 rows, data seeds 880000 + i. For 20 covariates, 18 independent normal columns are added and the learner is an unpenalised logistic model with main terms and products with treatment. A wrapper on `_pooled_rule_arm` records each fold's blip.
- **C.** `TMLE(learned_rule=LearnedRule(), estimands=["ey_optimal_rule", "ate_optimal_rule"], interventions=[Static(1)], n_folds=5, repeats=3, cv_evaluation=True, g_bounds="auto", random_state=1, ...)` on 1,000 rows, with both combiners counted: `mean_over_splits calls 3 median calls 0`.
- **D.** `_learned_rule_ep_law.optimal_estimator(i)` on `non_exceptional`, data seeds 770000 + i, with `FoldRule.margin` read at every row: `112 hat 0.343 sd 0.238 U 0.212 sd 0.092 labelled 0.875 today 0.920 ext 0.955 cov lab 0.959`.
- **Pass probabilities.** Exact binomial sums over the counts whose 99% Clopper-Pearson interval meets the gate. "Averaged" draws the true coverage from the Beta posterior of the pilot's count.

## Remediation (rev 3)

| finding | answer | where |
| --- | --- | --- |
| 1 | adopted, and confirmed on fresh seeds: `tiny_blip` labelled fits cover .858 (5,314 of 28,864), contrasts .848 and .840. The law and a constant blip of .05 are in the table, the files and the study (D5, D6). Stop rule (b) says which laws it judges, and (c) judges the others by the share of all fits labelled and missing, limit .08, stated as added after the numbers | 0 (finding 9), 2a.3, 2a.4, 5, 7 |
| 2 | adopted: the mean at `mean_over_splits`, the largest at `median_derived`, the stratum embedding, `replace` in the site test, a test of a repeated fit's own estimate | 2a.2, 3.5, 4 |
| 3 | adopted, first option: cell E1. A larger pilot is in [ep_pilot.py](evidence/ep_pilot.py). "Stay labelled" is removed for the EP studies | 1, 2a.2, 5 |
| 4 | adopted: a new limit is declared and the cells rerun once on fresh seeds, else `experimental` | 5 |
| 5 | adopted: [pass_probability.py](evidence/pass_probability.py), eight C readings, at least 4,000 labelled draws a cell. The pilots are extended to 4,000 package fits by the design test, before the declaration | 5 |
| 6, 7 | adopted | 2, 3.3, 3.4, 4 |
| 8 | adopted: narrower text; `labelled_30`, `labelled_40` and `upper_bound` are in the files | 2a.3, 9 |
| 9 | adopted: both coverages side by side everywhere | 2a.3, 3.7, 7 |
| 10, 11 | adopted. Both returns of `_clamped_limit` are named | 2a.4, 5, 7, 3.4 |
