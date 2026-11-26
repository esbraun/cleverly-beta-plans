# X118 (h) `plots`: implementation review 1

Diff `origin/main...HEAD` at 69c49e41 (notebook, callback, `example-notebooks.md`). I ran every code
cell but `zipper` in one namespace (Agg) and read figure text, `plotting.notes`, and each fit's
`support` record. I did not run the test suite.

**Verdict: merge after fixes** (3 blocking, 5 should-fix, 5 nits).

## Blocking

- B1 `exact-models`, `exact-models-reading`: `plotting.curve(exact_result, measure="rmst")` draws
  the restricted mean *survival* (event-free) time. The figure's y label is "Restricted mean survival
  time", it has one panel pair, and it plots 1.369, 1.660 and a difference of +0.291 (the `rmst_regimen[...]`
  rows). The reading says "The last figure draws the years lost to each event by two years", and the
  cell prints the `rmtl` rows beside it, so the printed values are not what the figure draws. Fix:
  use `measure="rmtl"`, which `_continuous_curve.py` supports and which draws one column per cause. Then
  re-check the RMST/RMTL wording in the callback and in the `example-notebooks.md` survival row.
- B2 `method-evidence`: the lesson says each method has a study and pairs adaptive IPTW, IPSI and
  missing-outcome TMLE with the weighting, policy and survey fits. Those three fits read
  `experimental` in the registry. Weighting: nearest row `AI.points.in_sample`, which differs on outcome. Policy:
  nearest row is canonical TMLE `T01.continuous`, differing on family, because the IPSI study uses a binary law. Survey:
  nearest row `T01.continuous`, differing on missing data. So no linked study covers them as run, and
  `forest-reading` and `policy-reading` on the same page already say so. The gap sentence names none of this. It also names
  "this page's linear models" for the main fit, which reads `supported` (`T01.continuous`; the canonical
  study uses GLMs). For the visits fit it names "two folds" but not the estimated mechanisms: the study supplies the
  generating mechanisms and five folds, and the fit still reads `supported` via G02. It also leaves out the
  experimental one-year risks and restricted means. The cell also lacks the parts the outline
  table at `example-notebooks.md` ("How we know the method works") asks for: the page's law versus
  another law, one gap per fit, a note that `zipper` is a page simulation, and technical-entry links. Rewrite it
  from each fit's `support` record.
- B3 `visit-caps`, `visit-caps-reading`, callback `_check_visits`: the floors 0.005 to 0.05 cap
  **no** score cell except one at 0.05 (`truncated_score_cells` 0, 0, 0, then 1 of 1303 and 1 of 2798). No
  cumulative chance falls that low, because the largest weight is 20.5. So "these estimates do not lean on their largest
  weights" is read from a curve that is flat by construction. The witness `moves.max() < 0.05` cannot
  fail on a wrong claim. Either choose floors that bind (for example up to 0.2) and print the share capped, or
  read it as "no patient's chance of following the plan is below 0.05, so nothing needs capping" and
  assert the capped counts.

## Should-fix

- S1 `omitted-variable-reading`: "A share of 1.000 means the whole share or more" does not parse.
  The columns are gains (`gain_y = sigma2_short/sigma2_long - 1`, `gain_d = nu2_long/nu2_short - 1`)
  clipped to [0, 1], and they are proxies for the shares (benchmark summary text). Say "the table caps each
  at 1; 1.000 means 1 or more". The weight column prints `1.0`/`0.0`, not `1.000`. The callback
  could assert `gain_d >= 1` for the two offer drivers, the fact behind "cannot rule out".
- S2 `fit` and `fit-reading` (pre-existing; now contradicted by the new `bootstrap-reading`): "leave out
  cross_fit=False" raises `CapabilityError` for this Gaussian score unless `q_bounds` is declared,
  which `bootstrap-reading` itself states. Make the advice conditional on a known range.
- S3 `example-notebooks.md` (line 334): "plots draws the bound with benchmarks" is wrong. The page draws the
  contour with the robustness value and prints the benchmarks; none is drawn on the contour.
- S4 `exact-models`: the weights figure draws `1/(pi * S_c)` (largest 10.9, 13.2, 9.4, 10.4), but the
  only number printed with it is the treatment-only Kish count, which the figure does not draw. Print what it draws.
  The treatment-only reading itself is correct (`_kish(1/received)`).
- S5 `exact-models`: the model figure and the "model each selection kept" print show the **first of ten**
  folds' selections (notes). Say so.

## Nits

- N1 `model-influence-reading`: "patients offered against the odds" also covers not-offered patients
  with a high chance. "patients whose own group was unlikely" is accurate (probe: 13 of the top 15 rows
  have an own-arm chance below 0.24).
- N2 `learners-reading`: errors 0.0032 and 0.0050 are on the score rescaled to 0 to 1. A reader will
  wonder why they are so small.
- N3 `visit-weights`: re-prints the support table that `node-overlap` already printed (restated
  output). The relation "the same `max_weight` and `effective_n`" holds (the figure's crosses are 8.63,
  10.89, 8.29, 20.54) but is not asserted.
- N4 Code comments: `visit-weights` (`regimens=`) and `visit-caps` (`bounds=`) have lines a reader
  changes, with no "For your own data" comment.
- N5 `_check_learners_and_bootstrap`: an SD below 1.5 SE is loose for "a little above"; 1.25 still passes
  at 0.076/0.068.

## Checked and accurate

- Robustness value read as a floor; "pass the floor on both sides" then "the bound cannot rule out"
  (monotone bound, cf_d = 1 unbounded); the cap-bias clause; the contour text (lower bound at rho = 1,
  robustness marker).
- The S9 true-chance SMD (same definition as `covariate_balance` notes).
- Calibration (in-sample notes; largest gap 0.055); influence Kish 30; bootstrap reading and label.
- Visit balance rows, including feedback 0.75; kish against `effective_n`; treatment-only exact ESS;
  `title` and `interpret`; the forest, policy, gamma, tilt and surface notes rewrites.
- `REFIT_CELLS`: no later cell reads `rows`, `record` or `name` from `benchmarks` (later uses are
  comprehension-local or rebind them).
- Main path: 1,933 words. No paragraph over six sentences.
