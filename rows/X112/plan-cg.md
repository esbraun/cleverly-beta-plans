# X112 plan, parts (c) to (g), rev 1

Row: X112 "User guide: analyses over time and survival". This plan covers parts (c) dose shifts over
time, (d) working-model summaries over time, (e) other estimators of a risk curve, (f) clustered,
weighted and known-mechanism designs over time, and (g) plots, diagnostics and links. Parts (a)
and (b) merged as cleverly-tmle #788 and #789 (`plan.md`, rev 2).

Base: cleverly-tmle main **`648d434e2`** (merge of #790), worktree `/home/user/wt-x112`, detached.
The review (`reviews/ug-time.md`) ran at `d30703e`. Every finding below is re-checked at
`648d434e2`, and line numbers are at that commit. Fix-9 (#748) is merged, so part (c) is written
against its state: `ModelSpec.ratio` defaults to `None`, which resolves to the classifier route for
a policy on a continuous or vector dose (`src/cleverly/_ratio_route.py:1-10`, `methods.py:486-496`,
`scope-and-refusals.md:1028-1060`).

Probes: `PYTHONPATH=/home/user/wt-x112/src MATPLOTLIBRC=/tmp/claude-0/x123
/home/user/cleverly-tmle/.venv/bin/python -W error::RuntimeWarning` (pytest turns `RuntimeWarning`
into an error, `pyproject.toml:133-136`), scripts `/tmp/claude-0/x112-cg/c1.py` to `g3.py`. Each
example below was run at the size the reader sees and at the size the fast tier runs it: the
runtime test shrinks the `n=` keyword of every `make_*` call to 200 and `density_bins=` to 8 and
nothing else (`tests/unit/test_documentation_runtime.py:125-160`), and it runs each page's fences
in one namespace. Today the two page tests take 54 s (`survival.md`, dominated by the hand-built
n = 1,000 exact-time fits, which are not shrunk) and 2.9 s (`longitudinal.md`) (`pytest
tests/unit/test_documentation_runtime.py -k "test_every_nonsemantic_example_runs and
(user-guide/longitudinal.md or user-guide/survival.md)" --durations=5`, run here). Every planned
example uses a `make_*` generator or is under one second at full size, so neither page grows by
more than a few seconds.

## Summary of verdicts

| part | finding | verdict at `648d434e2` | code change? |
| --- | --- | --- | --- |
| (c) | L-2 dose shifts over time | **partly holds**. The section is still missing. The review's evidence complaint is resolved by Fix-9: the default is now the classifier route, which `mtp-pricing` measures. The `policy_weighted` refusals are already linked from the bootstrap section | no |
| (d) | L-3 working-model summaries | **holds** on both pages | no |
| (e) | S-6 other estimators of a risk curve | **holds**, with one correction: `IPSI` refuses `TimeToEvent` (a held baseline decision); it fits a risk curve only on `LongitudinalTreatment` with a decision at each time point | no |
| (f) | L-4 clusters and weights | **holds** (jackknife and floors still in no reader section; floors are buried in the bootstrap section) | no |
| (f) | L-5 known node mechanisms | **holds**, and the probe found a **code defect**: the support label of a declared-mechanism fit depends on the user's column names | **yes, fix within the row (PR f0)** |
| (f) | L-8 `LearnedRegimen` | **holds** | no |
| (g) | L-6 balance over time, refute cost controls | **holds** | no |
| (g) | L-7 longitudinal plots | **holds** | no |
| (g) | S-5 / "S-7" survival plots | **resolved by #789** (grid `curve(risks)`, exact `curve(exact_risks)`, refute example). No edit | no |
| (g) | X-1 tutorial links | **holds**: none of `separable-effects`, `weekly-outcomes`, `model-based-over-time`, `sequential-pricing` is linked from either page | no |
| (g) | new: N-1 Repeated outcomes "result keys" row | **new, holds**: a `RegimeContrast` fit reports only `ate_regimen[...]`, not `ey_regimen[...]` | no |

Scope note: `scope.md` routes code findings to X124/X123, but `progress.md` records the part (b)
docstring fix as fix-within-row and the brief for this plan says code findings are fixed within
the row. This plan follows the brief and flags the one code change (PR f0).

## 0. Sources read

| source | what it gives |
| --- | --- |
| `scope.md`, `reviews/ug-time.md`, `plan.md`, `plan-review.md`, `impl-review.md`, `progress.md` | the parts, the findings, the format, and what the reviews of (a)/(b) caught |
| `CLAUDE.md`, `docs/development/writing-for-readers.md` (rules R1-R15, "Facts a reader page borrows", library words) | reader rules and the borrowed-facts owners |
| `docs/user-guide/longitudinal.md` (1,100 lines), `docs/user-guide/survival.md` (954 lines) | the two pages and every name their fences bind |
| `docs/technical-reference/longitudinal-tmle.md`: modified treatment policies `:746-865`, limits `:866-880`, vector nodes `:881-950`, known node mechanisms `:1757-1876`, learned regimens `:1877-1959`, clusters `:2617-2704`, SDR choices `:2902-2919`, policy-weighted interval `:2810-2901`, IPSI refusals `:3287-3306` | owners for (c), (e), (f) |
| `docs/technical-reference/msm-projections.md` `:110-219`; `scope-and-refusals.md` H5, H14, H19 (`:645-657`), density-ratio route `:1028-1060`, baseline refusals `:123,130` | owners for (c), (d) |
| `docs/technical-reference/inference.md` clusters `:458-491`, few clusters `:522-709`, cluster jackknife `:710-774`; `src/cleverly/_inference_status.py:105-215` | floors after X54: 6 in-sample / 4 cross-fitted `LTMLE` for always-vs-never on the measured designs, 20 for every other longitudinal estimate |
| `docs/technical-reference/parametric-gformula.md` `:73,104,222-235,303`; `sequential-baselines.md` `:53-67` | owners for (e) |
| method-evidence pages: `longitudinal-modified-treatment-policies`, `mtp-pricing`, `mtp-pricing-censored`, `mtp-boundaries`, `mtp-tuning`, `vector-modified-treatment-policies`, `mtp-policy-variance`, `mtp-density-tails`, `ordinary-` and `cross-fitted-longitudinal-msm-projection`, `hazard-msm`, `known-node-mechanisms-ltmle`, `learned-regimen-ltmle` | what each study covers |
| `src/cleverly/_support_rows.py` (G19, G20, G21 `:5013-5018`, G33.known `:5185-5192`, G39-G41 `:5487-5650`, G45 `:5436-5460`, G51.declared `:6575-6590`, G60 `:6597-6655`); `src/cleverly/_support.py:1320-1410` | the label rules; the qualifier defect |
| `docs/user-guide/assessment.md` "Balance when treatment repeats over time" `:461-513`; `refutation.md` "Count the refits before a long test" `:290`, "Save the draws as they finish" `:460`, "Refute a sample of a large fit" `:474`; `data-design.md` `:18-60`; `estimands.md` "Modified treatment policies" `:489-667`, "Marginal structural models" `:714`; `settings.md:48-49,132,254` | reader pages the new text links instead of repeating |
| `docs/examples/*.ipynb` (source grep) | which tutorial teaches what (X-1) |

## Namespaces (one per page)

The runtime test runs a page's fences in order in one namespace. Names already bound that a new
fence must not reuse with another meaning:

- `longitudinal.md`: `frame`, `truth`, `study`, `result` (rebound by the first, bootstrap, SDR,
  SNM, g-formula and IPSI fences), `rule_result`, `policy_result`, `mostly`, `continued`, `half`,
  `by_marker`, `panel`, `long_design`, `long_study`, `long_result`, `engaged`, `back`, `after`,
  `rows`, `bought`, `means`, `columns`, `regimens`, `gcomp`, `ipw`, `effect` (IPSI fence),
  `repeated`, **`curve`** (bound to a truncation curve frame in Diagnostics, `:1030`), `report`,
  `check`. So the plotting function is always called qualified (`import cleverly.plotting`), as
  #789 did on `survival.md`.
- `survival.md`: `frame`, `truth`, `design` (4 grid times), **`curve`** (first a fit, then
  rebound to the plotting function at `:343`), `gain`, `rmst`, `risks`, `risk_ratio`,
  `survival_ratio`, `exact`, `exact_design`, `exact_risks`, `placebo`, `exact_fit`, `gained`,
  `lost`, `ratio`, `any_event`, `engine_fit`, `own_models`, `panel`, `panel_truth`, `panel_study`,
  `panel_risks`, `two_causes`, `prevented`, `split`, `learner`, `separable`, `hazard_curve`,
  `projected`, `bootstrapped`, and `np`, `pd`, `rng`, `n`, `x`, `treated`, `time`.

New names below are chosen to collide with none of these.

## 1. Part (c): dose shifts over time (L-2)

### Re-check

- **Section still missing: holds.** `longitudinal.md` mentions a dose policy only in the bootstrap
  section (`:423-438`, the five-period price plan and `variance="policy_weighted"`) and the
  options table (`:446`). No fence declares a continuous node, a cap, a support, or a ratio route.
  `survival.md:80-82` covers one baseline dose only.
- **Default route and evidence: resolved by Fix-9.** `ModelSpec.ratio` defaults to `None`
  (probe: `ModelSpec.__dataclass_fields__['ratio'].default` is `None`), resolved per fit; a policy
  on a continuous dose takes the classifier (`_ratio_route.py`, table at
  `scope-and-refusals.md:1039-1048`). The probe fit prints `Policy ratio: classifier (default: a
  policy on a continuous or vector dose)` and `result.config.ratio_route` is
  `RatioRoute(route='classifier', reason='default: ...')`. `mtp-pricing` now measures learned
  classifier ratios at 2, 3 and 5 time points, cross-fitted at 3, and revenue at 3
  (`_support_rows.py:5503-5570`, rows `G39.*`); the learned-density arms are row `G40`. The
  review's sentence "the default ratio route has weaker evidence than the route the tutorial uses"
  no longer holds.
- **`policy_weighted` refusals: partly resolved.** The bootstrap section already links the owner
  ("The interval under heavy cumulative density ratios ... states which fits it refuses",
  `:436-438`). Under the borrowed-facts rule the page links that list; it does not copy it.
- **`q_bounds` rule: holds.** Probe `c2.py`: `outcome="revenue"` without `q_bounds` raises
  `LongitudinalError` "a continuous outcome ('revenue') under a modified treatment policy needs
  q_bounds equal to its known support ..."; with `q_bounds=(0.0, 10.0)` the fit runs and reads
  `supported` (`G39.ltmle.tau3_revenue`).
- **Support refusal (new detail worth one sentence).** Probe `c6.py`: with the price band declared
  and `Scale(1.1, cap=None)`, the fit raises `DataError` "regimen 'rise 10%' is not identified
  under the declared support: at node 'price_1' the policy 'x1.1' assigns 318 row(s) at risk a dose
  outside the declared support ... Cap the policy at the support boundary".
- **Tuned caps and `RiskRatioTilt` over time run** (probe `c4.py`): `Shift(0.5,
  cap=DoseQuantile(0.9), target="population")` at three price nodes runs on the classifier route
  and reads `experimental` ("differing on options (tuned_cap=True)"; `mtp-tuning` measures two
  time points). `DynamicRegimen("rr", (RiskRatioTilt(0.5),) * 2)` on `make_longitudinal` runs and
  reads `experimental`.
- **`LongPanel` table: holds.** The table at `:87-100` lacks `continuous_treatment=`,
  `treatment_support=`, `dose_atoms=`, `outcome_family=`, `weights_estimated=` and `eliminate=`
  (`study.py:2104-2124`).

### Owners

- Declaration of `Shift`, `Scale`, `Piecewise`, `ModifiedPolicy`, caps and tuned caps: reader page
  `estimands.md#modified-treatment-policies` (point form; it already says "In a longitudinal fit, a
  policy is a node of a `DynamicRegimen` plan"). The new section links it and does not repeat it.
- Route rule: `scope-and-refusals.md#density-ratio-route`; default: `settings.md:49`.
- Node contract, censoring at a dose node, vector nodes: `longitudinal-tmle.md` sections
  "Modified treatment policies at a node", "Vector nodes with a continuous component".
- What the studies do not cover: `longitudinal-tmle.md#limits-of-the-continuous-policy-evidence`.
- Labels: the fit's own `support.label`; studies `mtp-pricing`, `mtp-pricing-censored`,
  `mtp-boundaries`, `mtp-tuning`, `vector-modified-treatment-policies`,
  `longitudinal-modified-treatment-policies`, `mtp-policy-variance`.

### Edit (PR c, `longitudinal.md`)

1. New H2 **"Shift a continuous dose over time"** after "Declare a stochastic policy" (before
   "Time-to-event outcomes", `:387`). Opening paragraph, plain words: a plan can change each
   person's dose at each time point instead of fixing it, such as raising this month's price by
   10%; declare each dose column in `continuous_treatment=` and write each time point's change as a
   policy from `cleverly.interventions`, inside a `DynamicRegimen`. Link
   [modified treatment policies](estimands.md#modified-treatment-policies) for every kind of
   change, the cap and the tuned cap.

   Example (probe `c5.py`; 0.25 s per fit at n = 2,000, 1.2 s with imports; runs at n = 200 with a
   `SparseInfluenceWarning` only):

   ```python
   from sklearn.linear_model import LinearRegression, LogisticRegression
   from sklearn.pipeline import make_pipeline
   from sklearn.preprocessing import PolynomialFeatures, StandardScaler

   from cleverly import CausalStudy, LongitudinalTreatment, RegimeContrast
   from cleverly.datasets import make_sequential_pricing
   from cleverly.interventions import Scale, Shift, Support
   from cleverly.longitudinal import DynamicRegimen

   prices, _ = make_sequential_pricing(n=2_000, seed=1)


   def band(month):
       engaged = f"engaged_{month}"
       return Support(lambda h: 4 + 2 * h[engaged], lambda h: 8 + 2 * h[engaged])


   price_design = LongitudinalTreatment(
       outcome="renewed",
       treatment=("price_1", "price_2", "price_3"),
       baseline=("usage",),
       time_varying=(("engaged_1",), ("engaged_2",), ("engaged_3",)),
       continuous_treatment={f"price_{month}": band(month) for month in (1, 2, 3)},
   )
   current_prices = DynamicRegimen("current", (Shift(0.0, cap=None),) * 3)
   rise_plan = DynamicRegimen("rise 10%", (Scale(1.1, cap=8.0),) * 3)
   price_fit = CausalStudy(prices, design=price_design).estimate(
       RegimeContrast({"current": current_prices, "rise 10%": rise_plan}, reference="current"),
       outcome_learner=LogisticRegression(max_iter=1000),
       pseudo_learner=LinearRegression(),
       treatment_learner=make_pipeline(
           PolynomialFeatures(2, include_bias=False),
           StandardScaler(),
           LogisticRegression(max_iter=5000),
       ),
       cross_fit=False,
       random_state=0,
   )
   rise_effect = price_fit["ate_regimen[rise 10% vs current]"]
   print(round(rise_effect.psi, 3), rise_effect.ci, rise_effect.support.label)
   ```

   Output at n = 2,000: `-0.042 (-0.0634, -0.0217) supported`, no warning. The truth for this
   plan is not in `make_sequential_pricing`'s `truth`, so the prose makes no truth claim.
   Reading (2-4 sentences): raising each month's price by 10%, held where the raise would pass 8,
   lowers renewal by about 4 points (interval about -6 to -2). `Shift(0.0, cap=None)` changes no
   price, so it is current practice.

   Prose after the example (each paragraph at most six sentences):
   - **The band and the cap.** Each customer's price lies in a band that depends on engagement
     (`4 + 2e` to `8 + 2e`); `Support(lower, upper)` declares it, and each bound may read the
     history. A raised price above the cap keeps the customer's own price, so this plan never
     leaves the band. Without the cap the fit refuses the plan, naming the time point and how many
     customers it would send outside the band (probe `c6.py`). Link the owner section "Modified
     treatment policies at a node" for the rule.
   - **How the weights are learned (ratio route).** Plain words: the correction step needs, for
     each customer, how much more or less common the plan's price is than the price they got. By
     default the fit learns that from a classifier that tells the plan's prices from the observed
     ones (the treatment learner), and the summary names the route on its `Policy ratio` line.
     That is why the example gives the classifier squares and products of the history and price;
     with a plain logistic regression the same fit warns that the interval rests on few
     customers (probe `c2.py`, `SparseInfluenceWarning`). `ratio="density"` (or setting
     `density_bins=`) bins the dose instead. Link `scope-and-refusals.md#density-ratio-route` for
     which fits take which route. Do not use `density_bins=` in a fence: the runtime test rewrites
     it to 8 and it also switches the route.
   - **A continuous outcome.** Revenue needs its known range: `q_bounds=(0.0, 10.0)` here, because
     the band tops out at 10; the fit refuses a continuous outcome without it under a dose plan and
     never clips one. Prose only (the refusal is quoted from probe `c2.py`), with the owner link
     "Limits of the continuous-policy evidence".
   - **What the studies cover (borrowed).** The label checks the number of time points, whether
     the fit cross-fits, the outcome type and the ratio route, but not your classifier or the
     band (`_support_rows.py:5487-5492`): the price study screened a quadratic logistic classifier
     (owner Limits table). Price studies with the default route cover two, three and five time
     points ([mtp-pricing](../technical-reference/method-evidence/mtp-pricing.md)), and dropout
     at the dose nodes only at three cross-fitted time points
     ([mtp-pricing-censored](...)). Link [mtp-boundaries], [longitudinal-modified-treatment-policies],
     [mtp-tuning], [vector-modified-treatment-policies] in one sentence each naming its subject
     (a band that binds, the comparison with R `lmtp`, a cap learned from the data, a dose
     recorded beside a yes/no treatment). Then "[Limits of the continuous-policy evidence]
     lists what they do not cover." This is the only place the page names these studies.
   - **Other forms, one sentence each with a link:** a node that holds a dose and a yes/no column
     (owner "Vector nodes with a continuous component"); a cap from the data (`DoseQuantile`,
     `SupportBoundary`, needs `target=`, the tuned-cap study checks two time points, link
     estimands); the [sequential pricing tutorial](../examples/sequential-pricing.ipynb) fits a
     12% rise and a 15% cut under the same band and reads which larger rises the data support
     (X-1 link for this topic).
2. **Move the dose-interval paragraphs** `:423-439` ("A policy that shifts a continuous dose ...
   validated against.") from "Bootstrap for sparse regimens" into the new section as its last
   paragraph "When few customers carry the interval", and leave one sentence plus a link in the
   bootstrap section. Rationale: R10 (state once, where it matters); the bootstrap section keeps
   its options-table row for `variance="policy_weighted"`. Keep the owner link and the
   "close to nominal ... when the outcome model is right" condition verbatim in substance.
   Add the probe fact that the option reads `experimental` at three time points (probe `c2.py`;
   owner `POLICY_NOTES["G39.ltmle.tau3"]` and `longitudinal-tmle.md:2885-2888`: "at three nodes it
   stays experimental"). Two time points and five are licensed.
3. **IPSI section** (`:895`): replace "and `lmtp::ipsi` is the risk-ratio tilt `RiskRatioTilt`"
   with one sentence that declares it: "`lmtp`'s `ipsi` is a different plan, `RiskRatioTilt(delta)`,
   which keeps each treated person's treatment with chance `delta` at each time point; declare it
   as a node, `DynamicRegimen("rr 0.5", (RiskRatioTilt(0.5),) * 2)`, and fit it with the default
   method." Prose only (probe `c4.py`: it runs and reads `experimental`). Check the delta wording
   against `interventions/policy.py:798-810` (delta < 1 keeps treated units with chance delta;
   delta > 1 moves untreated units).
4. **`LongPanel` table** (`:87-100`): add rows `continuous_treatment=` (`True` when the
   treatment column holds a dose), `treatment_support=` (the dose's band, a `Support`),
   `dose_atoms=` (doses recorded on many rows, such as 0), `outcome_family=`, `eliminate=`
   (link survival.md's prevented-event section). `weights_estimated=` goes in PR f.

Size: about 90 lines added, 17 moved. Prose tool: expect `unlinked-claim` on "refuses" sentences;
each has its owner link in the same paragraph.

## 2. Part (d): working-model summaries over time (L-3)

### Re-check: holds

- `longitudinal.md:899-907` ("Longitudinal MSM projections") is two paragraphs with no
  declaration and no output; `survival.md` has no mention (grep "msm|working model" finds only the
  isotonic table row `:671`).
- Probes `d3.py`, `d5.py` (end of study): `MSMProjection(MSM(design=..., design_kind="known"),
  regimens=...)` runs through the study route with default cross-fitting (10 folds) and reads
  `supported` (`G20`; in sample `G19`).
- Probes `d1.py`, `d2.py`, `d6.py` (risk curve): on `TimeToEvent` with `MSMProjection(...,
  regimens=..., horizons=...)` both the default model and `survival_model="hazard",
  targeting="one_step"` run. With **five** grid times and the hazard model the coefficients read
  `supported` (`G60.survival`, one event, five visits, held treatment); with four grid times they
  read `experimental` ("differing on family"). The identity link is also `supported` there.
- Refusals (probe `d4.py`): collinear terms across the plans raise `DataError` ("... collinear
  across the regimens ... Drop a term"); `MSM.linear()` over plans raises `DataError` with the
  explicit design as the remedy; a design callable without `design_kind="known"` raises
  `CapabilityError`; `isotonic=True` raises `CapabilityError` (H5); `variance="policy_weighted"`
  raises `CapabilityError`. Owners: `msm-projections.md#variations`, `scope-and-refusals.md` H5,
  H14 (the hazard model needs `targeting="one_step"`), H19, R-i3 (`node_bounds=`), and the
  baseline-estimator rows `:123,130`.
- `MSM` is imported from `cleverly.msm` (not `cleverly`), as `estimands.md:726` does.

### Edit (PR d, both pages)

**`longitudinal.md`.** Rename the H2 "Longitudinal MSM projections" (R13: no "MSM" in a heading)
to **"Summarize several plans with a trend line"** and update the one inbound link,
`docs/examples/msm-projections.ipynb:1546` (a markdown cell; the notebook stamp's gated half covers
code cells and outputs only, `test_documentation_runtime.py` docstring). First sentence defines
it: instead of one mean per plan, fit a line (a working model, `MSMProjection`) through the plans'
means, such as the mean outcome against how many time points a plan treats. The coefficients are
the best line through the true plan means whether or not the line fits; they are a causal slope
only if it does (owner "What this solves"). Example (probe `d5.py`; 0.5 s with data at n = 2,000,
runs at 200):

```python
import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly import CausalStudy, LongitudinalTreatment, MSMProjection
from cleverly.datasets import make_longitudinal
from cleverly.msm import MSM

trend_frame, trend_truth = make_longitudinal(n=2_000, seed=11)
trend_study = CausalStudy(
    trend_frame,
    design=LongitudinalTreatment(
        outcome="Y",
        treatment=("A1", "A2"),
        baseline=("W1", "W2"),
        time_varying=((), ("L2",)),
        censoring=("C1", "C2"),
    ),
)
treated_points = {"never": 0, "early": 1, "always": 2}


def duration(plan, horizon, covariates):
    n = len(covariates)
    return np.column_stack([np.ones(n), np.full(n, treated_points[plan])])


line = MSM(design=duration, terms=("intercept", "time points treated"), design_kind="known")
trend = trend_study.estimate(
    MSMProjection(line, regimens={"never": 0, "early": (1, 0), "always": 1}),
    outcome_learner=LogisticRegression(max_iter=1000),
    pseudo_learner=LinearRegression(),
    treatment_learner=LogisticRegression(max_iter=1000),
    censoring_learner=LogisticRegression(max_iter=1000),
    random_state=0,
)
print(trend.coefficients()[["estimand", "psi", "ci_lower", "ci_upper"]])
```

Output: intercept 0.451 (0.403 to 0.498), slope 0.171 (0.139 to 0.203), both `supported`. The
true plan means are 0.419, 0.644 and 0.780 (`trend_truth`), whose least-squares line has slope
0.181 and intercept 0.434, inside both intervals; say "Only simulated data come with the truth"
once. Reading: each extra time point treated raises the chance of the outcome by about 0.17.

Prose after it (one paragraph, borrowed facts): the design function receives each plan's name, the
time point and the covariates and returns one column per term; `design_kind="known"` declares that
you wrote it without looking at the data, and the fit refuses a design without that declaration.
`MSM.linear()` is refused over plans because a plan's name is not a dose, so write the design
yourself as above. A design whose columns repeat across the plans (collinear terms) is refused.
`isotonic=True` and `variance="policy_weighted"` are refused with a working model.
[MSM projections](../technical-reference/msm-projections.md) states the construction, the
evidence (link the two study pages) and every refusal. Keep the existing sentence on cross-fitting
by default and the pooled update in shorter form. Link `estimands.md#marginal-structural-models`
for the point-treatment form and the [MSM tutorial](../examples/msm-projections.ipynb).

**`survival.md`.** New H2 **"Summarize the risk curves with a trend line"** after "Keep the risk
curve from dipping" and its subsection and dropdown (before "Let the data choose ...", `:824`),
since it reuses the hazard model taught there. Example (probe `d6.py`; 0.25 s fit, 1.8 s with
imports at n = 1,000, runs at 200):

```python
from cleverly import MSMProjection
from cleverly.msm import MSM

visits, _ = make_point_survival(n=1_000, seed=4, n_times=5)
visit_design = TimeToEvent(
    time="time", event="event", treatment="A", baseline=("W1", "W2"), grid=(1, 2, 3, 4, 5)
)


def risk_line(plan, time, covariates):
    n, treated = len(covariates), float(plan == "arm1")
    return np.column_stack(
        [np.ones(n), np.full(n, treated), np.full(n, time), np.full(n, treated * time)]
    )


risk_trend = CausalStudy(visits, design=visit_design).estimate(
    MSMProjection(
        MSM(design=risk_line, terms=("intercept", "arm1", "time", "arm1 x time"), design_kind="known"),
        regimens={"arm1": 1, "arm0": 0},
        horizons=(1, 2, 3, 4, 5),
    ),
    survival_model="hazard",
    targeting="one_step",
    outcome_learner=LogisticRegression(max_iter=1000),
    treatment_learner=LogisticRegression(max_iter=1000),
    censoring_learner=LogisticRegression(max_iter=1000),
    cross_fit=False,
)
print(risk_trend.coefficients()[["estimand", "psi", "ci_lower", "ci_upper"]].round(3))
```

(`np`, `make_point_survival`, `TimeToEvent`, `CausalStudy`, `LogisticRegression` are bound by
earlier fences; line-wrap the `MSM(...)` call to 100 columns for ruff.) Output: untreated risk
rises 0.117 per time unit (0.104 to 0.130); the treated plan's risk rises 0.029 less per unit
(-0.047 to -0.012); all four `supported` (`G60.survival`). Prose: the line summarizes both plans'
risk at five grid times; the hazard model with `targeting="one_step"` is the one a study measured
on such a summary, with one kind of event and five check times (borrowed from `G60.survival`
limits; link [hazard-msm](../technical-reference/method-evidence/hazard-msm.md)); other setups
read `experimental`. `link="logit"` gives log odds, and `coefficients(scale="ratio")` turns them
into odds ratios. The hazard model refuses a working model with the default
`targeting="iterative"` and beside a dose policy, and `isotonic=True` refuses any working model
(link `scope-and-refusals.md#hazard-and-isotonic-survival-refusals`, H5, H14, H19). With competing
events each cause gets its own coefficients (owner "A working model over the hazard curve").

Size: about 45 lines on each page.

## 3. Part (e): other estimators of a risk curve (S-6)

### Re-check: holds, with one correction

- `survival.md` names no other estimator (grep `sdr|gcomp|SequentialG|ParametricG|ipsi`: no hit).
- Probe `e2.py`, `e4.py` (`make_point_survival`, four grid times, one cause; and two causes):
  `method="sdr"`, `"gcomp"` (with `GLM` learners), `"ipw"` (with `GLM` learners) and
  `"parametric_gformula"` fit a `TimeToEvent` risk difference; `available_methods()` lists `tmle`,
  `collaborative_tmle`, `drtmle`, `sdr`, `ipsi`, `gcomp`, `ipw`, `parametric_gformula` as fitting.
  On the page's design the targeted fit reads `supported` and the others `experimental`.
- `gcomp`/`ipw` with scikit-learn learners report no interval (`.ci` raises `CapabilityError`: "A
  sequential g-computation or IPW fit reports no confidence interval ... when a regression it reads
  is fitted by a learner other than cleverly.learners.GLM"). Owner: the inference status table
  (`adaptive_baseline_plugin`) and `longitudinal.md` "Report the sequential baselines".
- `ParametricGFormulaMethod(hazard_learner=GLM(family="binomial"))` raises `CapabilityError` ("names
  a family ... Pass hazard_learner=GLM()"); `hazard_learner=GLM()` and the default run.
- **Correction to the review:** `method="ipsi"` on `TimeToEvent` raises `CapabilityError` "IPSI
  fits one treatment decision per node, and this design holds one baseline decision over every
  node" (owner `longitudinal-tmle.md:3302`). On `make_longitudinal_survival` (a decision at each
  time point) `IPSI` reports a risk difference at each time (probe `e3.py`).
- `survival_model="hazard"` and `isotonic=True` are refused by `sdr`, `gcomp` and `ipsi`
  (`MethodConfigurationError`: "... are settings of the targeted fit, method='tmle'"); probes
  `e3.py`, `e4.py`.
- **Fragility found:** the planned comparison on the page's own `frame` (`seed=4`) fails at the
  fast tier's n = 200: the IPW fit's `GLM` raises `DataError` "the information matrix is singular"
  (probe `e4.py 200`). Seeds 1, 2 and 3 pass at 200 and at 1,000. So the example builds its own
  frame with `seed=1`.

### Edit (PR e, `survival.md`)

New H2 **"Check the risk curve with other estimators"** after "Keep the interval when one set of
models is wrong" (`:864`), before "Bootstrap intervals". First sentence: the same risks can be
estimated in ways that lean on different models, and a large gap between them says one set of
models is off. Example (probe `e4.py` with `seed=1`; the four fits take 0.4 s together at n =
1,000; runs at 200):

```python
from cleverly.learners import GLM

check_frame, check_truth = make_point_survival(n=1_000, seed=1, n_times=4)
check_study = CausalStudy(check_frame, design=design)
check_plans = RegimeContrast({"arm1": 1, "arm0": 0}, reference="arm0", horizons=(4,))
learners_by_method = {
    "tmle": dict(
        outcome_learner=LinearRegression(),
        pseudo_learner=LinearRegression(),
        treatment_learner=LogisticRegression(max_iter=1000),
    ),
    "sdr": dict(
        outcome_learner=LinearRegression(),
        pseudo_learner=LinearRegression(),
        treatment_learner=LogisticRegression(max_iter=1000),
    ),
    "gcomp": dict(outcome_learner=GLM(family="binomial"), pseudo_learner=GLM()),
    "ipw": dict(treatment_learner=GLM(family="binomial"), censoring_learner=GLM(family="binomial")),
}
for method, learners in learners_by_method.items():
    fit = check_study.estimate(check_plans, method=method, cross_fit=False, **learners)
    estimate = fit["ate_regimen[arm1 vs arm0 @ t=4]"]
    print(method, round(estimate.psi, 3), estimate.ci, estimate.support.label)
```

(`design` is the page's four-time `TimeToEvent`; it reads only columns that `check_frame` has.
Verify during implementation that `horizons=(4,)` gives the same keys as the probe, which used
`(2, 4)`.) Output at seed 1 (probe, horizons (2, 4)): `tmle -0.146 (-0.21, -0.081) supported`,
`sdr -0.146 ... experimental`, `gcomp -0.149 ... experimental`, `ipw -0.147 ... experimental`.
Reading: the four agree to within 0.003, far inside the interval, so neither the outcome models
nor the weights pull the targeted estimate.

Then a table (five rows compared on the same columns, so R8 allows it):

| estimator | `method=` | what it leans on | on an event outcome |
| --- | --- | --- | --- |
| sequentially doubly robust | `"sdr"` | either the outcome models or the treatment and dropout models at each time point | fits survival and competing events like the default; refuses `survival_model="hazard"` and `isotonic=True` |
| sequential g-computation | `"gcomp"` | the outcome models alone | an interval only with `GLM` models; refuses the hazard model |
| sequential weighting (IPW) | `"ipw"` | the treatment and dropout models alone | an interval only with `GLM` models; refuses the hazard model |
| parametric g-formula | `"parametric_gformula"` | a model of every covariate and of each event's hazard (`hazard_learner=`, a `GLM` by default) | simulates each person forward |
| incremental odds change (IPSI) | `"ipsi"` | the treatment model | needs a treatment decided at each time point (`LongitudinalTreatment`); refuses `TimeToEvent`, the hazard model and `isotonic=True` |

Below the table, one paragraph of borrowed facts with links: these fits read `experimental` on
this design; the parametric g-formula's competing-event incidence has a study row on the wide
layout (link `parametric-gformula.md` validation, `G29.g3`); the longitudinal page explains each
estimator ([sequentially doubly robust](longitudinal.md#fit-the-sequentially-doubly-robust-estimator),
[sequential baselines](longitudinal.md#report-the-sequential-baselines),
[parametric g-formula](longitudinal.md#simulate-the-parametric-g-formula),
[incremental intervention](longitudinal.md#estimate-an-incremental-intervention-over-time)); the
owners `longitudinal-tmle.md` "Choices that differ from LTMLE" (survival and competing risks
behave as for LTMLE), `sequential-baselines.md`, `parametric-gformula.md` and "IPSI refusals" give
each refusal. Keep the table's refusal cells to the cases the reader meets on this page, per the
borrowed-facts rule.

Also: the longitudinal sections of these estimators show only end-of-study outcomes; add one
clause to each opening sentence where it fits ("also on an event outcome; see
[Check the risk curve with other estimators](survival.md#...)") only if the clause stays short. A
single link sentence in "Report the sequential baselines" is enough.

Size: about 55 lines.

## 4. Part (f): clustered, weighted and known-mechanism designs over time

### L-4 clusters and weights: holds

- `grep -rn jackknife docs/user-guide/longitudinal.md` finds nothing; `settings.md:132` names
  `cluster_variance="jackknife"` in one table cell. Floors appear only in the bootstrap section
  (`:401-408`).
- X54 state, re-read: `_inference_status.py:111-215` and `inference.md:522-709`. Below 40 clusters
  the interval uses Student t on `J - 2`; below 3 no interval; the always-treat-versus-never-treat
  difference of `LTMLE` has floors 6 in sample (one binary node, no censoring) and 4 cross-fitted
  (two binary nodes, censoring) on those designs only; every other longitudinal estimate keeps
  20 and below it reads `experimental` with its t interval shown (`few_cluster_estimand_plugin`).
  The bootstrap-section paragraph at `:401-408` is correct against this.
- Probe `f2.py` (`make_longitudinal(n=600, seed=3, cluster_size=50)`, 12 clusters, `n_folds=2`):
  the difference reads `supported`, `reference_df` 10, CI 0.165 to 0.504, summary prints a `df`
  column and the t note; each plan's mean (`RegimeMean`) reads `experimental` with status
  `few_cluster_estimand_plugin`. With `cluster_variance="jackknife"`: CI 0.141 to 0.528, label
  `experimental` ("differing on options (cluster_variance='jackknife')"), 0.6 s. At n = 200 (4
  clusters) every variant runs. With `n_folds=3` and 4 clusters the jackknife raises
  `CapabilityError` ("fold 1 holds 1 positive-mass cluster(s) ... Use at least 6 clusters ...,
  fewer folds (n_folds <= 2)"), probe `f1.py`; so the example must keep `n_folds=2`.
- Weights (probe `f3.py`, `make_longitudinal_weighted`): a cross-fitted weighted fit reads
  `supported` (`G04`); `weights_estimated=True` reads `experimental` with the same numbers.

### L-5 known node mechanisms: holds, and a code defect

- No reader section; `data-design.md#known-chances-beside-weights` is a point-treatment page.
- Probe `f6.py`: a two-node SMART with declared treatment and retention probabilities, fitted in
  sample with logistic and linear outcome models, reads **`supported` (row `G21`) when the columns
  are named `A1`, `A2`, `C1`, `C2`, and `experimental` ("differing on qualifiers (first and second
  and stayed and stayed2)") with the same data under other names**: estimate 0.4375, CI 0.375 to
  0.495 in both. Cause: `longitudinal_support_key` puts the raw column names of the declared
  factors into `qualifiers` (`_support.py:1398-1401`, `_known_factors` in
  `longitudinal/estimator.py:1759-1773`), and row `G21` lists `("A1", "A2", "C1", "C2")`
  (`_support_rows.py:5016`). By reading, the same mechanism ties `G33.known` (`("A1", "A2",
  "A3")`), `G45.*` (`("time>=1",)`) and `G51.declared` (`("A", "time>=2", ..., "time>=5")`) to the
  study's column names; `G51.declared` is the DR-TMLE row that `survival.md:844-864` points
  readers to when they pass known probabilities.

### L-8 `LearnedRegimen`: holds

- `longitudinal.md:304-318` has no code; no tutorial uses it.
- Probe `f7.py`: `LTMLE(regimens=LearnedRegimen(), ... n_folds=10)` on `make_longitudinal(n=2_000,
  seed=11)` runs in 0.37 s, `ey_regimen[learned regimen]` 0.775 (0.735 to 0.811), `supported`
  (`G47`). `result.learned_regimen.describe()` and `summary(detail="full")` print the treated share
  per node (0.97 to 1 and 0.94 to 1 by fold) and the fold disagreement (0.03 and 0.14); the plain
  `summary()` does not (the owner says "The summary prints the target and these shares": true only
  of the full summary; note for X116). At n = 200 it runs with a `SparseInfluenceWarning`.
- Refusals (probe `f8.py`): the default learners raise `CapabilityError` (the default library is a
  `SuperLearner`, which selects by internal cross-validation); `n_folds=1`, `n_bootstrap=5` and
  `repeats=2` each raise `CapabilityError`. Owner: `longitudinal-tmle.md#learned-regimens` table.
- Not on the study route: `CausalStudy.identify` refuses a learned two-node regimen
  (`study.py:5850-5860`), so the example uses the engine.

### PR f0 (code, fix within the row): key the declared-mechanism qualifier by position

**Flag: this is a code change.** It changes support labels, not estimates.

- Change `longitudinal_support_key` so a declared factor enters `qualifiers` by role and node
  position, for example `known_treatment@1`, `known_censoring@2`, instead of its column name. On a
  held or time-to-event design use the node index the data layer already uses (`time>=k` is the
  generated censoring name; key it as `known_censoring@k`).
- Update rows `G21`, `G33.known`, `G45.mean_model`, `G45.hazard_model`, `G51.declared` to the new
  qualifiers, and check `tests/studies/support_cases.py` and any test that asserts a qualifier
  tuple.
- Tests: a witness that renaming every column of the `f6.py` SMART leaves the label `supported`,
  and a mutation control that keys by name and fails it; the same for one time-to-event row
  (`G51.declared`, a `TimeToEvent` with its time and treatment columns renamed).
- Checks: the fast suite (`pytest -q -n auto --dist loadgroup`), which recomputes every verdict
  from committed artifacts; no study regenerates (the change is to the key, not to a result). Add
  a line to the PR body that the label of a declared-mechanism fit no longer depends on column
  names.
- Open question 1 asks whether to do this in X112 or route it to X124.

### Edit (PR f, `longitudinal.md`)

1. **New H2 "Clustered units and survey weights"** after "Weight trimming, shorter histories, and
   node bounds" (before "Diagnostics", `:1013`). Opening: when customers of one account, or
   patients of one clinic, influence each other, declare the group in `cluster=`; the fit then
   counts groups, not people, for the standard error and keeps each group whole when it splits
   the rows. Example (probe `f2.py`; 0.08 s and 0.6 s at n = 600; runs at 200):

   ```python
   from cleverly.datasets import make_longitudinal

   clinics, _ = make_longitudinal(n=600, seed=3, cluster_size=50)
   clinic_study = CausalStudy(
       clinics,
       design=LongitudinalTreatment(
           outcome="Y",
           treatment=("A1", "A2"),
           baseline=("W1", "W2"),
           time_varying=((), ("L2",)),
           censoring=("C1", "C2"),
           cluster="id",
       ),
   )
   clinic_learners = dict(
       outcome_learner=LogisticRegression(max_iter=1000),
       pseudo_learner=LinearRegression(),
       treatment_learner=LogisticRegression(max_iter=1000),
       censoring_learner=LogisticRegression(max_iter=1000),
       n_folds=2,
       random_state=0,
   )
   plans = RegimeContrast({"always": 1, "never": 0}, reference="never")
   for variance in ("influence_curve", "jackknife"):
       clinic_fit = clinic_study.estimate(plans, cluster_variance=variance, **clinic_learners)
       difference = clinic_fit["ate_regimen[always vs never]"]
       print(variance, difference.ci, difference.reference_df, difference.support.label)
   ```

   (Confirm during implementation that `cluster_variance="influence_curve"` passed explicitly is
   accepted on the study route; `settings.md:132` gives it as the default. If not, write two
   calls.) Output: 12 clinics; default CI 0.165 to 0.504 on t with 10 degrees of freedom,
   `supported`; jackknife CI 0.141 to 0.528, `experimental`.
   Prose (borrowed, owner links `inference.md#few-clusters` and `#cluster-jackknife`,
   `longitudinal-tmle.md#clusters`): below 40 clusters the interval uses a t distribution with
   the cluster count minus 2 degrees of freedom; below 3 the fit reports no interval; a simulation
   study measured the always-versus-never difference down to 4 clusters on a two-time-point
   cross-fitted panel with dropout (6 in sample with one time point), so it reads `supported`
   here, while every other estimate, such as each plan's mean, needs 20 clusters before it does.
   The jackknife refits the whole analysis once per left-out clinic; it needs parametric models
   (logistic, linear, `GLM`), at least two clinics in every fold, and no bootstrap, and no study
   covers it yet, so it reads `experimental`. Link the
   [few-cluster study](../technical-reference/method-evidence/few-cluster-floor-cross-fitted-ltmle.md)
   and the [discharge to readmission tutorial](../examples/discharge-to-readmission.ipynb) (100
   teams).
   Weights paragraph, no example: `weights=` names a per-person survey weight, constant over that
   person's rows; every model and the standard error use it, as for a treatment given once
   ([data design](data-design.md#point-treatment)); a cross-fitted weighted end-of-study fit is
   covered by a study (link `cross-fitted-weighted-end-of-study-longitudinal-tmle.md`); weights
   estimated from the same data are flagged with `weights_estimated=True`, which changes no number
   and makes the label `experimental` (probe `f3.py`). Add `weights_estimated=` to the `LongPanel`
   table.
   Then shorten the bootstrap-section floor paragraph `:401-408` to its bootstrap-specific part
   (the percentile range below the floor; no study of its coverage there) and link the new
   section for the floors (R10).
2. **New H2 "Known treatment and dropout chances"** right after it. Opening: in a sequentially
   randomized trial the chance of each treatment at each time point is set by design; pass it so
   the fit uses it instead of a treatment model. Example (probe `f6.py`; 0.14 s at n = 2,000; a
   hand-built frame, so it runs at full size in the fast tier):

   ```python
   rng = np.random.default_rng(2)
   size = 2_000
   severe = rng.binomial(1, 0.5, size)
   first = rng.binomial(1, 0.5, size)
   stay_chance = np.where(severe == 1, 0.8, 0.9)
   stayed = rng.binomial(1, stay_chance).astype(float)
   responded = rng.binomial(1, 0.3 + 0.3 * first - 0.1 * severe).astype(float)
   second_chance = np.where(responded == 1, 0.6, 0.3)
   second = rng.binomial(1, second_chance).astype(float)
   recovered = rng.binomial(1, 0.2 + 0.2 * first + 0.15 * second + 0.2 * responded - 0.1 * severe)
   ...  # build trial with nan after dropout, a second retention column of ones, probability columns
   smart = LongitudinalTreatment(
       outcome="recovered",
       treatment=("first", "second"),
       baseline=("severe",),
       time_varying=((), ("responded",)),
       censoring=("stayed", "stayed_2"),
       treatment_probabilities={
           "first": {0: "first_0", 1: "first_1"},
           "second": {0: "second_0", 1: "second_1"},
       },
       censoring_probabilities={"stayed": "stay_chance", "stayed_2": "stay_2"},
   )
   ```

   followed by a `RegimeContrast({"always": 1, "never": 0})` fit with only outcome and pseudo
   learners, `cross_fit=False`, printing the difference, its interval and the label, and one line
   showing the summary's `Treatment model: known (declared)` (or `config.known_factors`). Keep
   the fence under about 30 lines; the `...` line above stands for four lines the implementation
   writes out (the probe script has them). **The label in the prose depends on PR f0**: with it,
   the fit reads `supported` (`G21`, the two-time-point SMART with declared treatment and
   retention, in sample); without it, these column names give `experimental`. If PR f0 does not
   land first, either name the columns `A1`, `A2`, `C1`, `C2` (worse for the reader) or print the
   label without a claim that it reads supported.
   Prose (borrowed, owner `longitudinal-tmle.md#known-node-mechanisms`): the mapping form, one
   probability column per level; a node you do not declare is still estimated; a declared zero
   for the arm a person took is refused, and so is a plan that needs an arm whose declared chance
   is zero; the cumulative bound `g_bounds` must admit the product of the declared chances
   (`g_bounds=(1e-8, 1.0)` when the products are small); beside non-constant weights pass
   `mechanism_law=` (link `data-design.md#known-chances-beside-weights`). Link the
   [known-node-mechanisms study](../technical-reference/method-evidence/known-node-mechanisms-ltmle.md)
   (pairs with R `ltmle`, a two-time-point SMART) and the
   [sequential offers tutorial](../examples/sequential-offers.ipynb), which declares a three-level
   offer. Replace the `LongPanel` table row's link to `data-design.md` with a link to this
   section, keeping `mechanism_law=`.
3. **`LearnedRegimen` example** in "Declare a dynamic rule" (`:304-318`). After the existing
   paragraph, add (probe `f7.py`; 0.37 s at n = 2,000; runs at 200):

   ```python
   from cleverly.longitudinal import LTMLE, LearnedRegimen

   learned = LTMLE(
       regimens=LearnedRegimen(),
       outcome_learner=LogisticRegression(max_iter=1000),
       pseudo_learner=LinearRegression(),
       treatment_learner=LogisticRegression(max_iter=1000),
       censoring_learner=LogisticRegression(max_iter=1000),
       n_folds=10,
       random_state=0,
   ).fit(
       frame,
       outcome="Y",
       treatment=["A1", "A2"],
       baseline=["W1", "W2"],
       time_varying=[[], ["L2"]],
       censoring=["C1", "C2"],
   )
   print(learned["ey_regimen[learned regimen]"].ci)
   print(learned.learned_regimen.describe())
   ```

   (`frame` here is still the first fence's `make_longitudinal(n=2_000, seed=11)`: no fence
   between `:12` and `:304` rebinds it. Check that again after PR c inserts its section, which
   uses `prices`, not `frame`.) Output: 0.735 to 0.811, `supported`; the record says the rules
   treat 0.97 to 1 of the people at risk at the first time point and 0.94 to 1 at the second, and
   two folds' rules disagree on 3% and 14% of rows. Reading: the learned rules treat almost
   everyone, so the value is close to always-treat (0.780 in `truth`). Prose: the fit needs your
   own single learners, because the default library chooses among models by an internal
   cross-validation that would see each fold's own rules; it refuses `n_folds=1`, `n_bootstrap=`
   and `repeats=`; it is fitted with `LTMLE` directly, not through a study. Keep the existing
   link to the owner table for the rest.

Size: about 120 lines added, 8 removed.

## 5. Part (g): plots, diagnostics and links

### Re-check

- **L-6: holds.** `longitudinal.md` Diagnostics (`:1013-1076`) neither links balance over time
  (`assessment.md#balance-when-treatment-repeats-over-time`, `:461-513`, which shows
  `covariate_balance` on a longitudinal fit) nor names `planned_refits`, `sample_limit=` or
  `checkpoint=`. Probe `g3.py`: on the page's first fit, `planned_refits()` without an estimand
  raises `CapabilityError` ("estimand 'ate' was not requested in this fit"); with
  `estimand="ate_regimen[never vs always]"` it returns the count, and `refute(..., sample_limit=500)`
  runs on 500 of 2,000 units and says so in its summary.
- **L-7: holds.** No longitudinal plot beyond overlap, weights, learners and calibration. Probe
  `g1.py`: `cleverly.plotting.bootstrap(result)` on the bootstrap fence's fit (0.6 s; note
  "the histogram shows the bootstrap replicates, and the curve is a normal density ... for
  comparison only"), `influence(result)` (0.01 s; "Kish effective count: 25 of 300 rows"),
  `repeats(repeated)` (0.01 s; "each point is the estimate from one fold split"), `curve(means)`
  (0.04 s; on the `RegimeContrast` fit it draws only the differences: "The fit estimates only the
  differences between regimens, so no regimen's own curve is drawn").
- **S-5 / "S-7": resolved** by #789 (`survival.md:187-197` grid figure on `risks`, `:340-356`
  exact figure, `:315-333` refute example). The optional hazard-curve figure is not worth a fence.
- **X-1: holds** (grep of `examples/` links in both pages: only `sequential-offers`,
  `discharge-to-readmission`, `longitudinal-survival`). Topics confirmed in the notebook sources:
  `separable-effects` (Separable), `weekly-outcomes` (Repeated, SDR, IPSI),
  `model-based-over-time` (parametric g-formula and blip models), `sequential-pricing` (dose
  shifts; linked in PR c).
- **N-1 (new): holds.** `longitudinal.md:569` says the result keys are `ey_regimen[d @ t=h]` and
  `ate_regimen[d vs ref @ t=h]`. Probe `g2.py`: the page's `RegimeContrast` fit `means` reports
  only the three `ate_regimen[...]` keys; a `RegimeMean` fit reports the `ey_regimen[...]` keys.
  `truth` holds both.

### Edit (PR g, both pages)

- `longitudinal.md` Diagnostics, after the refute paragraph (`:1056-1064`): two sentences. "To
  check that weighting balanced the covariates at each time point, among people with the same
  earlier treatments, call `covariate_balance(result)`, as
  [Balance when treatment repeats over time](assessment.md#balance-when-treatment-repeats-over-time)
  shows. A refutation refits the whole analysis many times, which on a long panel is the costliest
  call on this page: `planned_refits(estimand=...)` counts the refits first,
  `refute(..., sample_limit=...)` runs on a random sample of people, and `checkpoint=` with
  `progress=` saves each draw as it finishes so a stopped run resumes
  ([Try to break the result](refutation.md))." No fence (the page's `result` at that point is the
  IPSI fit, which would make an example fragile). Link refutation headings "Count the refits
  before a long test", "Save the draws as they finish", "Refute a sample of a large fit" only if
  the link test accepts them as headings meant to stay; otherwise link the file (R14).
- `longitudinal.md` plots, one call and its question per section, all qualified:
  - after the bootstrap fence (`:484`): `cleverly.plotting.bootstrap(result)` with "Is the
    bootstrap distribution close to normal? The histogram shows the 20 resampled estimates and a
    normal curve for comparison." Put `import cleverly.plotting` in this fence.
  - after "The influence report" table: `cleverly.plotting.influence(result)`, "how few rows
    carry the interval"; the note gives the effective count (25 of 300 here).
  - after the repeats fence (`:943`): `cleverly.plotting.repeats(repeated)`, one point per fold
    split.
  - after the repeated-outcome fence (`:564`): `cleverly.plotting.curve(means)` and "on this
    `RegimeContrast` fit it draws the difference at each time with its interval and band; a
    `RegimeMean` fit draws each plan's curve". Fix N-1 in the same edit: result keys row reads
    "`ate_regimen[d vs ref @ t=h]` from `RegimeContrast`, as here, and `ey_regimen[d @ t=h]`
    from `RegimeMean`".
- X-1 links, one sentence each: `survival.md` "Separate a treatment's effect on two events"
  (`:660`) → [separable effects tutorial](../examples/separable-effects.ipynb); `longitudinal.md`
  "Repeated outcomes", "Fit the sequentially doubly robust estimator" and "Estimate an incremental
  intervention over time" → [weekly orders](../examples/weekly-outcomes.ipynb) (one sentence in
  the repeated-outcome section naming all three, and a short pointer in the other two);
  "Simulate the parametric g-formula" and "Estimate structural blips" →
  [three offers after discharge](../examples/model-based-over-time.ipynb).

Size: about 30 lines across both pages.

## 6. PR grouping and order

One PR per part, plus one code PR, because each part is a separate reader topic, each needs its
own review, and the longitudinal parts would otherwise produce one 300-line diff that a reviewer
cannot check against code in one pass. Nothing is small enough to merge into a neighbour except
X-1's tutorial links, which go into the PR that writes the section they belong to where one
exists (`sequential-pricing` into PR c) and into PR g otherwise.

| order | PR | branch | pages | depends on |
| --- | --- | --- | --- | --- |
| 1 | PR c: dose shifts over time | `claude/x112-c` | `longitudinal.md` | none |
| 2 | PR d: trend-line summaries | `claude/x112-d` | both, plus the link in `msm-projections.ipynb` | after c (same page) |
| 3 | PR e: other estimators of a risk curve | `claude/x112-e` | `survival.md` | none; can be built in parallel with c and rebased after d |
| 4 | PR f0: support key by node position (**code**) | `claude/x112-f0` | `src/cleverly/_support.py`, `_support_rows.py`, tests | none; can be built in parallel |
| 5 | PR f: clusters, weights, known chances, learned plan | `claude/x112-f` | `longitudinal.md` | after d (same page) and f0 (the label claim) |
| 6 | PR g: plots, diagnostics, links | `claude/x112-g` | both | last, because it re-anchors in sections c, d, e and f touch |

## 7. Checks (every docs PR)

- `python -m tests.prose`, judge each finding, `python -m tests.prose --update`, and
  `accepted: <reason>` in `tests/prose-report.md` for each retained finding.
- `pytest -q tests/unit/test_documentation_runtime.py -k "user-guide/longitudinal.md or
  user-guide/survival.md"` (the exact parametrize ids; the plan-review of (b) caught a broader
  `-k` that selected `longitudinal-tmle.md`), `tests/unit/test_documentation_links.py`,
  `tests/unit/test_documentation_examples.py`. PR d also runs
  `pytest -q tests/unit/test_documentation_runtime.py -k msm_projections` because it edits the
  notebook's markdown.
- `nox -s docs` (the `-W` build); `ruff format` over the tree (it formats Markdown fences).
- The fast suite as the handoff gate for PR f0; for docs PRs the targeted tests above plus the
  fast suite if time allows.
- Reader review: PR c, d (survival section), e and f each add a new section, not a whole-page
  rewrite; run the section reader review (persona on the reader view of the section) on c and f,
  which are the largest, as part (b) did. Check each paragraph against the six-sentence rule.
- Before writing any refusal, label or study sentence, re-read it off the owner named in this plan
  (borrowed-facts rule), and run the search the guide asks for: the method names with "refuse",
  "interval", "experimental", "has not run".

## 8. Open questions

1. **PR f0 routing.** The label defect (declared-mechanism labels depend on column names) is code.
   `scope.md` sends code findings to X124; the brief and `progress.md` treat them as
   fix-within-row. Confirm X112 owns PR f0. If it goes to X124, PR f either waits or prints the
   label without claiming `supported`.
2. **Is the name-keyed qualifier intended?** If a maintainer meant the qualifier to name exactly
   which nodes are declared, the position-keyed form keeps that meaning; confirm no row relies on a
   partial declaration matching by name.
3. **Move or copy the dose-interval paragraphs** (`:423-439`) out of the bootstrap section (PR c,
   item 2). This plan moves them and leaves a pointer; a reviewer may prefer to keep them where
   readers of the bootstrap section look.
4. **Heading rename** "Longitudinal MSM projections" → "Summarize several plans with a trend
   line" touches `msm-projections.ipynb`. Keep the old heading if notebook edits are out of scope
   for this row.
5. **Owner-page notes for X116** (not edited here): `longitudinal-tmle.md:1915-1920` says the
   summary prints the learned-rule shares (only `summary(detail="full")` does);
   `parametric-gformula.md:230` says the study "fits no survival outcome" beside the competing-risk
   row `G29.g3`; `longitudinal-tmle.md:873` says the learned-density arms of `mtp-pricing` "publish
   as reporting" while row `G40.tau3` labels such a fit `supported` (probe `c2.py`,
   `ratio="density"`): the wording should say which it means (publication policy or label).
