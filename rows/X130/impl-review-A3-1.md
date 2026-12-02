# X130 Part A3: implementation and study-design review 1

Reviewed 2026-12-02. Code: `/home/user/tmle-a3`, branch `claude/project-thread-vt4nh2-a3`, commits
`70f292997..15ef0786a` on `86ae852d4`. Plan: `plan-A3.md` rev A3-6, its reviews A3-1 to A3-3, the
pilot's `a3-pilot/results-combined/` and `a3-binary/report.md`.

**Verdict: needs remediation.** One finding blocks the merge (F1: how the verdict is licensed). It
does not block the study, which measures the shipped code path either way. Before the study runs, the
runner needs the should-fix items S1 to S6. They are small, and they change declared code, so they
must land before the first declared seed is drawn. The law, the truths, `U_n`, `J_n` and the band
readings match the plan. The fail-only state holds on every surface that prints a verdict: nothing
prints a pass, and `passed` is never `True`. A few surfaces still use wording from descriptive or
studied tests (F4, F5).

What I ran:

- `pytest -q -n 2 tests/unit/test_reassignment.py tests/unit/test_learner_assessment_reassignment_design.py`:
  78 passed in 4.9 s.
- `python -m tests.docs_impact --worktree`: it lists the 9 waivers that deviation 12 declares.
- Probes, with scripts in the session scratchpad:
  - rendered summaries of the three summary fixtures;
  - refusals on case-control, DRTMLE and direct `TMLE.fit` results;
  - a check that `read_nuisance` unscales `Q` correctly, with its arm order right (with and
    without cross-fitting, at `q_bounds=(0, 25)`);
  - `budget()`;
  - the binomial pass probabilities of the caps.

## Correctness against the plan (checked, no finding)

- **Law (2.1).** Every row is kept once and in order. `e` is the out-of-fold prediction over 10
  stratified folds, chosen by log loss from the default four members plus "yours". It is clipped to
  `result.config.g_bounds`, which `resolve_g_bounds` already resolves to the adaptive value, so it
  matches the pilot's 0.0229 at `n = 1000`.
  - The paired SE is `sd(diff)/sqrt(n)`, and the tie rule is `gap <= paired[yours]`.
  - The reference is a cross-fitted AIPW on `data.covariates`, with the plug-in fallback and the
    refusal.
  - The continuous shift and its clip, and the binary thinning and flip in both directions, follow
    the plan. The draw uses one uniform per row, so it reveals the single imputed outcome
    correctly. The null takes the arm-0 column in both the means and the draws.
- **Truths (2.2).** `PointTarget.truth` uses the unit means with `e` (ATT) or `1 - e` (ATC) as
  weights. Ratios are returned as ratios and logged for the readings.
- **Remainders (2.3).** I re-derived the ATE, level, ATT and ATC `b` terms, and the
  delta-method log-RR and log-OR terms (`scale = psi(1 - psi)` for the OR), against
  `_reassignment.py:830-869`. The ATC sign (`sign = -1` with `p_own - fitted_own = g - e`) gives
  `(e - g)(m1 - Q1)/(g(1 - pbar))`, as in the plan.
- **Readings (2.3, item 4).** `band_readings` (`_readings.py`) uses the half-width
  `1.96 sqrt(s^2/R + U)`. The ratio and both ends of its interval are multiplied by
  `s/sqrt(s^2 + U)`. Coverage is centred on `T + sqrt(J_n) Z_r`, with `Z` from its own seed
  stream. With `U = J = 0` the output is unchanged bit for bit, and T4 pins that.
- **Averaging.** `g_bar` and `q_bar` are averaged over the refits before `b` is formed. `Q` is
  the initial fit unscaled through `nuisance.scaler`. My probe confirmed the unscaling and the arm
  order: `Q1 - Q0` came to 3.11 against a true effect of 3.
- **Fail-only plumbing.**
  - `passed = False if fails else None` (`_reassignment_test.py:399`).
  - `verdict` returns `"no_confident_fail"`.
  - `__bool__` raises the plan's text.
  - `flagged` is `True` or `None`.
  - `CHECK_RESULTS` and `EVIDENCE_WORDS` have fail-only entries, and the summary reading uses
    `FAIL_ONLY_SENTENCE`.
