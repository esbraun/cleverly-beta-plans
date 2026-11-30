# Route for the static calibration family (2026-11-29)

This is an independent consultant's reading, at cleverly-tmle 3dbe7311b. The engine there matches
5c94c6990, the commit of `calib_correct_hr.py`: the only difference is a docstring. No code was
changed. Scripts and printed outputs are in `rows/X5/scripts/route/`. The fits are not committed,
because their jsonl files sit in the session scratchpad. About 3 CPU-h were used.

## Verdict

- **The screen is stricter than the gate, and the guide does not ask for that.** The screen
  refuses a row that departs from exactly 1, with 16,000 draws of power. The run's gate only asks
  for the row to sit inside [0.93, 1.07] at R = 4,000. Some examples:
  - A row at a true SE ratio of 0.98 passes the gate with probability 0.95, but the screen refuses
    it with probability 0.22.
  - A row at SE ratio 1 with coverage 0.94 passes the gate with 0.996, and the screen refuses it
    with 0.62.
- **The one genuine estimator or SE issue is the spline h/r on law S.** The additive spline
  class does not contain the true h and r (the `mediation_static` docstring says so). With it, the
  IC SE of the density-ratio rows sits at SE/eff 0.94 at both n = 2000 and n = 8000. With
  correctly specified h/r it sits at 0.99. That is a variance-consistency problem, so a larger n
  is not an exit. It is not the heavy tail, and it is not the targeting step.
- **Most of the other "departures" were noise.** On 2,000 fresh weighted draws per law, a joint
  test that allows for rows sharing draws finds no law off 1 with correct h/r (p 0.23 to 0.75).
  The between-row SD falls to 0.004.
- **Recommended route.**
  - Gate the 27 rows at n = 2000 on all four laws with correctly specified h/r, the
    `correctly_specified` convention of the CDE study and its siblings.
  - Size the run at R = 8,000.
  - Change the screen so that it refuses only a row it confirms the run would read as a defect
    suspect.
  - Keep the conservative reading.
  - Read the spline arm on the same draws, plus S at n = 8000, with a stated limitation.
- **Predicted outcome.** `ready()` passes with about 1.00. The run ends with no defect suspect
  with 0.92 to 0.93 if the readings are the truth, and 1.00 under the empirical-Bayes and halfway
  states. Eric's route reads 0.000, 0.29 to 0.37 and 0.09 to 0.13 on the same states.

## 1. Is the screen matched to the gate?

`screen_vs_gate.py` takes one row through the declared two stages and compares it with the run's
gate. When the SE ratio varies, the row's coverage is set at 2Φ(1.96 r) − 1.

| true SE ratio | P(screen confirms) | P(gate passes), R = 4,000 | P(gate passes), R = 8,000 |
| --- | --- | --- | --- |
| 1.000 | 0.001 | 0.999 | 1.000 |
| 0.985 | 0.073 | 0.978 | 1.000 |
| 0.980 | 0.221 | 0.946 | 1.000 |
| 0.975 | 0.436 | 0.882 | 0.997 |
| 0.970 | 0.643 | 0.779 | 0.984 |
| 0.965 | 0.805 | 0.637 | 0.941 |
| 0.960 | 0.913 | 0.472 | 0.834 |

| SE ratio 1, true coverage | 0.947 | 0.945 | 0.943 | 0.940 | 0.935 |
| --- | --- | --- | --- | --- | --- |
| P(screen confirms) | 0.014 | 0.088 | 0.273 | 0.615 | 0.944 |
| P(gate passes), R = 4,000 | 0.999 | 0.999 | 0.999 | 0.996 | 0.897 |

**Where the mismatch sits.**

- **What the screen tests.** It tests H0: SE ratio = 1, coverage = 0.95 exactly. At stage 2 its
  Bonferroni bound is ±0.021 on the SE ratio and ±0.006 on coverage.
- **What the gate tolerates.** On coverage, the gate tolerates about ±0.03. On the SE ratio, the
  gate's 50% point is 0.961 at R = 4,000.
- **The coverage leg is the worse mismatch.** It refuses rows that the run passes almost surely.

**Is that the guide's intent? No.**

- **The guide's "Sizing".** It says to size at target, extend the pilot of any arm below a plug-in
  pass of 0.90, and *diagnose* a confirmed departure before the declaration.
- **The guide's "Red cells".** These say how the run reads a red row. They include a
  finite-sample red and a conservative reading.
