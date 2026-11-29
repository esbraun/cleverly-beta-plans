# Fix-7 design review, Parts A and D (pre-queue)

Plan rev 5 (`rows/Fix-7/plan.md`), section 5's declared readings. Code: Part A worktree
`claude/fix7-a @ ca65d6d`, Part D worktree `claude/fix7-d @ cfcd13a`, both off main `305c37c`.
Scope: the re-declared cells only. Accepted plan-review decisions (complete reruns; the A power cell
at n = 10,000 with its own seed suffix and the same label; D sanity phases at 1,000 with the
SE-ratio reading table) are not re-raised.

Every probe ran with `PYTHONPATH=<worktree>/src:<worktree>` so that `cleverly` came from the
worktree. The scripts are in `/tmp/claude-0/dr-ad/` (`a1.py`, `a2.py`, `a3.py`, `d1.py`, `d2.py`,
`d3.py`). No study was run.

## Verdicts

| part | verdict | blockers | should-fix | nits |
| --- | --- | ---: | ---: | ---: |
| A `stochastic-categorical-ltmle` | **queue after fixes** (text and brief only; no cell, size or seed changes) | 0 | 4 | 3 |
| D four refuter studies | **queue after fixes** (text and a code reader; no cell or size changes) | 0 | 2 | 4 |

## Gated re-declared cells

| part | cell | R x n | pass probability | control power | notes |
| --- | --- | --- | --- | --- | --- |
| A | `power/mix__alternative` | 800 x 10,000 | 1 - 1.3e-8 (it needs 670 or more of 800 rejections); with all 8 replicates the failure bound allows lost and counted as misses, still above 0.99999 | the cell *is* the type-I cell's power control; exact power 0.9004 | power on the committed run's own spread (empirical SD 2.5% above the bound, SE ratio 0.97): 0.897. Sensitivity: SD +5% gives 0.997, SD +8% gives 0.88 |
| D | `refuter-calibration-longitudinal` `end_of_study/ate` | 1,000 x 1,000 | 0.9997 unconditional; 1.00 given its prefix at SE ratio 1 (200 simulations, all three legs); 0.925 at a true ratio of 0.95 | n/a | prefix: ratio 0.927, coverage 0.915 |
| D | `refuter-calibration-longitudinal` `survival/ate` | 1,000 x 1,000 | 0.9997; 1.00 given its prefix; 0.95 at a ratio of 0.95 | n/a | |
| D | `refuter-calibration-point` `binomial/ate`, `gaussian/ate` | 1,000 x 2,000 | 0.9997 each; 1.00 given their prefixes; 0.995 and 0.98 at a ratio of 0.95 | n/a | |
| D | `refuter-calibration-band` `point/ate` | 1,000 x 2,000 | 0.9997; 1.00 given its prefix; 0.99 at a ratio of 0.95 | n/a | |
| D | `refuter-sampled` `gaussian/ate` | 1,000 x 2,000 | 0.9997; 1.00 given its prefix at a true ratio of 1.0 or 1.015 | n/a | prefix ratio 1.197 (1.066 to 1.373) |
| D | six-row family | | 0.9985 at coverage 0.95, 0.873 at 0.94 (unconditional); 0.30 per row and below 0.05 for the family at R = 200 | | matches the plan and `test_refuter_sanity_sizing.py` |

Smallest cell: A, 800 replicates at n = 10,000. D, 1,000 replicates at n = 1,000 (longitudinal).

## Part A: what was checked

- **Exact power, recomputed on its own.** The contrast is `TRUTH[MIX]` = -0.048828125 and
  `EFFICIENCY_SD["mix"]` = 1.5053. The two-sided 5% Wald power is 0.5365 at 4,000, 0.8267 at
  8,000, 0.8681 at 9,000 and 0.9004 at 10,000. The 99% Clopper-Pearson rule at R = 800 needs at
  least 670 rejections. The pass probability is 1.9e-72 at 4,000, 0.225 at 8,000, 0.994 at
  9,000 and 0.99999999 at 10,000. This agrees with the plan and with the design test.
  `replicate_row` sets `rejected` from cleverly's reported p-value against 0, which is the test
  that `design_power` models.
- **The law and the truth binding.** The fit set is
  `("power", "alternative", "both_correct", POWER_N, NULL_REPLICATES, "policy")`. It draws
  `law.sample(law.PROBS, n, seed)`, and its rows are `mix__alternative`: role positive, truth
  `TRUTH[MIX]`, estimand `ate_regimen[mix vs low]`. `_cells_of` names it `power/mix__alternative`,
  so the published name holds. I ran 4 fits on the new stream (about 0.29 s each at n = 10,000):
  each gave `cell = mix__alternative` and `n = 10000` with the right truth, and all 4 rejected.
  `_probe_one` on 2 more fits found no failure.
