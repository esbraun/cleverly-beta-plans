# X130 Part A study `learner-assessment-point`: pre-run design review

Reviewed 2026-11-30 against plan rev 31 (the Rev 27 and Rev 31 paragraphs, sections 2.2, 2.3 and
5: the Part A entry rules, cells 2 and 3, the P-slow True status bullets and the budget). The
subject is cleverly-tmle branch `claude/project-thread-2q1eja` at `466c61ba` (study code) on
`8a471a4d` (drift ships as a reading). The template is `guide/step-prompts.md` section 7, with
findings classed blocking / major / minor / nit as the caller asked. No code was edited.

**Verdict: fix first.** Two findings block the run: the module declares no `PROPERTY_RULES`, and
the primary phase is sized at 200, which makes its truth row red by design. Four more (major)
should be fixed before the smoke. The cells, counts, seeds, ladder fractions and `study_delta`
match the plan, and the gated property rules pass with probability near 1 when the tool is
correct.

## What was checked and how

- Design test: `tests/unit/test_learner_assessment_point_design.py`, 17 passed in 0.4 s.
- Seeds: all 14,400 seeds the declared keys use are distinct, counting the data and fit seeds of
  5,350 keys, 850 tool seeds, 8,000 study share seeds and 200 primary seeds. The smallest is
  469,147 and none falls in the tuning range 610000 to 610199 or the pilot seeds (7000s, 9001,
  9002).
- `study_delta` against the tool, with small fits: the study path's share-1 refit reproduces the
  base `psi` and plug-in SE exactly for P-slow and P-ok (seed 11). On three P-slow data sets the
  tool and study `Delta(1/2)` agree within their noise: tool -0.01, 0.34 and 0.64 against study
  0.10, 0.21 and 0.41, with tool half-widths 0.14 to 0.16 and study draw SDs 0.34 to 0.57 over 20
  draws.
- `std_error` and `plugin_std_error` are equal on 8 fits (P-par, P-ok, P-ins, P-slow, two seeds
  each), and `int(0.7 * 1000) = 700`.
- The driver's property step ran with fast fake samples standing in for the fits, through
  `tests/canonical/property_smoke.run` with an injected failure (`fake_smoke.py` in the session
  scratchpad). At 2 sets per group it crashes (M3). At 4 it runs end to end: reconcile, summary,
  accounting and `correct_properties`.
- Registration tests: `property_failures.undeclared_verdict_writers` returns this module (B1).
- Pass probabilities: computed with exact chi-square power at `R = 120`, binomial simulation of
  the separation rule, a simulation of the slope rule, and
  `test_refuter_sanity_sizing.row_pass_probability` for the primary row.

## Gated cells

| gated cell | pass probability when the tool is correct | control / its power | smallest cell |
| --- | --- | --- | --- |
| `learner_ladder/P-ins__top` (separation) | >= 0.99. P-ins rejects 0.93 to 1.00 per data set at a geometric-mean `rho` of 1.73 to 2.0 and `sd(log rho_D)` up to 0.45 (pilot `rho` 2.02 at one set). At P-ok rates of 0.43 to 0.70 the rule passes 0.99 to 1.00 | design-test witness only; no in-study control | 200 (P-ok and P-ins) |
| `learner_ladder/P-ok__scaled_top` | 1 by construction (m4) | none; it can fail only if refute's `rho` used another SE or `m` | 200 |
| `learner_drift/P-mis__blind_spot` | 1 by construction | none; it cannot fail (M1) | 50 |
| `learner_drift_tuning/*__tool` (slope) | about 1.00 (2000 of 2000 simulations; mean slope 0.93) | the negated tool fails whenever the rule passes, a logical consequence. A within-pipeline shuffle passes 0.24 (M2) | 400 pooled (200 per pipeline) |
| primary truth row, P-ok ATE (shared gate) | 0.11 to 0.30 at P-ok's coverage of 0.936 to 0.95 and 200 draws; 0.93 to 1.00 at 1000 draws | n/a | 200 |

The chance of at least one false red is set by the primary row, about 0.7 to 0.9. Without it
the chance is close to 0.

## Blocking

