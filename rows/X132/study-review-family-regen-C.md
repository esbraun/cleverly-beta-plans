# Study design review: targeted family regeneration, stage C (X132 Part C, laws S and CS)

Repo `cleverly-tmle` at `0379bd28` (clean). Reviewed: `tests/studies/evidence/family_regen.py`
(stages, added in `8766cb78`), `tests/canonical/family-regen-plan-C.json`,
`tests/unit/test_family_regen.py`, the `family_regen` branch of `test_method_evidence.py`,
`tests/canonical/regenerate.py` (`CARRIED_MANIFEST_KEYS`), and the families study's cells,
properties and study modules. Checked against testing-strategy "Targeted reruns",
method-benchmarking "Targeted regeneration record", plan-C rev C7 section 7, and the stage B
review (`study-review-family-regen.md`).

## Verdict

**Queue after fixes.** There is no blocker. Each should-fix below is small. S2 to S4 change
what the record holds, so land them before the run.

- **Selection.** It is exact.
- **Replay.** It passes at HEAD. That includes the `18870f2a` step change, L1's stage B keys and
  every witness kind.
- **Chain and `validate`.** The chained baseline and the composite manifest are right.
  `validate` passes for stage B alone and for stages B and C installed together (simulated), and
  each tampered manifest raises a finding.

**Main finding: the rerun cannot move any row.** Every one of the 1,200 moved cells is unflagged
in the committed rows (0 of 200 on each of the six `__slope` cells, and 0 on each of the five
pseudo-slope rates in `c_m1_pseudo`). The analysis only allows a flag to move from flagged to
not flagged. So `property-replicates.parquet`, `properties.csv` and `printed.csv` come out
equal to the committed values whatever the run does. The smoke reproduces those bytes exactly.

The run's new content is limited to:

- the replay of 1,200 keys and 99 witnesses on code that has changed a lot since the baseline
  producer
- the slope sidecar at the grown family
- the record and the manifest entry

That is worth about 1.6 CPU-h. The plan and the record must not say that the flag rates "may
move" (S1).

## Probes (HEAD `0379bd28`, threads 1, 2 jobs, scratch output, deleted)

**`fit --stage C --smoke 1`, then `analyse --stage C --smoke`.** 31 keys: the 25 witnesses at
index 0 and the 6 selected keys at index 0. It took 6 min 50 s of wall time, mostly the four
ladders.

- Replay: clean, with 0 moved flags.
- The spliced rows hash to stage B's `composite_property_csv_sha256`.
- `properties.csv` is byte-identical to the committed file.

Readings at index 0:

| pipeline | slopes | family now | critical now | max \|slope-1\|/SE | seconds |
| --- | --- | --- | --- | --- | --- |
| P-ok-M, P-hSL, P-hdrop | 10 | 18 | 2.991 | 0.43, 1.04, 0.36 | 1.6, 8.3, 2.2 |
| P-ok-CS, P-gSL-CS, P-gdrop-CS | 1 | 5 | 2.576 | 0.29, 0.02, 0.22 | 3.3, 4.1, 2.3 |
| P-ok-L1, P-gSL-L1, P-gdrop-L1 (witnesses) | 2 | 4 | 2.498 | 1.29, 1.07, 1.52 | 1.1, 6.0, 0.9 |

**L1 witnesses against stage B's sidecar.** On all three L1 witnesses, the slope, the SE, the
family (4) and the critical value equal `family_regen/slope-readings.parquet` exactly (difference
0.0). Stage B's installed composite therefore still describes HEAD for L1.

**Simulated install.** I copied `tests/canonical/learner_assessment_families` to scratch, pointed
`family_regen.ROOT` at the copy, and overlaid the smoke's `artifacts/`:

| state | `validate` result |
| --- | --- |
| stage B only | `[]` |
| B and C, from the smoke as written | one finding, as expected: the replay counts are 6 and 25, not the plan's 1,200 and 99 |
| B and C, with the record's counts set to the plan's and the record re-digested | `[]` |
| `composite_history` removed | "its baseline is not stage B's composite" |
| stage B's composite row digest tampered | the same finding |
| `composite_history` holding stage B twice | `[]`: silently collapsed (N3) |
| stage B's `record.json` replaced | `KeyError` raised, not a finding (N2) |

