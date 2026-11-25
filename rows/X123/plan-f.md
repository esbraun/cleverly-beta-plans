# X123 part (f): a known randomization probability in the trial-with-external-data design (plan, rev 1)

Finding: TR-U2 (`rows/X113/reviews/ug-effects.md:300-311`). Code read at cleverly-tmle `d30703e`
(0.2.8). Every file:line below is at that commit.

**Decision: refuse.** The design does not take the trial's known treatment probability. A typed
refusal names what is missing, and the reader pages say where a known probability does apply (the
trial-alone `PointTreatment` fit).

## 0. Sources read

- cleverly-tmle `CLAUDE.md`; plans `guide/science.md`, `guide/studies.md`; `rows/X123/scope.md`;
  TR-U2 and its neighbours in `ug-effects.md`.
- `src/cleverly/study.py`: `TRIAL_BINARY_TREATMENT_REFUSAL` 894-900, `TrialWithExternalData`
  904-1063 (fields 960-966, `__post_init__` 968-990), `PointTreatment.treatment_probabilities`
  docstring 540-548.
- `src/cleverly/estimators/atmle.py`: module docstring 1-31 (nuisances `g(W) = P(A = 1 | W)` and
  `Π(W, a) = P(S = 1 | W, A = a)` on the pooled rows), `Nuisances` 770-816, `_nuisances_on`
  1616-1700. `g_model` is fitted on every training row, trial and external (1641-1643). `Π` comes
  from the `S` regression (1644-1652), and `π(W)` from `S` on `W` (1653-1656). No nuisance is the
  trial-arm propensity `e(W) = P(A = 1 | W, S = 1)`.
- `src/cleverly/_trial_family.py` (whole, 138 lines): the assessment-family refusals.
- `docs/technical-reference/adaptive-tmle.md`: identification A1/A2 (49-50), decomposition
  (63-80), influence functions 269-296, including "the model that knows the trial randomization
  has a smaller tangent space and `D_w` is not orthogonal to its scores, so `D_w` is a gradient
  there and not that model's efficient influence function" (271-273); remainder 291-296;
  inference status 298-312; refusals 325-341.
- `docs/technical-reference/scope-and-refusals.md:295-314` (the adaptive TMLE refusals; row 312:
  `weights=`, `cluster=`, ... "not a field of the design").
- `docs/technical-reference/point-treatment-tmle.md:1293-1300`: the ATT bound is smaller with a
  known score, and "the ATE bound is the same for both". Also the ATT `known_score` form, a
  precedent for a dedicated known-mechanism estimator backed by its own source (1261).
