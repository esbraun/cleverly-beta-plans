# X42a implementation review: sequential customer offers

Branch `claude/project-thread-eimhlw`, head `dbb6193`, diff `origin/main...HEAD` (20 files,
+4074/-21). Plan: `X42-plan.md` section 8 (rev 2) over sections 2 to 7. Reviewer probes are in
`_x42/review_probes/` (scripts, CSVs and logs). Nothing in `cleverly-tmle` was edited.

Checks run by the reviewer:

| check | result |
| --- | --- |
| `pytest tests/unit/test_datasets_offers.py tests/unit/test_sequential_baselines_declared.py` | 36 passed, 6.8 s |
| `pytest tests/unit/test_documentation_runtime.py tests/unit/test_documentation_links.py -k sequential_offers` | 9 passed, 10 s |
| `scripts/execute_notebook.py docs/examples/sequential-offers.ipynb --check` | exit 0, every cell reproduced; LF endings |
| `python -m tests.prose` | no gated finding on the notebook or the edited pages |
| `sphinx-build -W --keep-going` into scratch | 167 warnings, all intersphinx (`python:`, `numpy:` glossary/labels, offline sandbox), the same class on pre-existing modules. No offers-specific warning |

## Priority question: the -0.0063 "win-back bias"

**Root cause: Monte Carlo noise on seeds 1000-1099, concentrated in the shared `none` reference
arm. There is no mismatch between `make_sequential_offers`, `offers_truth`, the rule the notebook
passes, and the identified parameter. The four estimators share the deviation because they are
fitted on the same 100 data sets, not because they share a bias.**

Evidence:

| probe | result |
| --- | --- |
| What was measured. `summary.log` "bias of win_back" is the *contrast* `ate_regimen[win_back vs none]`, not the level | decomposing the sweep CSV: level `ey_regimen[win_back]` bias -0.0027 (MC SE 0.0013); implied `none` level +0.0035 (MC SE 0.0018). Shipping and win_back_ship contrasts carry -0.0058 and -0.0056 for the same reason; the four contrast estimates correlate 0.54 to 0.63 across draws through the shared reference |
| Truth vs an independent re-implementation (own code, Rao-Blackwellised over Y, 10M customers per plan; `indep.py`) | all five levels agree, |z| <= 0.43, MC SE 7e-5 to 8e-5. Quadrature at 48, 96 and 200 nodes agrees to 1e-6 |
| Truth vs the generator under `policy=` (20 x 50,000 per plan; `gen_check.py`) | none -0.40, discount +0.49, shipping +1.99, win_back +0.43, win_back_ship +0.04 SE. Shipping re-drawn on 40 x 50,000 fresh seeds: z = -0.60 |
| Pilot draws inside the sweep (100 x 10,000 under win_back) | pilot mean minus truth +0.0002 (MC SE 0.0005) |
| Logged branch (`policy=None`) through the identification formula: Horvitz-Thompson IPW with the logged columns and the *true* consent probabilities, 300 x 50,000 = 15M customers (`gen_check.py`) | win_back contrast 0.07208 vs truth 0.07218 (SE 0.00132, z = -0.08). All five levels and four contrasts within 1.41 SE. A -0.0063 contrast bias is excluded at about 4.7 SE. So censoring timing, the rule node, the fatigue count D, and week-4 engagement agree between the logged law and the truth |
| Fresh sweep of the notebook's LTMLE and IPW (declared offers, `RegimeMean`), seeds 2000-2399, n = 20,000 (`fresh.py`) | LTMLE win_back contrast bias -0.0017 (MC SE 0.0010); level -0.0004 (0.0007); none level +0.0013 (0.0009). IPW: contrast -0.0014 (0.0011). A -0.0063 bias is excluded at about 4.6 SE |
| Rule node in the notebook | the fit's 1270 win_back followers equal a hand count with the shipped rule on the same week's engagement; a one-week-lagged rule gives 900 followers on the same panel |

