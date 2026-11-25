# X123 part (f): a known randomization probability in the trial-with-external-data design (plan, rev 2)

Finding: TR-U2 (`rows/X113/reviews/ug-effects.md:300-311`). Code read at cleverly-tmle `d30703e`
(0.2.8). Review: `rows/X123/plan-f-review.md` (0 blockers, 2 majors, 5 minors, 2 nits).

**Decision: refuse.** This part adds one refuse-only field, in the pattern that X124 PR B (item
B4) sets for `weights=`, `cluster=` and `strata=` on the same design. It is built on X124 PR B's
branch once that PR is open, and merges after it.

## Rev 2 changes

| finding | fix |
| --- | --- |
| 1 (major) X124 refuse-only pattern | Section 1 and section 3 are rewritten as one more entry in X124 B4's pattern: the same annotation style as `PointTreatment` (`treatment_probabilities: Any = None`, study.py:637), the same `name : None` docstring form, and the same module-level `TRIAL_*_REFUSAL` constant raised with `CapabilityError.from_refusal` at the top of `__post_init__`. One ordered table drives the checks and the test (section 3), which this plan asks X124 PR B to introduce. If PR B lands without it, this part adds the table and moves B4's three checks into it. The test extends the converted parametrized test in `test_atmle_refusals.py` (today 106-113). The rows at scope-and-refusals.md:312 and adaptive-tmle.md:340 are split together with X124. The stale "siblings stay absent" premise is deleted from the out-of-scope section and from open question 2 |
| 2 (major) negative claim about the paper; "a gradient" wording | The refusal text and the F40 row now state only positive facts, and the gap is package-level ("no estimator ... is derived here"). The paper is cited only for what the recorded first-hand read gives (`git show 7a9f639d^:X90-sources.md`): Sec 2.2's model uses knowledge of `p_A` only (line 33); Lemma 1 gives the same EIF for `Ψ` in a model restricting at most `g(A \| S, W)` (line 44); Algorithm 1 and Lemma 8 use the pooled `g(a \| W)` (lines 74-76, 288-289). The wording is corrected: `D_w` is the canonical gradient when randomization is unknown, and stays a gradient, but not the efficient one, when it is known |
| 3 (minor) route 2 linear-remainder claim | deleted from section 2 and from the verdict |
| 4 (minor) non-orthogonality only under nonzero bias | Section 2, the F40 row and the adaptive-tmle.md sentence say "when the external rows' bias is nonzero", citing the review's exact check: the projection is zero at bias 0, and −0.019/−0.024 at bias 0.15 |
| 5 (minor) three missing docs places and the mutation test | added: user guide "What the method refuses" (trial-with-external-data.md:155-163); roadmap investigation summary row (roadmap.md:220); `test_atmle_exact.py:538-555` cited in section 2 and in the new adaptive-tmle.md sentence |
| 6 (minor) nonexistent test | W-f4 now points to `tests/unit/test_refusal_codes.py:553` and `:617`, which already cover a module-level gap record's roadmap id |
| 7 (nit) trial-alone wording | the user-guide sentence keeps its condition (the outcome regression is cross-fitted or a fixed parametric model) and links the "Known treatment mechanism" section (point-treatment-tmle.md:1226, table 1268-1273) |
| 8 (nit) W-f3 reference value | W-f3 compares the default against an explicit `None` in the same test |

## 0. Sources read

- cleverly-tmle `CLAUDE.md`; plans `guide/science.md`; `rows/X123/scope.md`; TR-U2; the review
  and its exact check (`/tmp/claude-0/x123/scratch-f/proj.py`, per the review).
- `rows/X124/scope.md:19-20` (TR-S2). X124 plan rev 1 (`rows/X124/plan.md` on plans branch
  `claude/project-thread-848bm0`, commit `054fec62`), item B4: fields `weights: str | None = None`,
  `cluster: str | None = None`, `strata: Sequence[str] = ()`; constants `TRIAL_WEIGHTS_REFUSAL`,
  `TRIAL_CLUSTER_REFUSAL`, `TRIAL_STRATA_REFUSAL`, each `implementation_gap`, F40; refused in
  `__post_init__` before any data is read; F40 rows. That plan has no shared field-to-refusal
  table.
