# band-finite-sample: Wave 2 declaration (PR 2, the default flip)

Status: declaration, 2026-11-11, written before any Wave 2 fit. Plan: `band-finite-sample-plan.md`
rev 2.2, sections 4.2, 4.4, 4.5 and 8. PR 1 (merged as cleverly-tmle #617, `cef2aa65`) shipped the
options and the gated `longitudinal-sdr` cell, which passed at joint coverage 0.9419 (99% interval
0.9366 to 0.9470). Code: cleverly-tmle branch `claude/project-thread-obrtl5`. The declared commit
is named in each runner brief, must descend from `62c966e9` (review fixes `9ee6c9aa`), and is
the same for every study of the wave (the tool refuses a mixed wave).

## What changes

The library default band becomes `band_scale="logit"`, `multiplier_kind="mammen"`,
`n_multiplier=10_000` (commit `45441cd4`). Pointwise intervals, estimates, standard errors,
p-values, `CurveBand`/`effect_curve` (Rademacher, 1,000 draws) and `bootstrap_band` do not change
(plan 4.3; `tests/unit/test_band_defaults.py` pins the curve path).

## Scope (the audit)

`tests/canonical/band-rerun-plan.json`, built from the code and validated against the tree by
`tests/unit/test_band_rerun.py`: **32 studies, 339,800 band fits, 81 moved cells**: 78 positive band cells,
the negative controls `binary_population__shipped_curve_band_control` and
`three_arm__shipped_curve_band_control` of the stacked studies, and the diagnostic `k5__ic_band`. Each entry lists the property keys whose cells include a band cell, the moved
cells with their roles, R, n, the committed `passed` value of each cell, the reference, and the
baseline hashes. The plan estimated 80 cells, 33 studies and about 383,000 fits before the code
audit; the audit's counts replace them.

- Excluded: `longitudinal-sdr` (its band cells use explicit options; witness in the plan) and
  `targeting-curves` (no positive band cell).
- Pinned draws: `composite-missing-drtmle` and `multi-arm-mar-drtmle` keep `N_MULTIPLIER = 1_000`
  (fixed design); their kind and scale follow the new default, so their bands are Mammen on the
  logit scale at 1,000 draws. `point-survival-curve` and `point-survival-curve-crossfit` read the
  defaults and move fully.
- Not moved: `long-horizon-categorical-ltmle:k5__simultaneous_band` is the bootstrap band; its row
  keeps the identity-scale statistic and must replay.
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

**Replay rule.** Every column of every non-band row of a refitted key, and every column of a band
row other than `truth`, `estimate`, `std_error`, `covered` and `rejected`, agrees with the committed
row: numeric columns within `REPLAY_TOLERANCE = 1e-9`, absolute or relative, whichever is larger;
keys, counts, cell names, roles and the discrete fields (`covered`, `rejected`, failure flags)
exactly. Every `properties.csv` row outside the moved cells agrees with the baseline within 1e-12,
with `passed` and `property_passed` exact. A study replays on the uv-locked stack, a deviation from
"match the original runtime" (`testing-strategy.md`) that `declared_stack` records against
`generated_with.subject`. A replay miss stops the wave's registration for that study: it is
reported, nothing is installed, and the owner schedules a complete rerun. A 5-key dry run on 9
studies replayed within 4.7e-15, and `canonical-ltmle` ran end to end in scratch (7,200 non-band
rows, largest difference 1.3e-14; summary rows outside the band cell within 1.1e-16).

**Failures.** A key that fails is classified from its traceback against an allowlist of band entry
points at or below the raise site (the band build, the multiplier, the refusal path, the joint
coverage rows). A failure inside the band counts as not covered for that cell and enters its
interval test; it does not block on its own. A failure outside the band is a replay miss. A key the
baseline lost must fail again.

**Replay miss.** The wave waits. The study with the miss takes a complete rerun as a normal
regeneration; its band cells are then read under this declaration's rule with the rest of the wave.

**Refused bands.** A logit band refused because a bounded estimate sits on or outside its range
counts as not covered (sentinel row, as in PR 1). The record carries the refused count and share per
cell. It is never a failed replicate.

## Decision rule (plan section 8; the blocking clause is the owner's choice, below)

| Wave 2 reading | action |
| --- | --- |
| every previously green band cell still passes | PR 2 installs the band rows in each study, keeps the flipped defaults, moves support rows through `BAND_CELLS` (plan 4.2) and merges |
| a previously green band cell fails (99% Clopper-Pearson lower limit < 0.92 or upper limit > 0.98, closed band as the code tests it; refused bands and in-band failures counted as not covered), or a moved negative control loses its declared side, **and the blocking clause fires** | the flip is blocked. Plan 4.4's blocked rule applies: every committed band row stays byte-identical, the regenerated readings go to `tests/canonical/<study>/band_rerun/` sidecars with would-be verdicts labelled diagnostic, commit `45441cd4` is reverted, and `("mammen", "logit")` stays supported only on `G23.cross_fitted`. Each failing cell's reading is recorded. No re-diagnosis changes this rule |
| a red cell turns green (unblocked) | it leaves its owner row and the ledgers (`red-cells.md`, `MEASURED_LIMITS`, `support_dispositions.py`) |
| a red cell stays red (unblocked) | it keeps its owner with a rebuilt reading; it does not block |
| either red-cell case, blocked | the committed cell and its ledger entries stay as they are; the sidecar records the new reading |

**Blocking clause: paired** (the owner chose it on 2026-11-11 at 16:00Z, over *strict*, under
which any such cell blocks). *Paired*
(such a cell blocks only when the exact one-sided McNemar test on its discordant pairs, b covered
before only and c covered now only, gives p <= 0.01 in the direction of the breach: covers less for a
lower limit below 0.92, covers more for an upper limit above 0.98, and the side it lost for a
control; otherwise the cell turns red with an owner row and the flip proceeds). The chosen clause is
written into `band-rerun-plan.json` (`decision_rule`) before any wave fit; the tool refuses a wave
fit or a decision while it is unset. The tool implements
both (`--decide --rule strict|paired`) and records b, c and both p-values for every moved cell
under either rule.

**What the wave controls.** Wave 2 re-reads the committed replicates (paired), so it is not an
independent replication, and "previously green" was selected on the same data. Each cell keeps the
grid's per-cell 99% Clopper-Pearson rule with no multiplicity correction; the wave controls no
family-wise error for false passes. Under the strict clause it also accepts a material probability
of a block caused by Monte Carlo movement of the critical value alone: the review estimated 0.3 to
0.5 before any fit, from six cells within ten replicates of the 0.92 floor and a per-replicate
change of the critical value with SD about 0.04. Disclosure: before the owner chose the clause, the
`canonical-ltmle` band cell was read once as the tool's end-to-end proof (0.945 to 0.954, b = 2,
c = 23); no other cell has been read.