Power of the committed truth tests: `MONTE_CARLO_N = 250,000` gives a per-plan SE of about
0.00098 and a 4-SE threshold of about 0.0039. A level gap of 0.006 is detected with probability
about 0.98. A contrast gap of 0.006 split evenly across the two arms (0.003 each) is detected per
arm with probability only about 0.17. The test also exercises the `policy=` branch only; nothing
compares the logged branch (the estimation sample) with the truth. The three truth mutation
controls do fail as claimed (the tests pass, so each mutation is rejected).

## Findings

### BLOCKER 1. The trust step publishes a sampling fluctuation as an unexplained bias of all four estimators

Evidence. The `trust` cell says: "The win-back estimate had a bias of -0.0063 with a Monte Carlo
standard error of 0.0020. The other three estimators showed the same sign and size. The probe did
not isolate the source of this bias." The section above shows the identified parameter equals the
truth to 0.0001, and 400 fresh draws give -0.0017 (SE 0.0010). The number is a contrast, not the
"estimate" of the level, and "the same sign and size" across estimators fitted on one set of data
is not independent evidence. A reader of "How far to trust this" takes this as a defect of every
shipped estimator on this law.

Fix. Commit a larger probe (extend `sweep.py` to seeds 1000-1399, or commit a `bias_check.py`
equivalent to `_x42/review_probes/fresh.py` plus the known-nuisance IPW check in `gen_check.py`)
and replace the paragraph with the measured result, for example: "Over 400 draws the win-back
contrast had a bias of -0.0017 with a Monte Carlo standard error of 0.0010. A Horvitz-Thompson
estimate with the true offer and consent probabilities on 15 million logged customers gives
0.0721 against a truth of 0.0722." Update `UNPRINTED_DECIMALS` and `summary.log` sources. Fix
`_x42/notes.md` ("source not isolated") the same way.

### SHOULD-FIX 2. The tutorial seed was chosen because every interval covers, and the page does not say so

Evidence. `_x42/notes.md`: "seed 42 gave a paired win_back - discount interval that missed the
truth ...; seed 3 is the first seed where every interval of every fit covers." The notebook then
narrates "All four intervals contain their true values on this draw", the secondary fit's
coverage, the pilot agreement and the paired intervals. Each statement is hedged "on this draw",
but the draw was selected on those outcomes. With roughly 20 intervals on the page, a random seed
covers all of them only on a minority of draws, so the page is unrepresentative by construction.

