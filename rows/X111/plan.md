# X111 plan, parts (a) and (b), rev 1

Row: X111 "User guide: designs and estimands" (`docs/roadmap.md:704`). Parts (a) and (b) only;
part (c), the tutorial links (UG-22), waits for these two and for X110.

Base: cleverly-tmle main `8394abfb0` (worktree `/home/user/wt-x111`, branch `claude/x111-a`). The
review (`rows/X111/reviews/ug-analysis.md`) ran at `d30703e`; every finding is re-checked below
at `8394abfb0`. Line numbers are at `8394abfb0`.

Probes ran with `PYTHONPATH=/home/user/wt-x111/src /home/user/cleverly-tmle/.venv/bin/python`,
explicit logistic or linear learners, each under 5 s. Scripts are in the session scratchpad and
are not cited as evidence beyond the results quoted here.

## 0. Sources read

| source | what it gives |
| --- | --- |
| `rows/X111/scope.md`, `rows/X111/reviews/ug-analysis.md` (G3 to G5) | the parts and findings |
| `CLAUDE.md`, `docs/development/writing-for-readers.md`, `docs/development/contributing.md` ("Write documentation") | reader rules R1 to R15, the tells, the borrowed-facts owners, the prose procedure, the reader-review trigger |
| `docs/user-guide/data-design.md` (316 lines), `docs/user-guide/estimands.md` (751 lines) | the two pages |
| `src/cleverly/study.py:526-940` (`PointTreatment`), `:2665-2860`, `:3240-3520` | design fields and the mean-level, MSM, dose and CDE estimands |
| `docs/technical-reference/point-treatment-tmle.md:557-586`, `:1075-1190`, `:2740-2800`, `:2909-2949` | strata under fold evaluation, treatment-mechanism covariates, policy classes and `Randomizer`, vector treatments |
| `docs/technical-reference/collaborative-tmle.md:1193-1245` | the per-arm C-TMLE with a missing treatment |
| `docs/technical-reference/inference.md:317`, `src/cleverly/data/weighting.py:205-220` | what `weights_estimated=True` changes |
| `docs/technical-reference/dose-response.md:179-326` | the study route, compositions, label table, assessment |
| `docs/technical-reference/conditional-effects.md:137-190` | CDE identification |
| `src/cleverly/methods.py:470-500`, `docs/user-guide/settings.md:1-60` | `ModelSpec.ratio` and the keyword/object equivalence |
| `tests/unit/test_documentation_runtime.py:120-330` | how page fences run: `PRELUDES`, `_FRAME`, `_STUDY`, the `Shrink` rewrite (`n=` of a `make_*` call to 200, `density_bins=` to 8), one namespace per page in fence order |

## 1. Scope

Ships: two docs-only PRs, one per part, on `docs/user-guide/data-design.md` (a) and
`docs/user-guide/estimands.md` (b). No code, no study, no technical-reference change except the
one optional row named in open question 1. Out of scope: the cluster-floor paragraph of
`data-design.md:46-50` (UG-01, X110), the copied coverage numbers on `estimands.md:200-460`
(review observation, not a finding), and every tutorial link (part c).

## 2. Findings, re-checked

Summary: of the eight findings, six still hold (UG-08, UG-09, UG-11, UG-17, UG-18, UG-19 for
the MSM half), one holds in part (UG-12), and one is resolved by #763 (UG-10, with the
dose-response half of UG-19). The stacked-label observation is resolved on both sides. No
finding needs a code change.

### Part (a): `data-design.md`

#### UG-08 Fold evaluation with strata: still holds

- Evidence: `data-design.md:61-63` says "Fold targeting and fold evaluation refuse them". The
  owner page says otherwise: `point-treatment-tmle.md:557-574` (the fold-evaluated stratified fit
  reports the arm means, their linear contrasts, the regime means and their contrasts, and the
  learned-rule value; supported for the arm means and the ATE with `repeats=1` and pointwise
  intervals; regime means, `repeats > 1` and the band experimental), and the refusal table at
  `:576-582` (fold targeting refuses; fold evaluation refuses other targets, a missing outcome,
  an intermediate and `id=`).
