# Batch F plan: refuters, learner checks and sensitivity

Rev 1, 2026-12-22

One plan for the fix rows X191, X195, X265, X283, X291 and X304. The docs rows X262 and X263 use
their scope files. Code is cited at cleverly-tmle `4b1b2f40`. Each finding was confirmed there by
reading the code; X195 was also reproduced by running its probe. No row changes an estimate,
standard error, draw, seed, licensing decision or verdict, so no registered study is affected and
none is rerun. No new theory is used.

Paths below are under `src/cleverly/`. `refute.py` is `validation/refute.py`.

## X191 Degenerate negative controls

**Defect.** The guard `_rounding_scale_se` (`refute.py:5374`) sees only that the control fit's
standard error is rounding error. The detail (`refute.py:7478-7484`) and `_DEGENERATE_WITHHELD`
(`:5365`) then claim that the adjustment set determines the control and that its contrast is 0.
A control `2W + 3A` has zero standard error and an estimate of +3.

**What the standard error establishes.** The control fit leaves no sampling variation in the
estimate. That holds when the adjustment set determines the control, and also when the treatment
and the adjustment set determine it together. The estimate separates the two readings.

**Change.** Keep the guard and the withheld z. Replace the constant by a function of whether the
estimate is at the no-effect value on the inference scale, within the same rounding scale
(`_ROUNDING_SE` times the control's spread, or 1 on a unitless scale):

- at the null: the estimate equals the no-effect value up to rounding, as it does for any control
  that the adjustment set determines, so the test cannot detect bias;
- away from the null: the fitted control differs between the compared treatments by the same
  amount on every row, so the adjustment set alone does not determine it. The control may have
  been computed from the treatment, or the treatment may change it. Check how it was built.

The detail and `withheld` come from one function, so the summary and the detail agree. The
preflight refusal of exact linear functions of the adjustment set (`refute.py:1599`) proves its
claim from the residual share and stays.

**Tests.** In `test_negative_control_degenerate.py`: `2W + 3A` (cross-fitted and not) withholds
the z, prints +3 and never says that the adjustment set determines the control or that the contrast
is 0; `W1 * W2` keeps the at-null text; `2W + 3A + noise` gets a finite z that rejects; `2W` is
still refused. A ratio-scale unit case for the null comparison.

## X195 Risk pairs for survival E-values

**Defect.** With no `estimand`, `_select_evalue` (`sensitivity/evalue.py:706-715`) lists
`sorted(parameter_index)`, which on a contrast-only fit holds only risk differences. No pair from
the list works. On a fit with means the list mixes causes and horizons. The refusals print an
example with invented names (`:134`, `:148`), and the continuous-time branch (`:636`) never names a
valid pair.

**Change.** One helper returns the valid pairs of a fit: two different static regimens at one cause
and one horizon, both reported, the fit's reference arm as the denominator when it is one of them.
A pair whose estimate supplies no inference is not offered.

- Pairs exist: the prompt and each refusal's alternative name real pairs from the fit, the first
  four and the count of the rest. Status stays `DEFERRED` for a call with no `estimand`.
- No two risks: the refusal says that the fit reports contrasts only (or one risk), and tells the
  user to request `RegimeMean` for both arms at the horizon. Its status is `UNAVAILABLE`, because
  no argument can complete it on this fit.
- Two risks but no static pair: the existing F34 refusal. Static pairs that all withhold
  inference: the existing inference refusal.
- An explicit request that names a contrast is told that it is a contrast, not a risk. Today a pair
  of two contrasts at one horizon reaches the "not static arms" refusal, which is wrong.
- A mismatched cause or horizon stays refused. The selector never substitutes another name.

The continuous-time branch uses the same helper on `_risk_index()`. It always reports both arms'
risks, so it never reaches the contrast-only case.

**Tests.** In `test_evalue_part_g.py` (discrete) and the continuous-survival E-value tests: a
contrast-only fit; a fit of means, where every offered pair is parsed from the refusal and run;
competing causes with two horizons, where each offered pair shares cause and horizon; a
cross-cause and a cross-horizon pair, both refused; a pair of contrasts; dynamic regimens.

## X265 Dependence in banded placebo reports

**Defect.** `_PLACEBO_SENTENCE` (`refute.py:4990`) says that treatment is independent of covariates
and outcome. A banded placebo permutes the dose's position in the band, so the dose still depends
on the covariates, as `BAND_SENTENCE` (`validation/_band_placebo.py:86`) says next to it. The
summary's purpose line also says that the treatment is replaced by a shuffled copy.

**Change.** `_placebo_record` takes the draw and picks the sentence. A banded draw says: the check
reads whether the estimator returns the null when the dose has no effect given the covariates;
each dose keeps its row's band, so it still depends on the covariates through the band, and only
its position in the band is drawn without them. The cautions about the effect and about
confounding stay. The position mechanism is named by draw: shuffled across rows (`permute`), drawn
from the recorded positions (`draw`), or drawn at each node from a kernel of the previous
position (`markov`). `RefutationTest` gets one new field, `perturbation : str | None`, which
records what the test changed. The summary's purpose line reads it. Unbanded placebos keep their
text byte for byte. `BAND_SENTENCE` keeps its caution on the treatment model and drops the clause
the new sentence states.

**Tests.** In `test_band_placebo.py`, for a point permutation, a point draw and a longitudinal fit:
no text of the test or of either summary says "independent of covariates", and the band and
position are described. An eligible PJ1 reading (`test_refuter_calibration_band_registry.py`) has
the same check on `scope_sentence`. The unbanded control keeps the old sentence. Estimates and
decisions are compared with values recorded at the base commit.

## X283 Noise added at each visit

**Defect.** `noise_nodes=True` adds a baseline column and one column per node (`refute.py:6010`).
`_noise_record` (`:5103`) never learns of the option, and the summary describes one column.

**Change.** `_noise_record` takes the option and records `perturbation` as `"baseline"` or
`"every_node"`. The purpose line, `detail` and the condition sentence describe the columns that
were added. With `perturbation` absent (`None`, as on a report made before the field), the
purpose line says that the report does not record whether noise was also added at each visit. That
is the field's default meaning, not migration code. The continuous-time survival refuter
(`validation/_continuous_survival_refute.py:464`) passes `"baseline"`.

**Tests.** SDR and MSM fits at seed 48304 with two draws, both settings: each summary names what was
added, `values` match the base commit, and a record with `perturbation=None` prints the unknown
text. The baseline summary is unchanged.

## X291 Warnings from learner-check refits

**Defect.** The refits of `learner_assessment` (`validation/_learner_assessment.py:2810`) show each
package warning once per refit. `refute()` already collects its refits' warnings
(`refute.py:6664-6726`, X172-F9).

**Change.** The check loop runs each check under `collected()`, `recording()` and `muted()`, and
stores what the check raised in a new field `LearnerCheck.refit_warnings` (`FitWarning` records
with counts). After the last check, or after the failure that stops it, one warning is shown per
distinct issue: a category and a message with its numbers masked, since refits of one issue
differ only in their numbers. It names the count, the checks and the first message, and points to
`refit_warnings`. The original fit's own warning is untouched. The cost warning is raised before the
checks, outside the block, and is shown as today. `refute()` called inside a check (the subsample
and reassignment checks) hands its records to the enclosing collector instead of showing its own
summary, so the check holds the records themselves. The check dispatch moves into a function; its
branches are unchanged.

**Tests.** With the audit's law: uncapped `drift` and `swaps` show one warning each with the right
count, capped ones show none, and a preview and `calibration` show none. Readings, planned and
executed counts equal those of the base commit. With injected warnings: two categories, two issues
of one category, and one issue whose numbers differ by refit. A check that raises still shows what
was collected, and later package warnings are shown and not collected. A nested `refute()` leaves
its records on the check with exact counts.

## X304 Gamma values in summaries

**Defect.** `marginal_summary` prints gamma with `:g` (`sensitivity/_summaries.py:1097`, `:1130`),
so 1.5 and 1.500001 both print 1.5, one licensed and one not. The scope reason
(`validation/_interpretation.py:1143`) prints "strength 1.5 (above 1.5)".

**Change.** One formatter in `_summary/_render.py` prints a set of values at six significant
digits, and raises the digits only until distinct values print apart. `marginal_summary`,
`marginal_repr`, the plot's breakdown text (`plotting/_sensitivity.py:369`) and the tilt table
(`_summaries.py:1317`) use it on their grid. The marginal surfaces also separate their values from
the largest studied gamma, so a grid of 1.500001 alone does not print as 1.5. The scope reason
uses it on the strength and the limit, starting at four digits. The note
`limits_descriptive_gamma` names the largest gamma the study measured, and the unlicensed singleton
grid names it too when gamma is the only mismatch. Ordinary grids print as today.

**Tests.** The pair, the pair reversed, 1.500001 alone, 1.5 alone, and `(1, 1.5, 2, 3)` with
unchanged text. Flags, warnings and endpoints equal the base commit's.

## Plots and assessment

No estimator, engine, target or option is added, so the sweep kinds and the plot matrix do not
change. The two new fields are descriptive. `test_sweep_coverage.py` and the plot result matrix run.

## Docs

`user-guide/refutation.md`, `user-guide/sensitivity.md`, `technical-reference/validation-methods.md`
(band placebo, learner checks, noise test, marginal bounds), and
`method-evidence/refuter-calibration-band.md` for X262 and X263. For X263 the reference, the study
page and the registry sentence name the measured classifier (a logistic classifier with quadratic
terms), say that another classifier can receive a verdict under the product-rate condition that no
cell measured, and say that a conditional density is a different method. X264 owns the scope change
that withholds the density verdict; this batch does not touch the scope. Then `docs_impact`,
`tests.prose`, `nox -s docs`.

## Order

X262 and X263, X191, X265 with X283 (they share the field), X195, X304, X291. One commit per row,
except that the field lands with X265.
