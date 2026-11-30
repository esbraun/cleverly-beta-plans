# X130 Part A study `learner-assessment-point`: pre-run design re-review

Reviewed 2026-11-30. The subject is cleverly-tmle branch `claude/project-thread-2q1eja` at
`58f833ad`, which is clean and equal to its upstream. It is checked against the remediation table
of `study-review.md`, plan rev 31 (the Rev 27 and Rev 31 paragraphs, sections 2.2, 2.3 and 5) and
the real smoke in `/mnt/project-files/x130/partA-smoke/` (scale 0.01, `smoke` stream). The slope
rule in the plan is superseded by the within-pipeline rule in the remediation table. No code was
edited.

**Verdict: fix first.** One major finding (R2-M1) needs a few lines of code. Settle three
declarations before the run as well (R2-m3). After that the study can run with registration
deferred, and no new smoke is needed.

## What was checked and how

- Design test: 21 passed in 0.8 s. Ruff check and format are clean on the seven files.
- **Seeds.** Every declared seed (data, tool and 20 share seeds over all 5,350 keys) is distinct:
  14,200 seeds. None is shared with the `smoke` stream at 0.01 or with the 1,000 primary seeds.
  None falls in the tuning range 610000 to 610199. Key counts are 500, 450, 400 and 4000.
- **Failure accounting.** A fake-fit run went through `property_smoke.run` with the real
  `PROPERTY_RULES` and 10 sets per group (script in the session scratchpad, `fake_acc.py`). It ran
  twice:
  - With one lost P-ok ladder key, `P-ins__top` turns red through its `reads` of `P-ok__top`, and
    so does `P-ok__scaled_top`. Diagnostic rows get no accounting row and stay green, and
    `property_passed` does not spread to unrelated rows.
  - With one lost P-ok tuning key, both `__tool` rows turn red.
- **Smoke.** The real smoke's set-aside ladder family published NaN rows read `passed = False`,
  with no division by zero. At 2 pairs per pipeline the slope reads `passed = False` (fewer than
  5 pairs), as designed.
- **Run before registration.** The driver (`tests/canonical/declared_run.py`,
  `tests/canonical/regenerate.py:main`) reads no registry, description, document or grid.
  - Seeds come only from `STUDY.seed`, `resampling_seed` and labels.
  - The manifest records `name`, `slug`, configuration, `failure_bound` and module hashes, and none
    of those changes at registration.
  - The provenance completeness walk (`test_study_provenance._required_from`) finds exactly the
    five study modules that `STUDY.modules` lists.
- **Slope rule and its control.** Simulated the permutation share over 40 to 150 synthetic data
  sets per setting (R2-M1).

## Remediation verified

| finding | status | evidence |
| --- | --- | --- |
| B1 `PROPERTY_RULES` | fixed | Two `FamilyRule`s (`learner_ladder`, `learner_drift_tuning`) with three unaccountable clauses whose `reads` name the cross cells (`properties.py:415-462`). `undeclared_verdict_writers` no longer applies. The fake run shows a cross-cell loss reaching the gated row. The promised design test with one lost key was not added (R2-m1). |
| B2 primary 1000 | fixed | `PRIMARY_REPLICATES = 1_000`, pinned by `test_the_primary_phase_is_sized_for_its_truth_row`. |
| M1 blind spot | fixed | `P-mis__blind_spot` has role `diagnostic`. `test_the_drift_check_states_its_blind_spot_on_every_path` counts `return LearnerCheck(` against `cannot_show=DRIFT_BLIND_SPOT` in the source (≥ 4 returns). It is a source-text pin, adequate for a declaration check. |
| M2 within-pipeline slope | partly fixed | Demeaning by pipeline and `df = N - G - 1` are correct, and a means-only tool fails (design test). The negation is no longer printed as a witness; it exists only in the design test. **The control's level is not the 2.5% its docstring states** (R2-M1). |
| M3 stream and tolerance | fixed | A stream label is on the seeds, keys and `payloads`, and the smoke ran on `smoke`. `separation` returns False on an empty cell, `scaled_holds` on a mismatch, and `slope_readings` below 5 pairs. The real smoke confirms the set-aside path. |
| regenerate.py and smoke entry | fixed | `--property-smoke` uses `instrumented(..., fail=(keys[0],))` and two primary draws on `smoke_primary`. The declared path is `declared_run.run`. The red-cell reading is in the docstring, apart from entry (i) (R2-m3). |

## Major

**R2-M1. The slope rule's SE ignores the pipelines' unequal spread, so the permutation control can
fail a correct tool.**
`_learner_assessment_rules.py:227-231` uses the homoskedastic OLS slope SE on the pooled demeaned
data. P-slow's `Delta(1/2)` spreads about 3 to 5 times as widely as P-ok's: the between-set SD is
0.43 to 0.46 in `partA-tuning/slow_grid_table.md`, and P-ok's is likely 0.05 to 0.2. Under a
within-pipeline permutation, the variance of `sum(x y)` is `sum_g Sxx_g Syy_g / n_g`. The OLS SE
assumes the much smaller `Sxx Syy / N`, so the rule passes a permutation more often than 2.5%.

