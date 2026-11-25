# X123 part (b) plan review (plan-b.md rev 1)

**Verdict: amend then implement.** Blockers 0, majors 0, minors 9, nits 3.

Reviewed at cleverly-tmle `d30703e` (branch `claude/project-thread-4gwls4`, HEAD `d30703e68f`),
read-only. Scratch probe: `/tmp/claude-0/x123/scratch-b/probe1.py`, which this review cites.

The plan is sound. It binds the existing `DoseResponseTMLE.fit` to the study's `CausalData`, and
the probe confirms the route equivalence the evidence rests on. Theory, identification, the
linear-remainder verdict and the "no study" claim hold. The two engine fixes are right on the
merits. The findings below are small gaps in tests, docs and refusal coverage, each cheap to fix
in the row.

## Verified plan claims

| claim | where checked | result |
| --- | --- | --- |
| `_refuse_unsupported` :673-720; order: kind, distinct doses, cluster, known mechanism, second mechanisms, atoms | `estimators/dose_response.py:673-720` | true |
| observed-range check in `_fit_prepared` :1036-1042 | same file :1035-1042 | true |
| `dose_response_support` :747, `_pair_support` :856, `_experimental_notes` :872, `DoseResponseTMLE` :886 | same file | true |
| `DOSE_RESPONSE_MEASURED` and `BAND_MEASURED`; band supported only at >= 10,000 draws | :729-744, :810-835 | true |
| dose engine never reads `treatment_support` | `grep -rn treatment_support src/cleverly` hits only `study.py`, `causal_data.py`, `policy.py`, `assessment.py:3504`, `validation/_band_placebo.py`, `validation/refute.py` | true. Note: the continuous-dose MSM path does not read it either (finding 7) |
| `treatment_support` doc: "A policy fit refuses ... an observed dose outside it and a policy that assigns a dose outside it" | `causal_data.py:389-392` | true |
| `declared_support_bounds(data)` returns per-row `(lower, upper)` | `interventions/policy.py:5834-5854` | true |
| density reads `data.mechanism_covariates` | `_nuisance.py:2478-2497` | true |
| restricted mechanism reaches the dose fit and the pair still reads `supported` (the defect of item 6) | probe1: `restricted names: ('W1',) (400, 1)`; pair `a=2.5` reads `supported` with the 1-column density | **confirmed** |
| `fit(frame)` and `fit(study.data)` bit-identical (probe 2) | probe1: every pair `True True True` for psi, SE, band limits | **confirmed** (n = 400, binary, three pairs) |
| kernels are compact on [-1, 1], so "a pair's kernel" is `[max(a0-h, lo), min(a0+h, hi)]` | `dose_response.py:62-108` | true; the item-7 check is well defined |
| `TMLEMethod` defaults equal the engine's except `n_folds` (10 vs 5) | `methods.py:597-603, 750-842`; engine `__init__` :927-945 | true: `learner_folds` 5, `n_multiplier` = `DEFAULT_N_REPLICATES`, `alpha` 0.05, `fluctuation` logistic, `q_bounds` None, `density_bins` None |
| `ATMLE_FIELDS` read-set pattern, field loop | `methods.py:2023-2037, 2201-2213` | true |
| `_differs_from_default` :1066 | `methods.py:1066` | true |
| `identify` dispatch order; `_continuous_dose_refusal` and `_CONTINUOUS_DOSE_ALTERNATIVE` :4175-4259; continuous axis rule :5005 | `study.py:4801-4825, 4176-4259, 5005-5006` | true |
| `_estimate_point` stamps `identified_effect`, `provenance.protocol_fingerprint`, `method`, `parameter_keys` | `study.py:6862-6887` | true |
| `_point_identification` prints the restriction when `treatment_adjustment` is a proper subset | `study.py:4119-4123` | true |
| `assess_score`, `targeting_curve` refuse every non-`ConditionalContrast` estimand | `study.py:5713-5719, 5888-5894` | true |
| point-route `sdr`, `ipsi`, `gcomp`, `ipw`, `parametric_gformula` records are generic point refusals | `study.py:6326-6327, 6375-6376, 6397-6398` | true, so reuse is safe |
| `_variant_roadmap` keeps a continuous dose in F5 | `study.py:4290-4297` | true |
| plotting and assessment key on the result class and `assessment_family`, not on `identified_effect` | `plotting/_overlap.py:492-505`, `_curves.py:398-405`; `assessment.py:350, 5661-5666, 5741-5769, 6522, 2024` | true. `identified_effect` is read only by refutation and sensitivity code, which the dose family refuses before it runs |
| `serialize._check_result` accepts `DoseResponseResult` | `estimators/serialize.py:53-70` | true |
| ordinary TMLE keeps `influence_curve` under estimated weights; DR-TMLE, IPW, SNMM etc. take `estimated_weight_plugin` | `data/weighting.py:119-131`; `_inference_status.py:629-650` | true (Q5) |
| study runner fits from a frame with no `treatment_adjustment`, `treatment_support` or `run_id`, `n_folds: 5` | `tests/studies/dose_response.py:353-400` | true |
| sources: Bibaut & van der Laan (2017) Section 1.3; Zheng & van der Laan (2011) Theorems 1 and 2 | `technical-reference/index.md:57`, `dose-response.md:76, 102-131` | the locators match what the reviewed technical reference cites. The plan restates those conditions and adds no new citation. This review did not reread the papers |
| `CONDITION_WORDS` matches by `startswith`, in order; `"positivity: "` does not prefix `"positivity over ..."` | `_summary/_setup.py:484-489`; `vocabulary.py:2586-2800` | true; the new entry needs no special placement |
| plotting-matrix family, sweep kind anchors | `test_plotting_result_matrix.py:795-806`; `_capability_sweep_support.py:1286, 2884-2885` | true |

