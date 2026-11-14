# Fix-16 plan review 2 (rev 2)

**Verdict: amend then implement.** Rev 2 resolves every rev 1 finding as written. The weighted-classification
identity holds exactly, at a point and at every longitudinal treatment and retention node. Two new
blockers stand. Law SW's weight is so variable (Kish ESS 13% of n) that a correct implementation
fails the gated n = 1,000 cell and very likely the n = 4,000 calibration band. And the longitudinal
half of the site inventory misses an LTMLE path that silently changes the estimand, plus a
support-key reader.

Counts: 2 blockers, 5 majors, 5 minors, 3 nits.

Code read at `80895cf`. Scratch scripts are in
`/tmp/claude-0/-home-user/651577b5-31c1-5d21-81c4-dc89927b52f1/scratchpad/review2/`:
`sw.py` (law, truth, identity), `fitsw.py` (an emulation of the `"sample"` route inside the shipped
estimated path), `mc.py`, `mc2.py`, `mc3.py` (Monte Carlo), `big.py` (n = 10^6 oracle fits), `power.py`
(family pass probability) and `longid.py` (longitudinal identity). Run each with
`cd /home/user/cleverly-tmle && PYTHONPATH=. .venv/bin/python <script>`. The parent may delete them
after reading.

The emulation (`fitsw.py`, `TiltClassifier`) is a sklearn classifier that receives the fit's
`sample_weight` w, forms v = w / g0(A | W) from W2, fits an unpenalised logistic regression of A on
(W1, W2) with weights v, and predicts normalize(g0 r̂). Passed as `treatment_learner` with no
declaration, it runs through the shipped estimated branch: same folds, the same `g_bounds="auto"`
at the Kish ESS, and the same curve. That is the planned route minus the bookkeeping.

## Rev 1 findings

| finding | resolved? | note |
| --- | --- | --- |
| B1 interval condition, misspecified gate | **resolved** | section 3 states the product condition; the misspecified `"sample"` cell is reporting |
| B2 control powerless | **resolved** | Law SW control bias −0.153 at n = 10^6 (`big.py`); bias/SD −6.0 at 4,000 and −10.1 at 16,000 (`mc.py`, R = 400). The gated cells now fail instead (new B1) |
| M1 DR-TMLE, AdaptiveIPTW, slabs | **resolved** | refusals, `TiltedPropensity`, assertion at `_nuisance.py:2862, 3020, 3083`. SDR fold mechanisms go through `fit_mechanism` with `fit_rows` (`longitudinal/sdr.py:435-495`), which W10 covers |
| M2 site classification | **point: resolved; longitudinal: not resolved** | point needs two corrections (new M4); longitudinal sites missing (new B2, M3) |
| M3 entries | **resolved** | spot-checked `study.py:597-605, 1231-1238, 1446, 1751, 1848`, `causal_data.py:1637`, `longitudinal/data.py:542, 1333`, `panel.py:100, 462` |
| M4 long-horizon sites | **resolved** | the refusal run is the inventory |
| M5 sizing and budget | **partly** | R = 2,800 is right for four perfectly calibrated cells (family 0.964, `power.py`). On Law SW as declared, the family pass probability is about 0 at any R (new B1). The budget overestimates: 0.14 s wall per fit at n = 16,000 on 4 workers |
| M6 training masks | **resolved** | trainable classifier and three mutations. See n3: the existing `CellMeanClassifier` must not be reused |
| M7 plots and operations | **resolved, except** the omitted-variable benchmark (new M4) | the plot table matches `plotting/__init__.py:49-67` |
| M8 docs, causal reading | **resolved** | |
| M9 weight regression | **resolved** | identity verified (new findings section (a)) |
| m1, m2, m4, m6, m7, n1 | **resolved** | |
| m3 retention parents | **resolved**; per-plan evaluation is new (M2) | |
| m5 0/1 declarations | **resolved**; edge semantics in new m1 | |

## Checks that pass (no finding)