The truth is `x = y = true + noise`, with tool noise 0.06, study noise 0.09, P-slow mean 0.15 and
200 data sets per pipeline. Simulated:

| P-slow SD, P-ok SD of the true `Delta` | mean permuted pass share | P(share > 0.10), the control fails a correct tool |
| --- | --- | --- |
| 0.20, 0.20 | 0.026 | 0 / 150 |
| 0.42, 0.15 | 0.056 | 0.007 |
| 0.44, 0.10 | 0.068 | 0.053 |
| 0.44, 0.05 | 0.075 | 0.067 |
| 0.60, 0.10 | 0.078 | 0.10 (of 100) |

With an HC1 sandwich SE in `slope_rule`, the hardest two settings (0.60/0.10, and 0.42/0.15
with t3 tails) give a mean share of 0.028 to 0.029 and 0 of 100 above 0.10. The docstring claim
(`permuted_pass_share`: "a valid rule passes one about 2.5% of the time") is false for the
declared pipelines. The design test's case (SD 0.42/0.15, one seed) happens to pass. The rule
itself still passes a correct tool with probability near 1, but its interval is too narrow by the
same factor of about 1.2 to 1.3. A pass therefore overstates agreement slightly.

Fix (it changes the declared rule, so it must land before the run):
- Use a heteroskedasticity-robust SE in `slope_rule`, either HC1 or the per-pipeline
  `sum_g sum_i x_i^2 e_i^2`, with `df = N - G - 1` kept.
- Add a design test on a strongly unequal case (for example 0.6 and 0.1) that pins the mean
  permuted share below 0.05.
- Print the negated slope as the witness the first review asked for, or drop "Keep the negation"
  from the remediation table.

No new smoke is needed: the smoke cannot reach the slope at 2 pairs, and the design test covers
the rule.

## Minor

**R2-m1. The accounting test that B1's remediation promised is missing.** The fake run above and
the real smoke show the behaviour, but nothing pins it. Add a design test that runs
`property_accounting` on synthetic rows with one lost P-ok ladder replicate and asserts that
`P-ins__top` is red. This can follow the run.

**R2-m2. Registration has to whitelist the three unaccountable clauses.**
`tests/unit/test_method_evidence.py:5199` `NOT_ACCOUNTABLE_CLAUSES` must gain these entries:
- `("learner_ladder", "separation of P-ins from P-ok at the top rung")`
- `("learner_ladder", "scaled-SE arithmetic")`
- `("learner_drift_tuning", "within-pipeline slope of the tool's Delta(1/2) on the study code's")`

This is a test-only change and does not touch the artifacts.

The separation clause is a proportion, which has natural candidates (`proportion_clause`, S3), as
the refuter study declares it. Declaring it unaccountable is defensible here only because
`FAILURE_BOUND = 0` makes any loss red either way. The published verdicts are the same, and only
the accounting legs' labels differ. State that reason in the registration change.

**R2-m3. Three declarations from the first review are still open, and they can change only before
the run.** Each one moves `properties.csv` or the declared reading, so after the run it costs a
rerun. Either fix each one or record in plan rev 32 that it is declined:
- m2: the separation rule counts rejections in both directions (`properties.py:113`). Negligible
  at `rho` near 2.
- m8: no red reading is declared for a failed P-slow entry (i). `regenerate.py`'s red-cell list
  does not name it.
- The nit on `P-ok__scaled_top` having role `"control"`: the framework's convention is that a
  control is red when it fails to fail (`property_verdicts.coverage_limit_verdicts`). The role is
  published in `properties.csv`. This row must pass, so `"positive"` matches the convention.

**R2-m4. Plan rev 32 is not written.** `plan.md` is still rev 31, and it states the pooled slope
with "its negated mutation control" (line 109, and section 5 near line 1059). The study
docstrings cite "plan rev 30" (`learner_assessment_point.py`, `_rules.py`, `_cells.py`,
`properties.py`), while `regenerate.py` cites rev 31. The declared run should cite a plan
revision that states the rule it runs, including R2-M1's SE. Write rev 32 and point the
docstrings at it before the run. That also changes the module hashes, which is expected.

**R2-m5. Carry-overs that do not touch the artifacts** (they can follow the run): m1, m5, m6 and
m7 from the first review, and the budget text (R2-m6).

m1 is less likely than the first review suggested:
- Drift refit failures are caught as `ReplicationFailure`.
- `status="failed"` needs fewer than 2 successes among up to 40 share refits.
- A seeded fit has no reference refit.