- **Witnesses.** T1 to T4 and T8 carry the mutations the plan lists: the sign of the imputation,
  the inverted ratio, ATT against ATC weights, the sign of `b`, `V_c + U_n` with a nonzero `b`, the
  coverage jitter, and the wiring to the exact truth.

## Findings

### F1. blocking (merge). The verdict is licensed by a module constant, called "exact L2", with no committed evidence and no scope

- **Where.** `src/cleverly/validation/_reassignment_test.py:53-77` (`SHIPPED_VERDICTS`,
  `VERDICT_DRAWS`, `PILOT_BANDS`), `:396-399` (`rung = "L2"`), and the module docstring
  ("stands on an exact reference (rung `L2`)").
- **What goes wrong.** Every other refutation verdict is licensed through
  `_interpretation.VERDICT_EVIDENCE`. Its rule (`_interpretation.py` header) is that an `L2` row
  "names a registered study and its cells unless its reference is exact", and that a reference is
  exact when it follows from the construction "and not from an asymptotic argument".
  - The reassignment truth is exact, but its intervals are not. The bias half-width and the
    SE-ratio denominator add `U_n`, a first-order plug-in that is conservative by about 22% in SD
    (plan 2.3, item 3). The verdict's false-fail rate is therefore an empirical property,
    measured only by the pilot.
  - The pilot's results live in the plans repository, not in the library. No fast test recomputes
    the gates that `SHIPPED_VERDICTS` cites, against the root `CLAUDE.md` rule: "The fast suite
    recomputes their verdicts from committed artifacts."
  - Because the license bypasses the registry, it has no `CalibrationScope`. The verdict therefore
    reaches configurations the pilot never read (F7): DRTMLE and collaborative TMLE, the ATT, ATC,
    levels, RR and OR, any `n`, and any learner class.
- **Fix.** Pick one of these:
  - **(a), preferred.** Add `VerdictEvidence` rows for an instrument `"reassignment"` (rules
    `bias_band`, `se_ratio_band`, `coverage_band`), with `exact=False`, rung `L2`, and a
    `CalibrationScope` covering what the pilot read: method `tmle`, a binary arm, gaussian or
    binomial, the ATE, and `R = 400`. Commit the pilot's `results-combined/pilot/gates.json`, and
    the per-sample JSONL it summarizes (12 MB in all, or a compact parquet of the read fields),
    under `tests/canonical/`. Add a fast test that recomputes G1 to G4, B1 to B5 and S6 from them.
    Point the rows at the registered study once it runs.
  - **(b).** Keep the constant, but ship the test as descriptive (`SHIPPED_VERDICTS = {}`) until
    the study registers. Then license it through (a).

  Either way, drop "exact" from the docstring and from `validation-methods.md`'s phrase "stands on
  an exact reference".

### F2. should-fix. The user-visible false-fail count is never gated; the gates count bias and coverage only

- **Where.** `tests/studies/learner_assessment_reassignment.py:530-537` (`confident_fail`) and
  `:633-642` (false-alarm rules). The S6 counts are at `:681-697`.
- **What goes wrong.** The shipped `passed is False` fires on a bias, coverage or SE-ratio fail.
  The study caps the witnesses' bias and coverage fails (for example 4 of 80) and, separately,
  their SE-ratio fails (4 of 80 under S6). Both gates can pass while the user-visible false-fail
  share is about 8 of 80, or 10%. The docs (plan section 9) will quote "the witnesses' false-alarm
  shares" as the tool's false-fail rate, and no rule measures that number.
- **Fix.** Before the run, add a printed line for each false-alarm arm with
  `sum(row["passed"] is False)` and its CP interval. Better, gate it at the same cap, so the S6
  count no longer has to stand in for it. Declare which of the two the docs quote.

### F3. should-fix. A sample whose verdict is withheld counts silently as "no fail"

- **Where.** `_reassignment_test.py:383-384` (any failed refit withholds every verdict), and
  `learner_assessment_reassignment.py:530-537` and `:553-557`. `carries` is `False`, so the
  sample is neither a fail nor a detection.