**B1. The module writes verdicts but declares no `PROPERTY_RULES`.**
`tests/studies/learner_assessment_point_properties.py:356-379` (`summarize_properties`) writes
`passed` without declaring rules. `property_failures.undeclared_verdict_writers(module)` returns
`['tests.studies.learner_assessment_point_properties']`, so registration fails
`tests/unit/test_method_evidence.py:5289` (`test_a_module_that_writes_a_verdict_declares_its_rules`).
It also fails `test_every_verdict_family_resolves_to_a_rule` once the artifacts publish the gated
families.

In the declared run itself, `property_accounting` resolves no rule. Any loss then turns the whole
family's `property_passed` red. The fake run showed one lost P-ok ladder key turning
`P-ins__top`, every rung and `P-par` red. Two cross-cell reads are also invisible to the
accounting, because both cells they read are diagnostic. Separation reads `P-ok__top`, and the
slope reads the `__study` cells, so a lost `P-ok__top` or `__study` row never reaches the gated
row's accounting. The rules shape `properties.csv` and the accounting files, so adding them after
the run means regenerating.

Fix: declare `PROPERTY_RULES` with one `FamilyRule` per gated family, following
`refuter_calibration_point_properties.py:314-344`:
- `learner_ladder`: a floor clause at 0.80 on `P-ins__top`, plus the disjointness test, with
  `sources` that include `P-ok__top`, and the scaled check on `P-ok__scaled_top`.
- `learner_drift`: the blind spot (but see M1).
- `learner_drift_tuning`: the slope rule, with `sources` naming both the `__tool` and the
  `__study` cells.

Add a design-test case that runs `property_accounting` with one lost key.

**B2. The primary phase is sized at 200, which makes its truth row red by design.**
`tests/studies/learner_assessment_point.py:126` sets `PRIMARY_REPLICATES = 200`. This repeats the
defect behind `X82-short-study-sanity`, which the project fixed by re-declaring each refuter
sanity phase at 1,000 (`tests/unit/test_refuter_sanity_sizing.py:1-10`,
`tests/studies/refuter_calibration_point.py:221`).

With `Margins()` defaults, a calibrated row passes its bias and coverage legs with probability
0.30 at a coverage of 0.95, 0.155 at 0.94 and 0.113 at 0.936. Phase 0 put P-ok's coverage at 0.936
to 0.949 and its SE ratio at 1.044 on L1 at `n = 1000`. So the run publishes a red row that needs
an owner, and it would have to be re-declared and rerun.

Fix: set `PRIMARY_REPLICATES = 1_000`. The pass probability is then 0.93 to 1.00. The cost is 800
more P-ok fits at 0.8 s, about 11 CPU-minutes. Alternatively, declare the primary row a reading
with no gate, if the framework allows it.

## Major

**M1. The P-mis blind-spot rule is a gate that cannot fail.**
`_learner_assessment.py` sets `cannot_show=DRIFT_BLIND_SPOT` on every return path of
`_drift_check` (lines 815, 841, 906 and 981: planned, failed reference, too few refits, ran). The
check at `learner_assessment_point.py:312-314` and the mark at `properties.py:367-368` can
therefore only read true. The one way the sentence could go missing is an exception, and that
loses the key rather than failing the rule. The row publishes a "positive" pass that carries no
evidence.

Fix (this changes the declaration): make `P-mis__blind_spot` diagnostic and pin the sentence in a
unit test of `_drift_check`, or say in the evidence page that this row is a declaration check and
not evidence. The scientific content of the blind spot is P-mis's printed `|Delta(1/2)|` and flag
share (pilot: `Delta` 0.045, half-width 0.061). If the plan wants a gate there, it would be a
ceiling on P-mis's mean `|Delta|`, which the plan has declined to set.

**M2. The pooled slope rule partly reads between-pipeline mean differences, and its mutation
control adds no information.**
`properties.py:334-345` and `_learner_assessment_rules.py:401-416` regress the tool's `Delta` on
the study's over P-slow and P-ok pooled. Two things follow:
- Negation flips the slope's sign, so whenever the rule passes, the negated tool fails it. The
  check at `properties.py:374-376` is therefore equivalent to the rule alone.
- A tool that gets each pipeline's mean right but has no data-set-level agreement still passes.
  When the tool's `Delta` is shuffled within each pipeline, the rule passes 0.24 of the time at
  plausible values: P-slow mean 0.15 and SD 0.42, P-ok mean 0 and SD 0.15, study noise 0.09, tool
  noise 0.06. It passes 0.998 of the time when the pipeline means differ by 0.4.