`pytest tests/unit/test_family_regen.py`: 9 passed.

## Checks requested

**Selection: complete and exact.** In the families study, only `history_sample` calls
`learners(checks=("history", "calibration"))`. Oracle keys read `("history",)` only. Ladder,
drift and direct keys read subsample, drift and the estimate.

Within a history key, the `__slope` cell is the only one that reads the calibration family:

- `__history` is the target's adjusted p-value.
- `__family` is the history test's family flag, `history["flagged"]`.
- The controls are history tests on another basis.
- The error rows are nuisance errors.
- The history test's Bonferroni family is `len(family)` of its own node models
  (`_learner_families.py:241`). It is not the calibration family.

`history_small/P-hdrop` computes a calibration reading but writes only its target flag. No rule
reads a `__slope` cell, because the guards G3a and G7a read `__family`. So the selection is
`C-M1` + `C-S1` history, 6 × 200 = 1,200 keys, and the six `__slope` cells. The plan's `by_cell`
matches.

**Recomputed columns: right.**

| columns | what they read | result |
| --- | --- | --- |
| `c_m1_slope_rate_hdrop`, `c_s1_slope_rate_gdrop`, `c_m1_pseudo` | the slope flags | correctly `moving` |
| `c_m1_h_error`, `c_s1_errors`, `labels` | the error rows | held |
| `c_m1_ok_count`, `c_s1_ok_count` | `__family` | held |
| `rules` | `__history`, `__family`, the controls, oracles, ladders | held |
| `family` | the pilot record only | held (harmless) |

The L1 columns are correctly not recomputed, because their samples are not refitted.

Three carried columns read the replaced keys' samples and are never compared (S5):

- `c_m1_ratio`
- `c_s1_ratio`
- the `"P-ok-M (C-M1's fits)"` entry of `c_m2_se_ratio`

**Old family: holds before Part C.**

- At the baseline producer's merge `0a293943`, the harness computed the critical value at
  `len(slopes)` (`slope_reading`), and `_calibration_check` used `len(tested)`.
- At `7fec4e78` (main with Part B), a family fit has `family = len(tested)`.
- The stage B review's probes read family 10 = 10 slopes on law S and 1 = 1 on law CS.

Member values are keyed `_iw_*`, so the `endswith("_slope")` parse counts only slopes.

**Witnesses.** These witnesses can detect drift in the S and CS fits:

- direct psi and SE at 1e-9 for every S and CS pipeline
- the oracles, ladders and drift
- the selected keys' error rows at 1e-9

`18870f2a` changes only the censoring steps of the CS and CL cumulative members (the
`StepRecorder` and `RunRecorder` stop, and `censoring_pairs` in the memory check). It enters no
replayed field. It enters only the CS family size (5 now), and so only the sidecar's
`family`/`critical`. No witness can see it, and none needs to. The reported smoke predates it.
Mine at `0379bd28` is clean.

**L1's stage B keys.** Thirty L1 history witnesses are compared in every field, including the
`__slope` flag, against stage B's composite rows. Index 0 also matches stage B's sidecar exactly.
The comparison against the sidecar is not part of the design (S2).

**Chained pinning and the composite manifest: right.**

`build_plan` for stage C requires all of these:

- the mode
- a `composite.stage` of B
- every artifact hash
- `after` = `{stage: B, **composite}`

`analyse` refuses unless the manifest digest is the plan's. The new manifest:

- appends stage B's composite to `composite_history`
- writes `composite` with `stage: C`
- names `record-C.json` and `slope-readings-C.parquet`
- keeps `generated_with` and the historical module hashes

`validate`:

- checks each installed stage: plan digest, record and sidecar digests, record = plan, a complete
  replay with no miss
- checks the chain: `after` = stage B's entry, and C's baseline rows = B's composite rows
- for the latest stage, checks the untouched artifact hashes, the rows and the carried rows

**Other readers of `composite`.** These handle the composite correctly:

