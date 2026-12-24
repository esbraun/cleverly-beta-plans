# X314 independent review of plan rev 2

**Verdict: amend, then review again. The plan may not proceed to its main (registered) run.**
1 blocker, 2 majors, 3 minors.

The D and W extension pilot may finish and be read: no finding touches those two laws. The implementation gets its
own review later. Read: [plan](plan.md) rev 2 and the later [extension](extension.md) and [sizing](sizing.md) at plans
92b744d70; library `codex/x314-harness` @ e8935ffeb594; the frozen 400-draw pilot at plans 11b74042d4ff. No extension
draw was read. The findings were formed before opening the row's earlier reviews, none of which raises 1 to 3.

In short: most of the sparse-law shortfall the plan sets out to label comes from the propensity bound and not from
weight concentration, and the 0.07 cutoff marks most ordinary fits at n = 1,000 to 2,000, which the study cannot see.

## Findings

### 1. Blocker. On law S the propensity bound is active, and it causes most of the reported shortfall

The low-stratum propensity is .0065. The default bound is $5/(\sqrt n\log n)$ (`utils/bounds.py:179`), which is
.00953 at n = 4,000, .00622 at 8,000 and .00408 at 16,000. So the bound lies above the truth at the first rung, 4% below it
at the main size, and clears it only at the last. The library's own page says that a fit with an active bound is outside
the theorem-backed contract (`docs/technical-reference/dr-tmle/targeting.md`, "The bound-inactive scope"). The plan never
mentions the bound for S, and calls the ladder "the same model as the sample grows".

Evidence, each on the pilot's own draws:

- `result.diagnostics.corrections().contract` reads `bound-active` on all 40 of the first 40 S draws and all 12 of the
  first 12 at n = 4,000. The median share of rows with a fitted propensity below the bound is 5% and 33%.
- In the pilot, 168 of the 204 stalled S draws carry the truncation warning, against 39 of the 196 others.
- I refitted all 400 S draws with the same samples, folds and learners and `g_bounds=(1e-4, 1 - 1e-4)`. The
  shipped setting reproduced the pilot's stored numbers exactly on the draws checked.

| S, n = 8,000, 400 paired draws | shipped bound | loose bound |
| --- | ---: | ---: |
| stalled exits | 204 | 1 |
| fits not converged | 108 | 0 |
| ATE: median SE / SD (99% bootstrap) | .841 [.769, .926] | .913 [.834, 1.010] |
| EY1: median SE / SD | .820 [.751, .911] | .917 [.840, 1.015] |
| ATE: mean and RMS SE / SD | 1.448, 1.880 | .921, .929 |
| ATE fits with an SE over twice the median | 107 | 0 |
| ATE largest SE | .404 | .086 |
| ATE and EY1 coverage | .930, .930 | .930, .938 |

(Ratios are on the original scale, so EY1 differs slightly from the pilot table.) One draw shows the size of it: on draw 3
the EY1 SE falls from .302 to .058 while the estimate moves from .592 to .598.

What this means:

- The scope's "SE four times the median" fits, the stalls and about half of the median gap come from solving the
  mechanism equation against the bound. A warning that says "few observations carry much of an arm's weight" gives the wrong
  cause for them. They may be an estimator or solver defect, which the standing rules fix before any study.
- What is left with the loose bound is a median ratio near .92. At 400 draws its interval still reaches 1, and coverage did
  not measurably improve. A real concentration shortfall may remain, but it is smaller than the plan assumes and not yet
  established.
- The detection gate would pass whatever the cause, so a registered S result would support the wrong claim. It would also need
  a rerun if diagnosis changes the solve.

Fix, before the declaration:

1. Diagnose the bound-active solve: which equation stalls, why the SE inflates, and whether the reported curve matches the
   constrained equation actually solved. Fix a defect in this row, or name its owner.
2. Report S by contract state, exit and convergence. Add a paired arm with an inactive bound, so that concentration and
   truncation are read separately. Declare the bound in each law.
3. Drop "same model" for the ladder, or make the bound inactive at every rung.
4. Decide what the label says on a bound-active fit. If truncation is the cause, the reason text must say so.

The loose bound is a diagnostic here, not a proposed default. I did not derive the cause of the inflated SE.

### 2. Major. The 0.07 cutoff marks most ordinary cross-fitted fits at common sample sizes