- Probe (n = 1,000, binary outcome, `strata=("V",)`, `CrossFitting(n_folds=5,
  fold_evaluation=True)`): `ATE()` returns `ate`, `ate[V='hi']`, `ate[V='lo']`, each `supported`
  with an interval; `CounterfactualMean()` gives six `supported` arm means;
  `result.simultaneous` is `SimultaneousBands(..., experimental)`. `ATT()` refuses with the
  message that lists the admitted targets. `targeting_scheme="fold"` refuses: "baseline strata
  are not combined with targeting_scheme='fold' ... X61".
- Edit, in the `strata` bullet of "Point treatment" (`:58-63`). Keep the first two sentences and
  the "Arm, regime, ..." sentence. Replace the last sentence and its link with a second paragraph
  inside the bullet (four sentences):

  > Scoring each fold on its own rows (`CrossFitting(fold_evaluation=True)`) also fits strata,
  > for the mean under each treatment option and their differences, the means under fixed plans,
  > and a learned rule's value, on complete data without `cluster=`. A
  > [simulation study](../technical-reference/method-evidence/fold-evaluated-strata.md) checks the
  > option means and the average effect with one split, so those read `supported`; the means under
  > plans and the band that covers every estimate at once read `experimental`. Running the
  > correction step separately inside each fold (`targeting_scheme="fold"`) refuses strata.
  > [Point-treatment TMLE](../technical-reference/point-treatment-tmle.md), section "Weights,
  > strata, and clusters", lists every case and refusal.

- Borrowed facts and owners: the label (owner: the study page above and `_support_rows.py`); the
  refusals (owner: `point-treatment-tmle.md`, "Weights, strata, and clusters", refusal table).
  Both linked in the same paragraph, so `unlinked-claim` passes.

#### UG-09 `cv_evaluation=True` on a reader page: still holds

- Evidence: `data-design.md:52` "(`cv_evaluation=True`)". `estimands.md` and `settings.md` use
  `CrossFitting(fold_evaluation=True)`; `methods-learners.md:534` gives the keyword in brackets.
- Edit: `:52` becomes "A fit that averages one estimate per cross-fitting fold
  (`CrossFitting(fold_evaluation=True)`) uses ...". Nothing else in the paragraph changes.

#### UG-17 `PointTreatment` fields missing from the page: still holds

- Evidence: `study.py:526-640` documents `weights_estimated`, `outcome_family`,
  `treatment_adjustment`, `continuous_treatment`, `treatment_support`, `dose_atoms`, and the
  in-sample per-arm C-TMLE route for `treatment_missingness` (`:571-576`). `grep` of
  `data-design.md` finds none of the first six; `:201-202` names only TMLE and DR-TMLE for a
  missing treatment.