Fix. Either choose the seed by a rule fixed before looking at outcomes (and keep any miss, which
`example-notebooks.md` allows with the sweep's coverage beside it), or state in Step 1 or the
trust step: "The seed was chosen as the first on which every interval covers. The review probe
gives the coverage over 100 draws." The second option needs no re-execution.

### SHOULD-FIX 3. The four-estimator reading does not give the condition that plan rev 2 (B1) requires

Evidence. Section 8 B1 adopts option 1: narrate the agreement "and state the condition: the logged
probabilities depend only on recorded strata that every main-terms model includes, so the
untargeted plug-in nearly solves the efficient score." The `compare` reading says the logged
probabilities depend on engagement "which every model here includes", then switches to the
outcome interaction and ends "on this draw they land close to LTMLE". The reason the agreement is
expected (the clever covariate 1/g(L_t) lies in the span of the regression, so targeting moves
the plug-in little) is missing, and the paragraph reads as luck.

Fix. Replace the last two sentences of that paragraph with, for example: "Each weight 1/g is a
function of engagement, which every regression includes. So the regression fit nearly solves the
equation that targeting solves, and the targeting step moves the estimate little. This is a
condition of this design, not a property of g-computation." The probe medians that follow already
support the "on this law" scope.

### SHOULD-FIX 4. The callback claims to check the rule node but tests only the imported function

Evidence. `tests/unit/tutorial_semantics/sequential_offers.py:210-218`, comment "The rule plans
read the engagement of their own week", calls `offer_for(engaged)` on the shipped function and
never evaluates `plans[label]`. A notebook rule that read `engaged@{week-1}` would pass this block.
The relation is caught today only indirectly: the crude follower list `[718, 427, 525, 1270, 928]`
and the summary line `win_back: 1270` are asserted separately. A lagged rule gives 900 followers on
this panel, so an explicit equality is a real witness.

Fix. Assert `crude["followers"]` equals the week-3 `n_followed` of the support report for every
plan, with a comment naming it as the rule-node witness. Delete or rewrite the vacuous block.

### SHOULD-FIX 5. The truth test cannot see a contrast gap of 0.006, and the logged branch is not compared with the truth

Evidence. See the power paragraph above: a 0.006 contrast gap split across two arms passes
`test_the_truth_agrees_with_a_monte_carlo_draw_of_the_intervened_law` for both arms with
probability about 0.69 (0.83 per arm).
The estimation sample comes from `policy=None`, which no test compares with the truth; the two
branches share code except the offer and consent lines, so the risk is low but nonzero.

Fix. Either test contrasts with a common-random-numbers draw (one seed for all five plans, so the
contrast SE falls well below the level SE), or raise `MONTE_CARLO_N` to 10^6 (the plan's figure;
the fixture costs 3.8 s now). Optionally add a fast logged-branch check: Horvitz-Thompson IPW
with `p_*` and `law._consent` on a 10^6 logged draw within 4 SE of each level (SE about 0.005; it
catches gross divergence such as consent drawn on L_{t+1}).

### NIT 6. The examples index names the failure mode backwards

`docs/examples/index.md`, retailer table: "a paired comparison that ignores the shared sample
overstates the standard error". The comparison that ignores the shared sample is the unpaired one.
Write "an unpaired comparison of two policies, which ignores the shared sample, overstates the
standard error of their difference".

### NIT 7. The truncation step labels the analysis, not each point of the curve

`truncation-heading`: "This analysis is a different estimator, not a sensitivity interval, and the
curve does not pick a preferred bound. It is descriptive." The roadmap asks to label the curve as
"a descriptive estimator change". Write: "Each point of the curve is a descriptive estimator
change: a different estimator, not a sensitivity interval, and no point is a preferred bound."

### NIT 8. Trust table, row 2, prints a 99% interval as "coverage 0.9272 to 0.9644"

The evidence page prints it the same way, but the trust table's "result" column gives point values
for the other rows. Write "coverage 0.948 (99% interval 0.9272 to 0.9644)". Row 1's law says
"binary offers" for a health SMART; write "binary treatment".

### NIT 9. "SDR equals LTMLE within 0.0005" borrows the probe's decimal

`sdr-reading` makes a claim about this draw, but `0.0005` passes the narration test only because
`UNPRINTED_DECIMALS` lists it as the probe median. The draw's printed value is 0.0004 (`compare`).
Write "within 0.0004 (Step 8 prints the distance)" or move the sentence after Step 8.

### NIT 10. Test and docstring wording

- `tests/unit/test_datasets_offers.py:3-4` calls `_enumerated_mean` "an independent enumeration".
  It reuses `law._first_engagement`, `_next_engagement`, `_fatigue_step` and the same path loop, so
  it checks only the bookkeeping. Say so, or make it independent (as `indep.py` is).
- `src/cleverly/datasets/offers.py:62`: comment "expit(intercept + tenure * tenure)" should read
  "expit(intercept + e1_tenure * tenure)".
- `make_sequential_offers` Returns mixes a type-only entry (`dataframe`) and a named one
  (`truth : dict ...`). Name both (`panel : dataframe`).
- `test_sequential_baselines_declared.py:250-253`: "a dropped cumulative factor moves an estimate
  here" holds for the IPW variants only (reviewer mutation: a constant censoring model moves Hajek
  and HT by up to 0.041 and leaves g-computation exact). Scope the sentence to IPW.