The rule is read over all 81 moved cells together, after every study has run. Runs write to a wave
directory outside the repository; `--decide WAVE --rule <clause>` checks every study's output (one
commit, one plan hash, manifest gate, file hashes) and writes the decision, and `--install-wave`
re-derives that decision and installs either every composite or every sidecar. A partial wave
installs nothing.

## Smoke and timing (before the wave)

Each runner first runs `--smoke` (20 keys per band cell on the salted stream
`band-finite-sample/wave2-smoke`, never the declared seeds; nothing committed) and reports per cell
the minimum Kish count, the refused share, the count of out-of-range levels and seconds per key.
`--timing` measured 6 studies (about 0.45 s a fit); the heavy studies
(`longitudinal-repeated-sdr`, `ctmle-oat-per-arm-parametric-extensions`,
`default-simultaneous-bands`, the long-horizon and repeated-outcome studies) are timed first on
their runner, with `--timing` stratified by cell and weighted by band keys. Measured: 
`longitudinal-repeated-sdr` 48.5 CPU-h, `long-horizon-categorical-ltmle` 32.4,
`long-horizon-ltmle` 13.0, `default-simultaneous-bands` 11.0,
`ctmle-oat-per-arm-parametric-extensions` 5.7; the six first-timed studies about 0.45 s a fit.
Estimate for the wave about 175 CPU-h (untimed studies at 1.35 s a fit), split into three cloud
shares and one local share (`band-finite-sample-wave2-runner-brief.md`). Studies are independent and are split across cloud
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

The four study module strings that name "2000 rademacher draws" (the manifests keep the baseline
configuration, which the composite gate requires, and the composite's replacement reason names the
new band), the method-evidence
pages that describe the old band, `test_arm_indexed_cvtmle_method_study.py`'s band draws, and the
tutorial notebooks with stored band output (their slow-tier refit cells re-run).

## Addendum, 2026-11-11 18:20Z: a replay miss and its complete rerun (before any coverage is read)

`default-simultaneous-bands` missed the replay rule on share A
(`missing_outcome_drtmle__pointwise_joint_control` r111, estimate 0.23632773808805274 →
0.2363276754323077, 6.3e-8). The thread reproduced the same value on the run commit, on the
recorded numpy 2.5.3 and pandas 3.0.6, and on code at `4fcc80d6` (the merge that committed the
baseline), so the baseline replicate came from another platform, not from a code change. Under
"Replay miss" the study takes a complete rerun: the study's own driver
(`tests/canonical/default_bands/regenerate.py`) at the same run commit `91a56e7b`, written outside
the repository. The targeted run is not repeated on another machine.