- **Identity, point.** P_v(A = a | W) = m(a, W) / Σ m, so normalize(g0 r) = g_w. On Law SW, MC with
  10^7 draws: P_v(A = 1 | W1 ∈ bin, W2) = 0.4623, 0.7003, 0.8648 against expit(0.8 + W1) = 0.4626,
  0.7006, 0.8641, with W2 = 0 and 1 alike. The rev 1 review checked `point_frame(2)` to 1.1e-16.
- **Identity, longitudinal** (`longid.py`, `smart_frame(censoring=True)`,
  w = (1 + L0)(1 + 2 A1)(1 + C1 L1 (1 + A1)), a function of observed data). The maximum
  |normalize(g0 r) − P_w| is 0 at A1 | L0, 0 at C1 | (L0, A1) and 1.1e-16 at A2 | (L0, A1, L1) on
  the rows at risk.
- **r(1 | W) on Law SW.** m = w, and r(1 | W) = e^{0.8+1.3 W1} / (e^{0.3 W1} + e^{0.8+1.3 W1})
  = expit(0.8 + W1). A main-terms logistic on (W1, W2) is correctly specified.
- **Truth.** Psi(P_w) = 0.462866 by quadrature, 0.462906 by 10^7-draw MC. The unweighted ATE is
  0.234120, so the guard has a margin.
- **Control power.** Large-n control bias −0.1529 (n = 10^6, `big.py`). Its spread is 0.0261 at
  4,000 and 0.0153 at 16,000, giving bias/SD −6.0 and −10.1. The 99% interval lies outside ±0.25 SD
  with power ≈ 1 at any R ≥ 400. `"sample"` with the misspecified outcome learner has bias −0.0022
  at 10^6, so the reporting cell does show the reading as the cause.
- **Plots table.** Complete against `__all__`.
- **Placebo `"target"` and simulated confounding carrying `law`.** Both correct. The placebo A′ is
  independent of (W, A, Y), and Bayes' rule holds for A_sim as for A.
- **No weight-based bootstrap or internal reweighting** builds weighted data from a declared
  unweighted container. Frequency merging (`longitudinal/frequency.py:174`) works on internal arrays
  and excludes weighted data (`estimator.py:6513`). The new refusal cannot fire inside a shipped
  replicate.

## New findings

### B1 (blocker). Law SW's weight makes the gated n = 1,000 cell fail by design, and likely n = 4,000; the declared red-cell reading would mislabel it

Evidence. w = exp(0.8 A + A W1 + 0.3 W1) has a Kish ESS of 0.133 n (`sw.py`, 10^7 draws), so
n = 1,000 carries about 133 effective rows. `g_bounds="auto"` resolves at that ESS
(`tmle.py:4742-4750`, `utils/bounds.py:123-151`) to 0.089 at n = 1,000. Under P_w, g_w(0 | W) falls
below 0.01 at W1 > 3. Gated cell (`"sample"`, correct outcome learner, correct tilt classifier,
5-fold), `mc2.py`:

```text
n=1000  R=1600 bias/sd=-0.191±0.025 SEratio=0.809 cov=0.868 exkurt=0.32 cvSE=0.298
n=4000  R=2400 bias/sd=-0.147±0.020 SEratio=0.944 cov=0.934 exkurt=-0.11 cvSE=0.116
n=16000 R=1600 bias/sd=-0.053±0.025 SEratio=0.997 cov=0.951 exkurt=0.06 cvSE=0.064
```

(`mc.py`, an independent R = 400 run, gave 0.790 / 0.870 at 1,000 and 0.992 / 0.960 at 4,000.)
`power.py` normal approximation under the registry rules: 99% bias interval within ±0.25 SD
(`inference.py:168-196`); exact coverage floor 0.90; calibration band [0.93, 1.07] and coverage band
[0.92, 0.98]. With the measured cell parameters:

```text
R=2800 family=0.000 1000:0.000 4000:0.043 16000:0.988
R=4400 family=0.000 1000:0.000 4000:0.100 16000:1.000
```

