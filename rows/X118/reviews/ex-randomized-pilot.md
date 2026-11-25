# Docs review: `docs/examples/randomized-pilot.ipynb`

Reviewer thread: "Review randomized pilot example" (project cleverly_tmle). Review only; no docs or code were edited and no PR was opened.

- Reviewed: `esbraun/cleverly-tmle` at `d30703e68f980df2d99ab31f3a14281df3307c3e` (origin/main, 2026-11-25), `cleverly` 0.2.8.
- Notebook last changed in `cde7e00` (2026-11-13, "WIP: the asymmetric interval screen (Fix-3)"); its stamp records `cleverly` 0.2.4, commit `26d6a17`.
- Read first: `CLAUDE.md`, `docs/development/writing-for-readers.md`, `docs/development/example-notebooks.md`, `docs/technical-reference/index.md`; then the notebook, its callback `tests/unit/tutorial_semantics/randomized_pilot.py`, its probe `reviews/notebook-review/probes/randomized-pilot/`, `src/cleverly/datasets/pilot.py`, the sensitivity, validation and plotting code, and the technical-reference and method-evidence pages the notebook links.

## What I ran (all in a scratch venv, `pip install -e .[all]`; nothing written into either repo except this file)

| check | result |
| --- | --- |
| `python scripts/execute_notebook.py docs/examples/randomized-pilot.ipynb --check` (re-executes every cell, including the refutation refit, writes nothing) | exit 1, and the only difference is cell `setup`: stored `cleverly 0.2.4`, fresh `cleverly 0.2.8`. Every number in every other cell reproduces on 0.2.8 |
| `pytest tests/unit/test_documentation_runtime.py -k randomized-pilot` (fast tier) | 6 passed |
| `pytest tests/unit/test_documentation_links.py -k randomized-pilot` | 2 passed |
| `python -m tests.prose --path docs/examples/randomized-pilot.ipynb` | only the advisory long-sentence list |
| the notebook's seed sweep, `reviews/notebook-review/probes/randomized-pilot/sweep.py`, re-run unchanged at `d30703e` (200 draws, 4 processes) | one row differs from the committed `sweep.log`: see RP-1 |
| calls the notebook does not make, run on the notebook's own fit (seed 21, n = 3,000, recorded chances, logistic outcome model) | outputs quoted under RP-5 to RP-10 |
| a 100-draw sweep (seeds 5000 to 5099, my own script, not committed) of ATT and ATC against truths computed by quadrature | RP-7 |

## Methods the notebook uses

`make_randomized_pilot`, `navigation_protocol` and `StudyProtocol` (`dataclasses.replace`), `CausalStudy`, `PointTreatment(treatment_probabilities=...)`, `identify(ATE(reference=0))`, `TMLEMethod` with a logistic outcome learner, `CrossFitting(enabled=False)` and `CrossFitting(n_folds=5)`, `Inference`, `Runtime`, `result.assess()` (only the `support` and `nuisance_models` reports are read), `result.diagnostics.refute()` (default `placebo`, `random_common_cause`, `subset`), `DRTMLEMethod` with reduced learners, `AdaptiveIPTWMethod`, `Targeting(step_bound=0.5, iterate="best", max_iter=1000)`, `thread_limit`.

## Checked and current (no finding)

Every call in the code cells runs on 0.2.8 and the stored outputs reproduce (above). Narrative claims I verified against code, a test, or a committed study page:

- A recorded chance outside the weight cap stops the fit with a message that names `g_bounds=` (probe: `Targeting(g_bounds=0.3)` raises `CapabilityError: treatment_probabilities has 3000 values outside the truncation bounds [0.3, 0.7]`; `src/cleverly/data/known_mechanism.py:622`).
- "Treatment model: known (declared)" prints as the page says; the overlap and weight numbers match `result.diagnostics.support()` (effective rows 969.2 and 952.3, largest weight 5.00).
- The verdict column reads `descriptive` for all three refutation tests; the page's reason ("no simulation study covers this kind of fit") matches the printed state.
- The DR-TMLE statement ("TMLE's interval is valid or too wide whenever DR-TMLE's is valid") is the same sentence as `docs/technical-reference/dr-tmle/index.md:99`; the Moore and van der Laan 2009 Section 4.2 pointer matches `docs/technical-reference/point-treatment-tmle.md:1271`.
- The method-evidence table matches the study pages: `known-treatment-mechanism.md` (law with a two-level stratum, a stacked five-fold CV-TMLE row), `known-mechanism-dr-tmle.md` (same law), `adaptive-iptw.md` (ten folds, `drtmle` comparator pending, line 17 and 27).
- The `Targeting` step-bound paragraph matches `docs/technical-reference/point-treatment-tmle.md:634-648` (`step_bound`, `step_search`, `iterate`).
- The page's simulated claims about the data (a larger effect in the high-risk group, `high_risk` = 1 when `discharge_risk` > 0, two unused covariates) match `src/cleverly/datasets/pilot.py:16` and `:48`.
- Not checked: the two Moore and van der Laan (2009) citations are first-hand paper claims. The technical reference states the same results, so I treated them as consistent with the repo, not as verified against the paper.

## Findings

Kinds: STALE (a claim or number no longer matches current code), MISSING-USE (a shipped tool this scenario naturally calls for), MISSING-PAGE (a section, link or required item that is absent). Size is S (under an hour of edits, no new study), M (a new section with new cells and callback assertions), L (needs new code or a registered study).

| id | kind | size | one line |
| --- | --- | --- | --- |
| RP-1 | STALE | S | the "61 of 200" coverage of the fitted-chance fit is 58 of 200 on current code |
| RP-2 | STALE | S | stored outputs and stamp are from 0.2.4; `--check` on 0.2.8 differs only in the printed version |
| RP-3 | STALE | S | the interval note that Fix-3 added to every binary difference summary is printed and never read |
| RP-4 | STALE | S | "The page does not ask how strong a missing confounder would have to be" contradicts `result.assess()` on this page |
| RP-5 | MISSING-USE | M | no sensitivity section, although five analyses run on this fit and the page's own main caveat is a broken draw |
| RP-6 | MISSING-USE | S | "no hidden confounding holds by design if the pilot followed its draw" is never checked against the data |
| RP-7 | MISSING-USE | M | ATT, ATC, risk ratio and odds ratio run, are `supported`, and answer the pilot's obvious next questions |
| RP-8 | MISSING-USE | S | the estimating-equations check is not shown |
| RP-9 | MISSING-USE | S / M | the pilot targets high-risk patients and the law has a larger effect there, but the page never shows or links the heterogeneity tools |
| RP-10 | MISSING-USE | S | no figure, although overlap, balance and forest plots run on this fit (optional) |
| RP-11 | MISSING-PAGE | S | the user guide pages that document `treatment_probabilities=` do not link this example |

### RP-1: STALE: the repeated-draw coverage for the fitted-chance fit moved from 61 to 58

- Where: cell `failure-reading` ("over 200 simulated draws its interval contained the truth only 61 times, against 186 for the recorded chances"); `tests/unit/tutorial_semantics/randomized_pilot.py:57` asserts `"covered 61 of 200"` against the committed log; `reviews/notebook-review/probes/randomized-pilot/sweep.log`.
- Evidence: the committed log and CSV come from `cad9419` (2026-11-13), before the asymmetric interval became the default for binary differences. I re-ran `sweep.py` unchanged at `d30703e`. Every row is identical to the committed log except `tmle_fitted_g_in  ... covered 58 of 200` (committed: 61). The CSV differs in the `tmle_fitted_g_in_covered` column for three seeds (1038, 1072, 1132); the estimates and standard errors are bit-identical. The recorded-chance rows (186 of 200 and the mean error, SD, SE/SD) are unchanged. The fast tier passes because it only compares the prose with the committed log, not the log with the code.
- Fix: re-run `sweep.py`, commit the new `sweep.log` and `sweep.csv`, change "61" to the new count in `failure-reading`, and update `_assert_sweep_log`. Order it after Fix-3 PR 3 (MOVER and skew-t intervals) lands, since that PR can move the interval again (guess: I did not read its diff). The edit is markdown only, so it does not need a re-execution by itself.
- Size: S. Related cross-check: if any other notebook quotes a count from a probe log written before the asymmetric default, the same drift exists. I did not audit those.