- `src/cleverly/study.py`: `TRIAL_BINARY_TREATMENT_REFUSAL` 894-900, `TrialWithExternalData`
  904-1063 (fields 960-966, `__post_init__` 968, `_check_prepared` 1052),
  `PointTreatment.treatment_probabilities` 536-544 and field 637.
- `src/cleverly/estimators/atmle.py`: 1-31, `Nuisances` 770-816, `_nuisances_on` 1616-1700 (`g`
  on all training rows 1641-1643; `Π` 1644-1652; `π` 1653-1656).
- `tests/unit/test_atmle_refusals.py` (spy `no_engine` 57-63; parametrized `TypeError` test
  106-113); `tests/unit/test_atmle_exact.py:538-555`; `tests/unit/test_refusal_codes.py:553, 617`.
- `docs/technical-reference/adaptive-tmle.md` 49-50, 63-80, 269-296, 297-312, 325-341;
  `scope-and-refusals.md:295-314`; `point-treatment-tmle.md:1226-1300`; `docs/roadmap.md:220` and
  2668-2682; `docs/user-guide/trial-with-external-data.md:100-163`.
- X90 source read (first-hand read on record): `git show 7a9f639d^:X90-sources.md`, lines 33, 44,
  74-76, 262, 288-289. I did not read the paper first-hand. The plan cites it only through those
  lines.

## 1. Scope

### What ships

1. **The field.** `treatment_probabilities: Any = None` on `TrialWithExternalData`, placed after
   X124's three refuse-only fields (study.py:966 plus X124's lines). Its annotation and default
   match `PointTreatment` (study.py:637). A non-`None` value raises
   `CapabilityError.from_refusal(TRIAL_KNOWN_MECHANISM_REFUSAL)` from the refuse-only check at
   the top of `__post_init__`, before `tuple(self.adjustment)` and any data is read:

   ```python
   TRIAL_KNOWN_MECHANISM_REFUSAL = Refusal(
       RefusalReason.IMPLEMENTATION_GAP,
       "Adaptive TMLE for a trial with external data estimates the pooled treatment mechanism "
       "P(A = 1 | W) and the trial-membership mechanism P(S = 1 | W, A) over trial and "
       "external rows (doi:10.1515/jci-2024-0025, read as arXiv:2405.07186v2, Algorithm 1), "
       "and the trial's randomization probability P(A = 1 | W, S = 1) fixes neither. When that "
       "probability is known, a smaller influence function exists for the working-model "
       "parameter if the external rows are biased, and no estimator that attains it is derived "
       "here (docs/technical-reference/adaptive-tmle.md, Influence functions).",
       alternative=(
           "Fit the trial rows alone with PointTreatment(treatment_probabilities=...), which "
           "divides by the known probability."
       ),
       roadmap="F40",
   )
   ```

   `implementation_gap` with F40 follows X124's three siblings and `TRIAL_BINARY_TREATMENT_REFUSAL`.

2. **One more row in X124's F40 table** (`docs/roadmap.md:2678-2682`; kind `efficiency`, which
   exists at roadmap.md:197):

   | kept claim | kind | missing argument |
   | --- | --- | --- |
   | adaptive TMLE that uses the trial's known randomization probability | efficiency | an estimator of the working-model parameter that attains the smaller influence function of the model that knows `P(A = 1 \| W, S = 1)`. `D_w` is not orthogonal to that model's scores when the external rows' bias is nonzero, and no projection or estimator is derived here |

   The same claim, with kind `efficiency`, goes into the investigation summary row
   (roadmap.md:220).

3. **Docs** (section 7).

### Refused

`TrialWithExternalData(treatment_probabilities=...)` with any non-`None` value: a mapping, pairs,
a scalar or an array. The check is `is not None`, so no form reaches validation.

### Out of scope

- `mechanism_law=` and `treatment_adjustment=`. They mean nothing without the field, and stay
  `TypeError` with `intermediate=` and `treatment_missingness=` in the residual test.
- X124's three fields and their texts, which are owned by X124 PR B.
- Any change to the estimator.

## 2. Theory (why refuse)

**Estimand and estimator.** `Ψ = E_W[τ_1(W)]` (or `Ψ_2`), identified by A1 and A2
(adaptive-tmle.md:49-50). A-TMLE estimates the working-model projection `Ψ_w` with pooled
nuisances `g(W) = P(A = 1 | W)`, `θ`, `Q̃`, `Π(W, a) = P(S = 1 | W, A = a)` and `π(W)`
(atmle.py:770-801, 1641-1656; Algorithm 1 and Lemma 8 per X90-sources.md:74-76, 288-289).

