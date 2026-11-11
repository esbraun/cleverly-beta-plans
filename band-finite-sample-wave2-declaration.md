# band-finite-sample: Wave 2 declaration (PR 2, the default flip)

Status: declaration, 2026-11-11, written before any Wave 2 fit. Plan: `band-finite-sample-plan.md`
rev 2.2, sections 4.2, 4.4, 4.5 and 8. PR 1 (merged as cleverly-tmle #617, `cef2aa65`) shipped the
options and the gated `longitudinal-sdr` cell, which passed at joint coverage 0.9419 (99% interval
0.9366 to 0.9470). Code: cleverly-tmle branch `claude/project-thread-obrtl5`. The declared commit
is named in each runner brief and must contain `62c966e9`.

## What changes

The library default band becomes `band_scale="logit"`, `multiplier_kind="mammen"`,
`n_multiplier=10_000` (commit `45441cd4`). Pointwise intervals, estimates, standard errors,
p-values, `CurveBand`/`effect_curve` (Rademacher, 1,000 draws) and `bootstrap_band` do not change
(plan 4.3; `tests/unit/test_band_defaults.py` pins the curve path).

## Scope (the audit)

`tests/canonical/band-rerun-plan.json`, built from the code and validated against the tree by
`tests/unit/test_band_rerun.py`: **32 studies, 79 positive band cells, 339,800 band fits**. Each entry
lists the property keys whose cells include a band cell, the moved cells, R, n, the committed
`passed` value of each cell, the reference, and the baseline hashes.

- Excluded: `longitudinal-sdr` (its band cells use explicit options; witness in the plan) and
  `targeting-curves` (no positive band cell).
- Pinned draws: `composite-missing-drtmle` and `multi-arm-mar-drtmle` keep `N_MULTIPLIER = 1_000`
  (fixed design); their kind and scale follow the new default. `point-survival-curve` and
  `point-survival-curve-crossfit` read the defaults and move fully.
- Previously red (9): `canonical-ltmle-survival:all_reported`,
  `canonical-stratified-tmle:strata` and `crossfit_strata`,
  `clustered-cross-fitted-ltmle:clustered_regimens`, `ctmle-oat-per-arm:three_arm_active`,
  `default-simultaneous-bands:categorical_ltmle`, `categorical_ltmle_crossfit` and `cde_z0`,
  `multi-arm-mar-drtmle:arms` (all `__simultaneous_band`).

**Baseline.** "Previously green" is the `passed` column of each study's committed `properties.csv`
at cleverly-tmle main `cef2aa65`, recorded per cell in the plan JSON (`baseline_commit`).

## Route: audited targeted rerun of band-carrying keys

`python -m tests.studies.evidence.band_rerun --study <slug> --jobs N --cache DIR --output OUT`
(mode `targeted_band_rerun`). For each study the tool lists the keys whose cells include a band
cell before any fit, refits them with the **committed seeds** and the new defaults, replaces only
the band rows, re-summarizes with the study's own `summarize_properties`, and keeps the primary,
reference and equivalence artifacts byte-identical. No R container runs. The data replicates are
the committed ones: Wave 2 measures the new band on the fits the old band was measured on, so the
comparison against the baseline verdicts is paired. The multiplier draws from its own generator
(`random_state` as committed).

**Replay rule.** Numeric fields of every non-band row of a refitted key (estimate, standard error,
interval ends, statistics) agree with the committed row within `REPLAY_TOLERANCE = 1e-9`, absolute
or relative, whichever is larger. Keys, counts, cell names, roles and the discrete fields (`covered`,
`rejected`, failure flags) agree exactly. A study replays on the uv-locked stack and records any
difference from its `generated_with.subject` under `declared_stack`. A replay miss stops that study's
registration: it is reported, nothing is installed for it, and the owner schedules a complete
rerun. A 5-key dry run on 9 studies replayed with a largest difference of 4.7e-15.

**Refused bands.** A logit band refused because a bounded estimate sits on or outside its range
counts as not covered (sentinel row, as in PR 1). The record carries the refused count and share per
cell. It is never a failed replicate.

## Decision rule (plan section 8, unchanged)

| Wave 2 reading | action |
| --- | --- |
| every previously green band cell still passes | PR 2 installs the band rows in each study, keeps the flipped defaults, moves support rows through `BAND_CELLS` (plan 4.2) and merges |
| any previously green band cell fails, on either side (a miss below 0.92, or an upper limit at or above 0.98), refused bands counted as not covered | the flip is blocked. Plan 4.4's blocked rule applies: every committed band row stays byte-identical, the regenerated readings go to `tests/canonical/<study>/band_rerun/` sidecars with would-be verdicts labelled diagnostic, the defaults revert to identity, Rademacher and 2,000 draws, and `("mammen", "logit")` stays supported only on `G23.cross_fitted`. Each failing cell's reading is recorded. No re-diagnosis changes this rule |
| a red cell turns green (unblocked) | it leaves its owner row and the ledgers (`red-cells.md`, `MEASURED_LIMITS`, `support_dispositions.py`) |
| a red cell stays red (unblocked) | it keeps its owner with a rebuilt reading; it does not block |
| either red-cell case, blocked | the committed cell and its ledger entries stay as they are; the sidecar records the new reading |

The rule is read over all 79 cells together, after every study has run. A study is installed only
when the whole wave is read; until then each run's output stays outside the repository
(`--output`), so no partial wave reaches `main`.

## Smoke and timing (before the wave)

Each runner first runs `--smoke` (20 keys per band cell on the salted stream
`band-finite-sample/wave2-smoke`, never the declared seeds; nothing committed) and reports per cell
the minimum Kish count, the refused share, the count of out-of-range levels and seconds per key.
`--timing` measured 6 studies (about 0.45 s a fit); the heavy studies
(`longitudinal-repeated-sdr`, `ctmle-oat-per-arm-parametric-extensions`,
`default-simultaneous-bands`, the long-horizon and repeated-outcome studies) are timed first on
their runner. Estimate: 40 to 150 CPU-h. Studies are independent and are split across cloud
runners (about 4 cores each) and the local machine (16 cores).

## Support after the wave (unblocked)

Mechanical through `BAND_CELLS` (plan 4.2, 4.5): a row whose mapped cells all pass lists
`("mammen", "logit")` with `BAND_OPTION_DRAWS` set to the draws its cells measured (1,000 for the
two pinned studies' rows, 10,000 elsewhere); a row with a mapped red cell keeps its shortfall on the
regenerated reading; `rademacher`, `normal` and `band_scale="identity"` become experimental with the
reason "no registered study after band-finite-sample". Until then (interim, commit `45441cd4`) every
row keeps the option its committed cells measured, so the new default band reads experimental
except on `G23.cross_fitted`.

## Also in PR 2

The four manifest description strings that name "2000 rademacher draws", the method-evidence
pages that describe the old band, `test_arm_indexed_cvtmle_method_study.py`'s band draws, and the
tutorial notebooks with stored band output (their slow-tier refit cells re-run).
