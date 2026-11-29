# X11 (n2) study design re-review: `learned-rule-ovb-limits` (r4)

Reviewed: `claude/x11-n2-study` at `4d19eb9` (`/home/user/cleverly-tmle-n2s`), diff
`aa44118..4d19eb9`, against `study-review-n2-r3.md` and `runner-brief-n2-study.md`. Scope: the r3
fixes only. Nothing declared was drawn.

**Verdict: the pilot may start.** The new shared reason `unperturbed input` is sound and does not
weaken clause binding for any study. The m2 extension rule and the brief updates are correct. One
new major comes from the r3 m1 fix. The one-sided threshold rose from a 99% bound below 0.955 to a
95% bound below 0.96, and that now sits above the one-sided coverage the main gate accepts. At the
S5 `z0` upper end, the r3 probe puts the run's chance of a suspect at about 13% (if the probe's
cell-wide 0.954 is the truth) to 71% (if its bin estimate 0.941 is). The pilot reads none of
this. It is a declaration in the hashed modules, so settle it before Stage 2, not before the
pilot.

Counts: **0 blocker, 1 major, 2 minor, 5 nit.**

Checks run:

- Design test at `4d19eb9` (`-n 2`): 62 passed, 7 pilot checks skipped, 79 s. The two new
  clause-binding tests take 41 s and 34 s (n3). Ruff check and format are clean on the six
  changed Python files.
- `property_differential.py -k "unperturbed or learned_rule_ovb" --co`: nothing collected.
  `clause-binding-reasons.csv` has no `unperturbed input` row yet, and the study has no committed
  rows, so the new reason's CI path has not run on anything (m2).
