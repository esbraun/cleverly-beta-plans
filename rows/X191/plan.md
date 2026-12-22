# Batch F plan: refuters, learner checks and sensitivity

Rev 2, 2026-12-22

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
In sample, a control `2W + 3A` has zero standard error and an estimate of +3.

**What the standard error establishes.** The estimated influence curve is about zero, so the z is
noise. It does not say what determines the control, or that a contrast is constant over rows.

**Change.** Keep the guard, its threshold and the withheld z. One function writes the reason, and
the detail and `withheld` both use it. Its lead is that the control fit's standard error is at
rounding scale, so the z is noise and is withheld. The distance of the estimate from the no-effect
value, on the inference scale and over the guard's own scale, picks the rest:

- at most 1e-8: the estimate is at its no-effect value up to rounding. A control that the
  adjustment set determines gives this whatever the confounding, so it is not evidence against bias;
- above 1e-6: the estimate is not at its no-effect value, so this is not the zero contrast of a
  control that the adjustment set determines. One cause is a control computed from the treatment.
  Check how the control was built;
- between the two: only the lead, and that the test reads nothing.

The preflight refusal of exact linear functions of the adjustment set (`refute.py:1599`) proves its
claim from the residual share and stays.

**Tests.** In `test_negative_control_degenerate.py`: in sample, `2W + 3A` withholds the z, prints
+3 and never says that the adjustment set determines the control or that a contrast is 0.
Cross-fitted, the same control keeps a small finite standard error (4.7e-6 of its spread) and a z
that rejects, and no text makes either claim. `W1 * W2` in sample takes the at-null text,
`W2 * W3` with a lightly penalized ridge the neutral text, and `A * W` on
`cate_projection[W]` the away text, with no claim about rows. `2W + 3A + noise` gets a finite z.
`2W` is still refused.

## X195 Risk pairs for survival E-values

**Defect.** With no `estimand`, `_select_evalue` (`sensitivity/evalue.py:706-715`) lists
`sorted(parameter_index)`, which on a contrast-only fit holds only risk differences. No pair from
the list works. On a fit with means the list mixes causes and horizons. The refusals print an
example with invented names (`:134`, `:148`), and the continuous-time branch (`:646`) never names a
valid pair.

**Change.** One helper returns the pairs a fit can answer: two different static regimens at one
cause and one horizon, both reported, the fit's reference arm as the denominator when it is one of
them. It keeps a pair only when both risks supply inference and the fit's own ratio does not
refuse it.

- Pairs exist: the prompt and each refusal's alternative name real pairs from the fit, the first
  four and the count of the rest. Status stays `DEFERRED` for a call with no `estimand`.
- No two different regimens share a cause and a horizon: the refusal says so, and tells the user to
  request `RegimeMean` for both arms at the horizon. Its status is `UNAVAILABLE`, because no
  argument can complete it on this fit. A contrast-only fit and a fit of one regimen both land here.
- Two regimens share a cause and a horizon, but no such pair is static: the F34 refusal.
- Static pairs that all withhold inference: the existing inference refusal. Static pairs whose
  ratio refuses: that refusal.
- An explicit request that names a contrast is told that it is a contrast, not a risk. Today a pair
  of two contrasts at one horizon reaches the "not static arms" refusal, which is wrong.
- A mismatched cause or horizon stays refused. The selector never substitutes another name.

The continuous-time branch uses the same helper on `_risk_index()`. It always reports both arms'
risks, so it never reaches the contrast-only case.

**Tests.** In `test_evalue_part_g.py` (discrete) and the continuous-survival assessment tests: a
contrast-only fit; one regimen at two horizons; a fit of means, where every offered pair is run;
competing causes with two horizons, where each offered pair shares cause and horizon; a
cross-cause and a cross-horizon pair, both refused; a pair of contrasts; dynamic regimens; a pair
whose ratio refuses, which is not offered. The pinned clauses at `test_evalue_part_g.py:689-711`
("kind='rr'; an odds ratio has no conversion here" among them) and
`test_continuous_survival_assessment.py:76`, `:193` keep their meaning.

## X265 Dependence in banded placebo reports

**Defect.** `_PLACEBO_SENTENCE` (`refute.py:4990`) says that treatment is independent of covariates
and outcome. A banded placebo draws the dose's position and places it in the receiving row's band,
so the dose can still depend on the covariates, as `BAND_SENTENCE`
(`validation/_band_placebo.py:86`) says next to it. The summary's purpose line also says that the
treatment is replaced by a shuffled copy.

**Change.** A banded placebo gets its own sentence. It says that the check reads whether the
estimator returns the null when the placebo treatment has no effect on the outcome, then the
mechanism, then the same two cautions as today. The mechanism comes from the draw:

- one dose: the position comes from a shuffle of the recorded positions (`permute`) or a random
  draw of them (`draw`), and the dose is placed there in the receiving unit's declared band, so it
  still depends on whatever the band reads. With declared atoms, an atom moves as itself;
- a vector: each banded component does this in the band read on the placebo components before it,
  and the other components move as recorded;
- a panel: each banded node takes a donor's position and places it in the band read on the row's
  placebo history, and the other nodes are drawn as recorded values.