The n = 1,000 cell fails even the performance verdict: the coverage lower bound is below 0.90 and the
SE ratio is under the 0.80 sanity band. No R reaches a family probability of 0.95. The declared
red-cell reading ("a calibration red at n = 1,000 only ... is a small-sample shortfall labelled in
the support row") conflicts with `guide/studies.md` "Red cells". That rule allows a finite-sample
label only when the 99% SE-ratio interval contains 1 and coverage is consistent with 0.95. A ratio
of 0.81 does neither, and n = 4,000 at 0.944 would block the merge under "any other red".

Remediation. Lower the weight's dispersion before declaration and keep the control powered. Halving
every coefficient, w = exp(0.4 A + 0.5 A W1 + 0.15 W1) and so r(1 | W) = expit(0.4 + 0.5 W1), gives
an ESS of 0.65 n. The gated cell then reads SE ratio 1.007 / coverage 0.949 at n = 1,000 and
1.019 / 0.956 at 4,000 (R = 1,000, `mc3.py` with `WSCALE=0.5`). The control's bias is −0.0316 at
n = 10^6, which is −1.0 SD at 1,000 and −2.0 SD at 4,000, still far outside the margin. Truth 0.3304
against an unweighted 0.2341. In the design test, measure the gated cells at the declared size
(guide "Sizing", last bullet), report the ESS, and size R from the measured SE ratio, kurtosis and
SE spread, not from perfect calibration. Restate the red-cell reading in the guide's terms.

### B2 (blocker). Longitudinal readers that the site table misses: LTMLE converts an odds tilt with g0 into a known policy, and `_known_factors` writes known-mechanism support qualifiers

Evidence.
- `longitudinal/estimator.py:5061-5097` (`LTMLE._resolve_tilts`). A plan with a tilt node whose
  treatment is declared becomes a **known stochastic policy** built from
  `known.treatment_at(time)` (line 5095), with `node_factors=()`. Under `"sample"` the check at 5093
  passes, because the node is declared. The fit then targets q_δ(g0) instead of q_δ(g_w), as a
  known policy with no mechanism term. That is a different estimand, and the result is silently
  wrong. Section 4 covers the point incremental (`mechanism_known=False`) and IPSI's
  `known_treatment_nodes`, but not this path. W8 is point-only and W10 static, so no planned test
  catches it.
- `longitudinal/estimator.py:1516-1527` (`_known_factors`) lists every declared node. It feeds
  `classify_longitudinal_fit(..., known_factors=...)` (5745, 5828), which puts them in the support
  key's `qualifiers` (`_support.py:990-993`), and the summary's known-factors note
  (`longitudinal/_summary.py:117, 166, 957-962, 1041-1044`). A `"sample"` LTMLE would match
  known-mechanism evidence and print that its mechanism is known. That is an unsupported claim, the
  longitudinal counterpart of `_support.py:782`, which the plan does handle.

Remediation. Under `"sample"` with weights, `LTMLE._resolve_tilts` refuses with `LTMLE_TILT_REFUSAL`
(the redirection to IPSI, which estimates the tilt with its mechanism term, is already that refusal's
alternative). `_known_factors` reads a per-node predicate (declared and not a `"sample"` weighted
node). Add a W10 case for each: an LTMLE `Incremental` under `"sample"` is refused, and the
`"sample"` LTMLE support key and summary carry no known factor.

### M1 (major). A `treatment_learner` that ignores `sample_weight` silently returns ĝ_w ∝ g0², wrong even for W-only weights

Evidence. `fit_on_rows` calls `fit_learner(..., warn_unweighted=False)` (`_nuisance.py:1340-1347`).
A learner whose `fit` takes no `sample_weight` is fitted unweighted with no warning
(`learners/_fitting.py:249-260`). Under `"sample"`, that fit gives r̂ = P(A | W) = g0, so
ĝ_w = normalize(g0²). The error then appears where the readings coincide: with W-only weights the
truth is g_w = g0. On the ordinary estimated path the same learner estimates P instead of P_w, a
smaller error. `data/weighting.py:42-44` says such learners "warn at fit time", which is not true on
this path. The package already refuses this case for a weighted classification that defines its
target: `interventions/learned.py:574-605` (`_unweighted_member`, members of a `SuperLearner`
included).

Remediation. Under `"sample"` with weights, refuse a `treatment_learner` without `sample_weight`
(reuse `_unweighted_member`) before any learner, with the alternative "pass a classifier whose fit
takes sample_weight". Add it to W11. A mutation in W4 already covers the unweighted fit. This also
needs a refusal test.

### M2 (major). The tilted retention factor must be evaluated per plan, and the plan does not say how

Evidence. The estimated retention factor is predicted at each plan's treatment history
(`sequential.py:1649-1657`, `history_design(time, treatment=plan.values, include_current=True)`).
The known factor is one row array broadcast to every plan (`sequential.py:1505-1509`). Under P_w the
retention depends on the treatment whenever w reads it, even when r0 does not. On the SMART law with
the `longid.py` weight, P_w(C1 = 1 | L0 = 0, A1 = 0) = 0.789 and P_w(C1 = 1 | L0 = 0, A1 = 1) = 0.857,
while r1 = 0.75 for both. Section 4 writes "r0_t r̂_t / Σ" with no design. r̂ can be predicted at a
plan's history, but r0 exists only at the observed row. Static regimes read followers only, so W10
cannot tell the two choices apart. IPSI and stochastic plans read non-followers.

Remediation. State the evaluation. Recommended: r̂ at the plan's history design (as the estimated
path does), and r0 at the observed row, which is the same convention as the shipped known treatment
factor (`declared[rows, plan.arm(time)]`, 1430-1434). Alternatively, refuse plans that read
non-followers' retention under `"sample"`. Add a W10 witness where the plan reads a non-follower,
with a mutation that predicts r̂ at the observed design.