- **The fresh seed stream.** The 800 new seeds share nothing with the old stream's 800, nothing
  with any other fit set's seeds, and repeat none among themselves. `SEED_SUFFIX` changes only
  `("power", "alternative")`. The type-I seeds and the joint band's seeds
  (`_seed(JOINT, BAND_LABEL, ...)`) are unchanged.
  `test_property_families_do_not_reuse_a_law_and_seed` passes.
- **Nothing else moves.** `POWER_N` is read in two places only: the power fit set and its
  `declared_cells` entry. The band cell uses `PRIMARY_N` and `BAND_REPLICATES`. The type-I cell
  keeps `NULL_N`. `longitudinal_sdr_properties` imports only `MIX` and `EFFICIENCY_SD` from this
  module. `canonical_longitudinal_sdr` and `band_t_reference` only list it in their module-hash
  lists, which are recorded and not gated. Replicate 0 of every unchanged fit set (19 rows: base
  rows plus the paired controls) refits at the worktree with exactly the committed estimate, SE,
  `covered` and `rejected` (largest difference 1e-16). So a complete rerun should reproduce every
  other cell.
- **Fast tests now.** Run at the worktree: `test_stochastic_categorical_ltmle_design.py` (18
  tests) and the `stochastic-categorical` / `band_rerun` / `regenerated` selections of
  `test_method_evidence.py`, `test_study_provenance.py`, `test_band_rerun.py` and
  `test_support_rows.py` (239 tests). All pass. The declaration commit breaks nothing before the
  run.