- `witness_frames("tests.unit.test_learned_rule_ovb_limits_design:refusal_witness_rows")`
  resolves (`tests/unit/__init__.py` exists, so that is the module's import name). It builds two
  frames of 22,000 rows in 0.4 s. The failing frame withholds 1,000 of 4,000 S5 calibration draws
  and 50 of 200 per S5 necessity arm.
- Binomial and Clopper-Pearson arithmetic for `near_cutoff_suspect` (exact), and a 4,000-draw
  Monte Carlo of `near_cutoff_specific` using the module's own `newcombe`. Bin of 800 draws,
  3,000 above.
- Brief facts: `smoke7.log` was written at 21:46, after `4d19eb9` was committed (21:45:41).
  42,000 property replicates is 10 × 4,000 + 2 × 1,000, and 24,000 primary is 6 × 4,000.

## Answers to the questions asked

### 1. The `unperturbed input` reason

**It does not weaken the guarantee, and it cannot wave through a clause that is never decisive.**

- *Opt-in and exclusive.* The reason applies only to a pair named in `clause-binding-reasons.csv`.
  `test_each_stated_binding_reason_names_what_exists` (`test_method_evidence.py:5150-5171`) still
  rejects any pair that has both a reason and a witness. `test_each_stated_reason_holds`
  (`property_differential.py:1420`) still asserts that the pair is not decisive at `none`. No
  existing code path changes: `REASON_CHECKS` gains one key, `SHARDED_REASONS` adds this code to
  the per-shard dispatch, and `judge` adds an `inputs` set that is empty for any subject without
  such a reason.
- *Binding.* The guarantee that rev 3 §8 wants is that a rule without the clause would disagree
  with the study somewhere the CI looks. `decides_both_ways` (`:1069-1112`) gives exactly that.
  On the named frames it requires the differential to be empty, the clause to read both pass and
  fail, and the clause to be in `clause_binding`'s decisive set on some frame. A rule that drops
  the clause therefore disagrees on that frame, and the check runs in the property-differential
  job (shard 0). The design test adds a mutation control: the passing frame alone fails both
  conditions (`test_the_refusal_clause_is_bound_by_its_witness_rows`).
- *The "unperturbed" premise* is checked strictly. The clause's complete-case reading, including
  `repr(slack)`, must be equal under every kind of `kinds(subject)` on every applying row
  (`:1156-1163`). A clause that a kind moves without deciding, which is the weak case the reason
  must not admit, fails this check.
- *Leaving targeted and composed kinds to the offline search is sound.* If one of them makes the
  clause decisive, `_search` writes a witness, and the disjointness test then forces the reason
  out. If one moves the reading without deciding, binding loses nothing. For this subject every
  targeted, composed and extra kind is numeric (`property_failures.py:3367-3560`): none drops a
  row or touches the `refusal` text, which with the row count are all that `refusal_verdicts`
  reads. Only the descriptive premise goes unchecked for those kinds (n2).

### 2. The near-cutoff reading

**The stated numbers are right, but the one-sided criterion is not aimed where the claim
implies** (M1). Fire probabilities from exact binomial sums, with a 95% Clopper-Pearson upper
bound:

| true coverage | criterion | 300 draws | 800 draws | 1,200 draws |
| --- | --- | --- | --- | --- |
| 0.95 (nominal) | two-sided < 0.935 | 0.0006 | 0.00004 | 0.00001 |
| 0.945 | two-sided | 0.0025 | 0.0005 | 0.0002 |
| 0.92 | two-sided | 0.17 | 0.37 | 0.52 |
| 0.90 | two-sided | **0.60** | **0.95** | 0.99 |
| 0.975 (nominal) | one-sided < 0.96 | 0.0001 | 0.0000 | 0.0000 |
| 0.956 (the gate's edge, Φ(1.96 − 0.25)) | one-sided | 0.05 | 0.10 | 0.12 |
| 0.954 (r3 probe, S5 `z0` upper, whole cell) | one-sided | 0.06 | 0.13 | 0.16 |
| 0.941 (r3 probe, same end, (2, 3] bin, n = 119) | one-sided | 0.32 | 0.71 | 0.85 |

- The page's and the docstring's claims hold. A two-sided 0.90 fires with probability 0.95 at
  800 draws and 0.60 at 300, and a nominal row fires with probability below 0.001.
- The Newcombe hybrid-score interval is correct: method 10, Wilson limits, and it reproduces
  Newcombe (1998) example (a). The specific flag is read on the statistic that fired, and a NaN
  (a perturbed count) raises no flag.
- Monte Carlo, bin of 800 draws against 3,000 above:
  - A real bin shortfall of two-sided 0.90 against 0.95 is suspect and specific with probability
    0.945.
  - A cell-wide two-sided 0.90 is suspect with probability 0.95 but specific with only 0.026, so
    the split works.
  - At the probe's one-sided point estimates (bin 0.941, above 0.958), the row is suspect with
    probability 0.71 and specific with 0.51.

### 3. The pilot extension rule and the brief

**Correct, and the brief is complete for a Sonnet runner, apart from m1 and n4.**

- *Extension rule.* The extension writes `<cell>-400.json` beside `<cell>-0.json`, and
  `--summarize` reads every JSON file in `--raw` (`learned_rule_ovb_limits_pilot.py:262-268`), so
  1,600 draws pool. `_pilot_refusals` recovers 2 of 1,600 exactly from `draws` and the six-digit
  `refusal_rate`. 1 of 400 fails the check (`refusal_gate_pass` < 0.99), and 2 of 1,600 passes
  above 0.999. So would 4 of 1,600: its 90% bound is about 0.0057, against a gate at 0.015 over
  4,000 draws. `test_no_pilot_seed_is_a_declared_or_fold_seed` now covers indices 0 to 1,599, so
  the extension's seeds are fresh and undeclared. The rule is fixed before the pilot and moves no
  bound and no verdict. Extending after a failed sizing check is not optional stopping on a
  result.
- *r3 m3* is fixed. The status line now reads done out of total (10 cells; 66,000 = 24,000
  primary + 42,000 property, both correct). The first-checkpoint rate check uses the 3.75 h
  threshold and says to keep running.
- *r3 n4* is fixed: if git cannot push, the runner stops, and commits or pushes no subset.
- *r3 n5* is fixed: the brief now cites the re-smoke on `4d19eb9` in `smoke7.log`, which postdates
  the commit.

## Blockers

None.

## Major

### M1. The one-sided near-cutoff criterion fires on one-sided coverage the main gate accepts, and S5 `z0`'s upper end is already measured there

- Where: `learned_rule_ovb_limits_properties.py:163-178` (`NEAR_CUTOFF_ONE_SIDED = 0.96`) and
  `:705-734`; `RED_CELL_READINGS["coverage just past the refusal cutoff"]`
  (`learned_rule_ovb_limits.py:210-224`); `method-evidence/learned-rule-ovb-limits.md:164`.
- What:
  - The main gate reads no one-sided coverage. Through the bias margin of 0.25, it accepts an end
    whose one-sided coverage is about Φ(1.96 − 0.25) = 0.956.
  - The r3 threshold (99% bound below 0.955) fired at that edge about 3% of the time. The new one
    (95% bound below 0.96) fires 10% at 800 bin draws and 12% at 1,200.
  - The r3 probe put S5 `z0`'s upper end at one-sided 0.954 over the whole cell and 0.941 in the
    (2, 3] bin (119 draws). At about 800 bin draws, the run's chance of a suspect is then 13% to
    71%, and of `near_cutoff_specific` 2% to 51%.
  - The page states the false-alarm rate only at nominal coverage (below 0.001), which is not the
    level that matters here.
  - The two routes then decide S5's registry row:
    - A specific suspect whose diagnosis reproduces it stays withheld "pending a redesign, with or
      without a code defect".
    - A cell-wide suspect is "read as a red bias row is" and withheld "until that diagnosis finds
      no defect". But its bias row is not red: the bias leg passed. A diagnosis that finds the
      same −0.13 SE bias the gate accepted has no declared outcome, so that call would be made
      after the run. This is the r3 m1 gap again, in a new place.
- Failure scenario: the run passes every S5 gate. The upper end's (2, 3] bin reads 0.945
  one-sided on 800 draws, with a 95% upper bound of 0.959. The row is flagged, and either S5 goes
  to a redesign over a shortfall the probe had predicted, or the thread decides after the run what
  a "no defect" diagnosis means for a 0.13 SE bias.
- Fix (either one, before Stage 2; the pilot is unaffected):
  - (a) Set `NEAR_CUTOFF_ONE_SIDED = 0.95`. At the gate's edge (0.956) it then fires with
    probability 0.004 at 300 draws and 0.003 at 800. At a true 0.92 it fires with 0.94 at 800,
    and at 0.93 with 0.68. State on the page the false-alarm rate at the gate's edge and the power
    at one-sided 0.92. Also declare that a non-specific suspect whose cell's bias leg passed is
    restored when the paired diagnosis's bias equivalence passes at the same margin.
  - (b) Keep 0.96, and declare on the page and in `RED_CELL_READINGS` that, from the r3 probe,
    S5 `z0`'s upper end is expected to be suspect with probability between about 0.13 and 0.71.
    Also declare the outcome of a cell-wide suspect whose bias leg passed, as in (a).

  Either way, update `test_the_near_cutoff_reading_separates_a_bin_shortfall` if the threshold
  moves.

## Minor

### m1. The trigger reads a 95% bound that is not published, and the brief quotes the 99% columns and omits the new flags

- Where: `learned_rule_ovb_limits_properties.py:684-701` publishes `coverage_t2_3_ci_upper` and
  `one_sided_coverage_t2_3_ci_upper` at `STUDY.margins.confidence_level` (99%). The trigger at
  `:724-728` uses `NEAR_CUTOFF_LEVEL = 0.95`, which is not written to the summary. The brief's
  verdict checks (`runner-brief-n2-study.md`, Stage 2, `properties.csv` bullet) quote
  `near_cutoff_suspect` with the 99% columns. They do not quote `near_cutoff_specific` or the six
  `near_cutoff_*_difference*` columns.
- Failure scenario: the runner reports a suspect with `one_sided_coverage_t2_3_ci_upper = 0.963`,
  which is above 0.96. The flag looks wrong to anyone reading the report, and the routing flag
  that decides the reading is missing from it.
- Fix:
  - Publish the two 95% upper bounds of the (2, 3] bin, for example
    `near_cutoff_coverage_upper95` and `near_cutoff_one_sided_upper95`.
  - In the brief, quote for each suspect `near_cutoff_specific`, the two 95% bounds and the
    difference columns, in place of the 99% columns.

### m2. The committed-rows half of `unperturbed_input` is untested until registration

- Where: `property_differential.py:1115-1173` (`unperturbed_input`, the `readings` filter,
  `_reasons_of`'s parse of `unperturbed input: pkg.mod:fn`) and `judge`'s `inputs` (`:626-630`).
  No test reaches them: `clause-binding-reasons.csv` has no such row, and the design test calls
  only `decides_both_ways` and `clause_readings`. It also exercises the 7 base kinds and S5's
  extras, not `binding_perturbations()` (`se/`, `coverage/`, `mixed/`, `two_point/`, and the
  control reshapes) and not other cells' extras. The neighbouring `unmoved` has a mutation
  control (`test_an_unmoved_reason_fails_where_a_kind_moves_the_cell`, `:1429`). This reason has
  none.
- Failure scenario: a defect in the `inputs` plumbing first appears in the property-differential
  job on the registering PR. It is shared, unhashed code, so the fix would not touch the study's
  hashed modules. That is why this is minor.
- Fix: add a fast mutation control in `property_differential.py`. Monkeypatch `REASONS` to a
  temporary CSV with one `unperturbed input` row for a synthetic subject, and assert two things:
  - `unperturbed_input` returns `"<kind> moves ..."` for a clause that a kind does move (any S2
    clause under `coverage/0.5`).
  - It returns `[]`, or only the frame conditions, for a clause it does not move.

  Optionally, run `binding_perturbations()` in `test_no_perturbation_moves_the_refusal_clause`
  too.

## Nit

- **n1.** `decides_both_ways` (`property_differential.py:1100-1111`) accepts decisiveness on any
  frame, not on the frame where the clause fails, as its docstring and the
  `method-benchmarking.md` row say ("alone decide a failure on another"). Under the S3 support
  imputation, a passing clause is unlikely to be decisive, but the code does not say so. Record
  `decided` only on frames whose readings include `False`.
- **n2.** The `method-benchmarking.md:264` row says "No kind of the job changes the clause's
  reading". The check reads `kinds(subject)` only, while `unmoved` reads the targeted and composed
  kinds as well. Add: "the targeted and composed kinds stay with the binding search; a witness it
  finds replaces the reason".
- **n3.** The two new design tests cost about 75 CPU-s of the fast tier, and `decides_both_ways`
  also runs in the differential job. The frames use 4,000 draws. At 400 draws with 100 refused,
  the failing frame's 99% upper bound is about 0.31 and the passing frame's 0 of 400 is about
  0.013, both far from 0.12. Check that the other calibration clauses still pass at 400 draws.
- **n4.** Brief, Stage 1: after a declared extension, the brief says only "wait for that command".
  Add: then rerun `--summarize` and the design test, commit the CSV as "learned-rule-ovb-limits
  pilot extension", push, and report. Note also that the pilot skips any existing
  `<cell>-400.json`. If the thread has already asked for a 400-draw ladder extension of the same
  cell, `--start 400 --replicates 1200` prints "exists; skipped" and draws nothing, so the thread
  must give `--start 800 --replicates 800` instead.
- **n5.** "A suspect whose shortfall is cell-wide" (page, `RED_CELL_READINGS`) means "not shown to
  be bin-specific". A moderate bin defect, such as two-sided 0.92 against 0.95, is suspect in 37%
  of runs and specific in all of them. A smaller one can be suspect and not specific through low
  power alone. Say "not shown specific to the bin".

## Fixes confirmed correct

- **r3 M1.** Shared `unperturbed input` reason, `SHARDED_REASONS` dispatch, the
  `test_method_evidence` resolution check, the witness frames and their mutation control. See
  answer 1.
- **r3 m1.** Newcombe difference and `near_cutoff_specific`, declared outcomes for the specific,
  reproduced and not-reproduced cases, and the two-sided power at 800 draws stated on the page.
  See M1 for the one-sided threshold and the cell-wide outcome.
- **r3 m2.** Extension declared in the test docstring and the brief; arithmetic test; seed check
  widened to 1,600.
- **r3 m3, n4, n5.** Brief.
- **r3 n1, n2.** Documented in `reported_rows`' docstring, left as they are. **r3 n3.** Lines
  wrapped.