## Theory (check 2)

- **Estimand, identification, influence curve and remainder.** These are unchanged and match
  `dose-response.md:85-127`. The plan's assumptions 1-7 and `dr_condition` restate that page.
  No finding.
- **Linear-remainder verdict.** No regression or mechanism is fitted on an estimated index. The
  fluctuation is one-dimensional along `w/ĝ`, and the density is a pooled hazard on bins of A
  with W. The remainder is the product at `dose-response.md:110-117`. The pattern in
  `guide/linear-remainder-audit.md` (a reduced fit on `g_n` or `Qbar_n`) is absent, so the
  verdict passes. No finding.
- **Item 6 (restricted mechanism).** The argument is correct. θ_h depends on P only through
  (P_W, Q̄). D has no component in the g-score space, so D lies in the tangent space of the
  g-restricted model and is its canonical gradient. Under the restriction the remainder keeps
  its product form. When the restriction fails, the remainder is first order in the
  outcome-regression error, which `RESTRICTION_TEMPLATE` (`data/treatment_covariates.py`)
  already prints and the plan's `model_restrictions` carries. Ordinary TMLE needed its own
  registered rows for the same option (T54, `_support_rows.py:3958-3985`). A dose curve with a
  restricted density is therefore unmeasured, and `experimental` is the right label.
