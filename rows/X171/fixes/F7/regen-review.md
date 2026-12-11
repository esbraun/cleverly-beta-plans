# X171-F7 `continuous_time_longitudinal` rerun: design review (Opus, 2026-12-10)

Ran `pilot_refusals()` at 627986d341 (returns `[]`) and the design and shard tests (41 pass);
no study.

**Verdict: run as briefed.** No design input is invalidated. The row thread does M1 to M3 before
registering.

## Design

- **D1 (keeping the pilot is defensible).** The driver accepts the run: the refusals read only
  the committed pilot and law-only truths. The counts are declared and `EXPOSED_ROWS` is pinned;
  nothing in the pilot is F7-sensitive.
  - The hazard, censoring and visit designs gain `1{k=0}`. That is a superset of the old span
    (old fit = new fit with that coefficient at `-0.5*beta_prev`), so correct models stay
    correct.
  - The unpenalized treatment span is unchanged; only the lasso members and the continuation
    move.
  - p18's relabel gap is 0.03 to 0.05 SE per fit, and the seeds pair the draws.
  - Fix-21 kept it through a larger change. Do not re-pilot; say so in the PR body.
- **D2 (controls keep their failure).**
  - The `L` columns stay at fixed leading positions (`HAZARD_L=3`, `TREATMENT_L=2`); the new
    column is appended last.
  - `ByBaseline` reads `X[:,-1]==1`, which is still the indicator after `OmitColumn` drops `L`.
  - `1{k=0}` cannot stand in for `L`. Plug-in control |SB| was 0.61 to 0.92 against 0.2.
- **D3 (pass probability).** Fix-21's gated rows have wide headroom:
  - bias CI at most 0.69 of the margin; mechanism rows at most 0.6;
  - coverage lower bound at least 0.920 against 0.90;
  - SE-ratio CI inside 0.91 to 1.08 against the 0.8 to 1.2 band;
  - no lost fits.

  The worst row needs a 0.065 SD bias shift to turn red, which is implausible. Expect the
  non-carried family to pass at 0.95 or better.

## Mechanics

- **K1.** Mechanics match Fix-21 L1..L3. Wall time stays about 10 h, under the 15 h cap.
- **K2 (nit).** If tar parts were used, restore with
  `cat $J/data.tar.part-* | tar -x -C /tmp/x171-$J/out`.

## At merge

- **M1 (major, certain).** The carried `cont_cf` calibration row is pinned at SE ratio 1.0467998…
  to 1e-12 (`CALIBRATION_CARRIED`). The rerun moves that ratio, so the gate and the ratchet test
  fail until the entry is updated.
  - Still red for the same reason: re-pin it, update roadmap line 620 and `red-cells.md`, ask
    Eric whether his 2026-12-09 decision covers it, and tell the censoring-variance row.
  - Green: remove the entry, the decision and the owner row.
  - Another calibration row red: a new decision.

  A flip is possible: F7 changes this row's censoring model.
- **M2 (major).** `LONGITUDINAL_REL_SD`, `_PAST_CAP_SHARE` and `_BOUNDED_SHARE` in
  `longitudinal_result.py` must equal the new `floors.csv` exactly, with `not jump_bound_acted`.
  Update the quoted numbers: roadmap line 818, the method-evidence page, `evidence.md` and
  `index.md`. Run `docs_impact`.
- **M3 (major).** Merge only on a clean checkout of `claude/x171-f7-run`: the run key holds the
  commit and tree. Copy the record to `claude/x171-minors` only if no result-determining change
  lands there after 627986d341. If the F7 code merges first, add the study to `RERUNS_PENDING`.
