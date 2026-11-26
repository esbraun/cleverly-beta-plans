# X118 part (b): `randomized-pilot` notebook, plan

Rev 1, 2026-11-26. cleverly-tmle base `3f6dea23` (main). Branch `claude/project-thread-i9dhgd` in
both repos. Review: `reviews/ex-randomized-pilot.md` (RP-1 to RP-11), plus EC-25 and EC-34 of
`rows/X122/reviews/ex-coverage.md`.

## Re-check of each finding on current main

| id | state at `3f6dea23` | action in this part |
| --- | --- | --- |
| RP-1 | still says "61 of 200". Fix-3 PR 3 is on main (2026-11-18), so the interval default has settled. `sweep.py` rerun unchanged for the five ATE fits: every row identical except `tmle_fitted_g_in covered 58 of 200` | commit the new `sweep.log`/`sweep.csv`; "61" becomes "58" in `failure-reading`; callback asserts 58 |
| RP-2 | done by X108 (stamp 0.2.8, commit `12d2f15a`) | re-execute once anyway, because code cells change |
| RP-3 | done by X108 (`estimate-reading` reads Note [1]) | none |
| RP-4 | `interpret` paragraph 2 still says "The page does not ask how strong a missing confounder would have to be" | rewrite with RP-5 (below) |
| RP-5 | no sensitivity analysis | new Go deeper lesson (below) |
| RP-6 | the balance check is not shown | new Go deeper lesson (below) |
| RP-7 | ATT, ATC, risk ratio unused; `randomized_pilot_truth()` has no `att`/`atc` | truth extension + Go deeper lesson (below) |
| RP-8 | score-equation check not shown | two lines in `assessment` |
| RP-9 | `where-next` lacks `conditional-effects.ipynb` and `treatment-rules.ipynb` | add both, one clause each |
| RP-10 | optional figure | skip: every value a figure would show is printed, and `plots.ipynb` teaches the figures |
| RP-11 | `docs/user-guide/data-design.md` and `methods-learners.md` do not link the page | one link each |
| "drtmle comparison not pending" | `method-evidence` already reads "runs no R package. A separate study compares ... with `drtmle`" (X117 (b) record) | none |
| EC-25 | `diagnostics.corrections()` never called | print it for the DR-TMLE fit in `comparison` |
| EC-34 | survival DR-TMLE: needs a time-to-event law this page does not have | left to X120 (b), which the scope says decides; noted in progress |

## Probes run (committed under `reviews/notebook-review/probes/randomized-pilot/`)

- `sweep.py`, extended: the page's in-sample recorded-chance TMLE also refitted for `ATT`, `ATC`,
  `RiskRatio` (default `arm_mean` form) and for the ATT/ATC with
  `Targeting(conditional_form="known_score")`, 200 draws, seeds 1000-1199, n = 3,000. Truths from
  the extended `randomized_pilot_truth()` (ATT 0.1789, ATC 0.1051, RR 1.3296). Results:
  ATT covered 192/200, mean error -0.0017, SE/SD 1.01; ATC 189/200, SE/SD 0.98; RR 189/200
  (log-scale SE/SD 0.99); known-score ATT 192, ATC 189, SDs equal to the default form's.
- `balance.py`, new: same draws, `sensitivity.covariate_balance` after weighting by the recorded
  chances. With offers that follow the recorded chances exactly, some covariate exceeds the 0.1
  line on 21 of 200 draws (medication_burden on 5); median largest 0.067.

On the page's draw (seed 21): ATT 0.227 [0.181, 0.273] (truth 0.179, a just-miss), ATC 0.076
[0.028, 0.124], RR 1.393 [1.272, 1.526]; balance flags `medication_burden` -0.118;
robustness value 0.119 (RVa 0.093); E-value 2.13 (1.86); `benchmark()` refuses (declared mechanism);
score check passed, ratio 0; DR-TMLE corrections passed.

## Main path (budget 2,000; now 1,988)

1. `failure-reading`: 61 -> 58.
2. `assessment` cell: add `score = result.diagnostics.score_equations()` and print
   `estimating equations: passed|failed, largest error / allowed {ratio:.2f}` (no raw residual).
   One sentence in `assessment-reading`: the correction step solved its equation, which the
   standard error needs; it does not show the standard error is right (library wording).