**A known trial propensity is not a nuisance of the estimator.** `e(W) = P(A = 1 | W, S = 1)` is
tied to the nuisances by `gΠ(·, 1) = πe` and `(1 − g)Π(·, 0) = π(1 − e)`. It restricts the model
but makes none of `g`, `Π` or `π` known, so it removes no remainder product
(adaptive-tmle.md:291-294). The existing deliberate mutation
`test_a_trial_treatment_mechanism_in_the_clever_covariate_leaves_a_first_order_remainder`
(`test_atmle_exact.py:538-555`) shows directly that putting `g(a | S = 1, W)` in place of the
pooled `g` leaves a first-order remainder (slope 0.85-1.15).

**What knowing it could buy.**

- **For `Ψ` itself, nothing.** Lemma 1 gives the same efficient influence function in a model that
  restricts at most `g(A | S, W)` (X90-sources.md:44). The review's exact check confirms it is
  orthogonal to `T_e = {S(A − e)h(W)}`.
- **For `Ψ_w`, possibly something.** `D_w` is the canonical gradient when randomization is
  unknown. When `e` is known it stays a gradient but is not the efficient one, because its `(S −
  Π)C` term has a nonzero projection on `T_e` when the external rows' bias is nonzero. The
  review's exact check gives −0.019 and −0.024 at bias 0.15, and 0 at bias 0. That projection is
  `πe(1−e)[(1−Π(W,1))τ_S(W,1)/g + (1−Π(W,0))τ_S(W,0)/(1−g)]`. Any gain therefore vanishes in the
  case where pooling helps most (no bias). Attaining it needs a new estimator and, for the selected
  working model, Theorem 1's data-adaptive selection argument re-derived in a smaller model. That
  is the kind of step `guide/science.md` "Natural extensions" bars.
- **A plug-in reparameterization** (`Π` from `π`, `g`, `e`) is just another nuisance estimator,
  with the same `Var(D_w)` limit and no shown gain. It is not offered.

**TR-U2's premise.** For the trial-alone ATE, a known probability does not narrow the interval:
the bound is the same (point-treatment-tmle.md:1299-1300). It gives an interval that is not
conservative, for any limit of the outcome regression, provided that regression is cross-fitted
or a fixed parametric model (1272). With a wrong outcome model, an ML treatment model in a correct
parametric family gives a smaller true variance, and the reported SE is then conservative (1273).

**Linear-remainder verdict.** The shipped A-TMLE fits no regression on an estimated index, and its
remainder is a sum of products (adaptive-tmle.md:291-296). It is outside the family, and this part
changes no estimator.

## 3. Code

On X124 PR B's branch:

| file | change |
| --- | --- |
| `src/cleverly/study.py` | `TRIAL_KNOWN_MECHANISM_REFUSAL` beside X124's three constants. The field after `strata`. One ordered module table, `_TRIAL_REFUSE_ONLY_FIELDS: tuple[tuple[str, Any, Refusal], ...]` = `(("weights", None, TRIAL_WEIGHTS_REFUSAL), ("cluster", None, TRIAL_CLUSTER_REFUSAL), ("strata", (), TRIAL_STRATA_REFUSAL), ("treatment_probabilities", None, TRIAL_KNOWN_MECHANISM_REFUSAL))`. The first statement of `__post_init__` raises the first entry whose value differs from its default, so a call with several such fields always gets the same order. `strata` is compared after `tuple(...)` so that `[]` counts as the default. Docstring `Parameters`: `treatment_probabilities : None`, plus the sentence in section 7; `Raises` names the refuse-only fields |

Ask the X124 thread to introduce the table in PR B. If PR B merges with three inline checks, this
part replaces them with the table, a result-neutral refactor that W-f1 covers.

## 4. Tests

In `tests/unit/test_atmle_refusals.py`, extending X124's conversion of the parametrized test
(today 106-113):

