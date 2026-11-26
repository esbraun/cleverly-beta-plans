# X118 part (g) plan: `population-impact` notebook

Thread "Review population impact notebook". Branch `claude/project-thread-cmtbvh` in both repos.
Base: cleverly-tmle main `3f6dea23`. Docs-only part: no study.

## Re-check against main (2026-11-26)

X108 already re-executed the page on 0.2.8 with a clean stamp (EPI-S3 discharged) and trimmed the
main path to 1,974 of 2,000 words (the review counted 2,574). `docs/user-guide/estimands.md:133`
and `:875` now link the page (EPI-P5 discharged). The `example-notebooks.md` sensitivity table now
has a controlled-direct-effect row (review note 1 discharged). Every other finding re-probed on the
page's own fitted objects (scratch probes, numbers below):

| id | still true | probe on main |
| --- | --- | --- |
| S1 | yes | `refute(gain_fit, estimand="par", ...)` 10 s: placebo -0.0007 (SD 0.0112), subset SD 0.0081 vs reference 0.007244, noise column -0.0956; all `descriptive` |
| S2 | yes | outcome-axis cells run on a missing-outcome fit; a treatment strength above 0 needs `observation_reads=` (F12) |
| S4 | yes | `writing-for-readers.md:116` and the page say "only when a simulation study backs" |
| U1 | yes | `robustness_value(estimand="ey1", null_hypothesis=today)`: rv 0.121, rva 0.093 (descriptive); `contour(estimand="ey1")` plots with `null=today`, tip line at 0.5756 |
| U2 | yes | direct fit: `evalue()` RR 1.185, E-value 1.40, limit 1.25 (limit descriptive); `robustness_value()` 0.118 / 0.075; `simulated_confounding(ConfounderStrengthGrid(treatment=(0.0,), outcome=(0.0, 0.5), intermediate=(0.0, 0.2)))` 0.1 s: 0.1153, 0.0720, 0.1555, 0.0567 |
| U3 | yes | `truncation_curve()`: gain -0.0956 at the fitted 0.0095 to -0.0983 at 0.20 (6.6% capped); direct 0.1153 to 0.1189 (6.55%), SE 0.0289 to 0.0281 |
| U4 | yes | `plotting.overlap(gain_fit)`, `covariate_balance(gain_fit)` (SMD discharge_risk -0.573 to 0.017; frame is arm 0 minus arm 1, the reverse of the association cell), `missingness_tilt(...).plot()`, contour all run |
| U5 | yes | `ATT(reference=0)` 0.200 (0.156, 0.243), `ATC` 0.170 (0.132, 0.208); both `experimental` ("No audited result covers ['att']", evidence X60) |
| U6 | yes | `ControlledDirectEffect(intermediate=0.0, ...)` 0.140 (0.072, 0.206), truth `cde_ate[visit=0]` 0.1142 |
| U7 | yes | `refute(gain_fit, estimand="par", tests=("dummy_outcome","simulated_outcome","plasmode"), BernoulliAdjustmentOutcome(...), n_replicates=10)` 4.9 s, L1 descriptive; at 10 repeats most band readings print "inside: no" with wide intervals |
| U8 | yes | `tipping_gamma("par", arm_gamma=direction, use_ci=True)` 1.375 (odds factor 3.96), 9.6 s |
| P1, P2, P3, P4(b), P6 | yes | score frame has `ratio` (all below 1e-9); identify prints the methods table; interval scales differ by estimand |
| P4(a) | no | the direct-heading no longer says the fit refuses cross-fitting; nothing to link |

## Main path (budget 2,000 words; gate `test_every_notebook_passes_the_gated_reader_measures`)

The additions below cost about 170 words, so the same change trims about 170 words of existing
main-path prose (heading cells for the protocol, estimate, tilt and sensitivity sections carry the
most), without moving any explanation into a dropdown. If trimming cannot hold the budget, the
fallback the outline allows is to move "What if a confounder is missing?" under Go deeper and have
`interpret` say what it found; this plan does not expect to need it.

1. `identify-reading` (P3): one sentence on the methods table: two methods can answer, the page uses
   TMLE, the other weights without an outcome model.