- `docs/roadmap.md:2668-2682` (F40 and its underived-scope table).
- `docs/user-guide/trial-with-external-data.md:100-138` (the overlap reading and "Compare with the
  trial alone").
- Not read: arXiv:2405.07186v2 / doi:10.1515/jci-2024-0025 first-hand. Every statement about the
  source below is the package's recorded reading (adaptive-tmle.md). The plan claims nothing about
  the paper beyond that page. The reviewer should confirm with the local research thread that the
  paper has no known-randomization variant before the refusal text says "the source derives no
  estimator" (open question 1).

## 1. Scope

### What ships

1. A field `treatment_probabilities: Any = None` on `TrialWithExternalData`, placed last. It
   exists only so that a reader who copies the `PointTreatment` spelling gets the reason, and not
   `TypeError: unexpected keyword argument`. Any value other than `None` raises in
   `__post_init__`, before any learner:

   `CapabilityError.from_refusal(TRIAL_KNOWN_MECHANISM_REFUSAL)`, with

   ```python
   TRIAL_KNOWN_MECHANISM_REFUSAL = Refusal(
       RefusalReason.IMPLEMENTATION_GAP,
       "Adaptive TMLE does not use a known randomization probability. It estimates the pooled "
       "treatment mechanism P(A = 1 | W) and the trial-membership mechanism P(S = 1 | W, A) "
       "over trial and external rows, and the trial's probability P(A = 1 | W, S = 1) fixes "
       "neither, because both mix in the external rows. Its influence function is a gradient "
       "in the model that leaves randomization unknown, and no estimator for the model that "
       "knows it is derived (arXiv:2405.07186v2; docs/technical-reference/adaptive-tmle.md, "
       "Influence functions).",
       alternative=(
           "Fit the trial rows alone with PointTreatment(treatment_probabilities=...), which "
           "divides by the known probability, and compare its interval with the pooled fit's."
       ),
       roadmap="F40",
   )
   ```

   `implementation_gap` with F40 follows the sibling refusal (study.py:894-900). F40 is the item
   for this estimator's underived scope.

2. A new row in F40's table (`docs/roadmap.md:2678-2682`):

   | kept claim | kind | missing argument |
   | --- | --- | --- |
   | adaptive TMLE that uses the trial's known randomization probability | efficiency | the efficient influence function of the working-model parameter in the model that knows `P(A = 1 \| W, S = 1)`, and an estimator that attains it. `D_w` is a nonparametric gradient that is not orthogonal to that model's scores (adaptive-tmle.md, Influence functions), and the source gives no projection |

3. Docs that state the boundary (section 7).

### Refused

- `TrialWithExternalData(treatment_probabilities=...)` with any non-`None` value: text above.
- Mapping, tuple-of-pairs and array forms are refused alike. The check is `is not None`, so no
  form reaches column validation. A plain `None` is the default and runs unchanged.

### Out of scope

- `mechanism_law=` and `treatment_adjustment=` on this design. They have no meaning without item
  1 and stay "not a field". Row 340 of adaptive-tmle.md lists them only if a reviewer wants it.
- The other "not a field" rows (`weights=`, `cluster=`, `strata=`, `intermediate=`,
  `treatment_missingness=`). Their refusal convention is unchanged (open question 2).
- Any change to the A-TMLE estimator, its nuisances or its inference status.

## 2. Theory (why refuse)

**Estimand and estimator.** `Ψ = E_W[τ_1(W)]` (or `Ψ_2` over the trial's covariates), with
`τ_1(W) = Q(1, W, 1) − Q(1, W, 0)`, identified by A1 (randomization in the trial) and A2 (trial
positivity) (adaptive-tmle.md:49-50). A-TMLE writes `Ψ = Ψ̃ − Ψ^#` (Lemma 2) and estimates the
working-model projection `Ψ_w`. Its nuisances are pooled: `g(W) = P(A = 1 | W)`, `θ(W)`,
`Q̃(W, a)`, `Π(W, a) = P(S = 1 | W, A = a)`, and `π(W)` (atmle.py:1-12, 770-801).

**Where a known trial propensity would enter.** `e(W) = P(A = 1 | W, S = 1)` is not a nuisance of
the estimator. It is tied to them by `g(W)Π(W, 1) = π(W)e(W)` and `(1 − g(W))Π(W, 0) = π(W)(1 −
e(W))`. With external controls only, `g = πe` and `Π(W, 0) = π(1 − e)/(1 − πe)`. A known `e`
therefore restricts the model. It does not make any of `g`, `Π` or `π` known, so it removes no
estimated nuisance and no remainder product. The products in adaptive-tmle.md:291-294
(`(g − g_0)(θ − θ_0)`, `(Π − Π_0)(Q̃ − Q̃_0)`, `(Π − Π_0)(g − g_0)τ_S/g`, ...) all remain.

There are two ways to "use" `e`, and neither is shippable:

1. **Plug-in reparameterization.** Estimate `π` and `g`, and set `Π(W, 1) = πe/g` and `Π(W, 0)
   = π(1 − e)/(1 − g)`. This is still a consistent `Π` at the product rate, so the TMLE stays
   valid, but it is only another nuisance estimator. Its error is a function of the errors of `π`
   and `g`, the targeted `Π` fluctuation (atmle.py module doc, "a logistic fluctuation of `Pi`")
   moves it anyway, and the limit variance is `Var(D_w)` either way. Nothing shows a gain, and a
   bounded `e` divided by an estimated `g` can leave `[0, 1]`, which would need its own guard. It
   claims nothing new and buys nothing, so it is not offered.
2. **Efficient use.** In the model that knows `e`, the efficient influence function of `Ψ_w` is
   `D_w − Π(D_w | T_e)`, with `T_e = {S(A − e(W))h(W)}`. The package's contract page states that
   `D_w` is not orthogonal to `T_e` (adaptive-tmle.md:271-273), so the projection is nonzero and a
   known `e` could in principle narrow the interval of `Ψ_w`. Attaining it needs an estimator of
   `h*(W) = E[D_w (A − e) | W, S = 1]/(e(1 − e))`, a regression on an estimated influence
   function. That is a regression on an estimated index, the pattern the linear-remainder check
   exists for (`guide/science.md`). The source gives neither the projection nor its estimator. The
   ATT precedent (point-treatment-tmle.md:1261, 1295-1300) shipped its known-score form only
   with Chen, Hong and Tarozzi (2008) behind it. This is new theory in the sense of
   `guide/science.md` ("Natural extensions"), so the request is refused.

A further point, derived here and not from a source, which the reviewer should check. The
nonparametric efficient influence function of `Ψ` itself is orthogonal to `T_e`, by the same
algebra as the ATE (`E[(Y − Q(1, W, A)) | S = 1, A, W] = 0`). So knowing `e` does not lower the
bound of the trial effect in the nonparametric model, which is what point-treatment-tmle.md:1299
records for the ATE. Any gain would come only through the working-model parameter `Ψ_w`, whose
interval is already experimental (`working_model_projection`, adaptive-tmle.md:298-312). This is
why the refusal says "not derived" and not "would not help".

**TR-U2's premise is partly wrong.** The reviewer wrote that the trial-alone fit "is more
efficient ... if the randomization probability is known". For the ATE the bound is the same with
or without a known `e` (point-treatment-tmle.md:1299-1300). A known probability makes the
trial-alone interval valid without a correct treatment model, and its variance exact rather than
conservative. It does not narrow the interval. The docs must say that and not repeat the reviewer's
wording.

**Linear-remainder verdict.** The shipped A-TMLE fits no regression on an estimated index, and its
remainder is a sum of products (adaptive-tmle.md:291-296). It is outside the linear-remainder
family. This part changes no estimator, so the verdict is unchanged. The efficient known-`e`
variant would fall into the family (route 2 above), which is one more reason it needs its own
derivation.

## 3. Code

| file | change |
| --- | --- |
| `src/cleverly/study.py` | `TRIAL_KNOWN_MECHANISM_REFUSAL` beside `TRIAL_BINARY_TREATMENT_REFUSAL` (894). Field `treatment_probabilities: Any = None` after `outcome_family` (966). In `__post_init__` (968), first statement: `if self.treatment_probabilities is not None: raise CapabilityError.from_refusal(TRIAL_KNOWN_MECHANISM_REFUSAL)`. It goes first so that a malformed rest of the declaration does not hide the reason. Docstring `Parameters` entry and a `Raises` line |
| `src/cleverly/study.py` `_check_prepared` (1031) | unchanged: the field is always `None` on a constructed design |

No engine, plotting, support-row or target change.

## 4. Tests

In `tests/unit/test_atmle_refusals.py`:

| id | witness | what fails it |
| --- | --- | --- |
| W-f1 | `TrialWithExternalData(..., treatment_probabilities={0: "p0", 1: "p1"})` raises `CapabilityError` with `reason == IMPLEMENTATION_GAP`, `roadmap == "F40"`, and an alternative naming `PointTreatment(treatment_probabilities=...)`. The same holds for the tuple-of-pairs form, a scalar `0.5`, and an array | a form that slips through, or a wrong code |
| W-f2 | the refusal fires before any learner: the existing spy engine shows zero calls. It also fires before the empty-adjustment `DataError` when both are wrong | a check order that hides the reason |
| W-f3 | `treatment_probabilities=None` (default, and explicit) builds the design, `dataclasses.replace(design)` round-trips, and an `atmle` fit on the module's small law is unchanged bit for bit | the field leaking into `prepare` or the fit |
| W-f4 | `tests/unit/test_refusal_texts` (or the equivalent registry test): the new `Refusal` names an alternative and a roadmap id that resolves to the F40 heading | a dangling roadmap id |

No term vanishes at the truth: this part adds a guard, not arithmetic. W-f2's ordering check is the
deliberate control for the guard's position.

## 5. Studies

None. A refusal makes no inference claim. The registered adaptive-TMLE studies
(`adaptive-tmle-trial`, `adaptive-tmle-selective`) cover an unchanged estimator path, and W-f3
shows the default path is bit for bit unchanged. A known-`e` variant would need theory first
(section 2), then its own study; neither is planned here.

## 6. Plots and assessment

Unchanged for every `cleverly.plotting` figure and every refutation, validation and sensitivity
operation. The refusal fires at design construction, so no result exists for them to read, and the
`augmented_trial` family's refusals (`_trial_family.py`) are untouched. No kind is added to `KINDS`
and no entry to `test_plotting_result_matrix.py`. No exemption is needed, because no new result
family exists.

## 7. Docs

- **`TrialWithExternalData` docstring**: a `treatment_probabilities : None` entry: "Refused for
  any other value. Adaptive TMLE estimates the pooled treatment and trial-membership mechanisms,
  which a known trial probability does not fix. Fit the trial rows alone with
  `PointTreatment(treatment_probabilities=...)` to use it." Add a `Raises` line.
- **`docs/technical-reference/adaptive-tmle.md`** Refusals table (330-341): row "`treatment_probabilities=` | `implementation_gap`, F40 | the estimator's mechanisms are pooled. `D_w` is not the efficient influence function of the model that knows randomization (see Influence functions), and no estimator for that model is derived". Add one sentence after 273: a known trial probability restricts the model but fixes none of `g`, `Π`, `π`.
- **`docs/technical-reference/scope-and-refusals.md`** (301-314): the same row with class and code.
- **`docs/roadmap.md`** F40 table: the row in section 1.
- **`docs/user-guide/trial-with-external-data.md`** "Compare with the trial alone" (116-138): two
  plain sentences. The pooled fit estimates the chance of treatment from all rows, so it does not
  take the trial's known chance. When the trial's chance is known, the trial-alone fit can use it
  with `PointTreatment(treatment_probabilities=...)`, which makes that interval rest on no model of
  who got treated. Say that it is not narrower, and link point-treatment-tmle.md for the bound
  fact. Do not copy the refusal list; link scope-and-refusals.
- Found along the way, for X124 and not this PR: the same page (102-106) says the upper overlap
  panel shows "each trial patient's predicted chance of the treatment". The fit's `g` is
  `P(A = 1 | W)` over pooled rows (atmle.py:1641-1643), so the panel may show the pooled
  mechanism at trial rows. Confirm against `plotting/_overlap_time.py:108` / `adaptive(...)`
  before filing.
- Documentation procedure: `python -m tests.prose`, judge, `--update`, `accepted:` reasons;
  `nox -s docs`.

## 8. Order of work

1. Field, refusal and tests W-f1 to W-f4 (one PR, with the docs of section 7).
2. No dependency on parts (a) to (e). It can merge first.
3. After the merge, X113's docs thread fixes TR-U2's page text using section 7's wording, if this
   PR has not already done so.

## 9. Open questions

1. **Does arXiv:2405.07186v2 (published JCI 14(1)) discuss a known trial propensity?** If it
   gives an estimator or projection for the model that knows randomization, route 2 becomes a
   natural extension with a source, and this refusal should become an F40 part to implement.
   *Recommendation: ask the local research thread to read Sections 2-4 and Appendix C before the
   refusal text is final. Keep "no estimator ... is derived" only if the reading confirms it.*
2. **A refusing field, or the "not a field" convention?** The sibling unsupported options are
   simply absent (scope-and-refusals.md:312). *Recommendation: the refusing field.* The scope
   asks for a typed refusal, and `treatment_probabilities=` is the one option a reader copies
   from `PointTreatment` on the same guide path. A `TypeError` would explain nothing. Converting
   the other absent fields is not needed for TR-U2.
3. **Refusal code: `implementation_gap` or `inference_gap`?** The estimate would exist (route 1),
   but the requested efficiency gain is underived. *Recommendation: `implementation_gap` with
   F40.* It matches the sibling binary-treatment refusal, and `inference_gap` means an estimate
   whose interval is incomplete, which is not this case.
