# X121 (f) plan review: `trial-with-external-data`, plan rev 1

**Verdict: amend then implement.** Blockers 1, major 3, minor 6, nit 2.

Reviewed against cleverly-tmle `e671bb7c` (`claude/project-thread-v8m49a`, no changes). Every
file:line the plan cites was opened. Probes ran from the repo root with `.venv/bin/python`. The
scripts and their outputs are kept in
`/tmp/claude-0/-home-user/944f13d8-216b-5ca2-a989-8980b96e5fcb/scratchpad/review/`: `r1.py` and
`r1.out` (labels and summaries), `sweep.py`, `sweepA.out`, `sweepB.out` and `summ.py` (a 40-draw
seed sweep of the page's configuration).

## Verified plan claims

| claim | verdict |
| --- | --- |
| ETD-S1 already done (stamp and `setup` print 0.2.8) | holds (notebook metadata `cleverly_version: 0.2.8`, stored output `cleverly 0.2.8`) |
| main path 1,487 of 2,000 words | holds (`scripts/render_for_reader_review.py ... --output`: "PASS; 1487 main-path words of 2000") |
| ETD-S2: the offset is arm-independent; records' offer share 1,203/2,440 against the pilot's 262/560 | holds (generator in cell `data`; stored table). P(S=0 given A=1) 0.821 against P(S=0 given A=0) 0.806, so the offset moves the unadjusted gap by about 3 x 0.015 = 0.05 |
| an adjusted pooled fit is biased because at a given risk the share of record rows differs between arms | holds for adjustment on W only: in the records P(A=1 given dr) = expit(0.8 dr), in the pilot 0.5, so the offset enters E[Y given A, W] with an arm-dependent weight. K1 (`tests/studies/adaptive_tmle_trial.py:354`, `laws.fit_point`) is a covariate-adjusted pooled TMLE on `a1b` |
| `docs/examples/index.md:27` repeats the wrong mechanism | holds |
| ETD-S3: cross-fitted pilot fit refuses without `q_bounds` | holds (`src/cleverly/estimators/tmle.py:4337-4342`) |
| ETD-M2 assess counts (16 rows, 4 run and passed, 12 not run, common reason) | holds (`r1.out`: "Checks run: 4 ... Not run: 12") |
| C1: `CHECK_NAMES["corrections"]` prints "DR-TMLE corrections" on an adaptive fit; `check_label` hook exists | holds (`_summary/vocabulary.py:2153`; `_assessment_summary.py:73-91`; survival precedent `survival/diagnostics.py:214`). It prints in the Checks table and in "Rows in full" of `summary("full")`; both go through `item_check_name`, so the hook covers both. `CORRECTION_TITLE` (`vocabulary.py:1359`, used at `validation/_score_summary.py:697`) does not print for an adaptive fit: `AdaptiveTMLECorrections` has no `summary` (`r1.out`: attributes `converged, epsilon, epsilon_bias, epsilon_effect, passes`). Label wording: minor 1 |
| C2: `atmle_summary` has no Study section | holds (`estimators/_atmle_summary.py:144-146`). Appending after Assumptions and Settings matches `_point_summary.py:1174-1179`, `_dose_response_summary.py:121-124` and `longitudinal/_structural_summary.py:346-351`. "Every other result's full summary" is overstated (minor 2) |
| no link targets the old `identify-heading` anchor | holds (grep of `docs/` and `tests/` for `tell-cleverly-which` finds nothing) |
| option numbers on seed 11 (pooled 6.31, force 6.42 se 0.69, controls-only se 0.67, binary 0.320 against 0.261) | holds (seed-11 row of `sweepB.out`: `se_force` 0.6895, `se_co` 0.6731, `b_psi` 0.3197) |
| binary truth formula | holds: for pilot rows Y = 50 + (5 + 2 dr) A + 3 dr + 2 age + N(0, 8), so P(Y^a > 55 given W) = `norm.sf((55 - mu_a)/8)`, averaged over the large draw's pilot rows: 0.2611 (`sweepA.out` "truths") |
| missing-outcome mechanism meets the design's assumption | holds: `expit(1.8 + 0.5 age - 0.4 A)` depends on (W, A) only, which is the MAR row of `adaptive-tmle.md:52` ("Y independent of Delta given (W, A) among trial rows"); external rows need none (`adaptive-tmle.md:264`) |
| controls-only construction `frame[(in_pilot == 1) or (navigation == 0)]` keeps the pilot whole, so the truth stays 6.054 | holds |
| force_arm "about as wide as the pilot alone" | holds by theory (`adaptive-tmle.md:403-406`: the efficiency bound is the trial-only one) and across draws: force/alone SE ratio at least 1.020 (median 1.038) in 40 of 40 draws (`summ.py` output below) |
| controls-only "about as wide as the pilot alone" | holds across draws, though no theory says so: ratio at least 1.001 in 40 of 40 draws. The reading must not give it force_arm's reason |
| b1y is a reported stress row; studies at spline 4,000 rows and Super Learner 3,200 | holds (`adaptive-tmle.md:441-454, 493-496`) |
| the default's narrowing (0.67 to 0.46) as the page's lesson | **does not hold as a typical result**: blocker 1 |

Sweep summary (`summ.py sweepA.out sweepB.out`, 40 draws of `simulate(3000, seed)`, seeds 11 and
100 to 138, the page's learners and `Runtime(random_state=1)`):

```text
force/alone: min 1.020 median 1.038; share>=0.9 1.00
controls/alone: min 1.001 median 1.021; share>=0.9 1.00
default/alone: min 0.509 median 0.938 max 1.070; share<0.8 0.23
default below force and controls: 0.75
binary: mean err 0.0057 (mc se 0.0052), mean se 0.0341, sd est 0.0327, bias/sd 0.17, cover 40/40
controls cover 39/40 force cover 39/40
40 draws with ratio<=0.6932: 2 quartiles [0.844 0.938 1.005]
```

## Findings

### 1. blocker: the page's narrowing is a draw in the lowest 5% of its own configuration

Evidence: in the sweep above, the default-to-pilot-alone SE ratio has median 0.938 and quartiles
0.844 and 1.005; only 2 of 40 draws are at or below the page's 0.693 (seed 11), and the default is
narrower than both the forced-arm and the controls-only fit in 0.75 of draws. The study agrees:
the efficiency contrast gains on `a0` (no bias, RMSE ratio 0.677) but reports 1.022 on `a1a` and
1.056 on `a1b`, "because the gain needs the lasso to drop every arm-shift column"
(`docs/technical-reference/adaptive-tmle.md:484, 519`). The page's law has a bias (the offset), so it
is the `a1` case. The plan keeps "cut the standard error ... by about a third" (`title`,
`estimate-reading`, `interpret`), keeps the mechanism sentence "the narrowing happens here because
...", and adds a lesson whose reading sets the default against two fits that "stay about as wide as
the pilot alone", with a callback relation "the default's below them". Rule
`example-notebooks.md:274` forbids a multiplier for a relation that holds on fewer than 90% of swept
draws, and asks for "in this sample". The plan's out-of-scope reason for the generator ("the page's
lesson is the case where borrowing helps") rests on the same draw.

Remediation: run the rule's sweep (at least 60 draws, a committed probe under the plan's probes, as
`example-notebooks.md:358` describes) of the default, forced-arm, controls-only and pilot-alone SEs.
Then either (a) keep seed 11 and rewrite `title`, `estimate-reading` and `interpret` to quote the
printed SEs without "about a third", say "in this sample", and add one sentence that on this
simulation the records usually narrow the interval much less (cite the probe, list its decimals in
`UNPRINTED_DECIMALS` with the source and assert them against the probe log in `check`), linking
the study's efficiency contrast for when the gain appears; or (b) revisit the ETD-S2 decision and
give the generator a law on which the gain is typical (for example no `prior_utilization` trend, or
a smaller offset), re-executing every number. Decide this before writing the options lesson,
because its reading depends on it. The plan's `index.md:27` row also quotes the narrowing and needs
the same treatment.

### 2. major: the protocol keeps the composite death strategy for a score with no worst value

Evidence: `navigation_protocol().intercurrent_event_handling[2]` is "The protocol scores death
before day 30 as the worst transition score (composite strategy)" (printed by
`dataclasses.fields` probe of `navigation_protocol()`). The generator's score is unbounded normal,
and the plan's own ETD-S3 sentence says the score "has no known range".
`docs/examples/index.md` ("death strategy on each page") says pages with synthetic scores with no
worst value use the hypothetical strategy, and `msm-projections.ipynb` and the dose step of
`interventions.ipynb` replace that entry ("The score has no worst value, so the protocol handles
death before day 30 by the hypothetical strategy ..."). `example-notebooks.md:190-192` asks each
field to be checked against the generator. The plan changes only `target_population`,
`eligibility`, `outcome` and `assumption_rationale[0]`.

Remediation: add `intercurrent_event_handling=(program.intercurrent_event_handling[0],
program.intercurrent_event_handling[1], "<hypothetical strategy, as msm-projections>")`, name it in
`protocol-reading`, and add it to the `changed_fields` set. Consider also whether
`assumption_rationale` should carry an entry for the all-patients question's condition (a pilot
and a record patient with the same characteristics respond alike), since `pooled_fit` is asserted
to carry this protocol; if not, the `comparison-reading` sentence that the data cannot check it
stays the only statement.