### M3 (major). Other longitudinal sites missing from section 4

Evidence. Each reads `known_mechanisms` or a declared node and has no decision:
- `longitudinal/gformula.py:1046-1093` (`declared_natural`): the g-formula draws natural treatment
  from the declared g0 for every unit. Section 2.1 item 3 puts "the g-formula's natural draws" in
  scope, but no code site or test follows. Under `"sample"` the draw must come from g_w. Either
  compose normalize(g0 r̂) at the node, or drop the declaration there so that the
  natural-treatment model is fitted by weighted loss.
- `validation/_interpretation.py:350-359, 402-424`: the longitudinal refutation fingerprint drops
  `treatment_learner` and sets `known_mechanism=True` whenever every node is declared.
- `validation/_markov_placebo.py:393-430` (`placebo_known_mechanisms`): the longitudinal placebo
  re-declaration needs a `law`, as `refute.py:4650` does.
- `sensitivity/_simulated_confounding_longitudinal.py:768-771` (`_flipped_declaration`): this must
  carry `law`, as the point site does.
- `_summary/_setup.py:271`: the longitudinal data summary prints "known mechanism".

Remediation. Add each to the table with its decision, and give one test each in W10 or W12 (the
g-formula natural draw exact on the SMART law, the fingerprint, the placebo `law`, simulated
confounding `law`, and the summary wording).

### M4 (major). Two point decisions in the table need correcting, and two point sites are missing

Evidence.
- `sensitivity/omitted_variable.py:3155-3162`, marked "predicate". The refusal's reason, that the
  design randomized and so no omitted confounder of the treatment is left to calibrate, holds in the
  sample under `"sample"` too. A benchmark refit that drops covariate k from the tilt classifier
  still divides by g0, which reads k, so "the mechanism without k" is not what the refit computes.
  Section 6 lists the benchmark as supported.
