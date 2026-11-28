# Fix-18 default-change plan: a dose second-order candidate in the classifier ratio route's default

Rev 1, 2026-11-28. Eric's decision (thread, 2026-11-28 23:07Z): take the targeted second-order
candidate forward as the default, with the n = 2,000 remainder check rewritten as a rate check
declared before the registered study runs. Evidence so far: `plan.md` Stage 4 reading,
`stage4-feasibility-review.md`. Code base: cleverly-tmle main.

## The change

**What.** When the classifier ratio route resolves its classifier from `treatment_learner=None`
(a `SuperLearner` whose `library` is `None`), the ensemble it fits for a continuous or vector
dose holds the default library plus one candidate, `dose_second_order`: a logistic regression,
standardized, ridge `C = 100`, on

- each dose component a_j and a_j²; for d > 1, the pairwise products a_j a_k;
- every other column of the stacked design (atom indicators, step columns, history) as h;
- a_j · h and a_j² · h for every such column.

For a dose whose conditional law is a location-scale family, the stacked label's log odds under
an affine policy have this form (linear in the dose for a shift, quadratic for a scale). Elsewhere
it is one more candidate that the Super Learner weights by cross-validated log loss. The number
of columns grows as O(d · p), not O(p²).

**Where.** One hook in `cleverly.learners.density_ratio.classifier_ratio` (and its planner
`plan_classifier_ratio`), the only place that knows the dose width d and the column layout
`[dose (d), atoms (K), steps (S), history]`. A new `ratio_library(base, dose_columns)` in
`cleverly.learners.library` returns `base + [("dose_second_order", DoseSecondOrder(d))]`; the
hook applies it when, and only when, the learner is a `SuperLearner` with `library=None`. An
explicit library, a bare classifier, or any user learner is used exactly as given.

- Covered: the point-treatment continuous and vector routes (`interventions/policy.py`
  `evaluate_by_classifier`, `_evaluate_vector`), the longitudinal continuous and mixed nodes
  (`longitudinal/sequential.py` `_classifier_numerator`, `_classifier_numerators`,
  `_mixed_node_ratios`), and SDR through the same calls.
- Not covered: the discrete-treatment `ratio="classifier"` path (`estimators/_nuisance.py:2796`),
  whose learner is also the propensity and whose dose is categorical, so a² carries nothing. The
  categorical-node mechanism, tilt and atom classifiers keep the plain default.
- Including the point-treatment route is the principled scope: the same stacked classification
  and the same location-scale argument apply, and a user would otherwise get different defaults
  for one estimand on two routes. Its gated cells regenerate (below).

**The candidate class** (`DoseSecondOrder`, `cleverly.learners.density_ratio` or a sibling
module, joined to the learners area of `tests/docs_map.py`): an sklearn classifier with
`dose_columns`, `C`; `fit(X, y, sample_weight)`, `predict_proba`. `policy_steps` is left unset, so
it reads the step columns (they enter as h). Seeds: none needed (deterministic solver). Fold
grouping by unit is the Super Learner's, unchanged.

**Planned fits.** `plan_classifier_ratio` counts the extra candidate. `tests/unit/test_planned_fits*`
pin candidate names for continuous-dose plans through `_planned_fits_support.py:176`; those
expectations gain `dose_second_order`. This is a shared-test edit, pre-approved, and the
implementation review must confirm it only adds the new candidate's fits.

## Unit witnesses (fast tier)

1. **Nonzero witness on a scale policy** (CLAUDE.md rule): on a seeded n = 4,000 draw of the
   `longitudinal-mtp` continuous law with correct outcome learners, the default route's
   `scale at 2` influence-curve variance with the hook exceeds the variance without it by at
   least 10% (Stage 4 draw 16: 1.04 vs 0.81 of var(D0)), and the Super Learner gives
   `dose_second_order` positive weight. A mutation control replaces the candidate's basis with
   main terms only and must fail the 10% rule.
2. **`up` tolerance:** on the same draw, `up`'s SE changes by less than 5%.
3. **Scope:** an explicit `SuperLearner(library=[...])`, a bare classifier, and the discrete
   `ratio="classifier"` path receive no extra candidate (fit-plan names show none).
4. **Design contract:** `test_classifier_policy_steps.py`'s `[dose, atoms, steps, H]` contract
   still holds; `DoseSecondOrder` on d = 2 builds a_1 a_2 and the per-component terms, checked on
   a 3-row array.

## The registered study

One study, `mtp-density-tails`, regenerates; a second law joins it as new cells. Margins are
declared here before any run; an Opus design review checks them first.

**A. Regenerated cells** (same laws, seeds, draws and margins as registered): the point-treatment
`G_classifier__*` and `T_classifier__*` gated cells and `S_classifier__reported`; the
`*_classifier_dr` reported cells; the longitudinal `LTMLE` and `SDR` default-route cells (gated
`ate_regimen[up vs natural]`, the six reported estimands, `control_LTMLE`). The module's own
`default_stack()` (`mtp_density_tails_fits.py:288`) is a local copy of the default and is changed
to resolve through the shipped default, so the study fits what users get. The pilot-only
`classifier_*` readings are rerun at n = 2,000 only. Cost from the pilot timings: about 46 to 54 s
per point fit (3 × 3,200 + 3 × 400 draws), 114 s per LTMLE and 200 s per SDR fit (3,200 each),
so about 470 CPU-h before the candidate's own cost (+5 to 10%). It runs on the local queue (16
cores, about 30 h).