### 3. major: the method-evidence plan credits the study with options it does not run

Evidence: plan item 8 says the options lesson runs "on the study's own scenarios (controls only,
missing outcomes, binary outcome as a reported stress row, the pooled form, the forced arm)". The
study's cells (`tests/studies/adaptive_tmle_trial.py:124-142`) have `a4`, `a5`, `b1y`, `f1a`,
`f1b` but no `force_arm` cell; the forced-arm evidence is the exact-law SD in
`tests/unit/test_adaptive_tmle_trial_design.py` (`adaptive-tmle.md:403-406`). No study or test
covers a custom `working_basis=` on any law. `example-notebooks.md:356-357` asks for one row per fit
and a gap sentence for each uncovered part; the plan's table has four rows and leaves out the
options, the binary outcome and the flexible fit as rows.

Remediation: add rows for the Go-deeper lessons (one row per lesson is enough if each names its
fits): options, each linked to the study page and "another law", with the forced arm linked to the
technical entry's efficiency paragraph as exact-law evidence and not a study; binary outcome, the
study's reported stress row. Add gap sentences for the custom `working_basis=` (no study) and the
boosted outcome learner at 560 pilot rows (no study at this size; S6 is Super Learner at 3,200). Keep
cell names out, as planned.

### 4. major: ETD-P1 item (e) gives the wrong reason for the missing grid row