- Protocol eligibility says "Marketing consent"; censoring is "tracking consent". One sentence in
  the protocol reading that they are two consents would prevent a misreading.

## What is correct (checked)

| area | finding |
| --- | --- |
| law and truth | enumeration over 16 engagement paths, 48-node `hermegauss`, converged; censoring absent under the intervention; D counts discounts to engaged customers in both generator and truth; the rule reads L_t in both |
| mutation controls (truth) | lagged rule rejects exactly win_back and win_back_ship; dropped week-3 discount rejects discount; consent-weighted truth rejects at least 4 plans |
| declared-factor tests (M6) | reviewer mutations: constant censoring model moves Hajek/HT by 0.0025 to 0.041; reading the declaration by sorted position moves Hajek by up to 0.044 and HT by up to 0.25; g-computation stays exact under both, and the support-report test shows the declaration reaches its weights only |
| four-estimator table | LTMLE/SDR consistent if outcome regressions or consent model are correct (offer factors exact); g-computation needs the regressions; IPW needs the consent model. Correct |
| paired comparison | `result.contrast` on the joint curve; unpaired SE larger on 100 of 100 probe draws; arithmetic of the three rows matches the stored output |
| truncation | shown only on the estimated-mechanism analysis; not on the declared fit; the score-cell unit is defined |
| sensitivity | the guide's longitudinal benchmark row; aimed at consent loss; tenure cannot be dropped (library limit 4 in notes) and the page says so |
| deployment check | `RegimeMean` level; SE of the difference `hypot(0.0133, 0.0049) = 0.0142`; 0.0050 / 0.0142 = +0.35; "no applied data access exists" stated in the notebook, the examples index and the trust table |
| trust table values | rows 1, 3, 4 and the step-8 control figures (1.7 to 2.0 SD, coverage 0.48 to 0.61, SE ratio near 1.00) match `known-node-mechanisms-ltmle.md`, `method-evidence/sequential-baselines.md` lines 37, 47, 231 and 273 |
| docs contract | `docs/README.md` recount (ten tutorials, two programs); `docs/examples/index.md` scope sentence, new section, toctree; reverse links from `sequential-baselines.md`, `longitudinal-tmle.md#known-node-mechanisms`, and two `user-guide/longitudinal.md` sections; roadmap keeps the anchor and only the pricing row; `docs/api/datasets.md` and `object-index.rst` list the five functions |
| notebook contract | cell ids per the outline, a reading after every code cell, execution span 11 s, `--check` clean, LF endings, every seed and `n_jobs=1` set, no refusal executed |

## Verdict

**Revise (small).** Fix BLOCKER 1 (replace the "unexplained bias" paragraph with the measured
null result from a committed, larger probe) and SHOULD-FIX 2 to 4; markdown-only except the
callback edit, so no re-execution is needed. SHOULD-FIX 5 is a test-strength improvement that
can land in the same PR. The law, the truth, the generator, the declared-factor tests, and the
docs contract are sound.

## Disposition (remediation of dbb6193, branch `claude/project-thread-eimhlw`)

Commits in `cleverly-tmle`: `035e0df` (probes), `6ab929b` (tests and source nits), `409d38f`
(notebook, callback, index), `07b1410` (merge of `origin/main` at `241a851`; the notebook
`--check` was clean after the merge).