### RP-2: STALE: stored outputs and execution stamp are from `cleverly` 0.2.4

- Where: cell `setup` prints `cleverly 0.2.4`; notebook metadata `cleverly_execution.recorded` has `cleverly_version: 0.2.4`, `cleverly_commit: 26d6a17`, `cleverly_worktree_clean: false`.
- Evidence: the `--check` run above. All other cells reproduce.
- Fix: re-execute and re-stamp with `python scripts/execute_notebook.py docs/examples/randomized-pilot.ipynb` when RP-3 to RP-9 change a code cell (any code edit forces it anyway); nothing moves except the version line. Do not re-execute for this alone if no code cell changes (a markdown edit keeps the stamp).
- Size: S. Cross-notebook note: `grep` finds `cleverly_version: 0.2.4` in 14 of the 22 notebooks under `docs/examples/`, so this is a shared state, not a pilot problem (14 at 0.2.4, 6 at 0.2.6, 2 at 0.2.3; guess: a sweep re-stamp would be cheaper as one item than as 22).

### RP-3: STALE: the interval note under the estimate summary is printed and never read

- Where: cell `estimate` output, Note [1]: "The interval of ate, a difference of two proportions, is built from the two proportions' log-odds intervals, so it need not be centred on the estimate. The p-value is the level at which the interval would just reach the null value." The `estimate-reading` cell never mentions it. The same note appears in the stored outputs of `collaborative-tmle`, `sequential-offers`, `sequential-pricing` and `weekly-outcomes`, with no prose reading in those four either (probe: scan of every notebook's markdown for "log-odds interval", "centred", "asymmetric").
- Evidence: the summary of the notebook's own fit (probe 4 output); the rule in `docs/development/example-notebooks.md:222` ("Give every printed library word a plain meaning") and R4 of the guide. On this fit the interval is nearly symmetric (0.1524 - 0.1115 = 0.0409 below, 0.1927 - 0.1524 = 0.0403 above), so the sentence the page needs is short.
- Fix: one or two sentences in `estimate-reading` ("the interval is built on the log-odds scale of each proportion, so it can sit slightly off-centre; here it is almost centred"), or trim the printed output to the table. Do the same in the other four notebooks under one item.
- Size: S.

### RP-4: STALE: the conclusion says the page does not ask the sensitivity question, but `result.assess()` on this page already answers it

- Where: cell `interpret`, second paragraph: "The page does not ask how strong a missing confounder would have to be. That question is about factors that drove the offer, and the random draw left none". Also cell `assessment`: `assessment = result.assess()`.
- Evidence: on this fit `result.assess()` now runs 8 checks, including the robustness value (0.119, 95% limit 0.093), the omitted-confounding bound and the E-value (2.13; 1.86 for the interval); the summary line reads "Checks run: 8 ... nothing needs attention", and the page's own `attention` print ("none") covers them. So the page's own cell computes the answer the conclusion says it does not ask for. Also the At a glance caveat ("if staff overrode the draw, it fails") is the situation the sensitivity tools describe, so the reason given for skipping is the page's main caveat. Rule at `docs/development/example-notebooks.md:288-293`: every tutorial runs the sensitivity analysis its fit supports.
- Fix: replace the paragraph once RP-5 lands; if RP-5 is deferred, at minimum reword the sentence so it does not claim the library has nothing to say, and name the tools.
- Size: S (the rewording); the analysis itself is RP-5.

### RP-5: MISSING-USE: no sensitivity section; five analyses run on this fit and one is refused

- Where: no section "What if a confounder is missing?" (the required landmark in `docs/development/example-notebooks.md:90`; sensitivity row for point-treatment TMLE at `:266`).
- Evidence (probe 1 and 3, `result.sensitivity`, seed 21):
  - `robustness_value()`: 0.119, 95% limit 0.093.
  - `omitted_confounding()` at the default strengths (cf_y = cf_d = 0.03): range [0.1157, 0.1892], one-sided limits [0.0811, 0.2229], "range excludes 0". Derivation for a declared known mechanism: `docs/technical-reference/validation-methods.md:1438-1441` (the mechanism term is zero), `src/cleverly/sensitivity/omitted_variable.py:876-895` (plug-in limits open for a declared known mechanism).
  - `evalue()`: risk ratio 1.393 gives 2.13, and 1.86 for the interval limit.
  - `marginal_bounds()`: runs, but prints "No validation study licenses the interval for the range for this kind of fit, so read it as descriptive"; the range at gamma = 1.5 already includes 0 ([-0.0126, 0.2703]). A reader would need that explained; optional.
  - `benchmark()` is refused with a `CapabilityError` that says a known design mechanism leaves nothing to calibrate against (`src/cleverly/sensitivity/omitted_variable.py:3414-3425`). The rules say to state a refusal once, in one sentence, inside the reading.
  - `simulated_confounding(grid=ConfounderStrengthGrid(treatment=(0.0, 0.05, 0.1), outcome=(0.0,)))` runs in 0.03 s on this fit: the estimate moves 0.152, 0.123, 0.100, and the association column is -0.019 to -0.032, which `docs/development/example-notebooks.md:296-300` reads as mislabeled treatments, not confounding. Under the checks rule it qualifies only if it is the only sensitivity output that reads the page's own fit; here three others do, so name it and link `point-treatment-tmle.ipynb` (judgement call, not a verified requirement).
- Fix: add the section between "Try to break the result" and "What we can and can't conclude" with `robustness_value()`, `omitted_confounding()` and `evalue()`, each read as `docs/development/example-notebooks.md:245` asks (name the side each strength measures, read the robustness value as a floor, and quote a tipping strength the cell computes); connect it to the staff-override caveat in At a glance; add `check`/`check_refits` assertions and update `REFIT_CELLS` only if a refit cell is added (`robustness_value`, `omitted_confounding`, `evalue` are cheap and not refit cells; `simulated_confounding` and `benchmark` are). Rewrite RP-4's paragraph in the same change.
- Size: M. Caution: the main path before "Go deeper" is already about 2,430 words and "Go deeper" about 670 (my count of markdown words by cell), and the outline puts the section on the main path, so expect to trim elsewhere.

### RP-6: MISSING-USE: "no hidden confounding holds by design if the pilot followed its draw" is stated, not checked

- Where: cell `identify-reading` ("'No hidden confounding' holds by design if the pilot followed its draw."), cell `association` (the group table already prints `recorded_chance` 0.2 / 0.8 beside `share_offered` 0.193 / 0.795), cell `interpret`.
- Evidence: `sensitivity.covariate_balance(result)` runs (probe 9): weighting by the recorded chances moves `discharge_risk` from 1.105 to 0.016, `age` -0.009 to -0.031, `prior_utilization` 0.040 to 0.080, and `medication_burden` -0.041 to -0.118. The library flags 1 of 4 as above its 0.1 threshold and says "the treatment model has not made the groups alike on it". My estimate (an approximation, not a derived value): the standard error of a weighted standardized difference here is about sqrt(1/969 + 1/952) = 0.045, so 0.118 is about 2.6 standard errors; with four covariates that is unusual but not impossible on one draw (seed 21). `plotting.balance(result)` and `plotting.overlap(result)` also run. `docs/development/example-notebooks.md:242` asks overlap readings to say what the model cannot see; the page's overlap reading does not say that the recorded chances themselves are an input, and the data cannot show that staff followed them beyond these checks.
- Fix: add a short "Did the pilot follow its draw?" check in "Check the fit": compare share offered with recorded chance per group (already printed), print `covariate_balance`, and read it in plain words. The page must explain the flagged `medication_burden` (0.118 against the 0.1 line) as a chance difference or change the seed; do not hide it. Decide with an Opus review whether a different seed is an acceptable fix (guess: it is not, since the draw is part of the stored results, but the callback's `UNPRINTED_DECIMALS` and the assertions would move).
- Size: S to M depending on the seed decision.

### RP-7: MISSING-USE: ATT, ATC, risk ratio and odds ratio

- Where: the notebook only asks the ATE. `docs/development/example-notebooks.md:333` says "No tutorial fits `ATC`" and lists ATT only on `twins-causal-inference`; the worked-examples row `:332` lists risk and odds ratios only on `population-impact`.
- Evidence (probe 4 and 10, same fit and the page's learner): `ATT()` 0.227 [0.181, 0.273]; `ATC()` 0.076 [0.028, 0.124]; `RiskRatio(reference=0)` 1.393 [1.272, 1.526]; `OddsRatio(reference=0)` 1.855 [1.569, 2.193]. All four read `supported`, row `T31`, and all four run on a declared known mechanism (the registered study `docs/technical-reference/method-evidence/known-treatment-mechanism.md:20` lists ATE, RR, OR, ATT and ATC; the ATT and ATC are paired with R `tmle` at the correct outcome regression only, which is the opposite of this page's deliberately wrong outcome model, so check what the study says for a wrong regression before the page claims coverage). `Targeting(conditional_form="known_score")` also runs on this design and reads `supported`, row `T55.binary`: ATT 0.226 [0.180, 0.273], ATC 0.076 [0.028, 0.124] (technical reference `point-treatment-tmle.md:1295-1337`, study `known-score-att.md`).
- Why it fits: the page's own story is that the pilot offered the program mostly to high-risk patients, and the generator's effect is larger there (`src/cleverly/datasets/pilot.py:48`), so ATT and ATC genuinely differ. A quantity "among the patients who got the offer" is the manager's follow-up; a risk ratio is the plain way to say "how much more likely a successful transition".
- Truths: `randomized_pilot_truth()` (`src/cleverly/datasets/pilot.py:52`) returns only `ey0`, `ey1` and `ate`. By quadrature (my script; g depends on the risk group only) the exact values are ATT 0.1789, ATC 0.1051, ATE 0.1420. On the page's seed the ATT interval does not contain the truth: the estimate 0.227 is about two standard errors above 0.1789, and the interval [0.181, 0.273] starts just above it. Over 100 other draws (seeds 5000 to 5099, n = 3,000, same fit) the coverage was 92 of 100 for ATT (mean error +0.0013, SD of the estimates 0.0279 against a reported standard error near 0.024 on the page's draw) and 94 of 100 for ATC. By the rule at `docs/development/example-notebooks.md:240` the page cannot call that ATT miss sampling variation without a larger sweep (at least 60 draws; mine was 100 and shows 92, below nominal), so the plan must either choose a different display or run the sweep first.
- Fix: add a section (under "Go deeper" if the word budget is tight) that fits `ATT`, `ATC` and `RiskRatio`, extends `randomized_pilot_truth()` with exact `att` and `atc` values (a small code and test change, plus the `docs/api` docstring example), reads the ATT/ATC gap as the effect differing by risk group, and updates `docs/development/example-notebooks.md:332-333` and the examples index. Add a registered-study line to the `method-evidence` table or say what is not covered.
- Size: M (L if the ATT miss is traced to a calibration problem and needs a study; that is a guess, not a finding).

### RP-8: MISSING-USE: the estimating-equations check is not shown

- Where: cell `assessment` reads only `support` and `nuisance_models`; the step-bound section talks about "the weighted average of their errors is zero" (`step-bound-heading`) without showing the check.
- Evidence: `result.diagnostics.score_equations()` runs and prints "Result: passed", allowed error 0.001 x SE / sqrt(n), ratios 0.00e+00 for both the outcome-mean equation and the ATE; it is also the one "Checks" row of `result.assess()` ("equations solved passed"). `docs/development/example-notebooks.md:211` says to print a score check as pass or fail and the rounded ratio to its threshold, never a raw residual below 1e-8 (this fit prints `0.000e+00`, so print the pass line and ratio only).
- Fix: add two lines to the `assessment` cell and one sentence of reading ("the correction step solved its equation; that is needed for the standard error to describe this estimate, but it does not show the standard error is right", the library's own wording).
- Size: S.

### RP-9: MISSING-USE: heterogeneity by risk group and the "offer only high-risk patients" policy

- Where: cell `plan` says the pilot "favored the patients it expected to gain most"; "Where to go next" (`where-next`) links `point-treatment-tmle`, `sequential-offers` and the reference pages but not `conditional-effects.ipynb` or `treatment-rules.ipynb`, the two tutorials for these questions.
- Evidence (probe 7, same fit): `ConditionalContrast(Modifiers(["discharge_risk"], domains={"discharge_risk": (-4.5, 4.5)}))` with `method="ep"` runs on the known-mechanism design, reads `experimental` and carries no interval (the EP summary says so); a `RegimeContrast((Rule(high-risk only), Static(0)))` with the page's TMLE runs, 0.141 [0.113, 0.170], `experimental`. `EPMethod` refuses `ATE` ("EP estimates a ConditionalContrast"), so EP is not an extra comparison for the ATE. Domain note: the data's `discharge_risk` runs from -4.28 to 3.50, so a `(-3, 3)` domain raises `DataError` (8 rows outside).
- Fix: at minimum (S) add both tutorials to "Where to go next" with one sentence each; if the ATT/ATC section of RP-7 is added, say there that the gap is an effect difference by risk group and link `conditional-effects.ipynb`. A worked section (M) is not required by the outline; both fits above are `experimental`, so a section would have to carry that label and cannot claim study support.
- Size: S for links, M for a section (not recommended without a decision).

### RP-10: MISSING-USE: no figure (optional, lowest priority)

- Evidence: `plotting.overlap(result)`, `plotting.balance(result)` and `result.plot()` (forest plot of the estimates) all return figures on this fit; `plotting.weights` refuses (it draws longitudinal weights). The outline does not require a figure, `plots.ipynb` is the plotting tutorial, and a figure needs printed values beside it (`docs/development/example-notebooks.md:218`; this page already prints every value a figure would show). Two candidates: the balance plot with RP-6 and a forest plot for the four-estimate comparison in "Go deeper".
- Fix: skip unless RP-6 or the comparison cell is rewritten anyway (guess: the benefit for the reader is small).
- Size: S.

### RP-11: MISSING-PAGE: user-guide pages that document the known mechanism do not link this example

- Where: `docs/user-guide/data-design.md:75-95` (declares `treatment_probabilities=` with no link), `docs/user-guide/methods-learners.md:57` and `:533`, `docs/user-guide/estimands.md:375`. A search of those pages for "randomized-pilot" finds nothing; the technical-reference pages (`point-treatment-tmle.md`, `dr-tmle/index.md`) and the examples index do link it.
- Evidence: `grep -rn "randomized-pilot" docs/user-guide docs/getting-started docs/workflow.md README.md docs/index.md` returns no hits.
- Fix: one "see the randomized pilot example" link in each of the first two pages. This item belongs to the user-guide review threads more than to this notebook; flagged here so the groups line up.
- Size: S.

## Not recommended (checked, no finding)

- `negative_control_outcome`: the page's pre-treatment columns are all adjustment columns, and `refute` refuses a control equal to an adjustment column ("the control fit would drop a measured confounder and give a false alarm by construction"). There is no other pre-treatment measure in the data, so this is the rule's "where the data hold a pre-treatment measure" case, which is not met. The balance check in RP-6 is the randomized-trial analogue.
- `truncation_curve()`: runs, but every limit tried moves the estimate by 0 (all chances are 0.2 or 0.8). Not informative here.
- `IPWMethod`, `GComputationMethod`: refused for a point treatment ("the baseline of a longitudinal fit"). `AdaptiveIPTWMethod` already covers the weighting-only comparison.
- `generated outcome` refutations (`dummy_outcome`, `simulated_outcome`, `plasmode`): allowed only when a reading changes the conclusion (`docs/development/example-notebooks.md:295`); none does here.
- `mechanism_law="sample"` and `PointTreatment(randomized=True)`: the first needs non-constant weights, the second is for an unadjusted trial without recorded chances; neither fits this pilot.

## Suggested grouping for the roadmap (the coordinator decides)

- One "randomized pilot: refresh" row: RP-1, RP-2, RP-3, RP-4, RP-8 (all S, one notebook edit and one re-execution; RP-1 waits for Fix-3 PR 3).
- One "randomized pilot: sensitivity and draw check" row: RP-5 and RP-6 (they share the staff-override caveat and the same cells).
- One "randomized pilot: ATT, ATC and ratios" row: RP-7, with RP-9's link fix inside it (needs the truth extension and a sweep decision).
- RP-2 and RP-3 also exist as cross-notebook items (14 of 22 notebooks stamped 0.2.4; the interval note in four more). A single cross-notebook row is likely cheaper than per-notebook copies.
- RP-10 and RP-11 ride with the rows above.