One consequence is worth knowing, though. If m1 does crash the run, the crash repeats on resume,
and a code fix changes `git_state()` in the run key, which discards every checkpoint.

**R2-m6. The smoke's per-group means understate the ladder and drift cost, because the smoke's
pipeline mix differs from the run's.** The injected failure removed the one P-ok ladder key, so
the ladder mean of 60.5 s averages 1 P-ok, 2 P-ins and 2 P-par keys. The run has 200, 200 and 100.
Here is the budget with pilot per-pipeline times (`partA-pilot`, `study-pilot`) scaled to the
smoke:

| phase | keys | basis | CPU-h |
| --- | --- | --- | --- |
| ladder | 500 | P-ok 143 s, P-ins 42 s, P-par 9 s; x1.23 to match the smoke's 60.5 s | 13.0 |
| drift | 450 | P-ok 45.6 s, P-slow 4.2 s, P-mis 2.6 s; x1.34 to match 23.5 s | 3.75 |
| tuning | 400 | 37.6 s (the smoke mix matches the run's 200/200) | 4.2 |
| P-slow status | 4000 | 0.217 s (balanced 1000/4000 in the smoke too) | 0.24 |
| primary | 1000 P-ok fits | about 1.3 s each (pilot direct P-ok) | 0.36 |
| summary, permutation control, accounting | | under 1 min | ~0 |
| **total** | | | **about 21.5** (16.1 if the smoke means are taken at face value) |

On a 4-core cloud runner at the smoke machine's speed, the run takes **about 5.5 to 6 hours of
wall time**: 21.5 / 4 = 5.4 h, plus scheduling and tail. The longest single key is about 3 minutes
(a P-ok ladder), so no long tail is expected. A slower runner scales the time linearly. Start it
early in the day. It resumes from checkpoints after an interruption only on the same commit.

## Nits

- `properties.py:65` still hard-codes `_TRUTH = 1.25`; use `laws.truth(study.LAW)`.
- In the `DRIFT_SHIPS_AS == "flag"` branch (`properties.py:136, 391-395`), `learner_drift` would
  publish `positive` rows that no `FamilyRule` declares, so `test_every_verdict_family_resolves_to_a_rule`
  would fail if the flag were ever set. The branch is dead; drop it.
- Cell 2 still passes the data seed as refute's `random_state` (`cells.py:94`), and still reads
  `std_error`, not `plugin_std_error` (`cells.py:99`). Both are harmless, and changing either now
  changes the rows, so decide with R2-m3 or leave them.
- `permuted()` relies on `Generator.permutation`'s stream. The fast suite's recomputation of the
  verdict from the committed rows would move only if numpy changed that stream. Low risk, and no
  action needed.
- `properties.py:23` docstring line is long. Ruff passes because docstrings are exempt, but it
  reads poorly.

## Registration deferred to after the run

The deferral is safe. The registry import, the `descriptions.py` entries, the evidence page and
index, the grid row, the `docs_map` area, the canonical README, the registry test and the
`NOT_ACCOUNTABLE_CLAUSES` entries (R2-m2) are all read after the fact. None feeds the driver, the
seeds, the rows or the manifest. Fields that registration might want to edit (`document`,
`anchor`) are not in the manifest. Fields that are in the manifest (`name`, `slug`,
`implementation`, `failure_bound`, `publication_policy`, configuration) match the refuter
pattern and need no change.

The exceptions are the declarations in R2-M1 and R2-m3, which live in the study code and must be
settled before the run.

Verdict: fix first. Make the slope SE heteroskedasticity-robust (R2-M1), settle or decline the
three declarations (R2-m3) and write plan rev 32 (R2-m4). Then run, with registration deferred
and no new smoke. The run is about 21.5 CPU-h, about 5.5 to 6 h on 4 cores.

## Remediation

| finding | status | where |
| --- | --- | --- |
| slope SE understates with unequal spreads | fixed: HC1 standard error on `N - G - 1` df; design test on a strongly unequal case keeps the permutation share at or below 0.06 | cleverly-tmle 5a646ef0 |
| separation counts both directions | fixed: upward rejections only (`rho > 1` and rejected), with a design test | 5a646ef0 |
| no reading for a failed P-slow entry | fixed: declared in `regenerate.py`'s red-cell reading (printed; P-slow's readings then described as a pipeline of unestablished status; nothing gates) | 5a646ef0 |
| `P-ok__scaled_top` role "control" | fixed: role `positive` | 5a646ef0 |
| plan text and docstrings | fixed: plan rev 32; docstrings cite rev 32 | this PR, 5a646ef0 |
| one-lost-key design test; `NOT_ACCOUNTABLE_CLAUSES` entries | deferred to registration (test-only; they do not change the run's artifacts) | registration PR |