- `test_method_evidence.py:511` delegates to `validate`.
- `test_family_regen.py` handles C not yet installed (the manifest digest equals C's plan) and B
  and C installed.

`regenerate.py`'s `CARRIED_MANIFEST_KEYS = ("generation_mode", "composite")` would drop
`composite_history`, but only on a reference-only run, and this study has no reference (N1).
Nothing else in `tests`, `src` or `docs` reads `composite` or `family_regen`.

## Findings

### Blocking

None.

### Should-fix

**S1. State that the rerun cannot move a row, and what its evidence is.** All 1,200 committed
slope flags and all pseudo-slope counts are 0, so `moved_flags` is `{}` and every artifact other
than the manifest, run log, record and sidecar equals the committed bytes. Do three things:

- Correct plan-C section 7 ("of those, the slope and pseudo-slope flag rates may move") and the
  PR text.
- In the record, say that on these laws the old-family flag replay has almost no power. Every z
  is far below the old critical value (1.96 for CS, z(10) ≈ 2.81 for S), and the largest here is
  1.04. The evidence that the slopes are unchanged is the 1e-9 error rows and `c_m1_pseudo`'s
  `mean_se` and `slope_sd` at the old family. Without those, it is the flags alone.
- Optionally, set stage C's `moving` to `()`. Monotonicity already enforces this, so it adds no
  power, but it makes the expected outcome explicit.

**S2. Compare L1's witnesses with stage B's sidecar.** The witnesses compare only flags. Stage B's
`slope-readings.parquet` holds each L1 key's slope, SE, family and critical value. Comparing the
30 L1 witnesses with it numerically is cheap. It is the direct check that stage B's composite
still describes the code that stage C runs: a member change on point fits would move L1's family
from 4 without flipping a flag in 30 keys. The probe shows an exact match at index 0.

**S3. Pin the run to P0-C's final code and re-smoke there.** The sidecar's `family` and
`critical` are the only outputs that P0-C's decisions can change. At HEAD the mediation
compatibility member counts (family 18), and so do the four CS members (family 5). If the code
changes after the run, nothing detects that the sidecar is stale. Three steps:

1. Run after P0-C's code lands.
2. Repeat `fit --smoke 1` and `analyse --smoke` at the run's HEAD. The smoke reported in the
   brief ran before `18870f2a`.
3. State in the record that the sidecar's family is the family at the run's commit.

**S4. The audit range is empty.** `audit_range` diffs from the baseline producer `f203d7a3`. That
commit is not in this shallow clone (and was squash-merged), so the record gets `shortstat:
"unavailable: CalledProcessError"`, as stage B's did. Fall back to `0a293943`, the merge that
installed the baseline, or write the range by hand: `0a293943..HEAD` touches 78 files under
`src` and `tests/studies`. For stage C, also give the range from stage B's refit commit
`fd8e13af`. The stage B review's S1 asked for this range.

**S5. Three carried printed values read the replaced keys and are never replayed:**

- `c_m1_ratio` (the history part of each C-M1 pipeline)
- `c_s1_ratio` (the history part of each C-S1 pipeline)
- `c_m2_se_ratio["P-ok-M (C-M1's fits)"]`, which is psi and SE from P-ok-M's history samples

None depends on the calibration family, so carrying them is right. But they are the only
continuous readings of the selected fits beyond the error rows. Comparing the refits' `_ratios`
and `direct_status` with the committed sub-entries is cheap and strengthens the replay.

`Spec.recomputed`'s docstring says the recomputed columns are those that "read the replaced
keys". They are the subset that the grown family can change.

**S6. Docs.** `method-evidence/learner-assessment-families.md:200-203` names only law L1 and
`family_regen/record.json`. Add laws S and CS, `record-C.json`, and the reason no rate changed.

### Nits

- **N1.** Add `composite_history` to `CARRIED_MANIFEST_KEYS`. The path cannot be reached today,
  and `validate` would catch the drop.
- **N2.** `_stage_findings` raises `KeyError` on a damaged earlier record after it has already
  noted the digest mismatch. Return the finding instead.
- **N3.** `_composites` silently collapses a duplicated stage in `composite_history`. Check that
  the list of stage names has no repeats.
- **N4.** The `family` printed column reads nothing that stage C replaces. Its recomputation is
  harmless.