- **What goes wrong.** A witness sample with one failed refit cannot false-alarm, and a P-mis
  sample with one failed refit cannot detect. The false-alarm gates get easier, and nothing is
  printed. The pilot had no failed refits. The study runs about 75,000 flexible-learner refits,
  P-ok4's early stopping among them.
- **Fix.** In `verdicts()`, count for each arm the samples with `failed_refits > 0` or no
  carrying reading, and print that count. Declare the rule before the run: either a withheld
  sample counts as a fail in a false-alarm gate and as a miss in a detection gate, or such samples
  leave the denominator and the cap is recomputed for the declared `count`. The first is the
  conservative choice.

### F4. should-fix. The combined report calls a fail-only test "descriptive"

- **Where.** `src/cleverly/assessment.py:5462-5476` (`_refute_item`).
- **What goes wrong.** In `result.assess()` with a `refute` report holding a reassignment test
  that showed no confident fail, `passed is None`. The row then reads "descriptive tests
  ['reassignment'] state no verdict: no registered calibration covers this fit". This mislabels
  the fail-only state the plan says gets its own words "everywhere it is rendered" (2.4), and it
  claims a missing calibration that the verdict's own code says it has. The `learners` row
  (`:5426-5456`, "no finding") is acceptable.
- **Fix.** Split the open tests on `test.fail_only`. Fail-only tests get the fail-only sentence.
  Add a unit test on a reassignment test that reached its verdict path.

### F5. should-fix. Withheld states say "is studied, but gives no pass or fail here", and the readings table cannot show a confident fail

- **Where.**
  - `src/cleverly/_summary/vocabulary.py:974` (`EVIDENCE_WORDS["withheld"]`), reached from
    `_reassignment_test.py:414-418`. The rendered fixture reads: "For this kind of fit the test is
    studied, but gives no pass or fail here because its 10 repeats are fewer than the 400 its pilot
    used."
  - `src/cleverly/validation/_refute_summary.py:180-201` (the `inside` column).
- **What goes wrong.**
  1. "Studied" claims a registered study, and none has run. "No pass or fail here" implies that
     the test gives a pass elsewhere, which the binding decision rules out.
  2. The readings table prints `inside: yes/no`. "No" covers both "not shown inside" and
     "outside". For a fail-only test, the only verdict-bearing distinction (outside or not) cannot
     be read from the table. The plan requires one of three places for each reading (2.4). They
     exist only in `test.detail`, which the summary does not show by default.
- **Fix.**
  1. Give fail-only-capable tests their own withheld words: "reports a confident fail or nothing,
     and gives neither here because {reason}". Have `_opt_in_reading` (`_learner_assessment.py:1134-1139`)
     use them. Its L0 fallback, "no registered study licenses a verdict for this draw count", is
     also the wrong reason when the bands differ or the fit has no interval.
  2. For a test with `fail_only` or `carries_verdict` set, print the place (`inside`,
     `not shown inside`, `outside`) in that column, and keep `yes/no` for the other tests.

### F6. should-fix. The `U_n` plumbing has no nonzero witness

- **Where.** `_reassignment_test.py:347-361` (`stacked`, `g_bar`,
  `q_bar = stacked[:, 1:, :].mean(axis=0).T`, `frozen.remainder`) and `_reassignment.py:1170-1191`
  (`read_nuisance`).
- **What goes wrong.** T4 checks `U_n` on hand-built arrays. The wiring test checks the truth,
  and `jitter_variance < 1e-15` on the continuous fixture. Every end-to-end fixture uses `CHEAP`
  (main terms, which ties "yours"), so `g_bar` is close to `e` and `b` is close to 0. None of
  these would fail on:
  - a swap of the `Q0` and `Q1` rows;
  - a lost `transpose`;
  - an unscale that drops `lower`;
  - a per-draw `b` in place of `b` at the averaged nuisances, which plan 2.3 calls necessary.

  My probe shows that the code is right today; nothing pins it. This is CLAUDE.md's "a term that
  vanishes at the truth".
