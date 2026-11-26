# Implementation review of X118 part (d) (`cross-fitting`)

Reviewed: `git diff origin/main` (3f6dea23) on `claude/project-thread-ueb5el` in cleverly-tmle, on
2026-11-26. The diff touches `docs/examples/cross-fitting.ipynb`,
`tests/unit/tutorial_semantics/cross_fitting.py`, one row of `docs/development/example-notebooks.md`
and one sentence of `docs/technical-reference/cv-tmle.md`. I read it against `plan-d.md` (with its
remediation), `plan-d-review.md`, `example-notebooks.md` and `writing-for-readers.md`, and against
every linked study page and the study code under `tests/studies/` where a page left a fact open.

**Verdict: fix first, then merge. No second review is needed.** Counts: blocker 0, major 1,
minor 4, nit 2. The major finding is one reading sentence. Each fix is a wording change or one
added assertion, and none of them needs a re-execution, except that I-R1's fix should be checked
against the stored output.

## Probes (2026-11-26, the page's own cells, scratch scripts deleted)

- Sensitivity elements of the two fits, via `result.sensitivity.elements(estimand="ate")`:
  first fit psi 0.15731, sigma^2 0.018093, nu^2 4.5363, so psi/sigma 1.170 and
  psi^2/(sigma^2 nu^2) 0.3015. Team fit psi 0.12563, sigma^2 0.23887, nu^2 4.4125, so psi/sigma
  0.257 and psi^2/(sigma^2 nu^2) 0.0150. rv 0.419 and 0.115 reproduce.
- Out-of-fold propensity range by arm (`support.propensity_quantiles`): offered 0.058 to 0.865, not
  offered 0.024 to 0.851.
- Stored PNGs: the overlap, influence and bootstrap figures were read (see check 1).

## Verified, no finding

1. **Statistics against the stored outputs.**
   - Association split: 0.185, 0.163, and the `discharge_risk` means 0.198 against -0.231 are
     printed by `association`. The callback pins the gap and the signs.
   - Overlap sentence: in the stored figure both arms span nearly the same range (probe above).
     The dotted lines are the probability limits, both corners read "0%", and the callback's
     `support.truncated["count"] == 0` pins "no patient reaches the dotted limits".
   - Break-even strength: `brentq` with `rho=1.0` on `[0.01, rv]` prints 0.23. The callback checks
     that it lies in the sign-change bracket and is a zero of `lower_end`.
   - Placebo: mean -0.0038, refuted_sd 0.0027, and t -3.1606, which is consistent with
     mean/(sd/sqrt 5). "With five refits it describes these draws and tests nothing" is correct.
   - Subset: rho 0.9358.
   - Planned fits: 30, which is 5 folds x 2 models x 3 splits.
     `result.diagnostics.planned_refits` exists (`assessment.py:4185`).
   - Team influence: Kish 111 of 200, top 2 at 0.041 and top 20 at 0.296. The figure's subtitle
     reads 4.1%, and the curve is far from a jump at the left edge. Kish is
     (sum D^2)^2 / sum D^4 (`inference/sparse.py:13`), so "equally weighted teams the standard
     error behaves like" is a fair gloss.
   - Team bootstrap: SE 0.0281 against 0.0301, and the percentile interval sits inside the
     reported one. The point and the influence-curve interval are equal to the team fit's. The
     label is `experimental`, and the figure is roughly bell-shaped with a slight right tail. The
     sentences about resampling whole teams and refitting folds, models and correction match
     `inference.md`.
   - Team sensitivity: rv is read as a bound, and rva is descriptive for the reason
     `validation-methods.md:1376-1377` gives. The sentence "Smaller because this effect is
     smaller next to the outcome's leftover variation" is **true**. nu^2 is almost equal on the
     two fits (4.54 against 4.41), and psi/sigma falls from 1.17 to 0.26, so the drop in rv comes
     from psi^2/sigma^2 (it is pinned only weakly, see I-R5). The attention rows and the effective
     sample sizes (0.83 and 0.88) match.
   - Interpret: the one-draw sentence satisfies the rule.
   - Team-clusters reading: the study numbers are gone, and "missed the truth too often, and the
     one with teams declared did not" matches `clustered-point-treatment-cv-tmle.md:108-109`
     (iid_control coverage 0.82 to 0.86, cluster_robust inside the bands).
