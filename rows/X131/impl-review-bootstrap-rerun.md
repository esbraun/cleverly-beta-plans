# X131 bootstrap rerun: implementation review

2026-12-04. Branch `claude/x131-bootstrap-rerun` at 5463ece441 (merges origin/main ee5d248d18),
reviewed against origin/main with `git diff origin/main...claude/x131-bootstrap-rerun`. Plan:
`plan-bootstrap-rerun.md` rev 2 plus the re-review fixes in `plan-bootstrap-rerun-review.md`.

## Tests run

- `tests/unit/test_underflow_rerun.py`: 9 failed, 22 passed.
  - 6 × `test_each_committed_composite_passes_the_gate`: "the operation plan attribution changed".
  - 3 × `test_the_composite_gate_refuses_each_mutation` (`silent_primary_producer`,
    `silent_bootstrap_producer`, `missing_section`): `KeyError: 'producers'`.
- `tests/unit/test_method_evidence.py -k composite`: 6 failed, 270 passed, 7 skipped. All 6 are
  `test_targeted_composites_attribute_carried_and_replaced_evidence`, with "the operation plan
  attribution changed".

So there are 15 failures, not 9: the nine in `test_underflow_rerun.py`, plus the same six gates
again in `test_method_evidence.py`. They all have one cause, the state before the install. The branch
reshaped the record's `environment` into `producers`, so the record's digest moved. The plan JSON
now carries the new digest, which moves the plan digest that every committed composite embeds. The
committed manifests still hold `producer`, not `producers`, and the three mutations index
`producers`. After the install, each failure clears. The branch must not merge before the install.

I also ran `install-check --slug continuous-survival-bootstrap` on the composite on main, on this
machine (SciPy 1.18.1, numpy 2.5.5). It returned no misses and printed no gaps: every rebuilt artifact
is byte-identical there.

## 1. Plan steps and controls

Each step is implemented: the keys from the committed `fits.csv` (33 b1 and 19 b2, with tags), the
screen results committed, `fit-bootstrap` and `merge-bootstrap`, the capture wrapper, the queue
(6 witnesses, then b2 before b1), the `.part` writes, `run.json`, controls a to d, the per-study
`_primary`, the replace path, the readings correction with its fallback, per-section producers,
the `_silent_producer` fix, `REASONS`, and the docs. The four new witnesses (b2 86, b2 989,
b1 19, b1 3020) match the rule, and a synthetic test covers that rule.

Can each control fail?

- **a (index identity).** Yes. It compares all 500 captured refits with the screen's per-fit
  JSON on both seed and `index_sha256`, plus the flagged rows. The mutation test covers this.
  I checked the checkpoint branch: it holds 4,200 per-fit files, each with 500 rows that carry
  both fields, and the glob resolves them. One caveat: the wrapper hashes a *recomputed* index
  (`engine._replicate_index(data, sequence)`), and so did the screen. The control therefore
  proves the two runs used the same seed sequences, not that `_replicate` received that index.
  Today `_drawn_replicate` calls exactly that function, so this is not a defect. Wrapping
  `engine._replicate`, which receives the index actually used, would make it a true capture.
  This is optional.
- **b (dispositions).** Yes. A stop fires on the old-refusal message, on more than 5 refusals,
  and when the capture's count of refusals differs from the fit's own `failed_refits`. Memory
  refusals route to `--alone`. The flagged and pre-existing refusals are reported. The engine's
  reason format (`Type: first sentence`) matches the `MEMORY_REFUSAL` prefix and `OLD_REFUSAL`,
  and the narrowed message ("The initial survival of N units…") does not contain the old prefix.
- **c (point fit).** Yes. The reference is the committed rows, or #986's rows for 2894 and 543,
  and the control has a mutation test. Estimands are unique per fit, so the merge on `estimand`
  is sound.
- **d and drift gate.** Yes. Misses are captured at fit time (the run stops) and again at merge.
  `check_entry` compares the recorded misses with a recompute. At merge time that compares a value
  with itself, but it means something in `analyse` and `record`, which read the leg from disk,
  and the stop never depends on it alone. The test covers "recorded misses hide a drift".
  The four new witnesses can compare no counts, because the committed rows hold no
  `failed_refits` or `jump_bounded_refits`. Only the two #986 witnesses carry the plan's
  "exact counts". Say so in the brief.
- **Readings fallback.** This one cannot check what Step 0 says. See finding 3.

## 2. The replace path