- **The refusal itself is X5's own rule.** It was added by design review static-4 S1, on the
  premise that "the run would almost surely read that row red with its interval excluding 1".
  - That premise holds for a stage-1 confirmation: |r − 1| > 0.043, where the gate passes with
    0.37 or less.
  - It does not hold for a stage-2 confirmation, where a row at the 0.021 boundary passes the gate
    with 0.93.
  - It does not hold for a coverage confirmation either.
  - Other registered studies run with no such screen and route their red calibration cells by
    "Red cells". The roadmap's Red-cell owners table shows this (for example `mtp-point-calibration`,
    `X19-competing-calibration`, `X45-finite-sample`, and RM18-boundary's "truth satisfies the
    gate").
- **A side fact for the route.** At R = 4,000, an anti-conservative failure of the SE band can
  never have an interval that contains 1, because the band's half-width of 0.07 exceeds twice the
  interval's 0.031. So the guide's finite-sample-red exit exists only through coverage. Any
  anti-conservative SE red is a defect suspect.

## 2. Which rows are genuine?

The fits are fresh, on the weighted engine. There are 2,000 draws per law at n = 2000: the 1,000
of `calib_correct_hr.txt` plus 1,000 new ones on the same stream, replicates 1000-1999. There are
1,000 new draws of S at n = 8000 on `x5s-route-n8000`. Every draw is fitted twice, with the spline
h/r ("study") and with correctly specified h/r ("param", the `TrueLogit` arm). The outputs are
`route_read.txt` and `pool8000.txt`.

| row | study: SE ratio, coverage | study: SE/eff, SD/eff | param: SE ratio, coverage | param: SE/eff, SD/eff | reading |
| --- | --- | --- | --- | --- | --- |
| S iie, n = 2000 | 1.020, 0.946 | 0.942, 0.924 | 0.995, 0.941 | 0.986, 0.990 | spline: the SE is low and the SD is shrunk too, so the ratio looks fine |
| S iie, n = 8000 | 0.976, 0.945 (fresh); 0.955, 0.938 (pooled with the earlier 1,000) | 0.939, 0.962 | 0.978, 0.943 | 0.992, 1.014 | spline: the SD catches up and the SE does not, so the shortfall is **genuine** (learner) |
| S θ(1,0), iie_rr, n = 8000, pooled | 0.981, 0.948; 0.957, 0.938 | SE/eff 0.94 to 0.96 | 1.006, 0.951; 0.982, 0.949 | 0.99 to 1.00 | as iie |
| S θ(0,0), n = 2000 | 1.033, 0.955 | 1.014, 0.982 | 1.024, 0.952 | | mild conservative, finite-n. The earlier 1.06-1.07 was noise |
| S_cont θ(1,1), ide, ite | 0.976 / 0.986 / 0.982; coverage 0.938 to 0.946 | SD/eff 1.00 to 1.04 | 0.969 / 0.965 / 0.974; coverage 0.938 to 0.942 | SE/eff 1.01, SD/eff 1.04 | mild anti-conservative finite-n excess SD in both arms, not h/r. Inside the band, joint p 0.23. The earlier 0.934 and 0.931 were the low end of 1,000 draws |
| Sv, S0 | 0.993 to 1.034 | Sv SE/eff 1.02 to 1.06 | 0.995 to 1.024 | 1.01 to 1.03 | the conservative spline-noise excess remains on Sv, smaller than in static-1. Correct h/r halves it. Joint p 0.22 to 0.86 |

What else the evidence shows:

- **The earlier low readings were artifacts.** The n = 2000 S under-coverage of 0.931 to 0.934
  came from the static-1 `x5s-calpilot` draws under the pooled tilts. Those draws read low by
  about 3 MC SE against every fresh set. Under the weighted tilts, the fresh S rows cover 0.941
  to 0.958 in both arms.
- **The stated cause in the draft is out of date.** The draft rev 8.1 states that "the Wald
  interval under-covers about 0.94 at n = 2000 because of the heavy-tailed mediator density
  ratio". The current evidence no longer supports this, and `diagnosis-review.md` section 1 had
  already shown that the pure-IC Wald covers.
- **The heterogeneity was mostly correlated noise.** The row-correlation-aware test (Hotelling on
  the bootstrap covariance) does not reject exact calibration for any law with correct h/r. With
  the spline h/r, only S is borderline (p 0.052). The between-row SDs that fed earlier predictions
  (0.020 to 0.026) came from adding up 27 correlated rows as if they were independent, on 1,000
  draws. On 2,000 draws they shrink to 0.004 with correct h/r and 0.012 with the spline.
- **Why the spline SE is a real issue.** When h and r are inconsistent, the EIF-based variance
  leaves out the first-order contribution of the (b̂ − b)(h_lim − h) remainder term. So the SE is
  not consistent for the estimator's SD. The SE/eff plateau at 0.94, at both n, is that effect.
  The docstring's grid figure for the class limit, 0.95 to 0.98, agrees with it.