| finding | what changed | commit |
| --- | --- | --- |
| BLOCKER 1, "unexplained -0.0063 bias" | Trust step rewritten with the measured result. New `bias_check.py` and `summarize_bias.py` (400 draws, seeds 2000-2399, LTMLE and IPW, levels and contrasts) and `logged_branch_check.py` (no fitted model: `policy=` cohorts at 60 x 50,000 per plan, and Horvitz-Thompson on 300 x 50,000 logged customers) are committed under `reviews/notebook-review/probes/sequential-offers/` with CSV, logs and `bias_check_summary.log`. Reproduced here: LTMLE win-back contrast bias -0.0017 (MC SE 0.0010), level -0.0004 (0.0007), none level +0.0013 (0.0009), IPW contrast -0.0014 (0.0011); logged HT contrast 0.0721 vs truth 0.0722 (SE 0.0013). The page also keeps the first sweep's -0.0063 (SE 0.0020), says the two sweeps differ by about two joint SEs, and says the probes do not show that the bias is zero or its cause (pooling the sweeps gives about -0.0026, so the page does not claim a null). `UNPRINTED_DECIMALS` re-sourced; the callback now reads the committed probe logs. `_x42/notes.md` updated | `035e0df`, `409d38f` |
| SHOULD-FIX 2, seed chosen for coverage | Seed is now 1000 (pilot 101000), the first seed of the swept range 1000-1099, stated in Step 2 as a rule set before the run. Notebook re-executed and `--check` clean. Every reading and narrated decimal rewritten for the new draw. All intervals again cover on this draw, and the page says it is one draw. Draw-dependent facts reported plainly: the shipping interval starts at 0.0000 (p = 0.0500); one shipping weight reaches the cap of 100 (truncated share 0.002, so the old "no truncated weight" sentence is replaced); the fit sits 1.01 SE below the pilot; the crude shipping contrast lands within 0.01 of its truth (the callback witness now names only the two plans the reading narrates). The probe-median comparisons say which side of its median each distance falls on | `409d38f` |
| SHOULD-FIX 3, B1 condition | Four-estimator reading gives the reason: each weight is a function of engagement and tenure, which every regression includes, so the regression nearly solves the equation targeting solves; a condition of this design, approximate because the regressions are main-terms | `409d38f` |
| SHOULD-FIX 4, vacuous rule-node block | Block deleted. The callback asserts the hand-counted followers equal the fit's week-3 `n_followed` for every plan, and that a one-week-lagged win-back rule follows a different count | `409d38f` |
| SHOULD-FIX 5, truth test power | `MONTE_CARLO_N` 250,000 -> 500,000 (1,000,000 cost 22 s of fixture; 500,000 gives a 4-SE contrast threshold of 0.004 and about 0.98 power at a 0.006 contrast gap). New contrast test per plan against `none`. New logged-branch Horvitz-Thompson test at 1,000,000 customers (SE about 0.004: gross divergence only, documented) with a mutation control that drops the consent weights (rejected by more than 10 SE). Tutorial seed in the test file follows the notebook | `6ab929b` |
| NIT 6, index wording | "an unpaired comparison of two policies, which ignores the shared sample, overstates the standard error of their difference" | `409d38f` |
| NIT 7, truncation label | "Each point of the curve is a descriptive estimator change ..." | `409d38f` |
| NIT 8, trust table | Row 2 reads "coverage 0.948, 99% interval 0.9272 to 0.9644"; row 1 and the sentence below the table say "binary treatment" | `409d38f` |
| NIT 9, borrowed 0.0005 | SDR reading says "within 0.0006 ... Step 8 prints the largest distance" (printed value of this draw) | `409d38f` |
| NIT 10, wording | `_enumerated_mean` described as reusing the law's step functions (bookkeeping check only); e1 comment fixed; Returns names `panel : dataframe`; dropped-factor sentence scoped to IPW with a pointer to the mutation control; protocol reading says marketing consent and tracking consent are two consents (the protocol text and its fingerprint are unchanged) | `6ab929b`, `409d38f` |

Checks after the merge: `ruff format .` and `ruff check .` clean; `mypy` clean (121 files);
`python -m tests.prose` exit 0 with no unjudged finding (`tests/prose-report.md` unchanged);
`pytest -n 4` on `tests/unit/test_documentation_*.py`, `test_datasets_offers.py`,
`test_sequential_baselines_declared.py`, `test_study_provenance.py` (2803 passed) and on
`-k "prose or notebook or tutorial or offers"` (181 passed); notebook `--check` exit 0; LF endings.
The full fast suite was not run: the only `src/` change is a comment and a docstring name.