`BAND_SENTENCE` keeps its caution on a treatment model that cannot follow a band and drops the
clause the new sentence states. `RefutationTest` gets one new field, `perturbation : str | None`,
which records what the test changed; the summary's purpose line reads it. Unbanded placebos keep
their text byte for byte (`docs/examples/exact-event-times.ipynb` stores it).

**Tests.** In `test_band_placebo.py`, for a point permutation, a point draw, a two-component vector
with one band, a longitudinal fit, and a panel with one banded and one unbanded node: no text of
the test or of either summary says that treatment is independent of the covariates, and the
mechanism is described. An eligible PJ1 reading (`test_refuter_calibration_band_registry.py`) has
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
with counts). After the last check one warning is shown per distinct issue. It names the count,
the checks and the first message, says how many distinct messages it stands for when more than
one, and points to `refit_warnings`.

- **One issue** is a category and a message whose measured numbers are masked, since refits of one
  issue differ only there. A number inside quotes or a word, or after a naming noun (horizon, node,
  fold, arm, component, bin, time), is an identifier and is not masked, so two policies or two
  horizons stay two issues.
- **A check that raises.** What was collected is still shown, without the pointer to a report that
  does not exist, and the check's own exception is the one that leaves the call, also when a
  filter turns warnings into errors.
- **Warnings that are not about a refit.** `muted()` hides only a warning that is recorded. One
  raised with `record=False` is shown at once, because no record would carry it. The time warning of
  the history test (`validation/_learner_families.py:231`) becomes one, so it still comes before
  the wait. The cost warning is raised before the checks, as today.
- **Workers.** `map_parallel` carries the mute to its tasks, which also stops the repeated prints of
  `refute()` with `n_jobs=2`. The records already travel back.
- **A nested `refute()`** (the subsample and reassignment checks) hands its records to the enclosing
  collector instead of showing its own summary, so the check holds the records themselves.

The original fit's own warning is untouched. The check dispatch moves into a function; its
branches are unchanged.

**Tests.** With the audit's law: uncapped `drift` and `swaps` show one warning each with the right
count, capped ones show none, and a preview and `calibration` show none. Two uncapped policies show
two. Readings, planned and executed counts equal those of the base commit. With injected warnings:
two categories, two horizons in one category, and one issue whose numbers differ by refit. A check
that raises, plainly and under an error filter. Later package warnings are shown and not
collected. A nested `refute()` leaves its records on the check with exact counts. The history time
warning is shown before the history work starts. `n_jobs=2` shows nothing from the workers.

## X304 Gamma values in summaries

**Defect.** `marginal_summary` prints gamma with `:g` (`sensitivity/_summaries.py:1097`, `:1130`),
so 1.5 and 1.500001 both print 1.5, one licensed and one not. The scope reason
(`validation/_interpretation.py:1143`) prints "strength 1.5 (above 1.5)".

**Change.** One formatter in `_summary/_render.py` prints a set of values at six significant
digits, and raises the digits only until distinct values print apart. The table, the breakdown
rows and `marginal_repr` use it on their grid, as do `MarginalSensitivityRow.__repr__`
(`sensitivity/marginal.py:214`), `_marginal_item` (`assessment.py:6053`), the plot's breakdown text
(`plotting/_sensitivity.py:369`) and the tilt table (`_summaries.py:1317`).

The marginal surfaces also separate a value from the largest studied gamma, so 1.500001 alone does
not print as 1.5. That limit travels as a new field, `MarginalSensitivityBounds.studied_gamma`,
which the code that resolves the licences sets when some registry row covers the fit at its own
limit, and leaves `None` otherwise. A value counts as above the limit only when the licence
comparison says so (more than `1 + 1e-9` times it). The scope reason uses the formatter on the
strength and the limit, starting at four digits. The note `limits_descriptive_gamma` names the
limit, and a grid with no licensed gamma gets that note too when gamma is the only mismatch.
Ordinary grids print as today.

**Tests.** The pair, the pair reversed, 1.500001 alone, 1.5 alone, a value inside the tolerance,
and `(1, 1.5, 2, 3)` with unchanged rows. A fit outside the study on another axis keeps the general
note. Flags, warnings and endpoints equal the base commit's. The pin at
`test_marginal_sensitivity.py:713` moves with the note's text.

## Plots and assessment

No estimator, engine, target or option is added, so the sweep kinds and the plot matrix do not
change. The three new fields are descriptive. `test_sweep_coverage.py` and the plot result matrix run.

## Docs

`user-guide/refutation.md`, `user-guide/sensitivity.md`, `technical-reference/validation-methods.md`
(band placebo, the negative-control reading at line 5217, learner checks, noise test, marginal bounds), and
`method-evidence/refuter-calibration-band.md` for X262 and X263. For X263 the reference, the study
page and the registry sentence name the measured classifier (a logistic classifier with quadratic
terms), say that another classifier can receive a verdict under the product-rate condition that no
cell measured, and say that a conditional density is a different method. X264 owns the scope change
that withholds the density verdict; this batch does not touch the scope. Then `docs_impact`,
`tests.prose`, `nox -s docs`.

## Order

X262 and X263, X191, X265 with X283 (they share the field), X195, X304, X291. One commit per row,
except that the field lands with X265.