## 3. The route

### What is gated

**The cell.** `interval_calibration` keeps its 27 rows at n = 2000 on S, Sv, S0 and S_cont. h and
r are correctly specified parametric models, the logistic regression on the true logit. g, q and b
stay the correct GLMs they already are. The u and v pseudo-regressions stay as declared.

**Why this is not "substituting an oracle".**

- **The h and r models are estimated, as g, q and b already are.** They are two-parameter models
  fitted by maximum likelihood, held to the same standard of correctness the declared cell already
  applies to g, q and b.
- **There is precedent.** The CDE study and its siblings (`canonical_cvtmle`, `ctmle_oat`,
  `categorical_incremental` and others) gate calibration on a `correctly_specified` cell. CDE's
  uses exact oracle nuisances, which is stronger than this.
- **The theory says what the calibration claim requires.** Under [1] Theorem 3, the Wald
  interval's calibration requires consistent nuisances. A cell with an h/r class that excludes
  the truth measures something the theory does not promise. Under "Red cells", that is a design
  bug that makes the cell measure the wrong thing. The fix goes under a fresh declaration that
  records why.
- **The choice was made after seeing pilots, and the route says so.** The spline arm stays in the
  record on the same draws, so nothing is hidden.

### The screen, declared before the fresh pilot

- **The stages and Bonferroni z stay as declared.** Stage 1 runs 4,000 draws per law. Stage 2
  runs 16,000 draws for a law with a row in the zone. z = 3.56 over 27 rows.
- **The refusal condition changes.** A row refuses only when its confirming-stage family-wise
  interval lies wholly in a region where the run more likely than not reads it as a defect
  suspect:
  - SE ratio below 0.93 + 2.576·sd_R, which is 0.952 at R = 8,000;
  - or coverage below 0.92 + 2.576·√(0.95·0.05/R), which is 0.926;
  - or SE ratio above 1.07, the existing suspect test.
- **Other confirmed departures still have to be diagnosed, but they do not refuse.** The note goes
  in the declaration commit, and the run reads the row.
- **This weakens no test.** The run's band and coverage rules are unchanged. Only a stop rule
  before the run moves, and it moves to the run's own boundary.

### R and the readings

**R = 8,000.**

- **Declared now, from the evidence above.** The fallback "at target" rule gives 4,000. That has a
  designed family pass of only 0.72 at a true row spread of 0.01, and 0.64 for a row at 0.965,
  where the readings put S_cont.
- **This is not buying replications to rescue a red.** It sizes the run prospectively, by the
  guide's predictive intent. A larger R narrows every interval, so the gate gets stricter on
  out-of-band rows: a row at 0.92 is caught more often.
- **The plug-in predictive rule itself is not usable here.** With 27 rows and 4,000-draw pilots,
  it refuses 0.14 of nominal families (`route_predict.txt`, route P).
- **Cost.** 8,000 draws × 4 laws × 0.92 s is about 8.2 CPU-h for the gated arm. Adding the spline
  refit on the first 4,000 draws brings it to about 12.3 CPU-h.

**The conservative reading.** It is kept, as in rev 8.1, for every gated row alike.

**The readings** have no colour and each has a prediction:

- **The spline arm.** All 27 rows on the first 4,000 draws, predicted from the "study" column
  above.
- **S at n = 8000 with the spline.** The 1,000 n = 8000 draws of `root_n_and_efficiency`, refitted
  under both arms. The prediction: the density-ratio rows read SE ratio about 0.96 with coverage
  about 0.94 under the spline, and about 0.98 with coverage 0.95 under correct h/r.
- **The stated limitation.** "With density-ratio learners whose class does not contain the true
  h and r, the influence-curve SE is not consistent. Under strong mediator shift (law S), the SE
  of the effects through θ(1,0) runs about 6% below the efficient SD at n = 2000 to 8000 with the
  study's additive spline. The interval looks calibrated at n = 2000 only because the spline also
  shrinks the spread, and it under-covers mildly (0.94) by n = 8000."

### Predicted outcome

`route_predict.py` uses 10,000 simulations, with the fresh pilot and run simulated as in
`ready_predict8.py`. Its inputs are the 2,000-draw state above, with S at n = 8000 pooled over
2,000 draws for the study arm. It reports four states:

- "central": the readings taken as the truth. This is pessimistic, because it treats MC noise as
  a real departure.
- "eb": each leg shrunk by its between-row variance.
- "half": every row moved halfway to nominal.
- "nominal".