3. `interpret` paragraph 2 replaced: what the two Go deeper checks found (balance consistent with a
   pilot that followed its draw, robustness value 0.119 read as a floor, E-value 2.13), the
   condition no check covers (an override driven by something unrecorded can still be any size
   the robustness value allows; well-defined treatment, no interference, independence stay judgment
   calls already in paragraph 1), plus the existing "not the effect of completing the calls"
   sentence and the one-draw sentence. Quoted Go deeper numbers go in `NARRATION_SOURCES`
   (outline rule: the sensitivity landmark may sit under Go deeper only when `interpret` says what
   it found and which conditions no check covers).
4. Trim to stay under 2,000: candidates are the `protocol-reading` sentence on the rationale
   (consistency), the repeated "Use the recorded chances when you have them" in
   `estimate-reading`, and the second half of `association-reading`. Re-check the claim ledger
   after each trim: every dropped claim must be redundant or kept elsewhere.

## Go deeper (new lessons, in this order after `method-evidence`)

A. `### Did the pilot follow its draw?` (cells `draw-check-heading`, `draw-check`,
   `draw-check-reading`). Prints `covariate_balance(result)` as a relabelled table (covariate,
   before, after) and the 0.1 line. Reading: weighting by the recorded chances removes the
   discharge-risk gap (1.105 to 0.016); `medication_burden` ends at -0.118, past the 0.1 line. The
   recorded chances do not read medication burden, so weighting cannot remove a chance difference
   in it; when offers follow the recorded chances exactly, the probe finds one covariate past 0.1
   on 21 of 200 draws, so one flag of this size is not by itself a sign of an override. The group
   shares (0.193 and 0.795 against 0.2 and 0.8, `association`) agree with the draw. What it cannot
   see: an override that followed something unrecorded leaves no trace here, which is why lesson B
   exists.

B. `### What if staff overrode the draw?` (cells `sensitivity-heading`, `sensitivity`,
   `sensitivity-reading`). The outline's sensitivity landmark. `robustness_value()`,
   `omitted_confounding()` at the strength where the lower limit tips (bisection on `cf_d` at
   `cf_y = 1`, as `point-treatment-tmle` does), and `evalue()`. Reading names each side
   (`cf_y`: share of the remaining success variation; `cf_d`: share of the weights' mean square,
   $\nu^2$, that only the hidden factor adds), reads 0.119 as a floor (both sides weaker cannot
   erase the effect; one strong side can), quotes the tipping strength, and the E-value with its
   trade-off caveat. One sentence each: `benchmark()` is refused because a declared mechanism leaves
   no recorded covariate whose removal changes the weights (`CapabilityError` text); the
   simulated-confounder surface is named and linked to `point-treatment-tmle.ipynb` (checks rule:
   it is not the only output that reads this fit). Read as a bound: the technical reference
   derives the bound for a declared mechanism (validation-methods.md, plug-in $\psi^\gamma = 0$,
   limits open). Details dropdown: definitions, rho = 1.

C. `### Effects among offered and other patients` (cells `att-atc-heading`, `att-atc`,
   `att-atc-reading`). Fits `ATT(reference=0)`, `ATC(reference=0)` and `RiskRatio(reference=0)`
   with the page's `recorded` method; prints estimate, interval, support label, and truth
   (`truth["att"]`, `truth["atc"]`, `truth["ey1"] / truth["ey0"]`). Reading: the effect among the
   offered (mostly high-risk) is larger than among the others, because the simulated effect is
   larger in the high-risk group; the ATT interval just misses its truth on this draw, and the
   probe's 192 of 200 coverage for this configuration makes that sampling variation (rule: sweep of
   >= 60 draws near nominal); RR says success is about 1.39 times as likely. The two are separate
   fits, so no difference test is read (no shared result for `contrast`); link
   `conditional-effects.ipynb` for how the effect changes with a characteristic. One sentence:
   `conditional_form="known_score"` weights by the recorded chances instead, gives the same
   numbers here (probe), and has its own study at a wrong outcome model.

D. `comparison` (existing): add `dr_fit.diagnostics.corrections()` pass line and one sentence
   (EC-25): DR-TMLE's extra corrections were solved; no cap binds, so the in-sample fit is the
   estimator the DR-TMLE theorem covers (library note).