`splice_primary` is correct. A withheld key takes its path only when it is exactly one failure
with no rows. A kept key takes its path only when it has no failure, exactly `key_rows` rows
(12 or 18, tied to `len(ROWS)` by a test) and a refit with that many rows. Anything else refuses,
and tests cover both paths and all five refusal shapes. `_rebuild_primary` checks each key's path
against its screen tag.

The targeting readings do not double count. Kept fits are excluded from `full`, so
`merge_readings` adds no `fits` for them. `correct_readings` runs first, on the 3,198-fit
baseline:

- `mean += lost / fits` is right, since the reading is the mean of `jump_bounded_refits` over
  `drop_duplicates(scenario, replicate)`;
- `fits_with += (before == 0) & (new > 0)` is right, because `lost >= 0`;
- `mean_seconds` and the point readings are carried.

`baseline_key_rows` comes out at 384 and 324 as declared.

**Gap.** `_primary`, the analyse path, has no tag check. On main the bootstrap composites already
hold b1 2894 (12 rows) and b2 543 (18 rows); I confirmed this from the parquet. If `analyse` runs
before the baseline restore, which is the order the module docstring gives, those two keys take
the **kept** path. The committed record's `analysis` then labels them `kept`, and its verdict and
coverage deltas are measured against the composite, not the baseline (finding 1).

## 3. Per-section producers

The format is read consistently:

- `write_record` sets `producers.bootstrap` from `run.json`, with clean set to True, which
  `run_key` enforces;
- `install` copies `record["producers"]`;
- `validate_composite_manifest` requires exactly `SECTIONS` and a clean or noted producer for each;
- the mutations (silent per section, missing section) now set clean to False and drop the note,
  as the re-review asked.

Not checked: the manifest's `producers` against the record's. Only the record's digest is checked.
This is optional.

## 4. `rebuilt_departure`

- **Cause.** The stated cause is plausible, and I reproduced it. On this machine,
  `scipy.stats.beta.ppf` alone rebuilds the *baseline's* (249ed4ce) Clopper-Pearson coverage bounds
  with 3 cells off in b1 and 2 in b2, by at most 1.17e-16 and 1.22e-16 relative (one ulp). It
  rebuilds the composite's bounds exactly, since the first install wrote those on a matching
  platform. #995's `beta_quantile` keeps SciPy's value wherever the cdf agrees, so no commit moves
  these cells. This looks like platform libm dispatch, not code.
- **Tolerance.** Relative 1e-12 with an absolute 1e-15 floor is acceptable. It sits about four
  orders of magnitude above the observed gap and three below `REPLAY_TOLERANCE`. Every
  verdict, flag, name and integer stays exact, because non-float text, an integer-looking cell, a
  NaN against a number, a shape change or a dtype change all fail. The tests show that 1e-16 agrees
  and that 1e-9, a name, an integer, NaN and 1e-14 at zero each fail.
- **Exactness elsewhere.** Every artifact that is not rebuilt is still exact. The check is now
  stricter than before: baseline-form artifacts, which used to be skipped, are hash-checked against
  the manifest.
