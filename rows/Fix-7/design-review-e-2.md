# Fix-7 design review, Part E, second look

This review checks the fixes to `rows/Fix-7/design-review-e.md`. The code is cleverly-tmle
`claude/fix7-e @ 3def59b`, read as `git diff 0524575 3def59b` (6 files, +65 / -21). Settled design
was not reviewed again. The tree was left clean at 3def59b.

## Verdict

**Queue.** The blocker and all four should-fix findings are fixed correctly. The fixes add no
blocker and no should-fix. The two new nits are optional.

| blockers | should-fix | nits |
| ---: | ---: | ---: |
| 0 | 0 | 2 new (2 old nits still open, both optional) |

## Previous findings

| finding | status | note |
| --- | --- | --- |
| B1 `PENDING_REASON` runners | fixed | Now reads "its R runner adaptive_iptw_pairing/run_study.R and the shared study_harness.R (its folds are drawn in Python)". Both files are tracked. `run_study.R:14-17` confirms that the Python phase deals the folds. |
| S1 `regenerate.py` docstring | fixed | Chance reds now read 0.04 at target (0.00 calibration, 0.04 bias) and about 0.3 given the prefixes. The cost reads 10 to 15 CPU-hours. The comparator is described as having run in `adaptive-iptw-pairing`, with `pending_reference` kept on purpose through `PAIRED_ELSEWHERE`. No stale sentence is left. |
| S2 prefix-reproduction test | fixed | `test_the_committed_draws_reproduce_the_frozen_pilot` checks every `PILOT_TABLE` cell on replicates below 2,000 and the positive role. It checks the count, coverage within 2, and the SE ratio at a relative 1e-4, skipping the SE ratio where it is `nan` (the band row). It also checks the composite-l3 first 400 against `DECLARED_STANDARDIZED_BIAS`. It passes on the committed pilot. A reseeded stream would move coverage by about 10 and fail. |
| S3 post-fit path for REGENERATED | fixed | `test_band_rerun.py` returns early on `regenerated_findings(slug) == []` when the slug is in `REGENERATED`. The branch sits after the `installed_complete` skip. The PENDING comment in `band_rerun.py` names the expected failure until the entry lands. Before the entry exists, the test still fails as expected (43,400 keys against 19,600). |
| S4 second-look sentence | fixed | It is in the README's calibration-sensitivity paragraph and in the comment above `R_CAL` / `R_BIAS` / `R_LADDER`. See new nit M1 for its wording. |
| README "Edits after the run" | fixed | The old table and the `run.log` digest line are replaced by one sentence saying that the full regeneration writes its manifest whole. |
| N1 `calibration_given_pilot` in `CONFIGURATION` | open (optional) | The 0.26 / 0.3 figure is in the text only. |
| N2 README line length | partly | The stale rows are fixed. `README.md:57` is still 134 characters. `:31` ("the committed artifacts are the run at the earlier counts") goes stale at install, as N2 already said. |
| N3 step dependence of the rule | fixed | The comment now names the 400 and 200 steps. |
| N4 unused fixture field, off-plan example | open (optional) | Unchanged. |

## New findings

- **M1 (nit).** The `R_CAL` comment says "at the 0.995 per-look pass bound". The plan's quantity is
  a per-look false-pass rate of 0.005 (`plan.md:144`, `:277`). As written, "0.995 pass bound"
  reads like a probability that a correct cell passes. Smallest fix: "at a per-look false-pass rate
  of 0.005 that at most about doubles, to about 0.01". This is text only, and it is in the hashed
  declaration, so make it before the run or not at all.
- **M2 (nit).** The composite-l3 check uses `rel=1e-6`, while the calibration checks use 1e-4.
  Rounding drift cannot reach 1e-6. A solver-path change in a floating library could, and would
  then fail the install for a reason that is not a real change. Smallest fix: `rel=1e-4`, which is
  still far tighter than any reseed would pass.

## Tests run (`-n 2`)

| test | result |
| --- | --- |
| `test_adaptive_iptw_study_design.py`, `test_adaptive_iptw_composite_l3_reading.py` | 64 passed, including the new prefix test |
| `test_band_rerun.py -k adaptive` | 3 passed, 1 failed: `test_the_post_fit_path_publishes_the_committed_bytes[adaptive-iptw]` (4,400 against the plan's 2,000). Expected before the run |

`test_method_evidence` was not rerun. The fixes touch only `PENDING_REASON` among the values it
compares, and its 5 adaptive-iptw failures were already expected because they compare against the
pre-run manifest. `git status` is clean.