`method-evidence` table gains a row: ATT and ATC with recorded chances | the
known-mechanism study pairs them with R `tmle` at a correct outcome model only; the known-score
study covers the known-score form at a wrong one | ...; RR is already in the known-mechanism study
at a wrong outcome model (the first row's estimands). Keep the table's columns.

`where-next`: add `conditional-effects.ipynb` (how the effect changes with discharge risk) and
`treatment-rules.ipynb` (whom to offer it to).

## Code changes (small, in this PR)

1. `cleverly.datasets.randomized_pilot_truth()` adds `att` and `atc`: the effect at each quadrature
   node, weighted by the node's chance of each arm. Docstring Returns/Notes/Examples updated.
   `tests/unit/test_datasets_pilot.py`: Monte Carlo oracle extended to ATT/ATC (ratio estimator with
   delta-method error); a pinned-value test; nonzero witness: swapping the chance weights (or using
   uniform weights) must miss the oracle.
2. `covariate_balance` on a declared mechanism currently prints "The probabilities are in-sample
   predictions; the fit was not cross-fitted" and "the treatment model has not made the groups
   alike on it". Both are false for declared chances (no model, no fit). Add
   `CovariateBalance.declared: bool` (from `data.known_treatment`), a source text
   ("The probabilities are the ones the data declare; no treatment model was fitted.") and a
   residual reading ("... so weighting by the declared probabilities has not made the groups alike
   on it."). Fitted fits keep today's text. Unit tests for both branches. This is the X124 class of
   finding (a message that misstates the code); X124 is closed, so per the project's "fix within
   the row" rule it is fixed here.

## Tests, docs, process

- Callback: `_assert_sweep_log` (58; ATT/ATC/RR rows), `_assert_balance_log`, checks for
  `draw-check`, `sensitivity`, `att-atc`, `assessment` score line, corrections line;
  `UNPRINTED_DECIMALS` for every probe number quoted; `NARRATION_SOURCES` for `interpret`.
  `REFIT_CELLS` stays `("refutation",)`: no new cell calls `refute`, `simulated_confounding`,
  `benchmark` or `stability` (the benchmark refusal is stated, not called).
- `docs/development/example-notebooks.md` worked-examples table: ATT and ATC row adds
  randomized-pilot (and drops "No tutorial fits `ATC`"); the risk-ratio row if it lists pages.
  `docs/examples/index.md` line for the page if it lists methods.
- Re-execute once with `scripts/execute_notebook.py`; `ruff format`/`check` first.
- Targeted tests: `test_documentation_runtime.py -k randomized-pilot` (fast and `-m slow`),
  `test_the_derived_refit_cells_are_the_reviewed_ones`, `test_documentation_links.py -k
  randomized`, `test_datasets_pilot.py`, the balance unit tests, doctest of `pilot.py`.
- `python -m tests.prose` on the touched pages, ledger update; reader review for the rewritten
  lessons; `python -m tests.docs_impact --worktree --body-file <body>`; `nox -s docs` (CI gate).

## Rev 2: plan review applied (review 2026-11-26, verdict "implement with changes")

1. Lesson B and `interpret` state the bound's condition: it covers overrides that kept the offer
   rate, among patients alike on the recorded characteristics, at the recorded chance (the bound
   reads $\nu^2$ at the declared $g_0$, validation-methods.md:887-892). An override that changed
   those rates makes the declared chances wrong, and with this page's wrong outcome model the
   estimate is then biased outside the bound; lesson A is the check for that kind. No check rules
   out an override that followed something unrecorded; the robustness value says how strong it
   would have to be.
2. Balance reading uses the right tail: `balance.py` now prints the draws whose largest
   difference reaches 0.118 (5 of 200). Read as unusual but within chance, and explain that the
   weights change which patients count, which moved `medication_burden` from -0.041 to -0.118.
3. The balance code change covers every declared-mechanism string: `BALANCE_WEIGHT_TEXTS`
   ("the probability the fit gave"), the `balance_descriptive` note ("fitted weights"), the source
   text (declared branch before the cross-fitted branch), the plot that reuses them
   (`plotting/_weights.py`), the summary fixtures, and the `covariate_balance` docstring;
   `declared` documented under `Parameters`.
4. Evidence row says outright that no registered study covers the default ATT/ATC at a wrong
   outcome model; the committed probe (192/200) is the evidence. The known-score sentence: it
   averages over every patient weighted by the chance of the offer, agreed within 0.001 here and
   had the same spread over the 200 draws.
5. ATT-vs-ATC "larger" rests on the truths and the simulated law, not on the intervals; RR reads
   "1.39 times as likely if every patient got the offer as if none did".
6. Keep the default ATT form (the manager's question is the effect among patients this pilot
   offered; no efficiency gain on this law).
7. `NARRATION_SOURCES` also for `draw-check-reading` (0.193, 0.795 from `association`).
8. Word target: at most 1,995 main-path words; fallback: move "Try to break the result" to open
   Go deeper (outline allows it).
9. Cell order after `method-evidence`: `draw-check`, `sensitivity`, `att-atc`, then the existing
   `comparison` (with `corrections`), `step-bound`. The `benchmark()` refusal links the owner page.