2. **Method-evidence rows I confirmed.**
   - Stacked study: the overfit cells use `nonlinear_bounded_dgp(concentration=12)`, which is
     `navigation_data`'s law, at `OVERFIT_N = 500` with a fully grown `DecisionTreeRegressor`
     (`tests/studies/cvtmle_properties.py:37-68`, `bounded_cv_laws.py:179,463-472`).
   - Clustered study: 200 clusters of 10, ATE 0.10405, which equals the page's 0.104, and a
     logistic outcome model.
   - Few-cluster floor study: point fits at 4 to 39 clusters (`few-cluster-floor-tmle.md:28`).
   - OVB standard-error study: `make_linear_ate`, correct GLMs, in sample.
   - Refuter calibration: T3 uses depth-2 HGB on the binary law, with 20 placebo refits.
   - Repeated study: binary and continuous canonical laws, GLMs, `PRIMARY_N = 1000`.
3. **New sensitivity-table row.** It is accurate against `validation-methods.md:1352-1377`: the
   cluster sum is in `influence_variance`, Theorem 4 assumes independent rows, and the study does
   not measure the clustered coverage. The anchor resolves to a heading.
4. **Callback hygiene.**
   - No tolerance was loosened to make a relation pass. The old steady-shift assertion
     (3.5 < t < 4.5) was dropped together with the "steady" claim, which is correct.
   - `UNPRINTED_DECIMALS` drops 0.23, 94.5, 0.9475 and 0.84125, and no reading still quotes one of
     them. 94.5 now goes through `DERIVED_DECIMALS` from `team-plasmode`.
   - The four study-CSV assertions are gone, and no number from them is quoted.
   - Nonzero witnesses are present where a term could vanish: `top20 > 0.1`, `0 < rva`, and the
     break-even root's sign-change bracket.
5. **Code-cell rules.** Seeds and `n_jobs=1` are set on every new fit, and the bootstrap reuses
   `simple`'s runtime. Each figure has a printed companion: overlap (the smallest probability and
   the cap share), influence (the shares and Kish) and bootstrap (the SE and the interval). Kish
   is relabelled in plain words, and the readings explain `bootstrap_support`. The XF-U4 comment
   attributes the folds to `CrossFitting()` and the Super Learner to `ModelSpec()` (D-R10).
6. **Writing.** There are no em or en dashes, and every paragraph has at most six sentences
   (`repeated-folds-reading` has exactly six). `python -m tests.prose --path
   docs/examples/cross-fitting.ipynb` reports only the advisory long-sentence list. `## Go deeper`
   is its own cell (D-R2). The cv-tmle.md sentence is accurate.

## Findings

### I-R1 (major): the noise-column reading compares an average with a spread, and the conclusion no longer follows from the new output

Evidence: `cross-fitting.ipynb` cell `refutation-reading`: "The noise column shifts the estimate
by -0.158 standard errors on average, less than a new split alone moves it (0.2008), so the
boosted models react to the noise, but little." Stored output of `fold-check`: paired shift
-0.1584, spread of the paired differences 0.2748, spread across seeds with no noise column 0.2008.
A `random_common_cause` refit keeps the original seed and folds (`validation-methods.md:3913`), so
each paired difference is the models' reaction to one noise column. Those reactions spread by
0.2748 SE, which is more than the 0.2008 SE a new split gives. The typical single-refit move
(root mean square about 0.29 SE) is larger than a new split's, not smaller. Under the old output
(spread 0.0950) the sentence held. With the new RNG stream after adding `placebo`, it misleads.
The callback pins only `abs(shift.mean()) < 0.2008`, so it certifies the misleading comparison.

Fix: rewrite the sentence from the stored output. For example: "With the folds held fixed, a noise
column moves the estimate by -0.158 standard errors on average, and single refits by about 0.27,
a little more than a new split alone gives (0.2008). So the boosted models react to the noise
about as much as to a new split, and both moves are small next to one standard error." In
`check_refits`, pin the relation the new text states: `np.std(shift, ddof=1) > 0.2008`, and the
size of both against 1 SE.

### I-R2 (minor): the verdict sentence drops a true claim, and the placebo half is unpinned