- Probes: a design with `treatment_adjustment=("W1",)`, `outcome_family="binomial"`,
  `weights="sampling_weight"`, `weights_estimated=True` builds on the docs `_FRAME`; a design with
  `treatment=["A", "dose"]`, `continuous_treatment=["dose"]` builds and its `design.support` is
  `"vector"`; on it `identify(ATE())` refuses ("a vector with a continuous component, and ATE is
  refused ... supports ModifiedTreatmentPolicy and ModifiedTreatmentPolicyEffect"), and a
  `ModifiedTreatmentPolicyEffect` of two `JointPolicy` plans fits. `CollaborativeTMLEMethod(
  strategy="oat")` with `treatment_missingness=` fits in sample and reports no interval (`.ci`
  raises the no-interval refusal); cross-fitted, it refuses ("A missing treatment is supported
  ... for point estimates, per-arm outcome-adaptive CTMLE fits").
- Edits, each a short paragraph (at most six sentences) and each rewriting only the bullet or
  paragraph it touches:

  1. `weights` and `weights_estimated`: rewrite the `weights` bullet (`:37-38`), which leans on
     library words ("nuisance losses, targeting, influence curves"), and add the second field:

     > `weights` names a column of sampling or survey weights. They set the population the answer
     > describes, and every model, the correction step and the standard error use them. If the
     > weights came from a model fitted to these same data, such as a nonresponse model, also pass
     > `weights_estimated=True`. That changes no estimate or standard error, because cleverly never
     > sees the weight model and treats the weights as fixed numbers. It makes the report say so,
     > and some fits then carry the `experimental` label
     > ([inference](../technical-reference/inference.md), status `estimated_weight_plugin`).

     Source: `weighting.py:205-210` ("It changes no number"); owner of the label fact:
     `inference.md:317`, the inference status table.

  2. `outcome_family`: one bullet after `strata`:

     > `outcome_family` is the outcome's type. The default `"auto"` reads an outcome with only the
     > values 0 and 1 as yes-or-no (`"binomial"`) and anything else as continuous (`"gaussian"`).
     > Declare it when the sample could mislead, such as a score that happens to take only 0 and 1
     > in a small pilot. A declared `"binomial"` refuses an outcome with any other value.

     Source: `src/cleverly/data/validate.py:462-496`.

  3. `treatment_adjustment`: a new subsection after the known-chances material, heading
     "### Let the treatment model read fewer columns":

     > When you know that the treatment was assigned from only some of the adjustment columns,
     > name them in `treatment_adjustment`. The treatment model then reads only those columns, and
     > the outcome model keeps every column of `adjustment`. The declaration is an assumption about
     > how treatment was assigned. The estimate stays on target if either model is right, but the
     > interval needs the assumption to hold and both models to be reasonably accurate. To leave
     > out a column that predicts who is treated and has no other path to the outcome, drop it
     > from `adjustment` instead, which removes it from both models.

     Then a fence (below) and one paragraph: "`summary(detail="full")` prints the assumption
     first under its assumptions. A design refuses it beside `treatment_probabilities=`, which
     already fixes the treatment model, and an incremental target refuses it
     ([scope and refusals](../technical-reference/scope-and-refusals.md), rows R-h1 to R-h6). A
     [simulation study](../technical-reference/method-evidence/option-treatment-adjustment.md)
     checks it; [point-treatment TMLE](../technical-reference/point-treatment-tmle.md), section
     "Treatment-mechanism covariates", states the conditions."

     Sources: `study.py:604-614`; `point-treatment-tmle.md:1075-1110`, `:1183-1190`;
     `scope-and-refusals.md:220-225`.

  4. A vector treatment: a new subsection after "Continuous treatment", heading
     "### Several treatment columns":

     > Pass a list to `treatment=` when the treatment has several parts, such as a coupon offered
     > or not and a discount amount. When every part takes a few values, cleverly treats each
     > combination as one option, so every question on [estimands](estimands.md) works with the
     > combinations as the options (up to 20). When a part is an amount, name it in
     > `continuous_treatment=`. Such a treatment has no fixed options: it answers policy questions
     > that set each part (`JointPolicy` inside `ModifiedTreatmentPolicy` or
     > `ModifiedTreatmentPolicyEffect`), and the questions about options, such as `ATE`, refuse
     > ([point-treatment TMLE](../technical-reference/point-treatment-tmle.md), section "Vector
     > treatments").

     Then a fence (below) and one sentence: "`treatment_support=` and `dose_atoms=` then take a
     mapping from the amount's column to its declaration, as in the next paragraph."

  5. `treatment_support` and `dose_atoms` for one dose: two sentences at the end of "Continuous
     treatment" (`:250-253` prose):

     > If you know the range the dose can take, declare it with
     > `treatment_support=Support(lower, upper)` (from `cleverly.interventions`); if many rows
     > share one dose, such as zero, list it in `dose_atoms=`. The section "Modified treatment
     > policies" of [estimands](estimands.md) says what each declaration changes.

  6. The C-TMLE route: append to `:201-202`:

     > In sample, collaborative TMLE with `strategy="oat"` (the per-arm design) gives point
     > estimates of the option means and their contrasts, with no interval
     > ([collaborative TMLE](../technical-reference/collaborative-tmle.md), section "Baseline strata
     > and missing data in the per-arm design").

     The paragraph is then four sentences. "Collaborative TMLE" needs a plain gloss on this page,
     since the page names it only at `:42`: write "collaborative TMLE (a variant that chooses the
     treatment model's inputs by how much they help the outcome estimate)". Check that gloss
     against `collaborative-tmle.md:3-35` during implementation.

- New fences for part (a). Both run under the `_FRAME` prelude and are ruff-formatted (checked
  with `ruff format --diff`, line length 100); both build only a design, so they add under a
  second to the page's runtime test:

  ```python
  restricted = CausalStudy(
      frame,
      design=PointTreatment(
          outcome="Y",
          treatment="A",
          adjustment=("W1", "W2", "W3"),
          treatment_adjustment=("W1",),
      ),
  )
  ```

  ```python
  bundle = CausalStudy(
      frame,
      design=PointTreatment(
          outcome="Y",
          treatment=["A", "dose"],
          adjustment=("W1", "W2"),
          continuous_treatment=["dose"],
      ),
  )
  ```

  `CausalStudy` and `PointTreatment` are imported by the page's first fence (`:21`), which the
  harness runs first in the same namespace. `data-design.md` already has a `PRELUDES` entry
  (`_FRAME`, `test_documentation_runtime.py:308`), so no registry change. A new document would
  need one; these are new fences on a registered page.

### Part (b): `estimands.md`

#### UG-10 Dose-response labels and the study route: resolved by #763, no edit

- Evidence: `estimands.md:668-734` was rewritten by #763 (`git log 9f83f5acf`). It fits through
  `study.identify(DoseResponseCurve(curve)).estimate(...)` (`:703`), says a continuous outcome
  needs `q_bounds=` (`:728`), links the label table (`dose-response.md#support-label`, which
  exists at `dose-response.md:267`) instead of copying it, and names `assess()`, `influence()` and
  `plotting.curve`. `dose-response.md:179-218` confirms the route and that it equals the direct
  fit bit for bit.
- Probe of the page's own fence: `to_frame()` has `lower`, `upper`, `band_lower`, `band_upper`,
  `low_support`, as the prose says; the pairs read `supported` except the two at dose 4.0
  (`experimental`, below the support floor); the band reads `experimental`; `diagnostics.influence()`
  returns an `InfluenceReport`; `cleverly.plotting.curve` exists.
- No edit. The tutorial link (`dose-response.ipynb`) is part (c).

#### UG-11 "about 25 times as long": still holds

- Evidence: `estimands.md:271-272`. No owner page states a timing (`grep` of
  `learned-rule-ep.md` and its study page; the canonical manifest
  `tests/canonical/learned_rule_ep/manifest.json` records no runtime).
- Probe (logistic learners, five folds, fold evaluation): the EP rule took 15 times as long as
  the default rule at n = 500 and 24 times at n = 2,000. The ratio depends on the learners and the
  size, so no single number is true in general.
- Edit: `:271-272` becomes "The curve also picks its own flexibility inside each fold, so a fit
  takes noticeably longer than one with the default rule." No number.

#### UG-12 Policy declarations and mean-level estimands: holds in part

- Resolved since the review: `Support` and `treatment_support=` (`:556-563`), `dose_atoms=`
  (`:515`), `ratio="density"` and the classifier default (`:501-554`).
- Still missing (`grep` of the page): `Randomizer` and `ModifiedPolicy(randomizer=...)`; the
  mean-level estimands `ModifiedTreatmentPolicy` and `IncrementalMean`; any example of
  `RegimeMean` (named once at `:142`); where `dose_atoms=` is declared; that `ratio=` and
  `density_bins=` are `ModelSpec` settings (`methods.py:478-496`).
- Edits:
  1. Policy table (`:582-589`): add a row
     `| ModifiedPolicy(name, pieces={value: pieces}, randomizer=Randomizer(values, probabilities), policy_kind="known") | a policy that picks one of several maps at random with known chances, such as raising the dose for a random quarter of customers |`.
     Delete the narration sentence "The table names each class." (`:580`), a tell in text this
     change touches; keep "Other maps of the dose use the same `policies=` axis."
  2. After the `halve_below_3` fence and its paragraph (`:611-619`), a new paragraph and fence:

     > A randomized policy draws one of its maps for each row, with the chances you declare in
     > `Randomizer`, and the fit averages over the draw. `ModifiedTreatmentPolicy` reports the mean
     > outcome under each policy, where `ModifiedTreatmentPolicyEffect` reports each policy's
     > difference from the first. `Shift(0.0, cap=None)` changes no dose, so its row is the mean
     > under current practice, named `natural course`.

     ```python
     from cleverly import ModifiedTreatmentPolicy
     from cleverly.interventions import ModifiedPolicy, Piece, Randomizer

     raise_some = ModifiedPolicy(
         "raise a random quarter by 0.5",
         pieces={
             "raise": (
                 Piece(
                     -float("inf"),
                     float("inf"),
                     lambda a, h: a + 0.5,
                     lambda b, h: b - 0.5,
                     lambda b, h: 1.0,
                 ),
             ),
             "keep": (Piece(-float("inf"), float("inf")),),
         },
         randomizer=Randomizer(("raise", "keep"), (0.25, 0.75)),
         policy_kind="known",
     )
     policy_means = dose_study.estimate(
         ModifiedTreatmentPolicy((Shift(0.0, cap=None), raise_some)), method=quick, random_state=5
     )
     ```

     Probe: estimates `ey_policy[natural course]` and `ey_policy[raise a random quarter by 0.5]`.
     The randomizer's finite known law and the branch mixture: `point-treatment-tmle.md:2763`,
     `:2782-2783`, `policy.py:649-688`. A continuous randomizer refuses with X64
     (`policy.py:744-752`); say so in one clause with the link to point-treatment TMLE,
     "Modified treatment policies".
  3. `dose_atoms=` (`:515`): "a declared `dose_atoms=`" becomes "doses that
     `PointTreatment(dose_atoms=...)` declares as recorded on many rows, such as zero".
  4. `ratio=` (`:522`, first mention): add "(`ratio=` and `density_bins=` are settings of
     `ModelSpec`, which `estimate` also takes as keywords; see the
     [settings reference](settings.md))". Owner of the argument fact: `settings.md:49`.
  5. Incremental section (`:647-653`): after the fence, one sentence and a two-line fence:
     "`IncrementalMean(tilts)` reports the mean outcome under each tilt rather than the
     differences."

     ```python
     from cleverly import IncrementalMean

     odds_means = study.estimate(IncrementalMean(tilts), method=quick, random_state=3)
     ```

     Probe: `ey_ipsi[natural course]`, `ey_ipsi[odds x2]`, `ey_ipsi[odds x0.5]`.
  6. Known regimes (`:142`): replace the opening sentence with "Use `Static`, `Rule`, or
     `Stochastic` interventions with `RegimeMean`, which reports the mean outcome under each
     plan, or `RegimeContrast`, which reports each plan's difference from the reference." No new
     fence: the existing fence is the pattern, and `RegimeMean` takes the same tuple.

#### UG-18 Controlled direct effect: still holds

- Evidence: `estimands.md:744-748` has no example and does not name `contrast=`.
  `study.py:3463-3510`: `contrast=` takes `ATE` (default), `ATT`, `ATC`, `RiskRatio`, `OddsRatio`
  or `ConditionalContrast`; the level is 0 or 1. `make_cde` gives `W1..W3`, `Z`, a continuous `Y`,
  and CDE 0.9 at `z = 0` and 1.5 at `z = 1` (`synthetic.py:1256-1286`).
- Probe of the fence below, at the shrunk n = 200: estimates 0.917 and 1.517 under the key `ate`.
- Edit: rewrite the section (three paragraphs and one fence):

  > A controlled direct effect asks what the treatment does when a yes-or-no variable that the
  > treatment can change, such as whether a patient was readmitted, is held at one value for
  > everyone. Declare that variable with `PointTreatment(intermediate="Z")` and ask for
  > `ControlledDirectEffect(intermediate=z)` with `z` equal to 0 or 1. Its `contrast=` takes
  > `ATE()` (the default), `ATT()`, `ATC()`, `RiskRatio()`, `OddsRatio()`, or a
  > `ConditionalContrast` from [effects that differ between people](conditional-effects.md).

  Fence (it fits in sample because a cross-fitted fit of a continuous outcome needs the
  outcome's known range, `q_bounds`, which the page's opening paragraph states):

  ```python
  from sklearn.linear_model import LinearRegression, LogisticRegression

  from cleverly import ATE, CausalStudy, ControlledDirectEffect, PointTreatment
  from cleverly.datasets import make_cde

  visits, _ = make_cde(n=1000, seed=2)
  cde_study = CausalStudy(
      visits,
      design=PointTreatment(
          outcome="Y", treatment="A", adjustment=("W1", "W2", "W3"), intermediate="Z"
      ),
  )
  held = {
      z: cde_study.estimate(
          ControlledDirectEffect(intermediate=z, contrast=ATE()),
          outcome_learner=LinearRegression(),
          treatment_learner=LogisticRegression(max_iter=1000),
          intermediate_learner=LogisticRegression(max_iter=1000),
          cross_fit=False,
          random_state=0,
      )
      for z in (0.0, 1.0)
  }
  ```

  > The two levels are two different effects, and together they do not split the total effect
  > into a direct and an indirect part. Each needs no unmeasured common cause of the treatment and
  > the outcome, and none of the intermediate and the outcome once the treatment and the
  > covariates are known. It also needs every patient to have had a real chance of each treatment
  > and of the held value of the intermediate.
  > [Point-treatment TMLE](../technical-reference/point-treatment-tmle.md), section "Missing
  > outcomes and controlled direct effects", states the conditions.

  Source of the conditions: `conditional-effects.md:149-153` (consistency, no unmeasured
  confounding of A given W and of Z given (A, W), positivity of the product of mechanisms); the
  missing-outcome condition applies only with `missingness=`, so it stays on the linked page.
  The fence must build its own study: the dose-response fence at `:693` rebinds `study`, and the
  CDE section comes after it.

#### UG-19 MSM example (still holds); dose-response assessment (resolved by #763)

- Evidence: `estimands.md:655-666` has no example. The assessment half is now at `:729-730`.
- Probe of the fence below: `trend` reports `msm[(intercept)]`, `msm[a]`, `msm[W1]`,
  `msm[a:W1]`; `dose_trend` reports `msm[(intercept)]`, `msm[a]`.
- Edit: rewrite the first paragraph in plain words (it touches "projection parameter" and
  "working model") and add a fence and a reading:

  > `MSMProjection` summarizes the mean outcomes under the treatment options with a simple formula
  > you choose, such as a straight line in the treatment (a marginal structural model, MSM).
  > `MSM.linear()` builds that line and needs no declaration; a formula you write as a function
  > needs `design_kind="known"`. The coefficients describe the best line through the true means
  > even when the true means do not lie on a line.

  ```python
  from cleverly import MSMProjection
  from cleverly.msm import MSM

  trend = study.estimate(MSMProjection(MSM.linear(modifiers=("W1",))), method=quick, random_state=3)
  dose_trend = dose_study.estimate(
      MSMProjection(MSM.linear(doses=(1.0, 2.0, 3.0))), method=quick, random_state=5
  )
  ```

  > On the yes-or-no treatment, `msm[a]` is the effect for units with `W1` equal to 0 and
  > `msm[a:W1]` is how that effect changes per unit of `W1`. On the dose, `msm[a]` is the slope of
  > the line through the mean outcomes at the doses 1, 2 and 3.

  Keep the existing refusal and X10 paragraph (`:663-666`) unchanged. Source: `msm.py:787-817`
  (the `MSM.linear` design and its reading); `msm-projections.md:205-215` (declarations).
  `MSM.linear(doses=...)` on a continuous dose: confirm the meaning of `doses=` against the
  `MSM.linear` docstring below `msm.py:817` before writing the last sentence.

#### Stacked learned-rule report label: resolved on both sides

- The review's observation: the page called the stacked report supported while
  `study.py:2591-2595` said "reads experimental until its study registers".
- Current code: X124(b) rewrote the docstring in `16515e060`. `study.py:2797-2804` now says the
  `learned-rule-stacked` study registers the stacked report on rows, with a known weight and with
  clusters, and lists what reads experimental. Probe (n = 1,000, `CrossFitting(n_folds=10)`, plug-in
  rule): `LearnedRuleValue()` reads `supported`, evidence `learned-rule-stacked`; the fold-evaluated
  fit reads `supported`, evidence `learned-rule-cvtmle`.
- Current page: `estimands.md:300-308` describes the stacked study's coverage but no longer
  states the label. Edit: append one sentence to that paragraph, which keeps it at six sentences:
  "cleverly marks the default report `supported` in the settings that study measured, which
  [learned rules](../technical-reference/point-treatment-tmle.md) lists." No X124 route: the code
  side is done. Tell the X124 thread that part (b)'s second clause is closed by `16515e060`.

## 3. Code-change routes

None. Every finding is a page edit. Two notes:

- X124(b), second clause: already delivered by `16515e060`; nothing to send except that note.
- The vector-treatments table of `point-treatment-tmle.md:2926` says a dose vector gets
  `ey_policy` and `ate_policy` "of `TMLE(policies=[JointPolicy(...)])`, and nothing else". The
  study route also fits them (`tests/unit/test_vector_study_spine.py`, and the probe above). That
  is a technical-reference sentence, not code, so it is not X124. See open question 1.

## 4. Writing rules applied to every new or changed paragraph

- At most six sentences per paragraph; `python -m tests.prose` reports `paragraph-length`. The
  draft paragraphs above are four to six sentences. The UG-08 bullet becomes two paragraphs.
- No em dash, no bold lead-in, no "The table below shows", no "Notably", no "X, not Y" habit,
  no repeated caveat. The CDE section keeps one "not a decomposition" contrast because it is the
  point.
- Library words: "nuisance", "targeting", "identify", "estimand" are kept out of new prose; each
  API name follows a plain description (R4). "Collaborative TMLE", "MSM", "ATE" get a plain gloss
  at first use on the page where it is missing.
- Links: new links go to a file and name the section in words (R14). Existing anchor links on
  touched lines may stay where the heading is meant to stay; the link test checks them.
- Borrowed facts: every label, refusal or interval statement names its owner in the same
  paragraph, as listed per finding. No full list of cases is copied.
- No prose decimal narrates a fence's output, so the narration test has nothing to compare.

## 5. Checks per PR

Run from the worktree with `PYTHONPATH=$PWD/src` (the shared venv's editable install points at
`/home/user/cleverly-tmle`, and the test harness refuses a mismatched import).

1. Page runtime: `pytest -q tests/unit/test_documentation_runtime.py -k "nonsemantic and
   data-design"` (a) or `-k "nonsemantic and estimands"` (b). Baseline at `8394abfb0`: both pass,
   0.2 s and 3.1 s.
2. Docs tests: `pytest -q tests/unit/test_documentation_examples.py
   tests/unit/test_documentation_links.py tests/unit/test_documentation_prose.py
   tests/unit/test_documentation_settings.py`.
3. Prose: `python -m tests.prose --path <page>`, judge every finding, fix where it helps, then
   `python -m tests.prose --update` (whole ledger, never with `--path`), and record
   `accepted: <reason>` in `tests/prose-report.md` for each retained row. Baseline: neither page
   has a ledger row today.
4. `ruff format --check .` and `ruff check .` over the tree (ruff formats Markdown fences).
5. `nox -s docs`, or `sphinx-build -W --keep-going -b html docs docs/_build/html` with the venv.
6. The fast suite, `pytest -q -n auto --dist loadgroup`, as the handoff gate.
7. Reader review: not triggered. Neither PR rewrites a whole page or writes a new one (part a
   adds about 40 lines to 316; part b adds about 90 lines to 751 and rewrites two short
   sections). If the reviewer of this plan judges part (b) a large rewrite, run the four-part
   review from `writing-for-readers.md` ("The reader review") on `estimands.md` before the PR.
8. No `-m slow` run: no notebook or callback changes.

## 6. Plots and assessment

Not applicable: no estimator, engine, target or option is added. `KINDS` and the plot result
matrix are unchanged.

## 7. Docs and roadmap

Pages: `docs/user-guide/data-design.md` (PR a), `docs/user-guide/estimands.md` (PR b),
`tests/prose-report.md` (both, if findings are retained). Optionally one row of
`docs/technical-reference/point-treatment-tmle.md` (open question 1). `docs/roadmap.md` stays:
X111 leaves it with part (c).

## 8. Order of work

1. PR (a) on `claude/x111-a`: UG-08, UG-09, UG-17. Independent of (b).
2. PR (b) on a new branch `claude/x111-b` from main: UG-11, UG-12, UG-18, UG-19, the stacked-label
   sentence. Independent of (a). The data-design page links into `estimands.md` by file, so
   section renames in (b) do not break (a).
3. Part (c) after X110 and both PRs merge.

Each PR: implement, implementation review on the branch, then open, then merge on green CI
(`guide/process.md`, "A row's path").

## 9. Open questions

1. Fix the vector-treatments row of `point-treatment-tmle.md:2926` in PR (a) so the owner page the
   design page links names the study route? Recommendation: yes, one clause ("or
   `ModifiedTreatmentPolicy` and `ModifiedTreatmentPolicyEffect` on a study"), because the reader
   page borrows from it and the clause is a doc correction, not a code change.
2. Show `RegimeMean` with its own fence? Recommendation: no; one sentence beside the existing
   `RegimeContrast` fence is enough, and every extra fit adds runtime to the page test.
3. Should `estimands.md:5-6` ("Every fit on this page shares one parametric configuration") stay,
   now that the dose-response and CDE fences use their own settings? Recommendation: change it to
   "Most fits on this page share one parametric configuration", in PR (b).