Evidence: the plan writes "no comparator pairing has run yet, so the method has no validation-grid
row". `docs/technical-reference/index.md:56` says each study "declares no property cell, so the
validation grid has no row for it". `CLAUDE.md` and `architecture-invariants.md` ("Theory and
comparators") say a missing comparator never blocks a method, so the plan's causal "so" contradicts
an invariant on a statistician's page.

Remediation: state the two facts separately: neither study declares a property cell, so the grid
has no row; the `atmle` pairing for `form="pooled"` is declared and has not run, and the CV form has
no comparator. Link the index row rather than restating it.

### 5. minor: C1's labels are narrower than the reports they name

Evidence: `AdaptiveTMLECorrections` holds the trial-membership passes and the effect and bias model
steps (`atmle_result.py:224-246`; `corrections_report` docstring at `:613`: "the trial-membership
passes and the model steps"; `r1.out`: `epsilon_effect=-0.0023, epsilon_bias=(0.0849, 0.0845)`).
"trial-membership corrections" leaves out two of its three updates. `AdaptiveTMLENuisanceReport`'s
learners add a missingness role when declared (`:208-210`), so a fixed "outcome, treatment and
trial-membership models" misnames the options lesson's missing-outcome fit.

Remediation: label the corrections row by what it reports, such as "targeting updates" or
"updates after model selection". Make the nuisance label a property that appends "and missingness"
when the learners hold that role (`item_check_name` accepts any `str` attribute). Test both
labels, including the missingness case.

### 6. minor: C2's premise and docstring should not say "every other result"

Evidence: the full summaries of `_summary/_continuous_survival.py:168` and
`longitudinal/_gformula_summary.py:172` print no Study section either (grep for `SECTION_STUDY`,
`_protocol_section` and `_study(` finds none in those files).

Remediation: word the PR body and docstring as "as the point-treatment, dose-response and
longitudinal TMLE summaries do". Do not widen the fix to the other summaries in this PR unless you
also test them.

### 7. minor: the `plan` sentence gives the wrong cause after adjustment

Evidence: plan item 1 keeps "the records mix the offer's effect with who was offered and with how
their hospitals differ" and adds "even after adjusting for the covariates". Once the covariates are
adjusted for, who was offered is handled: the records' offer depends only on `discharge_risk`. What
stays is the hospitals' offset, weighted differently in the two arms.

Remediation: write that, after adjusting for the covariates, the records' higher scores still bias
a pooled fit because at a given risk the records make up a different share of each arm.

### 8. minor: the missing-outcome reading needs its condition and refusal

Evidence: the user guide Options row and `adaptive-tmle.md:52` make the fit rest on missing at
random given covariates and arm among pilot rows. `example-notebooks.md:304` names `missingness()`
and `tipping_gamma()` for a fit with missing outcomes, and both refuse for this method (`r1.out`
Not run rows). The plan's reading says what each option is for and that it covers the truth here.

Remediation: say in one sentence that the fit assumes pilot non-response depends only on the
covariates and the arm (true of this simulation by construction, not checkable on real data), and
that the tilt checks a missing-outcome fit would usually get are refused for this method, pointing
to the `interpret` sentence rather than repeating it.

### 9. minor: some planned callback assertions cannot fail, and two readings go unasserted

Evidence: "the missing-outcome fit's design carries `missingness`" restates the input; "truth in
(0, 1)" passes for a wrong formula (for example averaging over all rows instead of pilot rows).
"Every fold's bias columns hold a `prior_utilization` term" is met by `age*prior_utilization`
alone. The reading's claim that fold 4 kept arm terms has no assertion. Removing the `fold`
variable breaks `_check_assessment` (`trial_with_external_data.py:63-64`).

Remediation: assert the missing-outcome result's `nuisance_models().learners` holds a
missingness role and the response share; recompute the binary truth in `check` by a second route
(a fixed potential-outcome draw from `simulate`, within its Monte Carlo error) or assert it to three
places against an independent quadrature; define the predicate as a column equal to
`prior_utilization` or one of its hinges; assert a fold with a column starting `A`; replace the
fold-0 count assertion with the fold-list ones.

### 10. minor: the word budget is plausible but tight

Evidence: per-cell counts (`word_count` from the renderer): `plan` 238, `association-reading` 64,
`estimate-reading` 203, `assessment-reading` 165, `interpret` 219, `method-evidence` 186. My
estimate of the plan's growth: protocol heading, intro and reading about +145, association +30,
estimate +60, assessment and overlap reading about +90 net, interpret +12, method-evidence table
about +60, plan +6: about 1,890. Finding 1's qualifier and finding 3's extra rows add perhaps 60
more, so 1,950 is at risk.

Remediation: measure after each cell. If needed, cut the first `method-evidence` paragraph's
description of how a simulation study works (about 95 words; the study page says it), or move
"How we know the method works" to open "Go deeper", which `example-notebooks.md:119` allows.

### 11. nit: `Runtime` without `n_jobs=1`

`example-notebooks.md:248` asks for `n_jobs=1` in `Runtime`. The page passes `Runtime(random_state=1)`
(the default is 1, `methods.py:1028`). Add it to the new cells, or leave a consistent page.

### 12. nit: the scope file's routing rule conflicts with the plan

`rows/X121/scope.md` sends code changes to X124 "not into a docs PR". X124 is archived
(`archive/INDEX.md:25`) and `guide/science.md:48-51` says to fix within the row, which outranks the
scope file. Cite `guide/science.md` in the plan and the PR body.

## Checks with no finding

- Notebook outline, protocol step (apart from finding 2), figure companions, score-check printing
  (ratio 8.3e-4 / 0.058 printed as 0.01, never the raw residual), adaptive sensitivity row,
  `HARDWARE_SENSITIVE_CELLS` for the boosted cell, no refit cell, timing (each new fit 0.5 to 3 s on
  the probe; the sweep ran about 3.5 s per seed for five fits): no finding.
- Docs page list: `docs/user-guide/assessment.md:122` ("`DR-TMLE corrections` applies only to
  `DRTMLE`") becomes true after C1 and needs no edit; no doc prints an adaptive full summary or
  battery. `tests.docs_impact` will list `adaptive-tmle.md` and the user guide through
  `tests/docs_map.py:368-377`, which the plan already edits. No finding.
- Study manifests list `_atmle_summary.py` among module hashes; per `CLAUDE.md` those are not
  gated, so C2 needs no provenance declaration. No finding.
- Binary lesson: over 40 draws the error averages 0.0057 (Monte Carlo SE 0.0052) and all 40
  intervals cover, so "contains the truth here" and the stress-row framing are fair. No finding.