Expected: the gated point cells and the gated `up` contrasts stay in band (a location-shift
law's ratio is already spanned); the reported `scale at 2` rows move from SE ratio 0.955 to 0.972
toward 1.0 (Stage 4 4c read 1.023). Every gated cell must still pass; a regression in any gated
cell stops the row.

**B. The second law, `H` (new cells).** Two nodes like the continuous law, with a dose the
location-scale argument does not match:

- W1 ~ Bernoulli(1/2), W2 ~ N(0, 1), W3 ~ Uniform(0, 1) (wider history).
- A1 | W and A2 | W, A1, L2: a two-component normal mixture truncated to [0, 6], with mixing weight
  expit(0.5 W1 - 0.8 W3), means nonlinear in the history (for example 2.0 + 0.8 sin(W2) + 0.5 A1
  and 3.5 + 0.3 W2² ...) and standard deviations exp(-0.2 + 0.3 W3) and 0.6, so the dose is
  skewed, bimodal and heteroscedastic. L2 and Y as in the continuous law, with W2, W3 terms.
- Plans: natural, `up` (shift 0.5, capped) and `scale` (factor 1.25, capped) at node 2.
- Truth and EIF in closed form up to one-dimensional Gauss-Legendre quadrature over each
  continuous node (the mixture density is known), checked by doubling the order (agreement below
  1e-10) and by a 10⁷-draw Monte Carlo of the g-formula. The exact ratio gives an oracle
  classifier as `OracleLogOdds` does now.

Arms on law H, LTMLE, R = 400 each, own seed root: (H1) correct outcome regressions with the
current default stack (mutation control: must fail); (H2) correct outcomes with the new default;
(H3) correct outcomes with the oracle classifier; (H4) the registered-style learners
(`QuasiBinomialGLM`, `LinearRegression`) with the new default; (H5) the same learners with the
oracle. Each at n = 2,000 and 8,000. Each draw records what `stage4/run4.py` records, for `up` and
`scale`, plus the efficiency n·V/var(D0).

**Declared readings for law H and the regenerated longitudinal scale rows** (the rate check
answering Eric's decision and the feasibility review). For the new default X against its oracle O
at the same n and outcome set:

1. *At n = 8,000:* Var(R_n)/V ≤ O's + 0.02 and abs(mean R_n)/SD ≤ 0.10 (the Stage 4 check 1).
2. *Rate:* the remainder share at 2,000 divided by the share at 8,000 is at least 2 (Stage 4:
   the candidate 3.77, today's default 1.57).
3. *At n = 2,000:* the net remainder contribution (Var(R_n) + 2Cov(P_n D0, R_n))/V, paired with
   O by draw, exceeds O's by at most 0.05, and the lower end of its 99% bootstrap interval by at
   most 0.03 (a variance excess of 5% is a 2.5% SE excess, below what the SE ratio resolves at
   R = 400; the two-sided form fails only an excess the data show). The feasibility review's
   caveat applies: the registered-style arm read +0.032 (99% -0.024 to +0.086) in Stage 4, and
   this rule is stated before law H runs, not fitted to it.
4. *Curve and interval at both sizes:* the median curve / var(D0) within 0.05 of O's, and the SE
   ratio's 99% bootstrap interval holds 1.
5. *Efficiency, `up` and `scale`:* n·V/var(D0) within 0.10 of O's at 8,000 (the feasibility
   review's flag that `up` ran 13% above the bound in 4c).
6. *Mutation control:* H1 must fail at least one of 1 to 3 on `scale`; if it passes, law H cannot
   see the defect and is redesigned before any reading.
7. Coverage is reported with its 99% binomial interval.

Precision and pass probability go in the design review; every gated check is sized there.

Cost: law H fits are about 70 s (three plans) at 2,000 and 200 s at 8,000 with learned stacks,
seconds with the oracle; 5 arms × 400 × 2 sizes is about 70 CPU-h. It runs on two cloud runners
before the local regeneration, so a failure on law H stops the row before 470 local CPU-h.

## Order

1. Opus review of this plan; remediation.
2. Law H module (`tests/studies/`), truth and EIF tests, `DoseSecondOrder`, the hook, unit
   witnesses, on branch `claude/fix18-default`; implementation review.
3. Opus design review of the law-H study (precision, pass probability, controls).
4. Law H runs (cloud). Read against the declarations.
5. If law H passes: regenerate `mtp-density-tails` on the local queue; register; docs (the
   ratio-route default in `nuisance-learners.md`, `policies.md`, `longitudinal-plans.md`,
   `longitudinal-tmle.md`, `scope-and-refusals.md`, `mtp-density-tails.md`, the validation grid);
   open the cleverly-tmle PR once the Python studies pass, and merge on green CI.
6. If law H fails: write it up and return to Eric.

## Rules

No registered margin changes; the new checks above are additions declared before their runs.
The `scale` rows stay reported, not gated, in the regenerated study unless the regeneration and
law H both pass, in which case a follow-up proposal to gate them goes to Eric. Shared-test edits
(planned-fit names, the route guard) are listed in the PR body.