- **Fix.** Add an end-to-end test with "yours" deliberately off the generated class: for example
  a `DummyClassifier` propensity, as the blind-note test already uses, with `q_bounds` and an
  outcome far from 0. Capture `withheld_variance` from `band_readings` and assert:
  - it equals `frozen.remainder("ate", q_bar, g_bar).withheld_variance`, recomputed from each
    refit's `nuisance` read independently;
  - `remainder_spread > 0`;
  - swapping the two `Q` rows changes it.

### F7. should-fix. Verdicts reach estimators and targets that no pilot cell read, while the docs say "TMLE"

- **Where.**
  - `_reassignment.py:1052-1060`: `learner_tools_refusal` admits CTMLE and DRTMLE.
  - `SHIPPED_TARGETS` (`:65-74`).
  - `SHIPPED_VERDICTS`, keyed by family only.
  - The docs: `docs/roadmap.md:1536` ("point-treatment TMLE fits") and
    `validation-methods.md:3746` ("a point-treatment TMLE fit").
- **What goes wrong.**
  - A `method="drtmle"` fit runs the test, and at `R >= 400` it would carry verdicts. My probe
    ran it at 12 draws, where it reads descriptive. DRTMLE's standard error has its own extra
    terms, which the pilot never read.
  - The ATT, ATC, the levels, RR and OR carry verdicts for both outcome types. The pilot read
    only the ATE with verdicts, plus 10 printed continuous ATT and E Y(1) samples each.
  - `U_n^ATT` is first order (see deviation 4), and RR and OR are delta-method.

  Plan section 9 says these targets "rest on derivation and exact unit tests". That covers the
  readings, but a fail-only tool's harm is a false alarm, which a derivation does not measure.
- **Fix.** Either scope the verdict to what was piloted (method `tmle`, the ATE; the F1(a)
  `CalibrationScope` does this for free), with the other combinations printing readings and a
  reason, or state explicitly in `validation-methods.md` and `methods-learners.md` that verdicts
  on the ATT, ATC, levels, RR, OR, DRTMLE and CTMLE rest on derivation and no measured false-fail
  rate. Option (a) fits the plan's "false alarms are the main harm" better. The study could then
  add printed ATT and binary RR arms if the thread wants those verdicts later.

### F8. should-fix. The study runner is not crash-safe and can abort for good on one deterministic error

- **Where.** `learner_assessment_reassignment.py:712-737` (`_done`, `_run_tasks`), and
  `:487-509` (`run_sample` has no `try`).
- **What goes wrong.**
  1. A kill during `handle.write` leaves a truncated last line. On resume, `_done` and `_read` call
     `json.loads` on it and raise, so the run cannot resume without hand edits. There is no
     `fsync`.
  2. Any exception in one task aborts the whole pool: `future.result()` raises, and the in-flight
     results are discarded. If the exception is deterministic, every resume hits it again. One
     example is the binary reference refusal: `CapabilityError` when a reference arm mean is at 0
     or 1, which `fit()` raises.

  The pilot runner (plan 6.1) wrote with `fsync`, dropped a cut line, and recorded a refused
  sample as `refused`, counted as a non-detection or no false alarm.
- **Fix.**
  - `fsync` after each line.
  - Make `_read` and `_done` skip an unparsable last line.
  - Wrap `run_sample` and `run_entry` so that an exception becomes a row with
    `status: "error"`, its type and message.
  - Declare how `verdicts()` counts such rows, as in F3.

### F9. should-fix. A rule's cap and detection minimum come from the rows present, not from the declared count

- **Where.** `learner_assessment_reassignment.py:612` (`count = len(sample)`), `:619`
  (`DETECT_MIN[count]`, a `KeyError` off 30), and `:638`, `:648`, `:693`
  (`false_alarm_cap(count)`).
- **What goes wrong.** An arm with missing or duplicated rows silently gets a different cap. That
  can happen after F8's manual repairs, or after two runs append to one directory. Detection
  raises `KeyError` instead of saying the arm is incomplete. A cap recomputed from the data in hand
  is the kind of moving threshold that method-benchmarking's "Never game" forbids.
