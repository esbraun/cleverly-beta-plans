# X130 Part B: supplement design review and B3 re-check (review B4)

This reviews the declared supplement that remediates review B3's B1, and re-checks S1 to S4
and the nits. Branch: cleverly-tmle `claude/project-thread-vt4nh2-b` at `a91d4f5ab`. The commits
reviewed are:

- `0d8a1d480`: the supplement driver, its design module and the design tests;
- `62279f60a`: the ladder direction text;
- `fcf544ead`: N3 and N6;
- `a91d4f5ab`: the docs changes for S1 to S4, N1, N2 and N4.

The draft brief is `rows/X130/runner-brief-B-supplement.md`. It is uncommitted, and this review
leaves it unedited.

## Verdict

**Ready to run, after three edits to the brief** (S1 below). No finding blocks the run. Nothing
in the code needs to change before the run.

Counts: **0 blocking, 3 should-fix, 4 nits.** Two further items must happen after the run and
before the PR (section "After the run").

### What was run

- **Supplement smoke.** Command:
  `python -m tests.canonical.learner_assessment_dose.supplement --smoke --output <scratch> --jobs 1`,
  with all five thread variables set to 1, at `a91d4f5ab`.
  - It exited 0, in 16.6 s of wall time.
  - It replayed 10 committed keys (two per pipeline) with 0 misses and 0 lost keys, and fitted
    two n = 4,000 keys.
  - Seconds per key: Q-ok 1.03, Q-drop 0.97, Q-ratio-ok 0.78, Q-ratio-mis 0.68, Q-ratio-int
    0.73, n = 4,000 3.99.
  - My environment does not match the declared run's: numpy 2.5.3 and pandas 3.0.5 here,
    against 2.5.5 and 3.1.2 in the run, and the tree holds the origin/main merge's library
    changes. The replay still held to 1e-9. That suggests the replay is robust to floating
    library versions.
- **Checkpoint path.** I called `fit_key` on two replay keys and one n = 4,000 key, and
  round-tripped each outcome through `json.dumps` and `json.loads`. Serialization works, and the
  round-tripped rows replay with 0 misses. The smoke does not exercise this path
  (`checkpoints=None`), so I checked it separately.
- **Targeted tests.**
  - `test_learner_assessment_dose_design.py`, `test_study_provenance.py`, `test_test_tiers.py`,
    `test_docs_map.py` and `test_learner_assessment.py::test_a_rung_s_interval_off_1_names_its_direction`:
    287 passed.
  - `test_method_evidence.py -k "learner_assessment_dose or learner-assessment-dose or stream_seeded"`:
    59 passed, 15 skipped.
  - The tmle tree is clean afterwards.

## The checks asked for

### The replay reproduces the committed rows