- **Item 7 (declared support).** The argument is correct. A declared `[l(W), u(W)]` asserts
  g0 = 0 outside it. If a pair's kernel reaches past it on some rows, Q̄(a, W) at those doses is
  not identified for those rows, and θ_h is not identified. Today the fitted density ignores the
  declaration and returns an estimate of an unidentified quantity. That is a silent wrong answer,
  so a refusal is required (CLAUDE.md, "Refuse unsupported but well-posed compositions
  explicitly").

**Judgment on the two engine fixes.** Ship both in this part. Neither moves a registered study,
because the runner sets neither field. Item 6 changes only the label of an unmeasured
configuration. Item 7 replaces a silent unidentified estimate with a refusal. Two amendments
follow, in findings 6 and 7.

## Findings

1. **minor: the label witnesses can be vacuous at the fast-tier size.** At n = 400 with three
   pairs at h = 0.8, one pair falls below the Kish floor of 50 and the band reads
   `experimental` before any setting changes. probe1 shows `r1` pairs `experimental, supported,
   experimental`, and `r3.band.support.label` is `experimental`. The `n_multiplier=2_000` witness
   ("must flip the band from supported to experimental") and "Labels unchanged" then need either
   `support_floor=0` or a declaration whose pairs clear the floor. Remediation: set
   `support_floor=0.0` in the label tests, and first assert that the baseline band reads
   `supported`, so the flip is observed.
2. **minor: the `learner_folds` forwarding witness needs a Super Learner.** With a bare learner,
   `learner_folds` changes nothing, so "(ii) differs from the default fit" cannot hold.
   Remediation: run the `learner_folds` row with a small `SuperLearner`, or witness it through
   `planned_fits` candidate counts.
3. **minor: the planned-fits preview is not registered with the gate that enforces it.**
   `tests/unit/test_planned_fits_refit.py:281-296` checks that every engine in
   `_planned_fits_support.engine_classes()` (`tests/unit/_planned_fits_support.py:471-480`) has a
   `_planned_fits` with `fit`'s exact parameters (`_priced`, :258-275). The plan's
   `DoseResponseTMLE._planned_fits(data)` would fail `_priced`, because `fit` also takes
   `outcome, treatment, covariates, weights, id, strata`. As planned, the gate never sees the new
   engine. Remediation: mirror `fit`'s signature, then add `DoseResponseTMLE` to
   `engine_classes()` and to `DISPATCHED`.
4. **minor: the refusal text that lists continuous-dose targets goes stale, and one doc page
   is missing.** The fallback at `study.py:4256-4259` says "a continuous-dose design supports
   modified treatment policies and MSM projections". `docs/user-guide/data-design.md:250` says
   "Set `treatment_kind="continuous"` when the target is a modified treatment policy." Both omit
   the curve once it ships, and Section 7 lists neither. Remediation: add `DoseResponseCurve` to
   the fallback text, and to the alternatives of the `ipsi`, `rr_tilt` and fallback branches
   where a curve is the natural redirect. Add `data-design.md` "Continuous treatment" to
   Section 7.
5. **minor: the notebook plan conflicts with the examples rules.** Section 7 has the refute cell
   "say the refutation and bound rows report their refusals". `guide/science.md` ("Examples and
   tutorials") says notebooks show working workflows, not refusals. The main path is already near
   or over the 2,000-word limit (`guide/decisions.md`, 2026-11-25). A crude count of markdown
   words before "Go deeper" gives 2,138: `python - <<EOF ... re.findall(r"\S+") ... EOF`, output
   `total md words 2483 before Go deeper 2138`. The protocol and study steps add more.
   Remediation: replace the "not wired" paragraph (notebook line 703) with one sentence that links
   the technical reference's refusal list, and trim elsewhere to stay within the budget.
6. **minor: item 7 should also refuse an observed dose outside the declared support.** A policy
   fit refuses data that contradict the declaration (`causal_data.py:389-391`). As planned, the
   dose route checks only the kernels, so it accepts a declaration its own data falsify.
   Remediation: in `dose_response_preflight`, refuse first any row whose observed dose lies outside
   `declared_support_bounds`, with the policy route's wording (`invalid_declaration`), then run the
   kernel check. Add a test for each.
7. **minor (outside this part, record it): the continuous-dose `MSMProjection` ignores
   `treatment_support` too.** The same grep shows no MSM or `TMLE` reader of the field. An MSM
   evaluates Q̄ at its grid doses on every row, so the positivity-by-declaration defect of item 7
   applies to it unchanged. Remediation: either add the same grid-dose check to the
   continuous-MSM preflight in this PR (cheap, same helper), or log it in `progress.md` and the
   tracker for X123 or X124. Do not leave it unrecorded.
8. **minor: band options are misclassified.** `inference.band_reference` and `band_scale` fall
   into the group-wide "does not apply. Remove it." `band_reference="t"` is a well-posed band the
   curve could build (`simultaneous_bands(..., band_reference=)`, `inference/multiplier.py:735-745`).
   It is an implementation gap, not an inapplicable field. `multiplier_kind` is likewise a
   one-argument forward. Remediation: classify `band_reference` with `multiplier_kind` as
   `implementation_gap`. Better, forward both to `simultaneous_bands` and add a reason to
   `dose_response_support` so any band other than Mammen with the normal reference reads
   `experimental`, as science.md's "be generous with standard steps" suggests. Leave
   `band_scale` as does-not-apply, and say in its text that the band is on the identity scale.
9. **minor: `PointTreatment(randomized=True)` with an empty adjustment set is not addressed.**
   The study adds the zero column `RANDOMIZED_INTERCEPT` (`study.py:743-751`), so the route fits a
   marginal density and the condition words switch to the randomized variant
   (`_summary/_setup.py:494-530`). The direct engine has no frame equivalent, so route
   equivalence cannot witness this case. Remediation: add one test in which a randomized
   continuous-dose study fits, reads the randomized condition words, and carries its label. Or
   refuse it explicitly if the zero-column density misbehaves.

**Nits.**

- (a) The restriction flag on the label compares data-level names, and the record compares
  design-level names. When a constant column is dropped they can disagree. `_point_identification`
  has the same behaviour, so match it or note it.
- (b) Assumption 4's plain words could say "inside the declared range" once, not twice.
- (c) The monkeypatch control in "Restricted mechanism" adds nothing beyond the both-sides test.
  An equal-set `treatment_adjustment` (reads `supported`) and an empty tuple (reads
  `experimental`) are better witnesses of the proper-subset rule.

## Per check

1. Code claims: every file:line cited and opened. All hold (table). No finding.
2. Theory: no finding. Items 6 and 7 are argued correctly.
3. Sources: the locators match the reviewed technical reference. No new citation. No finding.
4. Scope: standard steps only. Every unsupported composition is refused by name. Findings 6 and 8
   refine the refusals. No study-time tradeoff.
5. Tests: the vanishing branches (restriction reason, support cut, forwarded fields) have
   both-sides witnesses. Findings 1-3 fix witnesses that could not fire.
6. Studies: the "none" claim holds. The route is the same `fit` on an equal `CausalData` (probe1
   confirms). Labels come from the unchanged `dose_response_support`, the runner path does not
   move, and the new configurations read `experimental`.
7. Plots and assessment: every operation and plot is answered. The sweep kind
   `dose_response_study` and the matrix family are named. The sensitivity list matches
   `_dose_response_sensitivity_rows` (`assessment.py:5741-5769`). No finding beyond finding 3.
8. Docs: findings 4 and 5.
9. Open questions: below.

## Open questions

- **Q1. Wrapper.** Agree: `DoseResponseCurve(curve)`. It keeps `DoseResponse` an engine
  declaration and leaves room for X95's contrast.
- **Q2. Roadmap id.** Agree: one new X95 part for the study-route gaps (other designs, repeats,
  split plans, stratified folds, bootstrap, screening, plus `band_reference` and `multiplier_kind`
  if not forwarded, per finding 8). Add the part in the same PR so every refusal that names X95
  resolves to live text.
- **Q3. Fold default.** Agree: keep `TMLEMethod`'s 10. The label does not read the fold count,
  and CV-TMLE theory holds for any fixed V. Docs must not imply the route default is the study's
  5. Equivalence tests pass `n_folds` explicitly.
- **Q4. Engine changes for direct users.** Agree: ship both here, with findings 6 and 7.
- **Q5. `weights_estimated=True`.** Agree: no status change. Ordinary TMLE's interval conditions
  on the weights (`data/weighting.py:119-123`), and the dose curve's influence curve is the same
  kind of efficient influence function under P_w. A weighted curve already reads
  `experimental`. One sentence in the technical reference is enough.
- **Q6. `summary()`.** Agree: add it. P2 asks that the result be tied to the study description.
  Borrow label facts from `dose-response.md` by link, and keep the result outside `CausalResult`.