- **Fix.** Compute every cap and minimum from `ARMS_BY_NAME[arm].count`. Report `passed=None`
  with `reason="incomplete: k of N"` unless the indices present are exactly
  `range(arm.count)`, with no duplicates. Add a design-test witness.

### F10. should-fix. The printed statistics that the docs will quote are not computed by declared code

- **Where.** `learner_assessment_reassignment.py:595-659` (`verdicts` returns rules only), and
  `:774-777`.
- **What goes wrong.** Plan section 8 prints the following. None of them is computed, so they will
  be chosen after the data are seen:
  - P-mis's detection share and mean-reading fraction at `n = 1000`, 2000 and 4000 on L2, which
    give the docs their size sentence;
  - the reference-effect correlation and P-qg's drift with `n`;
  - fidelity, meaning each witness's mean reading against its entry;
  - each witness's Super Learner weights (A3-6, m5), which `read_test` does not even record;
  - the counts from F2 and F3.

  The arms `L2-1000-P-mis`, `L2-2000-P-mis` and `L2-2000-P-qg` have no output at all: they have
  nothing to measure in `verdicts.json`. Plan section 8 also lists P-ok's fidelity, and no P-ok
  arm is declared. Either add it or record its omission.
- **Fix.** Add a `printed(rows, entries)` function next to `verdicts()`, written into
  `verdicts.json`, with a design test on synthetic rows. Record the Super Learner weights in
  `read_test`. The values reach `RefutationTest.records`, not the extras, so this needs a
  `collect` or an extras line.

### F11. should-fix. No family-wise pass probability, and no declared consequence of a failed gate

- **Where.** The study module docstring and `CAP_RATE`/`CAP_LEVEL`
  (`learner_assessment_reassignment.py:67-70`).
- **What goes wrong.** Each cap passes with probability at least 0.9 at a 3% rate. The eight
  false-alarm gates together (G2 and G3 at both sizes, both B2 witnesses, B3, B5) pass with
  probability:

  | per-gate false-alarm rate | 0.01 | 0.02 | 0.03 | 0.05 |
  | --- | --- | --- | --- | --- |
  | P(all eight gates pass) | 0.99 | 0.89 | 0.61 | 0.10 |

  S6's seven SE-ratio counts sit on top of these. The pilot had 0 false alarms in every arm, so
  the predictive figure for the gates with pilot data is about 0.81. The `n = 4000` L1 gates have
  no pilot data at all. None of this is declared.

  The module also does not say what happens when a rule fails:
  - which `SHIPPED_VERDICTS` entry is removed (for example, S6 failing removes `se_ratio` for both
    families);
  - what the docs then claim;
  - what the claim line reads if P-ok2 fails its L1 `n = 4000` entry.

  The last case is likely. Its product bias grows like `sqrt(n)` in SD units, and it read +0.116
  SD at `n = 1000` (plan 7.4), so about +0.2 can be expected. G2 at 4000 then gives `None`, and
  the continuous `n = 4000` claim rests on P-qg alone, the class-holding case.
- **Fix.** Add the table above, the per-type figures and the S6 figure to the module docstring.
  Add a `CONSEQUENCES` mapping from rule to the verdict entry it licenses. Add a claim line in
  `verdicts()` naming the witnesses each type's claim rests on, as the pilot's B2 claim did.

### F12. should-fix. The run records no provenance

- **Where.** `learner_assessment_reassignment.py:749-777`.
- **What goes wrong.** `verdicts.json` and the JSONL rows carry no record of:
  - the library commit;
  - the package versions (scikit-learn floats, and `_spline_keywords` branches on it);
  - the module hashes;
  - the command;
  - the CPU count.

  Registration requires a hash-complete manifest. A run without one cannot be registered after
  the fact without re-running.
- **Fix.** Write `manifest.json` at the start of `run`. Fail on a resume whose manifest differs,
  apart from wall time.

### F13. nit. A case-control fit is refused with the weighted-fit text

- **Where.** `_reassignment.py:1071-1076`.
- **What goes wrong.** A `CaseControl` fit has outcome-dependent design weights, so it meets "a
  weighted fit's rows describe a reweighted law" under X82. Its real reason is the case-control
  design (X7), which `plasmode` names: "A generated outcome changes the case and control strata
  the case-control design fixed." A two-phase fit is likely the same.