- `_summary/_setup.py:232`: the point data summary prints "Treatment model: known mechanism"
  whenever `known_treatment is not None`. W7 checks only the fit summary.
- `sensitivity/simulated_confounding.py:2112`: `known_mechanism_carried` in the report text.

Remediation. Keep the benchmark refusal under both readings (the raw test) and adjust its text. Use
the predicate at `_setup.py:232` and check the wording in W7. Decide the text at 2112.

### m1 (minor). The 0/1 exemption and `law=None` need exact semantics

- Declared longitudinal arrays hold NaN off the risk set (SMART `r2`, `sequential.py:1505` fills
  with 1). Define the exemption as "every finite value is 0 or 1", within a stated tolerance.
- Say whether it applies per declaration (as written) or per node. Per node would let a container
  with a degenerate node-1 retention plus a non-degenerate treatment declaration name the keyword
  for the nodes where it matters. As written, either works if stated.
- The refusal keys on "weights present". `is_weighted` is `not allclose(w, 1)`
  (`causal_data.py:1009-1010`), so constant weights of 2 count as weighted though the readings
  coincide. Key on non-constant weights, or say why not.
- A `law` recorded on unweighted data that later gains weights activates the `"sample"` route.
  That is right, but W12 should pin it.

### m2 (minor). Conditioning set of the tilt classifier

The classifier is fitted on `data.mechanism_covariates`, which `treatment_covariates=` can restrict.
A restriction chosen because the sample randomization reads only W_mech does not hold under P_w when
w reads other covariates. Then r̂(a | W_mech) is not the tilt given W. Fit r̂ on the full adjustment
set under `"sample"`, or refuse a restricted `treatment_covariates`, or document the condition.

### m3 (minor). Weight v: scale, concentration and range claims

v has mean about K·w̄ and is large where g0 is small. Penalised learners in sklearn are not
weight-scale invariant (the loss is C·Σ v_i ℓ_i), so normalizing v to mean 1 within the training rows
keeps the regularization of the estimated branch. `warn_if_concentrated` reads w only
(`weighting.py:427-428`). Record the Kish ESS of v in the diagnostics. Section 2.2 says "r̂ ∈ (0, 1)
from a classifier", but predictions are clipped to [0, 1] (`_nuisance.py:2419`) and trees return 0.
ĝ_w = 0 is then possible, and `g_bounds` catches it. Reword. Set v = 0, not NaN, off the risk set at
longitudinal nodes, where g0 is NaN.

### m4 (minor). The longitudinal study cell has no law

"Two-node law with a declared node-one treatment and a weight on (L0, A1)" gives no coefficients,
no truth formula and no ESS. B1 shows the ESS decides the cell. Write the law with its truth and a
measured SE ratio at n = 4,000 before declaration.

### m5 (minor). The control and the gated cells differ in two factors

The control (`"target"`, misspecified Q) and the gated cells (`"sample"`, correct Q) differ in both
the reading and the outcome learner. The reporting cell (`"sample"`, misspecified Q) is the paired
contrast that isolates the reading: −0.153 against −0.002 at 10^6. Report the paired difference of
control and reporting cell on shared draws as the control's explanation (no new gate needed).

### n1 (nit). Budget

Measured cost is 0.14 s wall per fit at n = 16,000 on 4 workers, so the point cells cost under 2 CPU-h
at R = 2,800. The 15 to 30 CPU-h figure is safe but loose. The design test will time it anyway.

### n2 (nit). Citation

`tmle.py:4863` is the positivity warning's "a known" / "an estimated" wording, which reads
`nuisance.treatment_mechanism`. It follows 4787-4791 automatically and is not a separate summary
site.

### n3 (nit). Test helper

`tests/unit/_known_mechanism_support.py:241-268` `CellMeanClassifier` declares `sample_weight` and
ignores it, so `supports_sample_weight` passes it the weights silently. W4 needs a new weighted
cell-frequency classifier. Say so, so that nobody reuses the old one and gets an unweighted fit that
the M1 refusal cannot catch.
