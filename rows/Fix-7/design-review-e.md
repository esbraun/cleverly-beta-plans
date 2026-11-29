# Fix-7 design review, Part E (pre-queue)

Plan rev 6 (`rows/Fix-7/plan.md`), Part E and section 5. Code: cleverly-tmle `claude/fix7-e @ 0524575`
(the declaration commit, pushed, equal to its upstream), base main `305c37c`. Scope: the re-declared
sizes of `adaptive-iptw`, and the comparator and band-rerun bookkeeping. These plan decisions were
accepted and are not raised again: family-wise sizing of the bias family; the fallback rule with the
prefix-conditional clause for `R_CAL`; keeping `pending_reference`.

Probes are in `/tmp/claude-0/-home-user/2efc814e-764e-5dc6-b6d2-346c809f88ec/scratchpad/dre/`
(`cal.py`, `mc.py`, `bias.py`, `cond_bias.py`, `refit.py`). They ran with
`PYTHONPATH=<worktree>/src:<worktree>`. No study was run, and the tree was left clean at 0524575.

## Verdict

**Fix first.** Every fix is text or a test. No size, seed, law or margin moves.

| blockers | should-fix | nits |
| ---: | ---: | ---: |
| 1 | 4 | 4 |

The blocker is a false sentence in `PENDING_REASON`. The run records that string in its manifest,
and the fast suite requires the manifest to match the record, so fixing it after the run would mean
a second run or a hand-edited run artifact.

## What was checked

### Sizes against the plan and the rules

| constant | declared | plan | rule |
| --- | ---: | ---: | --- |
| `R_BIAS` | 1,200 | 1,200 | smallest multiple of 400 with the family at 0.95 or more, at `R_LADDER` 1,400 |
| `R_LADDER` | 1,400 | 1,400 | smallest multiple of 200 at `R_BIAS` 1,200 |
| `R_RAISED` | `{}` | `{}` | every scene's rows pass at `R_BIAS` (`test_no_bias_scene_needs_more_than_r_bias`) |
| `R_CAL` | 4,400 | 4,400 | first clause (at target) and the prefix-conditional second clause |
| `R_VL` | 1,200 | unchanged | the `vl1` rows read 1,200 in both the old and the new counts |
| `PRIMARY_REPLICATES` | 4,400 | `= R_CAL` | primaries at 1,000 or more |

`wt_known`, `cl_known` and `st_known` run 4,400 draws and fit their estimated-mechanism extras on
the first `R_BIAS` = 1,200 of them. `family_count` reads this correctly.

### Pass probabilities, recomputed

I wrote my own normal and Student formulas (`bias.py`, `cal.py`) and took only the design `b`
values and the member list from the test module.

**Bias family.** It has 80 members: 70 `bias`, 3 `root_n_points` and 7 targeted
`targeting_necessity` rows. With the 7 displacements and the slope added:

| `R_BIAS` / `R_LADDER` | 1,000 | 1,200 | 1,400 | 1,600 |
| --- | ---: | ---: | ---: | ---: |
| 800 | 0.801 | 0.852 | 0.875 | 0.886 (0.893 even at 3,000 or 6,000) |
| 1,000 | 0.861 | 0.916 | 0.941 | 0.952 |
| 1,200 | 0.880 | 0.936 | **0.9615** | 0.973 |

- At the old counts (400, 1,000, `p_rate` 600, `rm` 800) the family reads 0.2249, which agrees with
  the implementer.
- 800 never reaches 0.95 at any ladder, so under the multiple-of-400 rule 1,200 is forced.
- (1,000, 1,600) also clears 0.95, but 1,000 is not a multiple of 400. The plan's phrase "the
  smallest sizes" holds only under that step rule. That is accurate, but see nit N3.
- The weakest member at the declared counts is the n = 500 rung, at 0.981.
- Each of the 7 targeted necessity rows reads the same estimates as its `bias` row. Counting those
  verdicts once changes the family by less than 0.002 (0.9631 at 1,200 / 1,400), and the minimal
  sizes stay the same.

**Calibration family at target (first clause).**

| R | 2,000 | 3,200 | 3,600 | 4,000 | 4,400 |
| --- | ---: | ---: | ---: | ---: | ---: |
| P(all 31 pass) | 0.132 | 0.927 | 0.977 | 0.993 | **0.998** |

This agrees with the plan (0.977 at 3,600) and the implementer (0.998 at 4,400). The expected
number of reds at 4,400 is 0.002, which `EXPECTED_CHANCE_REDS["calibration"]` records as 0.00.
The bias family's expected count is 0.039, recorded as 0.04.