- **Fix.** Check `data.case_control` and `data.two_phase` before `is_weighted`, and reuse
  `design.CASE_CONTROL_GENERATED_REFUSAL` and `TWO_PHASE_GENERATED_REFUSAL`, or add
  `reassignment` to `_GENERATED_OUTCOME_TESTS` (`refute.py:2031`).

### F14. nit. A fit with no parameter keys gets "choose one of []"

- **Where.** `_reassignment.py:989-994`.
- **What goes wrong.** A direct `TMLE().fit(df, ...)` result has no `parameter_keys`, and the
  refusal names an empty list.
- **Fix.** Say what `plasmode` says: "this result records no identification metadata; fit through
  `CausalStudy`".

### F15. nit. A small arm raises instead of refusing

- **Where.** `_reassignment.py:394-398` (`StratifiedKFold`).
- **What goes wrong.** `folds` larger than the smaller arm raises `ValueError` from scikit-learn
  inside `fit`, after the preflight has admitted the request.
- **Fix.** Refuse in `reassignment_refusal` when `min(arm counts) < folds`.

### F16. nit. The summary fixtures build the fail-only state by hand, unlike the code

- **Where.** `tests/unit/summary_fixtures/checks.py:130-163`.
- **What goes wrong.** `replace(..., fail_only=True, rung="L2")` leaves `evidence=""`. The
  rendered "What each test was compared with" line then reads "gives a description only, with no
  pass or fail", which the real path never prints. The fixture therefore pins a summary that cannot
  occur.
- **Fix.** Reach the real path by patching `_reassignment_test.VERDICT_DRAWS` and the bands, as
  `test_reassignment.py`'s `verdicts` fixture does, or copy `evidence` too.

### F17. nit. The mixed-report reading counts the fail-only test among the "no pass or fail" tests

- **Where.** `_refute_summary.py:214-223`.
- **What goes wrong.** A report with a passing generated test, a descriptive test and a fail-only
  test reads "No test failed. 2 of the 3 tests give no pass or fail for this kind of fit ...", and
  then the fail-only sentence. The count includes the fail-only test, which can fail.
- **Fix.** Exclude fail-only tests from `_reading_open`'s `open_tests`.

### F18. nit. The docs lean on a pilot that is not in the repository; one refusal is missing from the table

- **Where.**
  - `methods-learners.md:606` ("A pilot simulation found that its fails separated ...");
  - `evidence.md` (the pilot row);
  - `nuisance-learners.md:389-391`;
  - `validation-methods.md:3748`;
  - `scope-and-refusals.md`, which lacks the binary reference-mean refusal
    (`INVALID_DECLARATION`).
- **What goes wrong.** No document quotes a pilot number, which is correct. But the documents cite
  evidence a reader cannot find.
- **Fix.** After F1(a), cite the committed pilot artifact. Until then, say "a pilot recorded in
  the X130 plan". Add the missing refusal row.

### F19. nit. Seeds are not shown disjoint from earlier streams, and binary SE-ratio detection has no control

- **Where.** `test_learner_assessment_reassignment_design.py:91-108`, and plan S6.
- **What goes wrong.** The study's hashed 31-bit seeds are checked only against each other. The
  pilot and phase 0 used integer offsets (from 9,400,000, for example), so a collision is unlikely
  but untested. Separately, S6 licenses the SE-ratio verdict for binary outcomes from a continuous
  P-ins only.
- **Fix.**
  - Assert that no declared seed falls in the pilot's or phase 0's recorded seed ranges.
  - Optionally, add a printed P-ins arm on L2 at `n = 4000`, so binary SE-short detection has a
    reading. This is a plan-level choice, so record it as such.

## The implementer's declared deviations