Each cell gives P(`ready()` passes) and then P(passes and no defect suspect at the run). The
ranges cover ρ = 0 and 0.5.

| route | nominal | central | eb | half |
| --- | --- | --- | --- | --- |
| **E**, Eric (rev 8.1): spline h/r, S gated at n = 8000, exact screen | 0.99, 0.97 | 0.000 | 0.32-0.41, 0.29-0.37 | 0.11-0.15, 0.09-0.13 |
| E′: Eric's shape with correct h/r | 0.99, 0.97 | 0.000 | 0.97, 0.96 | 0.36-0.47, 0.33-0.42 |
| A: correct h/r at n = 2000, exact screen, R = 4,000 | 0.99, 0.97 | 0.000 | 0.99, 0.97 | 0.36-0.48, 0.32-0.44 |
| B: correct h/r, gate-matched screen, R = 4,000 | 1.00, 0.98 | 1.00, 0.36-0.48 | 1.00, 0.985 | 1.00, 0.91-0.92 |
| **B8, recommended**: as B at R = 8,000 | 1.00, 1.00 | 1.00, 0.92-0.93 | 1.00, 1.00 | 1.00, 1.00 |
| C: spline h/r, gate-matched screen, R = 4,000 (no learner change) | 1.00, 0.98 | 1.00, 0.82-0.84 | 1.00, 0.98 | 1.00, 0.97 |

How to read the table:

- **C is the fallback if a reviewer rejects the learner change.** It passes on the screen fix
  alone. But it certifies an SE that is known to be inconsistent on S. Its n = 2000 pass rests on
  the spline's shrinkage, not on correct variance.
- **Eric's route fails for two reasons.** Its S n = 8000 gate keeps the spline, which is exactly
  the inconsistent-SE case. And its screen refuses on departures the gate would pass.

## 4. Claims made and withheld

**Made.**

- The Wald intervals of θ(1,1), θ(1,0) and θ(0,0) are calibrated, within the SE band
  [0.93, 1.07] and coverage (0.92, 0.98), at n = 2000.
- The same holds for the interventional effects (ide, iie, ite) on S, Sv and S_cont, the natural
  effects on S0, and the S log ratios.
- This includes strong mediator shift (S).
- It holds with the weighted submodel when h and r are consistently estimated (parametric rate)
  and g, q and b are correct.
- Rows that read conservative publish as "conservative, by up to about 10%" with an owner.

**Withheld, with the reading and limitation published.**

- Calibration with the study's additive-spline h/r, or with any h/r learner whose class excludes
  the truth.
- Calibration at any n other than 2000. S at n = 8000 is a reading.
- Exactness within about ±2%. The screen no longer certifies it, and the gate never did.
- Calibration with flexible but consistent density-ratio learners. That is untested, and it is a
  candidate later cell.

## 5. How it differs from Eric's route (rev 8.1)

| | Eric (rev 8.1) | recommended |
| --- | --- | --- |
| gated learners | spline h/r | correctly specified h/r, the CDE `correctly_specified` convention |
| n of the S gate | 8000 | 2000, one n for the family |
| S n = 2000 rows | readings | gated |
| spline rows | gated (all but S at 2000) | readings on all 27 rows, plus S at 8000 |
| stated limitation | heavy-tail under-coverage at n = 2000 | variance inconsistency under misspecified h/r. The heavy-tail claim is not supported by the weighted fresh draws |
| screen refusal | any confirmed anti-conservative departure from 1 | only a confirmed predicted defect suspect |
| R | 4,000 | 8,000 |
| conservative reading | yes | yes |
| predicted no-suspect pass (central / eb / half) | 0.00 / 0.29-0.37 / 0.09-0.13 | 0.92 / 1.00 / 1.00 |

## 6. What the route needs before the fresh pilot

- In `_mediation_static_law`, the `TrueLogit` h and r learners for the calibration cell.
- In `mediation_static_sizing`, the refusal regions above. `departures` stays as the diagnosis
  trigger.
- The design-test recompute of the designed rates at R = 8,000.
- The readings cell: the spline arm and S at n = 8000.
- Plan text for 5.1, 5.3, 5.6, 7 and 8 PR 1, at the spots rev 8.1's remediation table lists.
- The witness cell, which already uses oracle h and r, is unchanged.

## Reproduction

The scripts in `rows/X5/scripts/route/`:

- `run_route.sh` with `route_fit.py` does the fits.
- `route_read.py` gives `route_read.txt` and `route_state.json`.
- `pool8000.py` gives `pool8000.txt` and `route_state_pooled.json`.
- `route_predict.py` gives `route_predict.txt`.
- `screen_vs_gate.py` gives `screen_vs_gate.txt`.