- **Fast tests that fail after the run and before the registration edits (expected):**
  `red_cells` findings (`F1-power-design` "has an owner but is not red"); `band_rerun` plan and
  regenerated checks (the composite manifest is replaced, so the slug must join
  `band_rerun.REGENERATED`); `TestTheQuotedMeasurements` and `TestTheMethodEvidenceGrid` for the
  study (the page's power numbers); the generated `red-cells.md` page check; and the
  `support_dispositions` and `_support_rows` entries that name `F1-power-design`.

## Part A findings

### A1. Should-fix: decide the publication policy before the run (changes the declaration text)

The study is `publication_policy="reporting"` (`canonical_stochastic_categorical_ltmle.py:176`)
only because of `F1-power-design`. That owner holds its only red row (`red_cells.py:819-821`).
`TestArtifacts` asserts `configuration["publication_policy"] == study.publication_policy`
against the manifest (`test_method_evidence.py:569`). So if the registration PR returns the study
to its original `gated` policy (docstring `:32`), the manifest no longer matches and the study
needs another run. The plan does not say which policy holds after the owner closes.

Smallest fix: state in the plan and in the module docstring that the study stays `reporting` for
this run, and that it is then listed under "reporting without red" (`red_cells.py:1604`). A return
to `gated` waits for a later regeneration. If `gated` is wanted instead, set it in the declaration
commit. Under `gated`, a chance red stops the driver after it writes, so the brief must say that.

### A2. Should-fix: the runner must write to a scratch `--output` (brief, not declaration)

Part A runs the plain driver (`tests/canonical/stochastic_categorical_ltmle/regenerate.py` calls
`regenerate.main`, not `declared_run.run`, because it needs `--skip-reference`). Its default
`--output` is the study directory. `declared_run.py:3-6` says a run into that directory records
`cleverly_worktree_clean: false`. After the run the slug must join `band_rerun.REGENERATED`, and
`regenerated_findings` (`band_rerun.py:1346-1349`) refuses a manifest that does not record a clean
tree unless the study is also in `PLAIN_FORM`. That entry needs a refit witness and a
provenance-revisions record, which is a second round of work for nothing.

Smallest fix: the brief says `python -m tests.canonical.stochastic_categorical_ltmle.regenerate
--skip-reference --output <empty scratch dir outside the repo> --jobs N`, from a clean pushed
checkout with the thread variables at 1, and then a copy of the written files into
`tests/canonical/stochastic_categorical_ltmle/`. `--skip-reference` reads the committed reference
rows from the study directory (`regenerate.py:1733-1735`), not from `--output`, so the scratch
output works with it. Then add `REGENERATED["stochastic-categorical-ltmle"] = (<run commit>,
"Fix-7 part A: ...")` in the registration PR.

### A3. Should-fix: the failure-probe claim has no record (no declaration change)

`test_stochastic_categorical_ltmle_design.py:52-53` says the new power streams 0 to 199 "was probed
again ... and also found none". Neither the plans repo nor the worktree holds a log or count for
that probe. The earlier `_f1_failure200b.log` it cites as precedent is not found on disk either. I
checked 6 fits only.

Smallest fix: commit the probe's output, `failure_probe` restricted to `power/alternative`, streams
0 to 199 (about 1 minute on one core at 0.29 s per fit), as `rows/Fix-7/a-failure-probe.txt`, and
cite it in the comment and the brief.

### A4. Should-fix: the study docstring still declares the old route (changes the declaration text)

The plan's code table lists `canonical_stochastic_categorical_ltmle.py` (docstring `:43-49`), but
the A diff does not touch that file. The "Re-registration" paragraph still says "the run repeats
with no other change". Fix-7 changes n and the seeds of one cell. Smallest fix: rewrite the
paragraph in the declaration commit. Say that `POWER_N = 10,000` is declared on a fresh stream from
the exact power 0.9004, that the label and cell name are unchanged, that a red cell is diagnosed
against 0.900 (section 5), and how A1 is settled. The module hash is not gated, so this is free.

### A5. Nit: the type-I "not inert" witness cites a number the rerun overwrites

The `POWER_N` comment and plan line 72 cite "the same Wald test rejects at 0.56 (0.5575) at
n = 4,000 in the committed run". After the rerun no power cell at 4,000 remains in the
artifacts. Cite it as the reading of the run at `cef2aa6`/`6016304` (the manifest baseline), or
cite the new cell's power at 10,000 as the witness.

### A6. Nit: the module hashes of two other studies move

`longitudinal-sdr` and `band-t-reference` list `stochastic_categorical_ltmle_properties.py` among
their module hashes. Their recorded hashes now describe old bytes. This is not gated
(`CLAUDE.md`), and the edit is result-neutral for them, but say so in the PR body.

### A7. Nit: the reviewer worktrees are dirty

Both worktrees hold an untracked symlink, `.venv -> /home/user/cleverly-tmle/.venv`. The
`.gitignore` pattern `.venv/` does not match a symlink. A runner checkout set up the same way
fails `refusals(False)` (a clean tree) and records an unclean manifest. The brief should say to
use no symlinked `.venv` in the run checkout.

## Part D: what was checked

- **Pass probability at 1,000, recomputed.** Per row: bias leg 0.9999999 and coverage leg 0.99974
  at a coverage of 0.95 (0.9777 at 0.94). Six-row family: 0.9985 (0.873 at 0.94). At 200 the row
  passes with 0.30 and the coverage leg with 0.455. The prefix-conditional simulations
  (`d2.py`) put the 200 committed rows together with 800 simulated draws and apply the
  repository's own `performance._cell`. That covers all three legs, the SE screen included, with
  2,000 bootstrap draws instead of 10,000 for speed. Every row passes in all 200 simulations at a
  true SE ratio of 1, and the sampled row also at 1.015.
- **The SE-ratio reading table can be run from what the run publishes.** Each row's 99% SE-ratio
  interval is `se_ratio_ci_lower` / `se_ratio_ci_upper` in `performance-tests.csv`: a
  percentile bootstrap over 10,000 resamples with seed
  `stream_seed(record, "performance", implementation, scenario, estimand)`
  (`performance.py:150-168`, `:197`, `:226-227`), with `se_ratio` beside it. `summary.csv`
  carries only the point ratio.
- **The I2-F comparison can be computed from the committed `trials.csv`.** It holds 1,000
  `cell == "I2-F"` rows out of 8,100. `se_ratio_interval(full_estimate, full_std_error,
  record=refuter_sampled.STUDY, seed=stream_seed(STUDY, "fix7", "i2f-se-ratio"))`, with seed
  2803228674, gives 1.01517 (0.95787 to 1.08172), which matches plan review 5. The comparison is
  like for like: `full_std_error` is `plugin_std_error`, which is the same body as `std_error`
  (`influence.py:1925-1945`). The primary row and I2-F fit the same `point.CELLS["T1"]` estimator
  on the same `point.draw_law("gaussian", 2000, ·)` law, on disjoint seed streams.
- **No property cell moves.** `regenerate` calls `generate_property_rows(n_jobs=...)` and
  `generate_property_artifacts(n_jobs=...)` with no replicate count (`regenerate.py:2132-2134`).
  The trial counts are each module's own `SIZE_TRIALS`. That count is also 200 in three of the
  four studies, a coincidence that matters only because no count is passed through. Trial seeds
  are `stream_seed(STUDY, ...)`, and `stream_seed` reads only the record's seed or resampling
  seed. `replicate_seed` reads `(seed, scenario index, replicate)`, so the 200 registered draws
  are the first 200 of the 1,000. Replicate 0 of all six primary scenarios refits at the worktree
  to the committed estimate within 2e-13 with the same `covered` value. Primary fits take about
  0.1 s each, so the 4,800 new fits add minutes to the run.
- **The declared-run path takes the new count with no flag.** Each `regenerate.py` calls
  `declared_run.run`. With no `--replicates` it is a declared run (`declared_run.py:217-219`),
  and `regenerate._arguments` defaults `--replicates` to `study.PRIMARY_REPLICATES` = 1,000
  (`regenerate.py:990`). A smoke must pass a count other than 1,000 and an `--output` outside the
  repo (`:221-227`), and it skips the property phase.
- **Fast tests now.** The refuter design and registry tests, `test_regenerated_study_routes.py`,
  `test_declared_run.py`, `test_refute_sampled.py` and `test_refuter_sanity_sizing.py`: 620
  passed and 29 skipped. The `refuter` selection of `test_method_evidence.py` and
  `test_study_provenance.py`: **15 fail, as expected, until the artifacts are regenerated.**
  - `TestArtifacts::test_the_manifest_hashes_every_published_result` x4 (manifest
    `configuration["replicates"] == study.replicates`)
  - `TestArtifacts::test_the_replication_file_satisfies_the_shared_contract` x4
  - `TestTheQuotedMeasurements::test_every_quoted_value_is_the_one_the_generator_writes` x4
  - `TestTheMethodEvidenceGrid::test_the_headline_results_are_the_committed_ones` x3 (band,
    point, sampled)

  After the run, `red_cells` findings report the six `X82-short-study-sanity` keys as "has an
  owner but is not red" until the owner is removed. The policies stay `reporting`, so no manifest
  policy mismatch arises.

## Part D findings

### D1. Should-fix: the SE-ratio reading is read by eye (no cell change; adds a code reader)

The reading table decides whether `X82-short-study-sanity` closes, but no code applies it. It
lives only in the docstring of `test_refuter_sanity_sizing.py` and in the plan. `guide/studies.md`
"Design rules" says that declared gates are read by code, not by eye.

Smallest fix: before the run, add a pure function, `se_ratio_reading(lower, upper, evidence=None)`
returning one of `anti-conservative`, `consistent`, `disjoint`, `conservative`,
`conservative-beyond-band`, `calibrated` and `under-resolved`, with the table's bounds (1, 0.93,
1.07). Add a test that feeds it one interval per table row, plus the I2-F interval computed in
code from `trials.csv` with the declared seed. The registration PR then applies it to the six
`performance-tests.csv` rows and publishes the six readings. Writing it before the run keeps it a
pre-declared reading.