| id | witness | what fails it |
| --- | --- | --- |
| W-f1 | parametrized over `_TRIAL_REFUSE_ONLY_FIELDS`, with the `no_engine` spy (57-63): each field with a non-default value raises `CapabilityError` with the entry's `reason`, `roadmap` and alternative. For `treatment_probabilities`, also the mapping, pairs, scalar `0.5` and array forms, and the alternative naming `PointTreatment(treatment_probabilities=...)`. The spy shows zero calls | a form that slips through; a wrong code |
| W-f2 | order: `treatment_probabilities` beside an empty `adjustment` raises the refusal, not the `DataError`. `weights=` together with `treatment_probabilities=` raises the weights refusal (table order) | a check order that hides a reason or depends on merge order |
| W-f3 | `TrialWithExternalData(...)` and `TrialWithExternalData(..., treatment_probabilities=None)` compare equal, `dataclasses.replace` round-trips, and both fit to identical estimates in the same test | the field leaking into `prepare` |
| W-f4 | no new test: `test_refusal_codes.py:553` (`test_every_roadmap_id_is_a_literal_with_a_heading`) and `:617` (`test_every_module_level_gap_record_names_a_roadmap_id`) pick up the new constant | — |
| residual | `intermediate=`, `treatment_missingness=`, `mechanism_law=` still raise `TypeError` | — |

No term vanishes at the truth: this part adds a guard. W-f2 is the control for its position.

## 5. Studies

None. A refusal makes no inference claim. The adaptive-TMLE studies cover an unchanged path.

## 6. Plots and assessment

Unchanged. The refusal fires at construction, so no result reaches any plot or any refutation,
validation or sensitivity operation. No `KINDS` entry, no plot-matrix entry and no exemption is
needed.

## 7. Docs

- `TrialWithExternalData` docstring: "`treatment_probabilities : None` Refused for any other value.
  Adaptive TMLE estimates the pooled treatment and trial-membership mechanisms, which a known
  trial probability does not fix. To use the probability, fit the trial rows alone with
  `PointTreatment(treatment_probabilities=...)`."
- `docs/technical-reference/adaptive-tmle.md`:
  - Refusals table (330-341): split row 340 with X124 into refuse-only fields (`weights=`,
    `cluster=`, `strata=`, `treatment_probabilities=`, each `implementation_gap`, F40, with its
    reason) and "not accepted by the design" (`intermediate=`, `treatment_missingness=`).
  - After 273, one sentence: a known trial probability restricts the model but fixes none of `g`,
    `Π`, `π` (mutation test `test_atmle_exact.py:538-555`).
  - Qualify 271-273's "not orthogonal" with "when the external rows' bias is nonzero".
- `docs/technical-reference/scope-and-refusals.md:312`: the same split, with class and code.
- `docs/roadmap.md`: the F40 table row and the summary row 220 (section 1).
- `docs/user-guide/trial-with-external-data.md`:
  - "Compare with the trial alone" (116-138): two plain sentences. The pooled fit estimates the
    chance of treatment from all rows, so it does not take the trial's known chance. When that
    chance is known, the trial-alone fit can use it with
    `PointTreatment(treatment_probabilities=...)`, and its interval then needs no model of who got
    treated, as long as the outcome model is cross-fitted or a fixed formula. It is not narrower.
    Link point-treatment-tmle.md "Known treatment mechanism".
  - "What the method refuses" (155-163): one clause for the known probability, with the
    scope-and-refusals link.
- Found along the way, confirmed by the review: the overlap upper panel plots the pooled `g` at
  trial rows (`plotting/_overlap_time.py:616-648`, `atmle.py:2605`, `:1642`), while
  trial-with-external-data.md:102-106 calls it each trial patient's chance of treatment. Passed to
  X124 as a misstatement.
- Documentation procedure: `python -m tests.prose`, judge, `--update`, `accepted:` reasons;
  `nox -s docs`.

## 8. Order of work

1. Wait for X124 PR B to open. Branch from it.
2. Add the constant, the field and the table entry (or the table), W-f1 to W-f3, and the docs.
3. Merge after PR B. If PR B changes, rebase.

## 9. Open questions

1. **Research read of the paper for a known-`p_A` estimator of `Ψ_w`?** *Recommendation:
   optional and non-blocking.* The text no longer depends on the paper's silence. If a variant
   exists, open an F40 part.
2. **The table, in X124 PR B or here?** *Recommendation: in PR B,* so the refuse-only fields have
   one order from the start. This part adds one entry.
3. **Code.** *Recommendation: `implementation_gap`, F40,* as the siblings use.