Evidence: `refutation-reading`: "because no simulation study backs these checks for boosted
models and 5 refits". The old text said that no study backs `random_common_cause` for any fit.
That is still true: the refuter calibration study calibrates only placebo, subset and
negative-control rules (`refuter-calibration-point.md:9-11`), and `validation-methods.md:3892`
lists `random_common_cause` as descriptive on every fit. The new wording implies that it is backed
for simpler fits. `example-notebooks.md` "The page outline" asks to keep each scientific claim
unless it is redundant or false. Separately, the callback pins only `subset`'s scope sentence
(`cross_fitting.py:384-388`). The placebo half of "boosted models and 5 refits" is not pinned, and
T3 *is* a boosted fit, so what differs there is the outcome family, the regressor and the refit
count.

Fix: "...because no simulation study backs `random_common_cause` for any fit, or the shuffled offer
and `subset` for boosted models on this outcome with 5 refits". Add an assertion on
`tests["placebo"].scope_sentence` naming the replicate count and the learner, as for `subset`.

### I-R3 (minor): the method-evidence opening contradicts its own rows and misses one gap

Evidence: cell `method-evidence`: "Each fit has a simulation study behind it". The last two rows
then read "none for the team bootstrap" and "none for the limit summed over teams". The team row
says that the clustered study uses "the true treatment model". The study uses "exact propensity
from the law" (`clustered-point-treatment-cv-tmle.md`, "What was compared"), not a fitted model,
while the page *fits* a logistic treatment model. That is a fitted mechanism no study covers. The
"gap" rule (`example-notebooks.md` "How we know the method works") names a fitted mechanism as a
gap to state.

Fix: open with "Most fits have a simulation study behind it; none uses this page's boosted models,
its 3,000 rows, its teams of 15 or a fitted treatment model on the team data." Change the team row
to "the law's exact offer probabilities, not a fitted model".

### I-R4 (minor): the bootstrap row understates how far the nearest study is from this fit

Evidence: cell `method-evidence`, last-but-one row: "[full-refit bootstrap] checks a bootstrap of a
point-treatment fit with correct models and no teams". In `full-refit-bootstrap-and-derived-contrasts.md`
(the cells table, `:39-40`) the point-treatment bootstrap is in sample (one fold, saturated cell
means). The study's only cluster bootstrap is in-sample LTMLE at 60 clusters of 25, and its
contrast cell **fails** coverage (`:73`, `:119-120`). The row reads as if teams were simply out of
scope, when the nearest cluster-bootstrap evidence is a failed cell of another estimator. That
matters for the reading's "use the bootstrap as a cross-check".

Fix (no numbers): "...checks a bootstrap of an in-sample point-treatment fit with correct models
and no teams; its only team bootstrap is of an in-sample longitudinal fit, where the contrast's
interval fell short".

### I-R5 (minor): the reason given for the smaller team robustness value is not pinned

Evidence: `team-sensitivity-reading`: "smaller because this effect is smaller next to the outcome's
leftover variation". The probe confirms it: nu^2 is 4.54 against 4.41, and psi/sigma is 1.17
against 0.26. The callback asserts only `rv < namespace["robustness"]["rv"]`
(`cross_fitting.py:331`), which holds whatever the cause, for example a larger team nu^2.

Fix: in `_check_team_uncertainty`, read
`clustered.sensitivity.elements(estimand="ate")` and `namespace["elements"]`, and assert that
nu^2 agrees within 10% and that psi^2/sigma^2 on the team fit is below a tenth of the first
fit's.

### I-R6 (nit): two qualitative borrowings have lost their pins

Evidence: (a) `team-clusters-reading` still states the study's direction ("missed the truth too
often ... did not"). The removed CSV assertions were its only tie to the artifact. (b)
`team-bootstrap-reading` gives the reason for the label ("no simulation study covers it for this
kind of fit"). Only the label is pinned, not the summary note that states the reason.

Fix (optional): (a) one assertion on `tests/canonical/lmtp_clustered_tmle/properties.csv` that
`iid_control` coverage < `cluster_robust` coverage, with no numbers in prose. (b) Assert
`"No validation study covers the bootstrap interval" in str(namespace["team_bootstrap"].summary())`.

### I-R7 (nit): the printed label "share of the squared total" misdescribes the quantity

Evidence: cell `team-influence` prints "share of the squared total that the top 2 teams carry".
The quantity is a share of the *sum of squared* centred team totals, not of a squared total.
`team-influence-reading` repeats "of the squared total".

Fix: print "share of the summed squared team contributions" and use the same words in the
reading. Re-execute only that cell's output, or the whole notebook through
`scripts/execute_notebook.py`.