$T>.07$ is $1/c-1/m>.0049$. The effective count must therefore exceed 67 at $m=100$, 145 at $m=500$, 170 at $m=1{,}000$ and
204 in the limit. The shipped cross-fitted floor is 20, so the check is a floor three to ten times higher. I ran the branch's
estimator, 150 draws per row, both nuisance models correctly specified:

| law | n | ATE fits labelled | coverage, all fits | coverage, labelled fits |
| --- | ---: | ---: | ---: | ---: |
| `canonical-drtmle` law and fit, `both_correct` | 1,500 | 77% | .920 | .913 |
| same | 3,000 | 7% | .920 | 1.000 (10 fits) |
| logit propensity .8W1 + .4W2 − .4W3, normal W | 1,000 | 94% | .953 | .950 |
| same | 2,000 | 74% | .953 | .955 |

With 150 draws a coverage has a standard error of about .02, so these rows show label rates, not calibration. For
calibration, the registered `drtmle-foldwise-n1500` study covers at least .951 on the same canonical law with correct
nuisances, over 2,000 draws, using the foldwise fit. Most fits of that law would now read experimental. S at 16,000 is the same case
inside this study: 400 of 400 labelled, median ratios .966 and .972, coverage .953 and .950. So is SW, with ratios 1.05 and
1.01.

The plan says that "a powered high-yield comparison on good overlap is essential", but tests yield only on D and W, at n = 8,000
with propensities in [.25, .75]. The [evidence audit](evidence-audit.md) leaves the label rate on the standing
studies unknown. That is a loss of support users would meet, so it must be measured and stated.

Fix: measure the label rate on the standing DR-TMLE laws at their registered sizes, on development draws, and add a gated yield
cell at moderate overlap and n between 1,000 and 2,000. If the rate stays near these values, change the rule under finding 3.

### 3. Major. No gate can tell the proposed rule from very different ones

Largest and smallest values over the pilot's gated settings, taking the worse of the two vectors and the worse arm:

| setting | $T$ | effective count |
| --- | --- | --- |
| S, SW (must be labelled) | .132 to .484 | 4 to 56 |
| D, W (must be unlabelled) | .0145 to .0221 | 1,431 to 1,948 |

Every cutoff from .023 to .131 gives the same decisions on all of these fits, and so does a plain count floor anywhere from 57 to
1,431. The all-labelled and never-labelled mutations fail, but a cutoff three times stricter or almost twice as loose passes.
The study would therefore validate neither .07 nor the flat subtraction, and could not show that $T$ adds anything to a higher
floor. The derivation is right as algebra, but it measures the response to a unit perturbation of every weight. The plan
says itself that this has no link to the 7% tolerance. So the cutoff has no theoretical support and no empirical support.

Fix:

1. Relate the statistic to the error that matters. For residuals with kurtosis $\kappa$, independent of the weights, the relative SD of the variance
   estimate is about $\sqrt{(\kappa-1)/c}$, and that of the SE half of it. This is the standard fourth-moment calculation, and
   it gives a scale for a floor on $c$.
2. On separate development draws, run laws that fill the gap (effective counts of about 20 to 400, several arm sizes, bound
   inactive). Read the SE ratio and coverage against $c$ and $T$, then fix the rule and compare it with a plain floor.
3. Register at least one cell on each side near the chosen boundary, and mutations at half and twice the cutoff that must fail.

This is a new design on development draws, not tuning on certification draws, and plan section 9 already asks for it if the
threshold fails.

### 4. Minor. SW does not show that the label finds a short interval

SW is calibrated in the pilot (ratios 1.05 and 1.01, coverage .950 and .940). Its .99 label gate shows that the rule detects
concentration, not a shortfall. Say so in the gate table and docs. The scope's criterion for a wrong propensity then
rests on W and on the exact laws.

### 5. Minor. Name the exposure the label does not cover

L reads −1.09 SD of ATE bias and .800 coverage with 1 label in 400. The plan handles this correctly as a negative control. The reader pages
should say next to the new warning that a clear check says nothing about this bias.

### 6. Minor. The sizing assumes a different S

Law S has no calibration gate, so its .999 detection rate survives finding 1. If the fix adds S or boundary cells with
calibration gates, recompute the family and joint bounds with them. Dispersion .80 does not describe the
present S, whose RMS ratio is 1.9.

## Claims checked