### D2. Should-fix: the in-repo declaration states the evidence row narrower than the plan (changes the declaration text)

The docstring bullets of `test_refuter_sanity_sizing.py` say "entirely above 1, on a row with
independent evidence: consistent when it overlaps ...". Plan rev 5 (table, and review 4 finding 2)
says "any interval, on a row with independent evidence (this row comes first)". The docstring's
own closing paragraph then says "above 1 or not". So a sampled-row interval that contains 1 or
lies below it has no row in the bullets. Smallest fix: reword the bullet to "any interval, on a row
with independent evidence (read first)", and qualify the other bullets "no independent evidence",
as in the plan.

### D3. Nit: the diagnosis method is named for one suspect only (carried over from plan review 5)

Only the below-1 bullet names "paired fresh-seed arms". Name it once for all three suspect
outcomes: below 1, disjoint from I2-F, and wholly above 1.07.

### D4. Nit: the "800" check is monotone and proves nothing

`test_the_declared_size_is_the_primaries_floor` asserts
`family_pass_probability(800, 0.94) < family_pass_probability(1000, 0.94)`, which holds for any
pair of sizes. `DECLARED >= 1_000` is the real rule check. Drop the first assertion or replace it
with the guide rule's number.

### D5. Nit: the family probability leaves out the SE screen

`row_pass_probability` multiplies only the bias and coverage legs. The docstring's claim that the
SE leg is "near 1" holds for a calibrated row, as the simulations confirm. For the sampled row the
screen binds only if its true ratio is well above I2-F's (about 1.12 or more). That case is a
defect suspect under D1/D2 anyway. Say this in one sentence.

### D6. Nit: name the `trials.csv` the I2-F interval is read from

The rerun rewrites `trials.csv`. The replays suggest it comes back the same, but the plan should
say the interval is read from `305c37c`'s file (as plan review 5 did) or from the regenerated
one, filtered `cell == "I2-F"`.