| # | deviation | judgment |
| --- | --- | --- |
| 1 | `reassignment` kept out of `_GENERATED_TESTS`, with branches on its name | **Accept.** Its law, parts and verdict rules differ from the generated tests. I checked every `_GENERATED_TESTS` use (`refute.py:898, 1143, 5939, 6537, 6655, 7039`; `_planned_refits.py:535, 741`): replicate counts, stored draws, the bands-type refusal and the draw-floor refusal are each reproduced on the reassignment branch. The exception is `_GENERATED_OUTCOME_TESTS`, the case-control and two-phase refusal, which it misses (F13). |
| 2 | `band_readings` takes `withheld_variance`, `jitter_variance` and `jitter_seed` | **Accept.** A3-4 replaced the `U_n` jitter with `J_n`, so a separate variance argument is needed. Zero reproduces the old readings bit for bit (T4), and a positive jitter without a seed is refused. |
| 3 | The verdict is licensed by a `SHIPPED_VERDICTS` constant at rung `L2`, not by registry rows, and needs the pilot's bands and `R >= 400` | **Fix (F1, blocking for merge).** The bands and `R` conditions are right. The license should go through `VERDICT_EVIDENCE`, with a scope, `exact=False` and committed pilot evidence, or wait for the study. |
| 4 | ATT `U_n` omits the `A~`-ratio term | **Accept**, with a note. The implemented `U_n^ATT = (1/n^2) sum (t + b - b_bar)^2` is the between-sample variance of the linearized `psi_n,ATT + b_bar` (the ratio's linearization is `t`), and the pilot ran the same form. The `E[SE^2 | S]` identity at `psi_n + b_bar` centres at `t + b - e b_bar/pbar`, not `t + b - b_bar`. The two differ at second order, in `b_bar` times the spread of `e/pbar`. Docstring or test: say "first order" for the ATT and ATC `U_n`, and add an enumeration check that `E[sum D*_ATT^2]/n^2 - V_c - U_n` is `O(b_bar^2)`. The bigger question is whether the ATT carries a verdict at all (F7). |
| 5 | Any failed refit withholds the verdict; readings come from the successful refits | **Accept** in the library, where it is conservative against false alarms. **Fix in the study (F3):** count the withheld samples and declare how they score. |
| 6 | A known mechanism is carried into each draw and counted as tied | **Accept.** The refit then uses the true `e`, so `b` is 0 except at the clip and the bias reading is blind, which is the blind-note case. |
| 7 | The outcome-only plug-in for the ATT and ATC weights by `e` | **Accept.** The truth weights by `e` too, so the difference isolates the outcome fits' error. The line is descriptive. |
| 8 | Part D family refusals keep the `learner_tools_refusal` text; the clustered refusal names Part B | **Accept.** `plan.md` line 223 puts clusters in Part B, and the Part D families already carry X130's own text. |
| 9 | The G4 reference at L1 `n = 4000` comes from a new P-mis entry run. The L2 `n = 4000` witness entries reuse the pilot's `RECORDED_ENTRIES`. S6's P-ins rule is scaled to 21 of 30. R3's P-ins has its own seed block. c1 reuses P-mis's samples | **Accept all.** An entry is a property of the real law, so reuse is sound. 21 of 30 keeps CP lower 0.506. Pilot P-ins read 10 of 10 below. A separate P-ins block makes S6 independent of G1. c1 sharing P-mis's samples and fit seeds makes the control paired, as the pilot did. F11 covers the likely failure of P-ok2's L1 `n = 4000` entry. |
| 10 | The user-guide example uses `plan_only=True` | **Accept.** The docs examples run, and 400 refits would not fit the runtime test. The text says how to run the check. |
| 11 | Cross-links go to `validation-methods.md#refutation-operations` | **Accept.** `myst_heading_anchors = 3` (`docs/conf.py:61`), so the h4 "The reassignment plasmode" has no anchor. The links name the subsection in words. |
| 12 | `docs_impact` waivers: `pull-requests.md`, `testing-strategy.md`, `assessment.md`, five attribute pages, `unit_means` | **Accept.** The two development pages are routed only by a one-line `tests/tiers.py` addition. `assessment.md:380` describes `learners(checks=...)` generically, and stays true. The attribute names are documented through autodoc of the three exported classes. |

## Shared-test and allow-list edits

- `tests/unit/test_check_summaries.py` (`SWAPPABLE` excludes `refute_reassignment_fail_only`):
  **needed.** `test_every_swappable_fixture_has_two_rows_and_the_rest_one` requires that a fixture
  with one test is excluded. Nothing is weakened.
- `tests/unit/summary_fixtures/_check_fidelity.py` (expects `no_confident_fail`): **needed.** It
  mirrors `_report_result` exactly.
- `tests/unit/test_assessment_cache_budget.py`: **needed and accurate.**
  - The three `_SAFE` seeds: `draw(seed)` takes a child seed, `law_seed` is a list-seed
    `SeedSequence`, and the jitter seed is refused when missing.
  - The `_DIRECT_FITS` count of 1 for `_reassignment_test.py`, the `chosen.fit(...)` of the law,
    whose learners go through `fit_learner`.
- `tests/tiers.py` (the design test joins `ONCE`) and `tests/docs_map.py` (two modules join the
  learner area): **needed.**

None of these edits makes a validation test easier to pass.

## Study design (`tests/studies/learner_assessment_reassignment.py`)

- **Laws.** L1 and L2 at `c1 = 0.5`, unchanged from the pilot.
- **Witnesses.** P-ok2, P-ok3, P-ok4 and P-qg match the pilot's `core.py` definitions:
  - the booster's settings;
  - P-ok3's third member, the basis learner;
  - P-ok4's early stopping, with a 10% validation share and `n_iter_no_change = 20`;
  - P-qg's logistic `C = 100`.
- **Controls.** Each one can show its target failure, and each can fail to.
  - c1 forces `e` to cross-fitted main terms. It must fail both detection and keep, and a design
    witness shows that it fails when P-mis still detects.
  - c2 reads P-qg without `U_n`. In the pilot it gave 14 of 60 plain fails at `n = 1000`, against
    a cap of 4. The frozen term is scale-free in SD units, so `n = 4000` should behave the same.
  - P-ins (S6) is the deliberately invalid-SE control, on continuous outcomes only (F19).
- **Sizes and counts.** These are plan section 8's.

  | cell | arms |
  | --- | --- |
  | L1, `n = 1000` | P-mis 30, P-qg 60, P-ok2 80, P-ins 30 |
  | L1, `n = 4000` | P-mis 30, P-qg 60, P-ok2 40 |
  | L2, `n = 4000` | P-mis 30, P-qg 60, P-ok3 80, P-ok4 80 |
  | L2, `n = 1000` and `2000` | P-mis and P-qg, 30 each |
  | c1 | three arms of 30 |

  - The caps follow the binomial at 3% and 0.9: 2 of 30, 3 of 40, 4 of 60 and 4 of 80. Their CP
    upper bounds are 0.221, 0.204, 0.162 and 0.123.
  - Detection needs 21 of 30 (CP lower 0.506). The pilot read 30 of 30 on L1 and 28 of 30 on L2
    at 4000, so detection is near certain.
  - The family-wise figures are in F11.
- **Measurement.** Every rule has something to measure, except the printed arms (F10).
- **Seeds.** `blake2b`-keyed `SeedSequence` spawn keys, separate for samples, fits and entries.
  The design test shows them disjoint within the study. Prior streams are untested (F19).
- **Resumability.** The resume is by index or chunk per JSONL file, but it is not crash-safe and
  cannot survive a deterministic error (F8). Caps are not tied to the declared counts (F9).
- **Budget.** `budget()` gives 79.7 CPU-h at the declared seconds. The smoke's measured figure is
  about 63 CPU-h, and the design test brackets 70 to 95.
  - The four expensive arms are 83% of it: P-ok2 at L1 1000 (17.0) and 4000 (13.4), P-ok3 (18.4)
    and P-ok4 (19.4).
  - The longest single task is a P-ok4 sample, about 15 minutes.
  - If P-ok2 fails its L1 `n = 4000` entry, which is likely (F11), 13.4 CPU-h are saved.
- **Registration readiness.** F12 (the manifest) and F11 (the declared consequences) are needed
  before the result can be registered.

## Remediation order

1. Before the run: F8 to F12 in the study module and its design test, then F2 and F3. Re-run the
   smoke after them.
2. Before the merge: F1, then F4 to F7.
3. Whenever convenient: the nits F13 to F19.