- **Scope.** The tolerance is wider than its cause. It applies to every rebuilt artifact
  (`replicates.parquet`, `summary.csv`, `targeting-readings.csv`, the variance study's tables),
  while the cause reaches only the Clopper-Pearson tables (`performance-tests.csv`,
  `failure-accounting.csv`). Keep the other tables byte-exact (finding 2).
- **Gaming.** None: the install still writes the fresh bytes.

## 5. The runner path

- **Resume and refusals.** `run_key` refuses a dirty tree, any of the five thread variables not
  set to 1, and a HEAD without 5947e94d4d. I verified that 5947e94d4d is #996 and is an ancestor
  of both origin/main and the branch head. A resume refuses a different key (HEAD, required
  commit, versions, threads) and a directory that holds files but no `run.json`. A drift miss
  refuses every later run.
- **Writes and peak RSS.** The refits JSON and the CSV each go through a `.part` file and an
  atomic replace, and a fit counts as done only when both exist. A failed fit writes a 1-byte
  CSV, which merge reads as empty. `max_tasks_per_child=1` makes each fit's peak RSS its own.
- **Order.** The witnesses are submitted first, but at `--jobs 14` they run alongside the first
  8 keys rather than before them. This is correct, because merge refuses on any miss, but a miss
  wastes those 8 fits.
- **Commands.** They are not yet runnable without design calls (finding 5).

## 6. Docs

The agreed wording is present in `REASONS` and in all three pages, and nothing claims that the
inherited fits match main. Two problems remain:

- `REASONS` says the jump-bounded readings are carried "where that cannot be shown", and the pages
  say "its jump-bound counts are corrected" without condition. Both overstate what is checked
  (finding 3).
- Numbers the run can move are stated before the run:
  - "All 12 gated rows pass on 3,199 fits";
  - B1 coverage 0.942–0.952 and SE ratio 0.975–1.006, and the largest bias;
  - B2 coverage 0.927–0.960 and SE ratio 0.965–1.044, and the largest bias;
  - "replicate 2,894 loses no refit of 500".

There are also three prose lines over 100 characters in the two method-evidence pages.

## 7. Shared-test edits

Only the module's own test file, `tests/unit/test_underflow_rerun.py`, changed, and
`test_method_evidence.py` is untouched. The `_silent_producer` change is required (it is
re-review fix 3) and makes the control stronger. `_missing_section` adds a control, and the new
tests are all synthetic or read committed inputs. No assertion was loosened. The only relaxed
control is the install-check, covered in section 4.

## Verdict

READY WITH FIXES:

1. Give `_primary` the tag check that `_rebuild_primary` has. Run `analyse` and `record` after
   `git checkout BASELINE -- <records>`, so that 2894 and 543 take the withheld path and the
   recorded deltas are measured against the baseline. Fix the module docstring's order to match.
2. Limit `rebuilt_departure`'s tolerance to `performance-tests.csv` and `failure-accounting.csv`,
   and keep every other rebuilt artifact byte-exact. Have the runner paste the gaps that
   `install-check` prints into the PR.
3. The readings fallback cannot check Step 0's condition, because no committed artifact holds a
   kept fit's old per-refit `bounded` or its old count. What it actually checks is that no implied
   count is negative and that 2894 and 543 agree with #986. Say exactly that in `REASONS`, the
   docstring and both pages, and make the pages' "corrected" depend on the record's
   `bootstrap_readings.mode`. Alternatively, carry the two columns.
4. List every run-dependent number in the three pages for a post-install refresh, and rewrap the
   long lines.
5. Write the exact runner sequence into the brief or the docstring:
   - `export` the five thread variables;
   - a full-history clone, since #986's record is read with `git show 9c7be6ae`;
   - `git worktree add <ckpt> origin/claude/x131-bootstrap-screen-ckpt`, passed as
     `--screen-fits`;
   - `fit-bootstrap`, and `--alone` on a memory refusal;
   - `merge-bootstrap`;
   - the baseline restore, naming the six record directories;
   - `analyse`, then `record` and commit;
   - `install-plan` and commit the plan only;
   - `install-check --write`;
   - `install --jobs`, then commit.

   `_clean_head` allows only the record directories to be dirty, so the record and the plan must
   be committed before `install`.

## Re-review

2026-12-04. I reviewed `claude/x131-bootstrap-rerun` from 2e42ef1324 to 5261ced6dd (6e4c3ee061,
2e42ef1324, 7e5ffc5380, 42f4cb5187, 47b90c0b9a, 5261ced6dd), and diffed it against 5463ece441.

### Tests

- `tests/unit/test_underflow_rerun.py`: 34 passed.
- `tests/unit/test_method_evidence.py -k composite`: 276 passed, 7 skipped.

The 15 failures before the install are all gone.

### 1. Fixes 1 to 5

1. **Resolved.** `check_tags` is factored out and called from `_primary` and `_rebuild_primary`.
   `test_a_bootstrap_key_must_take_the_path_of_its_tag` tests it. In the record, b1 2894 and b2 543
   read `path: withheld`, and every verdict change and failure count is measured against the
   baseline.
2. **Resolved.** `ROUNDING_TABLES` limits the tolerance to `performance-tests.csv` and
   `failure-accounting.csv`. Any other rebuilt artifact must match byte for byte. A new test
   adds one ulp to `summary.csv`, `targeting-readings.csv` and `replicates.parquet`, and each
   fails. The PR body carries the printed gaps.
3. **Resolved.** `readings_mode`, `correct_readings`, `REASONS` and both pages now say what is
   checked: no negative implied count, and 2894 and 543 against #986. They also say the
   assumption itself cannot be shown. The pages name the mode the record holds (`corrected`).
4. **Resolved.** I checked the docs numbers against the installed artifacts in section 4 below.
5. **Resolved.** The docstring gives the full sequence:
   - the five thread exports and `PYTHONPATH`;
   - a full-history clone and the checkpoint worktree;
   - `fit-bootstrap`, plus `--alone`;
   - `merge-bootstrap`;
   - the restore of the six named directories at 249ed4ce;
   - `analyse`, then `record`, then a path-only commit;
   - `install-plan`, then a path-only commit;
   - `install-check`, then `install`, then a commit.

   A path-only `git commit <path>` leaves the restored records out of the commit, which is what
   `_clean_head` needs. One small gap: `git worktree add CKPT origin/…` assumes the checkpoint
   branch has already been fetched.

### 2. The gate fix

The fix is correct. The old loop variable `section` overwrote `section = manifest["composite"]`,
so the later lookups `section["analysis"]` and `section["carried_rows_sha256"]` indexed a string.
I ran the old function on the installed B1 manifest. It raised `TypeError` on the clean manifest
and again on the `_receipt` mutation, while the fixed function passes. Existing tests cover it:
the six positive gate tests, and `_receipt`, which expects `ValueError`. No mutation exercises the
analysis-producer check (`analysis.cleverly_worktree_clean` set to False). Adding one is optional.

**Truth in `WITNESS_CLOSE`.** This is acceptable. The truth is a recomputed integral, it still
needs to match within 1e-9, `POINT_COLUMNS` already read it within tolerance, and Eric approved it.

### 3. Install consistency

The install is consistent.

- **Four other studies.** Their diffs touch only `manifest.json`: the analysis commit,
  `operation_plan`, and `producers` in place of `producer`.
- **B1.** It changes `replicates.parquet`, `summary.csv`, `performance-tests.csv`,
  `failure-accounting.csv`, `targeting-readings.csv` and `manifest.json`.
- **B2.** It changes the same files apart from `failure-accounting.csv`, whose bytes did not move
  against the composite.
- **Record.** Every replacement and witness has `failed_refits` 0, and no refit was refused. All
  120 flagged refits fitted, with `bounded` set. The readings mode is `corrected`, with no
  misses.
- **Targeting readings.** The changes match an exact correction. B1 moves by 51 kept flagged
  refits over 3,199 fits, from 573 to 576 fits with a bounded refit. B2 moves by 28 over 999,
  and stays at 339. `mean_seconds` moves only through the withheld fit's new seconds, which is
  expected.
- **Verdicts.** No `passed`, `coverage_valid`, `se_calibrated`, `bias_equivalent` or
  `over_covered` flag moved, against either the composite or the baseline.

### 4. Docs numbers

Every number matches the installed artifacts:

- B1: coverage 0.9415 to 0.9522, SE ratio 0.9750 to 1.0061, largest bias 0.0278 SD at control
  cause 1, t = 2.32;
- B2: coverage 0.9269 to 0.9600, SE ratio 0.9650 to 1.0439, largest bias 0.0741 SD at control
  cause 1, t = 0.46;
- jump bound: 576 and 0.75 (B1), 339 and 1.68 (B2);
- "no refit of the 52 failed" and "no verdict moved".

`document.fill` on both records reports no change, so the generated tables are current. The prose
is rewrapped.

### 5. PR body

The PR body is accurate. I checked:

- the key counts (51 + 28 kept flagged refits, plus 34 + 7 withheld, which makes 120);
- the moves against #986 (SE 1.6e-4 and 1.2e-4; BCa 2.9e-3 and 1.1e-3);
- the verdict table and the deltas against the baseline (3.0e-4 and 7.3e-5; 3.7e-4 and 2.2e-3);
- the targeting table;
- the side effects and the shared-test statement.

Two nits:

- The install-check bullet under Evidence lists "a dtype change" as a tested failure. That test
  was removed along with the row-file cell test. The cases tested now are 1e-9, a name, an
  integer, NaN, 1e-14 at zero and a dropped column, plus one ulp outside the two tables.
- The bias moves "1e-17" and "6e-17" read 3.5e-18 and 1.4e-17 as a change in the largest
  |bias|. That is fine if they mean the per-cell move.

The fast suite (`pytest -q -n auto --dist loadgroup`) is still unchecked. It is the default
handoff gate.

### Re-review verdict

READY WITH FIXES:

1. In the PR body's Evidence section, replace "a dtype change" with the cases actually tested.
2. Run the fast suite before handoff and tick its box, or state in the body why it was not run.