| Claim | Verdict |
| --- | --- |
| Curve, signs of both corrections, shared-substitution difference $D_s-D_g$ | Right |
| Both exact laws give SD ratio 1 | Right, by the identity in section 2 |
| Three-cell H1 counterexample: $(5,2,4)$ to $(45/11,26/11,4)$, 7 to 743/121 | Right, recomputed by hand. It rules out a general shared substitution |
| Remainder linear in one error; H1, H2, known mechanism; no new claim | Right, and consistent with `guide/linear-remainder-audit.md`. L is the needed non-H1 cell |
| $T$ is the RMS of the stated derivative | Right. Its use as a cutoff is finding 3 |
| $c=36.6$, $T=.164$ at the expected S counts | Right |
| 4,373 of 4,400; 2,286; 4,054 to 4,243 of 4,356; .00165 per ratio; .9736; .9379 | All reproduced |
| Numbers, points and curves do not move | The pilot's bypass check supports it. The implementation review owns the rest |
| Code anchors at b8da26d12e79 | The dozen opened match the plan |
| Benkeser et al. (2017) locators | Not reread: the journal and PMC are blocked here. The formulas agree with the library's theorem page |
| Nuisance standard | No breach. No learner is inspected, certified or shipped |

Plan section 9. Question 1: no, on the evidence above the threshold does not leave useful unlabelled inference at common sizes.
Question 2: agreed, the shared substitution is not licensed.

## How to reproduce

Library e8935ffeb594, Python 3.13, one BLAS thread per process. Development fits only, no registered stream.

- Finding 1: `phase_jobs("pilot")` in `tests/studies/drtmle_sparse_support.py` gives each S draw's seeds. Build the sample with
  `draw("S", 8000, draw_seed)` and the fit with `estimator("S", 8000, fold_seed)`, both in
  `drtmle_sparse_support_laws.py`, adding `g_bounds=(1e-4, 1 - 1e-4)`. Compare with `S-*.json` of the pilot. Intervals are
  10,000 paired resamples.
- Finding 2: `canonical_drtmle.draw_from_seed("both_correct", n, 910000 + s)` with `fit_cleverly`, s = 0 to 149. The second law
  has three standard normal covariates, outcome logit −.3 + .5A + .6W1 − .4W2 + .3W3, logistic nuisances with `C=1e4`,
  linear signed reductions, a logistic reduced treatment fit, seeds as above and default folds and bounds.
- Finding 3: the `arms` block of each S, SW, D and W pilot record.

## X314 responses to the six findings

These are prospective decisions for [plan rev 3](plan.md). They do not clear the hold. The owner of all six items is Codex X314.

| ID | Decision | Where and why |
| --- | --- | --- |
| 1 | Adopt | §§1–5, [derivation and archived tally](bound-analysis.md), [solver scope](solver-scope.md). The open equation is the mechanism moment on all 108 missed final solves. Large SEs persist even on some closed solves. Fix the actual likelihood mismatch before further studies. Compare original and repaired stopping on paired data, cross both with both bound policies throughout the ladder and decompose the variance. Expose bound proximity separately. Establish point identity of the warning on the same solver, disclose any solver-induced movements separately and never dismiss them as labelling. |
| 2 | Adopt | §5 and [development design](boundary-design.md). Measure actual impact by standing-law specification. Include ordinary moderate samples and a fresh n = 1,500 foldwise gate for clear yield and both all-fit and clear calibration. The .07 rule remains only a comparator. |
| 3 | Adopt | §§2, 4 and 5 with [fixed candidates and decision protocol](boundary-design.md). Condition explicitly for the fourth-moment argument. Compare against plain floors across two arm-size regimes and S. Qualify on separate data. Require near-boundary switch mass and failed mutations. Prefer a floor absent demonstrated incremental benefit. |
| 4 | Adopt | §§5 and 7. SW is a concentration check only. Keep W and the exact laws for wrong-propensity inference. |
| 5 | Adopt | §§5 and 7. Pair the warning with an explicit non-H1 bias limitation. Keep L as a control with no requirement for detection by a support count. |
| 6 | Adopt | §5 and [sizing and stop rules](boundary-design.md#sizing-and-stop-rules). Freeze a complete new gate inventory, distinct conditional denominators and empirical dispersion for each applicable ratio. Include both bound policies, nearby cells and every added event. Treat solver changes as requiring new inputs unless equivalence is proved. Do not use the historical search to select a budget. |