The replay is correct. Each replayed key is the declared run's property key `(family, pipeline,
index, committed count, "declared")`. It goes through the study's own `properties._draw` and
`_fit_key`, so the draw, the seeds and the row builder are exactly the declared run's. The design
test asserts that the 1,000 keys equal the declared coverage and balance keys, seed by seed.

`replay_misses` compares as follows:

- **Exact fields:** property, cell, role, replicate, n, requested_replicates, failed_replicates,
  covered and rejected. A string compare falls back to a numeric compare, so `1` and `True`
  match.
- **Numeric fields:** truth, estimate and std_error, within
  `abs(new - committed) <= 1e-9 * max(1, abs(committed))`. A NaN matches only a NaN.
- **Cells:** the set of cells must be identical.

The design test applies three deliberate mutations, and each is caught: a flipped flag, an
estimate moved by 1e-6, and a lost cell. A change of 1e-12 relative is accepted.

A miss or a lost key publishes nothing. `declared()` writes `replay-miss.json` or
`failures.json` and raises `SystemExit` before the copy into `supplement/`. A checkpointed key is
replayed again on resume, because `evaluate` runs over every outcome, so a checkpoint cannot slip
past the replay.

### The dropped readings come from the same check objects, and no hashed module is touched

`recorded_checks` wraps `cells._learners` at run time, inside the worker that runs the key.
`_tool_checks` takes the one call made without `coverage_basis`, which is the call whose
`density` and `ratio_balance` objects produce the committed row's flag and statistic
(`density_sample` and `balance_sample`).

No study module changed between `5cddf2d82` and `a91d4f5ab`. The supplement's manifest hashes the
study modules beside its own two modules.

`warning_printed` reads the library's own warning sentence from `check.reading`. It is tested
against the threshold rule, and in the smoke it agrees with `tail_index < 2.5`.

### The n = 4,000 cell can measure the trend

It runs 200 data sets on stream `supplement`. The design test asserts that all 400 sample and
tool seeds are distinct, and disjoint from every declared, smoke and supplement-smoke seed.

The baseline is the committed 32 of 200 at n = 1000. Review B3's probe read 34 of 34 at
n = 4000, and the smoke 2 of 2. With 200 data sets at each n, any change larger than about 0.1
is resolved.

### Every printed reading has something to measure

| reading | what it measures |
| --- | --- |
| tail-index warning on Q-ok's density-route ratio | the false-warning rate (probe: about 0.7) |
| tail-index warning on Q-drop | the false-warning rate (probe: about 0.1) |
| tail-index warning on the three classifier ratios | the false-warning rate on correct ratios (probe: 0, a legitimate measurement) |
| Q-drop's PIT histogram | that the histogram is flat when the density errs only along the omitted covariate (Thm. 1), which is why the histogram cannot see it |
| local tests, Bonferroni-adjusted, read at 0.05 | where the misfit sits. The summary counts them but they never flag |
| balance and tail readings at n = 4,000 | how they move with n, at no extra fit |

The PIT bins are shares, so "mean share" is the right label.

### N5 and N6's `_LADDER_PLAIN`

- **`_LADDER_PLAIN` (`refute.py:4988-4992`): fix before the PR, not before the run.** It prints
  Part A's "flagged in 43% to 50% of data sets in a pre-study measurement" on every fit,
  including dose fits. On the dose study's valid pipelines the 0.7 rung rejected 0.205, 0.115 and
  0.13. A number measured on another study, printed as if it applied here, breaks the
  measured-numbers rule in spirit.
  - The fix is a one-line text change. No study row reads the text, so nothing is regenerated
    and the supplement replay is untouched.
  - For example: "a sound standard error was rejected on 12% to 50% of data sets across the
    package's studies, depending on the law".
- **N5: fix in the post-run docs commit.** The generated measured column of the separation rows
  still prints the two-sided rate (`learner-assessment-dose.md:79`, `:81`, `:83`). The measured
  values table now carries every upward and downward count, so the gap is cosmetic. It is one
  `document.py` line, and the post-run docs commit edits that page anyway.

## Findings

### S1 (should-fix). Brief: three edits before handing it to the runner

1. **Add a runner smoke before the declared launch.**
   - Command: `.venv/bin/python -m tests.canonical.learner_assessment_dose.supplement --smoke --output /tmp/lads-smoke --jobs 1`,
     with its log outside the repository.
   - Rule: on any miss, stop and report.
   - Why: setup installs floating versions (`uv pip install -e ".[dev]"`), and `uv.lock` has
     changed since the run (`c1227e79...` against the manifest's `67f4c065...`). A version drift
     would surface as a replay miss after 6 minutes. That outcome is safe, but the smoke shows it
     in 20 s, before any branch is touched by checkpoints.
2. **Create the destination directory.** Under "When it finishes", step 1 copies into
   `~/lads-push/tests/canonical/learner_assessment_dose/supplement/`, which does not exist at
   the code commit. Add `mkdir -p` to that step, or the copy fails.
3. **Give a fallback for the keep-alive poll.** Some cloud sessions refuse a command that starts
   with a foreground `sleep N` (this review's session did). Add: "if the shell refuses the sleep,
   poll with the Monitor tool and an until-loop on `pgrep`, a few minutes at a time".

Everything else in the brief is mechanical and correct:

- the commit and the two branches;
- the guard's four refusals;
- `--output` and `--jobs` only;
- the scratch path, which depends on the commit only, so a resume on a new machine restores it;
- the checkpoint pushes from a second worktree, never the run tree;
- the resume steps;
- never refilling a lost key (an error is not checkpointed, so "do not rerun" is the needed
  rule);
- the record and the report.

The budget of about 0.44 CPU-h agrees with my smoke.

### S2 (should-fix, after the run). Register the record with a test, and quote it from the record

When `supplement/` lands, add a fast test that checks:

- `supplement/manifest.json`'s hashes match its files;
- its `baseline` hashes equal the committed `property-replicates.parquet` and `manifest.json`;
- `replay_misses == 0` and `replayed_rows` equals the committed row count of the two families.

The page should quote the readings through `claims.py` quantities read from
`supplement/summary.csv`, so the fast tier checks the numbers. Then replace the "not recorded"
and "no study has measured" text:

- `validation-methods.md:3806` and `:3830`;
- `learner-assessment-dose.md:167-169` and `:295`.

Add the n = 4,000 trend to the limitation that now says "The study measured one n".

### S3 (should-fix, after the run). The tail warning's wording (review B3 S5)

This is still open, as expected, because it waits for the measured rate. Quote the rate beside
the warning, together with Q-ok's coverage of 0.9725. Consider adding a clause, on the density
route, that the estimated ratio's tail follows the fitted bins. Keep `BALANCE_TAIL_INDEX = 2.5`.

### Nits

- **N1.** Nothing binds the readings to the rows they came from. `evaluate` could assert, for
  each replayed key, that the readings' `flagged` for `density` and `ratio_balance` equals the
  replayed row's `rejected`. This holds by construction today, and the assertion would keep it
  so.
- **N2.** `test_a_replay_miss_publishes_nothing` tests `evaluate`, not the copy in `declared()`,
  because the guard blocks a test of that path. The code is correct by reading.
  Optionally, move the copy decision into a small function and test it.
- **N3.** `_RHO_ABOVE` (`_learner_assessment.py`) gives `rho > 1` without the `1/m` caveat that
  `_RHO_BELOW` carries. Both directions need the variance to scale as `1/m`. Optionally, say
  "the direction of a standard error that is too short, when the variance scales as 1/m".
- **N4.** The checkpoints are committed to the run branch under `run-checkpoints/`. The
  registration should bring only the six record files onto the PR branch, as was done with
  `484603983`.

## Re-check of review B3

| B3 item | status |
| --- | --- |
| B1 | Remediated by design: the supplement, ready to run. |
| S1 | Fixed, at every location. The page says what Q-ok's hazard cannot represent, that the estimate still covered 0.9725, and that the density went unflagged on 0.84. "Grows with n" is gone, and the page says "the study measured one n" until the n = 4,000 cell lands. The conservative paragraph is narrowed to "a law the hazard learner represents". |
| S2 | Fixed. The guide gives the balance check's 17%, Q-ratio-ok's 5.5%, Q-drop's density-route ratio at 197 of 200, the valid pipeline's 41 of 200 (38 with `rho < 1`), and the per-check "every data set". |
| S3 | Fixed. `_RHO_ABOVE` and `_RHO_BELOW` print only when the rung's 95% interval excludes 1, which is equivalent to the two-sided 5% test. A test covers both directions and the straddling case. The docs explain the direction in three places. See N3. |
| S4 | Fixed. The valid-side rows read "read by Gk's rule; the verdict is Gk's, not one on this pipeline's ...". The role is unchanged. |
| S5 | Open until the run (S3 above). |
| Surprise 4 | Fixed. The pilot's 3 of 400 is dropped, and 11 of 200 is quoted. |
| N1, N2, N3, N4, N6 | Fixed. N3: every rung's split and its mean and SD of `log rho` are quantities on the page, and they match my recomputation. N6: `_draw` is bound to `sample_seed` for one key of each family and for the oracle sets. |
| N5 | Open: post-run docs commit. |
| N6 `_LADDER_PLAIN` | Open: fix before the PR (above). |