How it is read, fixed before its output exists: `--decide` takes the complete rerun as the study's
output (route `complete_rerun`, beside the targeted run's `replay-miss.json`, from the wave's one
commit) and reads each moved band cell exactly as for a targeted study: interval test, b and c by
replicate against the baseline rows, the paired clause in the direction of the breach. Non-band
cells whose verdict changed are listed in the decision and do not block; they are ordinary
regeneration results and take owners as usual. Unblocked, PR 2 installs the complete artifacts;
blocked, they go to the study's sidecar and the committed artifacts stay byte-identical.

Further fixed before the output exists (18:45Z):

- The complete rerun counts only if its driver exits 0. A driver that refuses the run is a failed
  regeneration: the study goes back to its owner and the wave waits, as for a replay miss.
- A replicate of a moved band cell that one side lost counts as not covered on that side, so a
  baseline-covered replicate the rerun lost adds to b. The decision records the lost counts per
  cell. (The targeted route keeps its own rule: a key the baseline lost must fail again.)
- The complete rerun runs on the uv-locked stack; the decision records its differences from the
  baseline's recorded stack and checks nothing about them.
- Blocked, the whole complete rerun, non-band changes included, stays in the sidecar.

Disclosure (20:23Z): the local runner saw the `covered_share` field of the
`longitudinal-repeated-sdr` smoke report (20 keys per cell on the salted smoke stream, never the
declared seeds). The smoke report carries that field for every study; no one deciding the wave has
read it. The rule, the cells and the run commit were fixed before any run, the decision is computed
by `--decide` alone, and smoke draws enter no reading, so this changes nothing.

Validation note (21:10Z, before any reading): the default-simultaneous-bands complete rerun
(band-wave2/complete-default-simultaneous-bands, 31fef8d8) passes `validate_complete` once the
tool accepts the primary `failure_bound` its study record now declares (0.01, absent from the
baseline manifest); the tool accepts that key only at the declared value (code 49436eab). It
bounds tolerated primary failures and changes no fit or row. Every other configuration key
equals the baseline's.

Note (01:25Z, 11-12): the multi-arm-mar-drtmle complete rerun (band-wave2/complete-multi-arm-mar-drtmle,
af1ebeb8, run on the local machine with the R comparator) exited 0 and passes `validate_complete`.
Its driver reported one non-band published failure (`interval_calibration`,
`ate__correctly_specified`), which the local runner saw in its log tail; it is not a band cell and
enters the decision only as a listed `complete_rerun_changes` entry, if it changed. The
longitudinal-repeated-sdr targeted run replayed within 1.1e-16.

Deviation (12:40Z, 11-12): `canonical-ltmle-competing` cannot run `--smoke` at the run commit on any
platform (the smoke's process pool cannot pickle the study's local `runner` closure; the main run
uses joblib, which can). The commit stays fixed for the wave, so its runner skips the smoke and
runs the main study at 91a56e7b. The thread ran the same smoke serially in its sandbox (identical
fit code; the executor replaced by an in-process loop): 20 keys per cell, 0 failed, 0 refused,
0 out-of-range levels, minimum Kish 366.2 (`all_reported`) and 393.8 (`curve_always`), estimate
11.1 CPU-h. The smoke enters no reading.

## Result (2026-11-12 15:20Z)

The third replay miss, recorded here for completeness: `multi-arm-mar-drtmle`
(`arms__pointwise_joint_control` r75, 0.20956897253666187 → 0.20956897828217974, 5.7e-9) and
`composite-missing-drtmle` (`composite_observational__pointwise_joint_control` r855, 1.3e-9) also
missed on the cloud; both took complete reruns on the local machine with the R comparator, at the
run commit. With `default-simultaneous-bands`, three studies took the complete route and 29 the
targeted one.

`--decide` over all 32 studies (rule paired): **flip**. No previously green band cell lost its
verdict and no control lost its side. Previously red cells that turned green:
`canonical-ltmle-survival:all_reported`, `canonical-stratified-tmle:crossfit_strata`,
`clustered-cross-fitted-ltmle:clustered_regimens`,
`default-simultaneous-bands:categorical_ltmle_crossfit`, `multi-arm-mar-drtmle:arms`. Still red,
owners kept: `canonical-stratified-tmle:strata`, `ctmle-oat-per-arm:three_arm_active`,
`default-simultaneous-bands:categorical_ltmle` and `cde_z0`. Installed in cleverly-tmle 1fcb07ee
(record `tests/canonical/band-rerun-decision.json`); PR #629. The cells that left their ledgers did
so on a paired re-read of the same replicates, selected on the same data, without family-wise
control, as "What the wave controls" says.