2. `estimates-reading` (P6): one sentence that the rate and ATE intervals are built on a scale that
   keeps them inside their range, so they need not be symmetric, linking
   `../technical-reference/inference.md#small-sample-scale`.
3. `direct-effect` (U6): fit the visit held at no (`intermediate=0.0`) beside held at yes, print both
   with truths. `direct-reading` replaces "could give another answer" with the two numbers and keeps
   "the gap does not measure how much the visit explains".
4. `assessment` (P2, U4): print the score check as PASS with its largest ratio to the threshold
   (rounded, "below 0.001" style, never a raw residual); draw `plotting.overlap(gain_fit, ...)` with
   plain labels, its printed companion being the overlap lines already printed.
   `assessment-reading` (P1, U3): name the fitted logistic models, out of fold, and say the chances
   describe those models, not the population, and a slope near 1 does not show a model is right.
   Replace the unmeasured "which widens its interval" with a pointer to the cap check under Go deeper.
5. `tilt` (U8, U4): add `tipping_gamma(..., use_ci=True)` and the tilt figure (the printed curve is
   its companion). `tilt-reading`: the interval reaches zero sooner (odds factor 3.96), and that
   number is descriptive. `interpret` quotes the interval tip as the safer number.
6. `sensitivity` (U1): print `robustness_value(estimand="ey1", null_hypothesis=today)` rv and rva;
   draw `contour(estimand="ey1").plot(robustness=..., benchmarks=[discharge_risk record], null=today)`
   or `plotting.confounding(contour, null=today)`, whichever the API takes. Keep the bisection as the
   one-sided case. `sensitivity-reading` reads rv as a floor (a confounder weaker than 0.121 on both
   sides cannot pull the everyone-offered rate down to today's), per the guide's rule, not as the
   strength needed.
7. `interpret` (S1, U2): the refit checks now test the gain itself; one sentence on what the
   direct-effect sensitivity found (E-value 1.40, robustness value 0.118) since that check sits under
   Go deeper, and which conditions no check covers.
8. `title`: unchanged unless a quoted number moves.

## Go deeper

9. `method-evidence`: add a sentence that the ATT and ATC lesson is experimental (no study), the
   held-at-no direct effect uses the same direct-effect study, and the sensitivity outputs are
   descriptive.
10. Refutation (S1, S2, S4): `refute(gain_fit, estimand="par", tests=...)`; heading text drops "they
    run on the ATE fit"; the subset reference becomes the printed 0.007244 (rounded as printed).
    Reading: "refuses every cell that moves the offer, because the offer changes who answers (F12)";
    "a simulation study or an exact reference".
11. New lesson "Test the method on outcomes with a known effect" (U7): `dummy_outcome`,
    `simulated_outcome`, `plasmode` on `gain_fit` with `BernoulliAdjustmentOutcome`, at a small `R`.
    At `R = 10` the band readings are uninformative; the implementation probes `R = 40` (about 20 s)
    and keeps the lesson only if its reading says something true and useful (means near the declared
    -0.045 and 0); otherwise it drops U7 and names the check once with the
    `survey-nonresponse.ipynb` link, with the reason in the PR body. The 400-repeat version is named
    as a review probe, not run.
12. New lesson "Is the direct effect robust to a missing confounder?" (U2), per the
    `example-notebooks.md` controlled-direct-effect row: `evalue()` (four associations, limit
    descriptive), `robustness_value()`, `omitted_confounding()` at the discharge-risk benchmark if
    `benchmark` runs on the direct fit, and `simulated_confounding()` with every treatment strength 0
    on the intermediate and outcome axes. State once each: the surface refuses a treatment strength
    above 0 (F15); the limit's coverage study (O2) does not cover this fit, so it is descriptive;
    `marginal_bounds` is unavailable (X87).
13. New lesson "How much do the weights matter?" (U3, U4): `covariate_balance(gain_fit)` table and
    figure, read against the association cell with the sign convention stated (the frame is not
    offered minus offered); `truncation_curve()` on the gain and the direct effect at the fitted cap,
    0.05, 0.10 and 0.20, each move in standard errors, with one figure. Read it as how much the
    estimate leans on its largest weights, not a validity check; balance covers recorded covariates
    only.
14. New lesson "The effect among the offered and the not offered" (U5): `ATT` and `ATC` fits, print
    each with its truth and label, and the products `P(A=1) x ATT` and `P(A=0) x ATC` beside the two
    PAR estimates. Say plainly the label is `experimental`: no simulation study covers the ATT or ATC
    with missing outcomes and cross-fitting.
15. `where-next` (P4b): one sentence naming the checks not run here (marginal bounds, the full
    simulated-confounder surface) with `point-treatment-tmle.ipynb`, and `plots.ipynb` for the figures.

## Outside the notebook

16. `docs/development/writing-for-readers.md:116` (S4): "a simulation study or an exact reference".
17. `docs/development/example-notebooks.md` worked-examples table: ATT and ATC row adds
    population-impact (ATT and ATC, experimental) and drops "No tutorial fits `ATC`"; the PAR row
    notes the refutation and tilt of the PAR.

## Callback and tests

- `tests/unit/tutorial_semantics/population_impact.py`: point `check_refits` at the PAR refutation
  (reference SD recomputed with `subset_reference_sd`), add the generated-outcome, direct-sensitivity
  and refit assertions (each quoted relation pinned, nonzero witnesses where a sign matters: e.g. the
  surface at intermediate 0.2 moves the estimate up and outcome 0.5 down); add `check` assertions for
  the held-at-no fit, rv/rva, interval tip, ATT/ATC labels and products, truncation and balance;
  update `REFIT_CELLS`, `NARRATION_SOURCES`, `UNPRINTED_DECIMALS`. Keep names a refit cell binds
  distinct from those later cells read, so `refit_cells()` derives only the intended set.
- `ruff format`/`ruff check` the notebook, execute once with `scripts/execute_notebook.py`, then
  `pytest tests/unit/test_documentation_runtime.py -k population-impact`, the refit test by name,
  `-k population-impact -m slow`, the link test, `python -m tests.prose` with ledger update,
  `nox -s docs`, `python -m tests.docs_impact --worktree --body-file <body>`.
- Timing: non-refit cells under 60 s each (tilt grows to about 30 s with the interval tip); refit
  cells well under 5 minutes in total.
- Reader review: the page is edited, not rewritten, so the reader review is not required; the
  gated measures still run.

## Plan review (Opus, 2026-11-26): implement after fixes. Remediation adopted

1. U6: the truths at visit 0 and 1 are nearly equal (0.1142, 0.1160), so the held-at-no fit moves
   under Go deeper (direct-effect lesson), read as "true effects almost equal; separate fits give no
   interval for the gap". The main-path sentence stays. Callback pins `intermediate == 0.0` and a
   nonzero gap between the two estimates as the witness.
2. Budget: main path keeps only rv (sensitivity row), P1, P2, P3, P6, the interval tip as a printed
   line plus one clause, the overlap and contour figures (no words), and the `interpret` updates.
3. U4 balance dropped: `covariate_balance` uses ATE-style offer weights and ignores response, so it
   is not the gain's weighting. Named once with `plots.ipynb`. The truncation curve stays under Go
   deeper and replaces the unmeasured "widens its interval".
4. Print rv only (rva treats today's rate as fixed).
5. The CDE E-value is read as "in each of four associations", in the lesson and in `interpret`.
6. The CDE limit is descriptive because O2's law has no missing outcomes and a discrete W
   (`ovb-limit-coverage.md:24`); cf_d for the CDE combines offer, response and visit weights.
7. U7 runs at the default R = 20; the reading flips the sign to the gain and says the generated
   outcomes are missing at random by construction.
8. Refit derivation: direct-effect `evalue`/`robustness_value`/`omitted_confounding` in a non-refit
   cell; `benchmark` and `simulated_confounding` in a separate refit cell; no Go deeper cell reads a
   name a refit cell binds. Placebo bound uses `abs(psi)`.
9. ATT/ATC kept under Go deeper, label sentence from the library-words table; products pinned as a
   relation in this sample with a tolerance.
10-13. P3 wording says the weighting method gives no interval here; interval-tip witness pinned;
   contour API `sensitivity.contour(estimand="ey1")` plotted with `null=today`; PAR worked-examples
   row names the PAR refutation and generated-outcome checks.