The plan's stated purpose (rev 31 and the True status bullet) is agreement data set by data set.

Fix (this changes the rule's wording):
- Fit the slope within pipelines: demean both variables by pipeline, or add a pipeline fixed
  effect, and set `df` to 397.
- Make the declared control a within-pipeline permutation of the tool's `Delta`, which then fails
  with power near 1.
- Keep the negation as a printed witness.

The simulated pass probability of the corrected rule is still about 1.

**M3. The property smoke cannot run as the framework requires.**
There are two problems:
- (a) The draws are not on a disjoint stream. `sample_seed`, `tool_seed` and `share_seeds`
  (`learner_assessment_point.py:187-202`) take no stream label, and `payloads(scale)`
  (`properties.py:258-274`) draws indices 0 to k-1. A smoke therefore fits exactly the declared
  run's first data sets. `property_smoke.py:7-8` requires "a few draws of a stream disjoint from
  the declared one", and a smoke on the declared stream amounts to looking at declared results
  before the run.
- (b) With 2 sets per group, which is the guide's minimum, and the injected failure, the injected
  cell keeps one survivor. `set_aside` then removes the whole family, and `summarize_properties`
  divides by zero in `rejection_interval` (`_learner_assessment_rules.py:371`, reached from
  `separation_holds`, `properties.py:316-322`). This is reproduced with fake fits.

Fix:
- Add a `stream` label to the three seed functions and to `payloads`. The declared stream is
  `"declared"` and the smoke's is `"smoke"`.
- Make `summarize_properties` tolerate an absent family or cell. Mark the gated row false, or
  skip it when its family was set aside, since the accounting already reads the family as
  "bound exceeded".
- Write the smoke entry point in `regenerate.py`, as in
  `tests/canonical/score_assessment_compositions/regenerate.py:79-102`. The worker is
  `_fit_key(key, drawn)`, so `instrumented` sees `(key,)`. Use `fail=(first_key,)` and
  `group_of=lambda k: k[0][0]`, or splat the key as the refuter studies do.

**M4. The pieces a declared run needs are missing.**
None of these exist yet:
- `tests/canonical/learner_assessment_point/regenerate.py`, with the red-cell reading stated in
  its docstring as in `tests/canonical/refuter_calibration_point/regenerate.py`.
- A `README.md` in that directory.
- The registry import (`tests/studies/evidence/registry.py`, near line 844 for the sibling).
- A `descriptions.py` entry.
- The document `docs/technical-reference/method-evidence/learner-assessment-point.md`, its entry
  in the evidence index, and the validation-grid row(s).
- A `tests/docs_map.py` area.
- A registry test such as `test_refuter_calibration_point_registry.py`.

The design test is already in `tests/tiers.py:180`. The plan lists these as "Next", and
`regenerate.py` and the smoke are needed before any runner brief.

## Minor

**m1. A failed tool reading stops the whole run instead of costing one key.**
`properties.py:131` indexes `sample["values"]["delta_0.5"]`. When `_drift_check` returns
`status="failed"` (fewer than two share refits succeeded), `values` is empty and this raises a
`KeyError`. `cells.py:97` with `properties.py:97` has the same problem when a ladder rung has no
reading. `KeyError` is not `recordable` (`cleverly/validation/_failures.py:71-92`), so the run
stops instead of recording one lost key. The probability is low.

Fix: in `drift_sample` and `subsample_sample`, raise a recorded error type when
`check.status != "ran"` or when a rung is missing.

**m2. The separation rule counts rejections in either direction.**
`properties.py:109` sets `rejected = pvalue < 0.05`, which also counts P-ins data sets rejected
for `rho < 1`. The declared failure is an SE that is too short, so `rho > 1`. At `rho` near 2 the
difference is negligible, but the gate can pass for the wrong reason.

Fix: count `pvalue < 0.05 and rho > 1` for the P-ins rule, and print both directions. This changes
the declaration slightly.

**m3. The scaled-SE check reuses the tool's own arithmetic.**
`cells.py:99-102` recomputes `rho` with `subset_reading`, the function the tool uses, from
`result.std_error` and a copy of refute's `m` formula. It does not re-read a scaled stored SE
through refute, which the module docstring (`learner_assessment_point.py:32-33`) and the plan
("the stored SE scaled by 0.8") describe. The check can detect refute reading another SE or `m`.
It cannot detect a defect in `subset_reference_sd`, because both sides use it. Refute reads
`plugin_std_error` (`refute.py:6395`). The two are equal on every fit tried, but nothing pins
that.

Fix: compute the expected top-rung `rho` in study code,
`sd(values, ddof=1) / (plugin_se * sqrt((n/m - 1) n/(n - 1)))`, with `m` parsed from the extras
label `"(700 units)"`. Compare it with refute's reported `rho`, then check the scaled value.
Alternatively, reword the docstring and evidence page to say what the check does.

**m4. The design test has gaps.**
`tests/unit/test_learner_assessment_point_design.py:59-73` checks seeds only for P-ok and P-slow
over 50 indices. It checks no tool or share seeds and nothing against the tuning range. The
review's full check passed, so this is a test to add, not a defect. The test also lacks:
- a witness that the blind-spot mark goes false (`properties.py:367-368`);
- a check that the study path's share-1 refit reproduces the base fit (P-slow or P-par; fast);
- a summary run with a set-aside family (M3);
- a run of the accounting with one loss (B1).

**m5. A slope fail does not turn cell 3 red.**
The plan says a slope fail "turns cell 3 red and is diagnosed before anything else in cell 3 is
read". `properties.py:377-378` marks only the two `learner_drift_tuning` rows. The
`learner_drift` family's `property_passed` does not depend on it.

Fix: tie the two families into one joint verdict (a `PROPERTY_GROUPS` declaration or
`property_passed`), or state the order of reading in the document.

**m6. The drift tool never reaches its stopping width on L1, so section 2.3's power text does not
describe the shipped reading.**
All 400 tuning sets (b = 0.29 and 0.32) and all three pilot pipelines hit the 40-draw cap. The
median `Delta(1/2)` half-width was 0.13 SE (minimum 0.083), and P-ok's was 0.109 at seed 9001.
The share-draw SD is 0.33 to 0.43 SE, well above the 0.156 at which the cap binds. The study
should print the distribution of the half-width reached and of the draws. The docs and
`would_show` should not imply a 0.05 SE interval on pipelines like these.

**m7. Cell 2's printed readings are incomplete.**
The plan asks for bootstrap intervals on the centre and spread of `log rho_D`, but
`rules.ladder_readings` (`_learner_assessment_rules.py:353-362`) has none. The "directly
simulated `sd(psi_n)/E[SE]`" printed beside each pipeline comes from phase 0, not from this
study, so the document must cite `/mnt/project-files/x130/phase0/` or the committed equivalent.

**m8. No reading is declared for a failed P-slow entry (i).**
If entry (i) fails (P-slow's bias is not outside its band, or does not fall from 1000 to 4000),
the docs cannot call P-slow "consistent but slow". The printed P-slow drift counts then describe
an unnamed pipeline. Declare that reading before the run, in the module docstring and
`regenerate.py`.

**m9. The plan text is stale.**
- Section 5's budget table is rev 28's, about 26 CPU-h. From the pilot timings the run is about
  16.8 CPU-h: ladder 10.4, drift cell 2.75, tuning tool runs 2.7, `study_delta` 0.7, P-slow
  status 0.23 and primary 0.04 (0.22 at 1,000 draws).
- The P-slow paragraph says the study draws rows with `_TrainingShare(...)._rows(y, None)`. The
  code wraps the learners in `_TrainingShare` and fits through the public path. The two are
  equivalent, but the plan should say what the code does. It should also say that the study's
  independence is from the tool's refit path, not from `_TrainingShare`.
- The study docstrings cite "plan rev 30".

## Nits

- `properties.py:61` hard-codes `_TRUTH = 1.25`. Use `laws.truth("L1")`.
- `P-ok__scaled_top` has role `"control"`, but it must pass, not fail. Use `"positive"`, or name
  the convention in the document.
- In the `DRIFT_SHIPS_AS == "flag"` branch, `properties.py:369-373` reads P-slow's rule even
  though the plan reads it only when P-slow qualified. The branch is dead now; drop it.
- `subsample_sample` should read `plugin_std_error` (`cells.py:99`) to match refute.
- Cell 2 passes the data seed as refute's `random_state` (`cells.py:94`). It is also the seed of
  `draw_law` and of the fit, so the subsample draws come from the same PCG64 stream as the
  covariates. A check over 3,000 seeds found no dependence (the SD of the selected-minus-rest mean
  of each W was 0.067 to 0.070 against 0.068 to 0.072 independent). Use a `stream_seed`, as
  `tool_seed` already does for drift.
- `SLOW_B = 0.3` (`k = 8`) is not a grid point. No 200-set tuning ran at `k = 8`, only at its
  neighbours `k = 7` and `k = 9`. This is declared and fine; the document should say so.
- `learner_drift_tuning` no longer tunes anything. A name such as `learner_drift_agreement` reads
  better. Renaming it before the run changes its seeds, which costs nothing now.

## What matches the plan

- **Counts**: 200/200/100 ladder sets, 200/200/50 drift sets, 200+200 tuning sets, and 2000 status
  draws at each of `n = 1000` and `n = 4000`.
- **Ladder**: fractions (0.7, 0.2) at `R = 120`; the small rung `b = max(200, ceil(1000^{2/3})) =
  200` is `n/5`.
- **Pipelines**: P-slow's `k = round(n^b)` with no floor (8 and 12), and its propensity
  `k = round(n^0.5)` (32 and 63), five folds and the default bound.
- **Rules**: the separation floor 0.80 with disjoint Clopper-Pearson intervals; the slope
  regresses the tool on the study.
- **`study_delta`**: plug-in SE, the base fit's seed and folds, one share seed for both roles, 20
  draws, learners built at the full `n`, and none of the tool's refit code.
- **Entry rules**: entry (i) and (ii) and the SE condition, as `slow_entry_bias` and
  `slow_entry_sign`.
- **Declarations**: `publication_policy="reporting"`, `FAILURE_BOUND = 0.0` (allowed:
  `MAXIMUM_BOUND` is 0.05), and the diagnostic role used as the framework intends.

Verdict: fix first (B1, B2; then M1 to M4 before the smoke).

## Remediation

| finding | status | where |
| --- | --- | --- |
| B1 `PROPERTY_RULES` | open: declare one `FamilyRule` per gated family (`learner_ladder`: separation on `P-ins__top` with `sources` naming `P-ok__top`, the scaled check; `learner_drift_tuning`: the slope rule with `sources` naming both `__tool` and `__study` cells), following `refuter_calibration_point_properties.py`, and add an accounting test with one lost key | next commit on cleverly-tmle `claude/project-thread-2q1eja` |
| B2 primary phase 200 | fixed: `PRIMARY_REPLICATES = 1_000`, pinned by the design test | cleverly-tmle a3d0fe32 |
| M1 blind spot cannot fail | fixed: `P-mis__blind_spot` is a recorded declaration check (role `diagnostic`); a unit test pins `cannot_show=DRIFT_BLIND_SPOT` on every return of `_drift_check` | a3d0fe32 |
| M2 pooled slope | fixed: the slope is within pipelines (both readings demeaned, `df = N - G - 1`); the control is the share of 200 within-pipeline permutations the rule passes, at most 0.10 (a correct rule passes about 2.5%); design tests show a means-only tool fails and the negation fails | a3d0fe32 |
| M3 smoke | (a) fixed: seeds and keys carry a stream label (`declared`, `smoke`), tested disjoint; (b) fixed: `separation`, `scaled_holds` and `slope_readings` read an empty or set-aside cell as not passed instead of dividing by zero. The smoke entry point in `regenerate.py` is open with M4 | a3d0fe32 |
| M4 registration pieces | open: `tests/canonical/learner_assessment_point/regenerate.py` (red-cell reading, smoke entry), README, registry import, `descriptions.py`, evidence page and index, validation-grid row, docs_map, registry test | next |
| minor and nits | open; to be taken with B1 and M4 (budget text to about 16.8 CPU-h, docstrings to rev 31, the ladder's refute seed to a `stream_seed`, failed-key handling, the separation rule's direction) | next |

Plan text: rev 31's slope-rule sentence ("its negated mutation control") is superseded by the within-pipeline rule and permutation control above; rev 32 records it.
