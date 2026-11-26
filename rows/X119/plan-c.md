# X119 part (c): `sequential-pricing` notebook

Plan for part (c) of X119, written 2026-11-26 against cleverly-tmle main `86e18339`. Source review:
`reviews/ex-sequential-pricing.md` (26 findings, at `d30703e`). Docs only: no code, no study.
Branch `claude/project-thread-eldx5a` in both repos.

## What moved since the review

Fix-9 (#748), X108 (#759 to #786) and `dc96f363` (the longitudinal-SDR regeneration) already changed
the page. Re-checked on `86e18339`:

- The probes were rerun on current code. `sweep.csv` row 0 (seed 1000) holds `lo`/`hi` equal to the
  printed MOVER and skew-t intervals (-0.12138, -0.09189 renewal rise; -0.48321, -0.22595 revenue
  rise), and recomputing coverage from the csv `lo`/`hi` gives 190, 191, 191, 192, zero-in-interval
  85, warnings 83 and 82: every Details number of the page matches. So F02 holds only for the
  placebo probe: `placebo.py` prints "share of draws whose 95% **Wald** interval holds 0: 0.9475"
  (`np.abs(values) <= 1.96 * errors`), and the page quotes "94.75% of the 95% intervals contain 0".
- F07 (version line), F09 (influence `kish`), F10 (weights figure), F20 (association heading and
  "associations only"), F25 (user guide "Shift a continuous dose over time") are done.
- EC-28 (`ratio_trim` shown): the X108 cap-curve cell prints `truncation_curve`, whose column is
  `ratio_trim`. The `assessment-reading` Details still says "`Targeting(ratio_trim=q)` ... this page
  does not use it", which is now false in spirit.
- F11: `Inference(variance="policy_weighted")` is now reachable from `TMLEMethod`
  (`src/cleverly/methods.py:892`). Probe on this fit: label `experimental` ("Row G39.ltmle.tau3
  licenses no Wald interval, policy-weighted variance"); intervals barely move.
- Main path: 2,572 of 2,600 words (`scripts/render_for_reader_review.py`). Dropdowns do not count.
- Fast tier for this page: 49 s (`test_tutorial_semantics_at_documented_size`).

## Changes (one cleverly-tmle PR)

Notebook `docs/examples/sequential-pricing.ipynb`, callback
`tests/unit/tutorial_semantics/sequential_pricing.py`, and two rows of
`docs/development/example-notebooks.md`.

1. **F01 protocol-reading.** Replace "prints `causal study protocol: absent`" with the current
   sentence, "No study protocol was recorded." (`vocabulary.NO_PROTOCOL`,
   `src/cleverly/_summary/vocabulary.py:841`). Callback: assert `vocabulary.NO_PROTOCOL` appears
   in the markdown and that a no-protocol fit's `summary(detail="full")` prints it (one cheap
   refit of the renewal fit without `protocol=`? No: use the `identify`-level summary if it prints
   the study section; else build the full summary of a protocol-free copy of `result` only if a
   public route exists; otherwise assert the constant against the markdown only). Implementation
   picks the cheapest route that exercises the real summary path, and says which in the PR.
2. **F02 placebo share.** Drop the "94.75% of the 95% intervals contain 0" clause from the
   `refute-reading` Details and its `UNPRINTED_DECIMALS` entry. The SE-over-SD ratio 1.01 carries
   the paragraph's point ("the ratio 2.31 comes from the small spread of ten draws"), and refute's
   placebo record carries no interval to recompute the share on the page's scale. Callback drift
   guard: assert `sweep.csv` row 0 `y_price_up_lo/hi`, `y_price_down_lo/hi`, `r_price_up_lo/hi`,
   `r_price_down_lo/hi` equal the page fit's `ci` to 4 decimals, so the probe and the printed
   interval cannot drift apart again.
3. **F05 label sentence** (`ltmle-reading`). "The label does not look at the models or the plan"
   becomes: the label reads the kind of plan, the number of months, the splitting, the outcome
   scale and the weight route, not the learners, the sample size or the size of the rise
   (`src/cleverly/_support_rows.py`, the `long_row` key). Word-neutral.
4. **F06 and F21 refused checks.** Delete the Go-deeper section `skipped-checks` and fold each
   refusal into the reading that needs it (`example-notebooks.md`, "state each refused check once,
   in the reading that needs it, not in a section of its own"):
   - `sensitivity` (main path): link
     `../roadmap.md#f16-longitudinal-sensitivity-bound-estimation` and
     `../roadmap.md#f13-longitudinal-simulated-confounding-replay` in place of the bare roadmap
     link, and drop "Go deeper lists the other checks this design cannot run." Add a dropdown
     "Details: the checks this design cannot run" holding the covariate-drop refusal (empty
     baseline, X63 (c) link with anchor `#x63-missing-data-intermediates-and-designs`; engagement
     defines the band), the E-value and `simulated_confounding` refusals, and a link to
     `point-treatment-tmle.ipynb` for the checks a point-treatment fit runs.
   - `refute-reading` Details: the negative-control outcome (no pre-month-1 measure that is not
     adjusted for), `future_treatment` (needs a 0-or-1 later treatment), and the generated-outcome
     checks (Gaussian draw does not fit the renewal; revenue draws leave 0 to 10).
   Net main-path change: negative (about -10 words). Callback: move the three `skipped-checks`
   asserts to the new cells, keep every refusal check in `_check_refusals`.
5. **F03, F04 and F12 other estimators.** Rewrite `other-estimators`: `identify` lists three other
   methods that fit (SDR, sequential g-computation, the parametric g-formula); IPW refuses, in one
   sentence. Add one code cell that fits SDR on the renewal question with the page's learners
   (probe: -0.1065 (-0.1215, -0.0919) and 0.1090 (0.0936, 0.1233), label `supported`, row
   `G39.sdr.tau3`, about 17 s here) and prints it beside LTMLE. Reading: the two doubly robust
   routes agree on this draw; SDR needs only one of the two models right at each month; on this law
   `mtp-pricing` measures SDR's interval passing at three months and the cut's reading 0.92 to 0.923
   (fail) at five, by link. Keep a short table for g-computation (outcome models only, no
   protection; withholds its interval with scikit-learn learners and needs `q_bounds` for revenue)
   and the parametric g-formula (models every covariate and the outcome, link
   `parametric-gformula.md`). Non-TMLE methods are described, not extended (decision 2026-11-14).
   The g-computation revenue foil of F12 is dropped: it refuses revenue without `q_bounds`, which
   `GComputationMethod` does not take.
6. **EC-28 ratio_trim.** In the `assessment-reading` Details, replace "this page does not use it"
   with a pointer: Go deeper's cap curve refits at three trims and reports how far each moves the
   estimate. In `caps-reading` name the option once (`Targeting(ratio_trim=q)`) as what a curve
   point refits with, if the cell's words allow.
7. **F11 policy-weighted variance.** One sentence in the `ltmle-reading` Details after the
   `SparseInfluenceWarning` sentence: when that warning comes, the user guide's policy-weighted
   variance (`Inference(variance="policy_weighted")`) reports a wider interval; link
   `../user-guide/longitudinal.md#shift-a-continuous-dose-over-time` (or the bootstrap section that
   holds the option table). No label claim, no new fit.
8. **F22 method-evidence link.** Add
   `../technical-reference/longitudinal-tmle.md#validation-issues-special-to-this-method`.
9. **F24 where-next.** Add `interventions.ipynb` (one-decision continuous policies),
   `point-treatment-tmle.ipynb` if not linked by step 4, `cross-fitting.ipynb` (the out-of-fold fit
   the `ltmle` comment names), and the user guide section "Shift a continuous dose over time".
10. **F08 and F26 dev page.** `example-notebooks.md:381`: "with learned and tuned inputs" becomes
    "with a classifier-learned density ratio" (nothing tuned on the page). Add a row to "Sensitivity
    analysis for each kind of fit" for a longitudinal fit with a modified treatment policy at a
    node: nothing in `cleverly.sensitivity` runs (F16), `simulated_confounding` refuses a covariate
    after the first node (F13), and the covariate-drop benchmark refuses an empty baseline when the
    only baseline column is dropped and cannot drop a covariate that defines the band; state each
    limit in one sentence. Insert it directly after the "a continuous-dose shift" row, a spot no
    other X119 part edits. Row 388 ("no tutorial fits end-of-study SDR") is shared with part (b),
    which adds end-of-study SDR to `sequential-offers`: tell the (b) thread; whichever PR merges
    second fixes the row's wording to list both pages.
11. Re-execute the notebook (`scripts/execute_notebook.py`), then `--check`; fast callback; slow
    `-k sequential-pricing -m slow` (refit cell unchanged, but the namespace before it changes);
    `python -m tests.prose`, ledger; `nox -s docs`; `python -m tests.docs_impact`.

## Findings not taken, with reasons

- **F10 forest plot.** The page now has a figure (weights); a forest of two contrasts repeats the
  printed table and needs main-path words the page lacks (28 left).
- **F13 cross-fitted refit.** About 57 s here, more than the page's whole fast-tier cost. The sweep
  shows nominal coverage (190, 191 of 200) for the all-rows fit with these parametric learners, and
  the `ltmle` comment already names `CrossFitting(n_folds=5)` for flexible learners; step 9 links
  `cross-fitting.ipynb`.
- **F14 plan levels.** A `RegimeMean` refit costs about 13 s and the levels are already printed
  from the truth for context; the question's decision quantity is the contrast. Not worth the fast
  tier cost.
- **F15 learned cap.** Experimental on this configuration; narrowed the dev row instead (step 10),
  which the review offered as the alternative.
- **F16 alternative classifier.** A meaningful alternative (degree-3 features) took 222 s per fit
  here; a weaker one (degree 1) cannot follow the band and would teach the wrong lesson. The reading
  keeps the advice to refit with another classifier.
- **F17, F18, F19.** Optional, and F18, F19 need a data-generator change that moves every stored
  number.
- **F23.** Code comments carry the settings at no word cost; the trade is intended.