**Prefix-conditional clause (second clause).** Each cell's plug-in pass probability, given its
2,000-draw prefix:

| R | clustered `ey0` | `ey_s` one-step | `ey_s` | expected reds | product |
| --- | ---: | ---: | ---: | ---: | ---: |
| 3,600 | 0.859 | 0.905 | 0.936 | 0.58 | 0.55 |
| 4,000 | 0.898 | 0.933 | 0.957 | 0.39 | 0.67 |
| 4,400 | **0.9255** | 0.953 | 0.971 | 0.26 | 0.77 |
| 4,800 | 0.946 | 0.967 | 0.980 | 0.17 | 0.84 |

This agrees with the implementer (0.9255) and the plan (0.86 at 3,600; lowest of the rest 0.905).
4,400 is the smallest multiple of 400 at which every cell is at 0.90 or more.

I checked the model's spread `(m/R) r sqrt(1/(2(m-1)) + noise^2/m)` by simulation (`mc.py`). I
held a 2,000-draw prefix fixed at ratio 1.029974, drew new draws with SE noise 0.03, and ran 25,000
simulations, reading the combined ratio as mean SE over SD. The simulated SD is 0.00813 against a
model 0.00812 at 4,400. The simulated pass is **0.922 ± 0.002** against the model's 0.9255, and
0.892 against 0.898 at 4,000. The small gap comes from E[1/SD] lifting the combined mean to 1.0301.
The cell stays above 0.90, so the declared model holds. The published "0.93" (plan section 5) is
0.92 to two figures under simulation. That is not a finding.

**Prefix-conditional bias rows** (`cond_bias.py`):

- composite-l3: the prefix is -0.1529 at 400 draws and design `b` = 0, so the conditional mean is
  -0.051 and it passes with probability about 1.000. The plan's -0.058 uses the probe's -0.011.
- `ate__rate`: the prefix is 0.1553 at 600 draws and `b` = 0.0863, so the conditional mean is 0.121
  and it passes with probability 0.9964. The plan says 0.121 and 0.996. The same holds for
  `p_ate__targeted`.

### Frozen pilot table

- `PILOT_TABLE` has the 31 cells (30 `interval_calibration` rows and the band row).
- Compared with the first 2,000 rows of the committed `property-replicates.parquet`, the SE ratio
  (mean SE over SD) agrees to within 4.9e-7, which is the table's six-decimal rounding. Coverage
  agrees exactly.
- `DECLARED_STANDARDIZED_BIAS` = -0.15289568256587535 equals both the committed `properties.csv`
  and a recomputation from the first 400 rows.
- No pilot cell is a confirmed departure.
- The band row is handled correctly: se_band (0, 10), noise 0, coverage only.

### Seeds and the prefix

- Property draws are `stream_seed(STUDY, "property_sample" | "property_fit", scene, r)`, and
  primaries are `replicate_seed(record, scenario, r)` (a `SeedSequence` spawn key of scenario index
  and r). Neither depends on R, so the old draws are a prefix by construction.
- An empirical check (`refit.py`): at 0524575 I refitted replicate 0 of every one of the 25 scenes,
  plus the last prefix draw of `pd_known` (1,999), `cl_known` (1,999), `p_rate` (599), `rm` (799),
  `c_l3` (399) and `p_ladder_500` (999). All 332 estimates and SEs equal the committed rows
  exactly, with a difference of 0. That includes the band rows of the composite.
- Primary replicates 0, 1 and 1,999 differ by at most 9e-17.
- The prefix holds today. A post-run test is still worth having (S2).
- The composite-l3 probe's seed labels stay disjoint from the study's 1,200 draws
  (`test_no_probe_seed_is_a_study_seed` reads `SCENES[...].replicates` and passes).

### Comparator state

- `pending_reference="drtmle"`, `comparison="matching implementation"` and
  `PAIRED_ELSEWHERE = {"adaptive-iptw": "adaptive-iptw-pairing"}` are kept, as the plan says.
- These pass: `test_each_comparator_paired_elsewhere_ran_there`,
  `test_the_pending_comparator_block_is_fresh` and the registry checks.
- The `pending_reason` text has a factual error (B1).

### The PENDING comment for `REGENERATED`

The approach is sound, and an entry now could not work. `regenerated_findings` requires the
manifest's `cleverly_commit` to equal the listed commit, and an entry committed now would itself
move HEAD off any commit it could name. Forgetting the entry is caught:

- after the install, the regenerated manifest has no `composite`;
- `installed_state` then reads `adaptive-iptw` as `baseline` while the other planned studies read
  `composite`;
- `test_the_planned_studies_install_as_one_unit` then fails.

The install commit needs one more change that the comment does not name (S3).

### Fast tests before the run

All of these were run targeted, with `-n 2`, and every failure is the expected kind:

| test | result |
| --- | --- |
| `test_adaptive_iptw_study_design.py`, `test_adaptive_iptw_composite_l3_reading.py`, `test_adaptive_iptw_status.py`, `test_adaptive_iptw_pairing_design.py` | pass |
| `test_band_rerun.py` | 1 fails: `test_the_post_fit_path_publishes_the_committed_bytes[adaptive-iptw]` (the selection is computed at 4,400 against the plan's 2,000). Expected |
| `test_method_evidence.py -k "adaptive or pending or comparator or manifest or provenance or declaration"` | 5 fail, all `[adaptive-iptw]`: comparator state ("the manifest's pending reason is not the record's"), manifest hashes (2000 vs 4400), replication-file contract (primary cells at 2000, not 4400), headline cell (4,400), quoted measurements (replicates and `subject_failures_allowed` 20 vs 44). Expected |
| `test_study_provenance.py`, `test_canonical_regenerate.py`, `test_adaptive_iptw_support.py`, `test_red_cell_ledger.py`, `test_support_dispositions.py`, `test_support_rows.py`, `test_comparator_pending.py`, `test_canonical_runner_parity.py`, `test_adaptive_iptw_composite.py`, `test_assessment_cache_budget.py` | pass |

No test fails for a reason other than the run being pending.

### Run command

`tests/canonical/adaptive_iptw/regenerate.py` already calls `tests.canonical.declared_run.run`, so
the plain command *is* the declared run form.

- Without `--replicates`, it runs the guard: a clean tree, HEAD equal to its upstream, `cleverly`
  imported from the tree's `src`, and every thread variable at 1.
- It writes into a scratch `--output` outside the repository, records `git status` before it copies
  anything, and then copies into the study directory.
- Its manifest therefore records `cleverly_worktree_clean: true`, which `regenerated_findings`
  requires. No `PLAIN_FORM` entry is needed.
- The old checkpoint key (at da527b4) cannot be reused, because the key hashes the declaration and
  the git state.

Brief command, at the final fixed commit:

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
.venv/bin/python tests/canonical/adaptive_iptw/regenerate.py --output <new empty dir outside the repo> --jobs "$(nproc --all)"
```

Resume with the same command and a new empty `--output`. Do not pass `--fresh` on a resume, and do
not pass `--replicates`. Budget: 10 to 15 CPU-h (README 10, by a timed smoke; plan 11), one runner.

### Second-run risks

- Inputs: X81's open cache PR is declared bit-identical (`rows/X81/plan.md:15`), and no other open
  row touches the hashed modules, so nothing that is due to land should move the inputs.
- The only text that the run freezes and that is wrong is B1.

## Findings

### B1 (blocker) `PENDING_REASON` names R runners that do not exist

`canonical_adaptive_iptw.py:68-73` now says the pairing ran "with its R runners draw_folds.R,
run_study.R and print_fixtures.R".

- No file named `draw_folds.R` or `print_fixtures.R` is tracked (`git ls-files`).
- The pairing study's manifest hashes `tests/canonical/drtmle/Dockerfile`,
  `tests/canonical/adaptive_iptw_pairing/run_study.R` and `tests/canonical/study_harness.R`, and it
  draws its folds in Python.
- The old reason listed those files as "written with that study and have not run". The new reason
  turns that into a claim that they ran.
- The run writes this string into `manifest.json` (`comparator.reason`), and `comparator_findings`
  requires it to equal the record. Correcting it after the run means a second run or an edited
  manifest.

Smallest fix: replace the clause with what ran, for example "with its R runner
`adaptive_iptw_pairing/run_study.R` on `study_harness.R`, its folds drawn in Python, and the
nuisance gate of the 1e-8 rule". The README sentence at `:5-6` is fine. This changes the declaration
text only.

### S1 (should-fix) `regenerate.py` still carries the old declaration

The driver's docstring is the declared red-row reading ("declared before any run"). It still says:

- "About 3.4 red rows are expected by chance ... (2.0 calibration and 1.5 bias, ladder and necessity
  rows)". The new value is 0.04 at target, or about 0.30 given the prefixes.
- the full run "costs about 4 CPU-hours";
- the `drtmle` reference is "a placeholder until `adaptive-iptw-pairing` lands and clears
  `pending_reference` and `comparison`". That is the record Part E deliberately rejects.

The plan says Part E rewrites "every sentence the regeneration would otherwise write again stale".
This file is not hashed, but the run's commit is the declaration, so fix it before the run. Smallest
fix:

- point the chance-reds bullet at `EXPECTED_CHANCE_REDS` with the new numbers, 0.04 at target and
  0.26 calibration given the prefix;
- say 10 to 15 CPU-hours;
- say `REFERENCE` is the declared `drtmle` source of a comparator that ran in
  `adaptive-iptw-pairing`.

Text only.

### S2 (should-fix) No test reads the prefix that the sizing rests on

The conditional clause, and the plan's "second look, not a redraw", both assume that the
regenerated first 2,000 calibration draws (and the first 400 composite-l3 draws) *are* the pilot.
The seeds guarantee it and the refit confirms it today. But after the run, the overwritten
`properties.csv` no longer shows it, and the guide wants declared gates "read by code, not by eye".

Smallest fix: add a test to `test_adaptive_iptw_study_design.py`. For each `PILOT_TABLE` cell, it
takes the first `PILOT_REPLICATES` rows (by replicate) of the committed `property-replicates.parquet`
and checks two things:

- the SE ratio, as mean `std_error` over SD (ddof 1) of `estimate`, matches the table within a
  relative 1e-4;
- the covered count is within 2 of `round(coverage * 2000)`.

Make the same check on the composite-l3 first 400 against `DECLARED_STANDARDIZED_BIAS`. These
tolerances allow for library rounding drift but would catch a reseeded or reordered stream. The test
passes at 0524575: the largest SE-ratio difference is 4.9e-7 and the coverage difference is 0. It
does not change the declaration, and it is best committed before the run.

### S3 (should-fix) The install commit will also break `test_the_post_fit_path_publishes_the_committed_bytes[adaptive-iptw]`

`EXTRA_COLUMN_STUDIES` (`test_band_rerun.py:32-38`) includes `adaptive-iptw`. The test skips only
when `installed_complete` is not None, and a full regeneration writes no `complete-rerun.json`.

After the install, the test recomputes the band-rerun selection at 4,400 against the plan's 2,000
and fails, which it already does today. Unlike the method-evidence failures, the run does not cure
it. `dose-response`, the only precedent, is not in `EXTRA_COLUMN_STUDIES`, so this path was never
exercised.

Smallest fix: now or in the install commit, add `if slug in band_rerun.REGENERATED:
pytest.skip(...)` (or `assert band_rerun.regenerated_findings(slug) == []; return`, as
`test_the_decision_reads_the_committed_properties` does). Name it in the PENDING comment so the
installer knows. The install commit should also run all of `test_band_rerun.py` against the new
manifest before it opens the PR.

### S4 (should-fix) The two-look false-pass statement is not in the declaration

Plan Part E says the second look "at most about doubles the per-look 0.005 false-pass rate, to about
0.01, which the declaration states". It is not in `canonical_adaptive_iptw.py`, the README or
`regenerate.py`.

Smallest fix: add one sentence to the README's family-wise paragraph (`README.md:28-32`) and to the
`R_BIAS` comment. Text only.

### Nits

- **N1. Expected reds given the prefix.** The manifest's `expected_chance_reds` records only the
  at-target values (total 0.04). The realistic expectation given the prefixes is about 0.30, with
  the clustered cell alone at 0.074. That figure appears only in comments and the README. Consider
  recording it in `CONFIGURATION` (for example `"calibration_given_pilot": 0.26`), so that a single
  red does not read as 25 times the expectation.
- **N2. Stale README rows.** The README's "Edits after the run" table (`:80`, "`replicates` is now
  2,000") and its `run.log` digest line describe the old run. Rewrite them in the install commit.
  `README.md:55-57` is one 130-character line.
- **N3. The R_BIAS rule's dependence on the step.** "Smallest sizes" holds only under the
  multiple-of-400 step: (1,000, 1,600) also reaches 0.952. The test docstring says this correctly.
  The README's `R_BIAS` row could say "multiple of 400" (it does) and that 800 fails at any
  `R_LADDER` (0.893 at 6,000).
- **N4. Unused field and an off-plan example.** The `declared` fixture's `"replicates"` field is
  unused. In `test_band_rerun.py:130-131`, the replacement `canonical-ltmle` is not a planned
  band-rerun study. That is harmless for an "is not regenerated" assertion, but the plan asked for
  another composite that stays.
