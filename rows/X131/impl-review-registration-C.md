# Review of the X131 Part C registration implementation (Opus, medium effort, 2026-12-07)

Scope: `git -C /tmp/claude-0/x131c/wt diff 0266217179 HEAD`, Part C commits only (b9f8991f, be748684,
f6ec25aa, cdd9d9ba, d0c26312). Part B's merge was not reviewed.

What I did:
- read the design rev 2 and its review, the src, test and docs diff, the driver's stand-ins and `read_clocks`, and `gates.csv`;
- recomputed the shares of every size and power cell from `property-replicates.parquet` and the primary row from `summary.csv`;
- ran `tests/unit/test_longitudinal_calibration_registry.py`: 68 passed in 212 s single-process, 162 s of it the refit fixture. It is in the ONCE tier and well under the 1,500 s group cap;
- ran two witnesses: an LD fit whose node 1 censors nobody, and an `SDR` fit.

Verdict: 0 blockers, 3 majors, 4 minors, 3 nits.
- Every number in the nine row sentences, the grid row, the Result section, the Limitations and the reference pages matches the committed run.
- The design-review findings M1 to M6 and m1 to m8 are implemented as adopted.

## Majors

**M1. A censoring node where no unit is censored sets `known_mechanism=True` and drops the licence of both clocks.** `_interpretation.py:843-854`.
- `declared` ORs in `mechanism.no_censoring_nodes`. The fit fills that list itself, from the data: it holds every node where all eligible units were retained (`longitudinal/sequential.py:1714-1715`). It is not a declaration.
- Witness: an LD draw at n = 2,000 with node 1's censored units dropped gives `no_censoring_nodes == (1,)`. The event-clock reading is then descriptive, with "This fit differs on known mechanism True".
- Data where censoring starts after baseline is common, so the licence is lost often, and the event clock does not read the censoring model at all.
- `plain_mismatches` (`_interpretation.py:3228-3231`) then tells the user the fit has "a declared treatment model", which is false.
- The design (m4) and `longitudinal-tmle.md` say "no declared censoring node". The code does more than that.

Fix:
- set the flag only from `known_censoring_nodes`, and only when `curve == "censoring"`. The function needs the clock name, or `_path_licence` can apply the flag itself.
- A constant node is not modelled (`_path_calibration.py:264-270`), adds no steps, and needs no flag. If you still want it descriptive, give it its own reason text, not the known-mechanism axis.
- Add a refit witness in the registry test: a node with no censored unit leaves the LF1 rows licensed. The current test only checks `replace(fit, known_mechanism=True)`, so it never runs the builder.

**M2. A continuous-time fit whose visit cap falls below a unit's visits is licensed, but no cell measured it.**
- Law CT stops visits after three, "so that no fold's visit cap falls short of them" (page l.33, laws l.30).
- The study counted the short keys, and `cap_below_visits` is 0 in every CT cell of `gates.csv`.
- Past the cap, the clock reads the cap's window (`WINDOW_TEXT`, `_path_calibration.py:58-62`). The reading changes there: a per-step rejection can be the window itself.
- The CT rows have no axis for this, and `_path_licence` has no check for it (`diagnostics.py:1374-1401`).

Fix:
- in `_path_licence`, on the CT family, make the reading descriptive with a `PATH_CAP_TEXT`, as for `PATH_DECIDED_TEXT`, when any unit's observed visits exceed `record.clocks.cap` (or when `record.caps` differ);
- add a Limitations row;
- add a refit witness at a forced small cap.

**M3. X131 is fully delivered but stays on the roadmap as an open item.**
- `roadmap.md:153` and the section at l.1600-1631 now say "Part C ships", and no part is left open.
- The roadmap's own rule (l.7-8) is "A delivered item leaves this page". The design's §4 also asked for "the item's status".

Fix: either
- move X131 to `roadmap-delivered.md`, with a commit link to the last roadmap that holds it, and repoint the anchors that docs cite (`#x131-...`); or
- if the descriptive compositions are planned work, keep an open part (D) that names them: competing risks, `SurvivalCTMLE`, the global visit reading, clusters, weights, the SDR and IPSI witness, and M2 above.

## Minors

**m1. The limitation on the power-cell shares is incomplete.** Page, Limitations, "The power cells' shares lie outside their rows".
- The page names LF4h, LF4c and CF5c. The parquet shows other power cells with shares partly outside their rows:
  - LF2 events, 0.351 to 0.42, against a row of 0.4075 to 0.48 (mostly outside);
  - LF3 censorings, 0.2395 to 0.3055, against 0.2505 to 0.3245;
  - CF3 censorings, 0.127 to 0.182, against 0.095 to 0.1535;
  - CF5d deaths, 0.3608 to 0.4132, against 0.3095 to 0.381.
- Only CF4 lies inside its row.
- Fix: state "wholly outside: LF4h, LF4c and CF5c; partly outside: LF2, LF3, CF3 and CF5d", and add a test that recomputes these ranges.

**m2. The builder's weight and cluster branches have no witness through a fit.**
- `test_the_uncovered_compositions_read_descriptive` (test l.~400) only applies `replace(fit, weighted=True)`, `clusters=200` and similar to a configuration.
- Deleting `weighted=` or `known_mechanism=... or declared` from `path_calibration_configuration` (`_interpretation.py:851-855`) would pass the suite. The design review's M3 asked for a weighted-fit test.
- Fix: refit LF1 at n = 600 with `weights=` and with `id=`, and assert `passed is None` and the reason.
- Also use `data.is_weighted` (`longitudinal/data.py:2490`, `allclose`), not exact `== 1.0`, at `_interpretation.py:842` and in the CT branch.

**m3. Some hand-written numbers are correct but no test checks them.** All match `gates.csv` today.
- "On the same fits the global reading rejects in at most 0.004" (Result). It holds only for the same clock: LF3's event-clock global rate is 0.012, so say "on the same clock".
- "at least 2,998 of 3,000 draws" (Result, and the grid row).
- "at 0.0003 to 0.013" (Limitations, LF5 to LF7).
- "(0.009 on CF1)" (Limitations).
- "bias −0.0002, coverage 0.952 and SE ratio 1.006" (Result).
- Fix: add them to `test_the_pages_state_the_committed_rates`.

**m4. Plots drop the clock notes of licensed readings beyond the first.**
- `plotting/_continuous.py:623, 952` read `readings[0].caveats` only.
- Now that a licensed reading's notes go to `caveats` and not to `reason`, a licensed second or third clock's notes show only if the first reading carries them. Today every clock carries the same notes, so nothing is lost yet.
- `censoring_notes` (`COLLABORATIVE_CENSORING_TEXT`) is clock-specific. It reaches only descriptive `SurvivalCTMLE` readings, through `reason`, so it is safe for now.
- Fix: take the union of all readings' caveats in order, or test that the notes are equal across clocks.

## Nits

- n1. `path_method` (`_interpretation.py:753`): if `fitted_method` is `"tmle"` but `survival_model` is missing, the tag is `"LTMLE:None"`. That is harmless. Name the form `"unknown"`, or document it.
- n2. A declared treatment mechanism makes both clocks descriptive (`_longitudinal_axes` `known_mechanism`), although neither clock reads the treatment model. That is conservative and acceptable. Say so on the page, or leave it.
- n3. Several things were checked and are correct:
  - `PATH_DECIDED_TEXT` and `_path_licence` handle stand-ins correctly. The LD oracle has no `fit`, so it is unreadable and descriptive. The CT stand-in carries the real estimator and data, so its configuration equals the full fit's, and the records do not move.
  - An `SDR` fit reads descriptive with no crash. `IPSI` is refused on a held design and would hit `PATH_DECIDED_TEXT` otherwise.
  - `SurvivalCTMLE`, `SurvivalDRTMLE` and `RieszLTMLE` have their own type names.
  - Clustered, `n_folds != 10`, one-cause CT and in-sample fits are all descriptive or withheld.
  - Stale "no verdict" wording: none is left in `docs/` or `src/`.

## Answers to the brief's checks

1. Numbers: all correct (see m3 for the unchecked ones). Ranges, n_min, widths (7/2000 and 3/2000), the 62/36/9/7/10 counts and the ten limitations recompute.
2. Licence:
   - Nothing unmeasured is licensed, except M2 (CT past the visit cap).
   - M1 wrongly de-licenses covered fits.
   - An LTMLE hazard fit on a one-cause `TimeToEvent` grid is licensed by the LD rows (outcome `survival`). That is acceptable: the same estimator and clock, with LT size measured under LF5.
   - msm, learned regimens, pooled hazards, `joint_learner` and repeats are licensed because learners and repeats are no axis. The page states this.
3. Wiring: no new exception path was found. No consumer besides the plots reads `reason` or `caveats` of these readings (m4). `scope_sentence` is filled on licensed readings only.
4. Tests:
   - Containment is guarded well: each widened axis, failed cells, and refits of LF5, LF6 and LF7 that would catch a too-wide method or family.
   - The CF1 full-fit refit equals the recorded stand-in reading: p-values at rel 1e-9, and the configuration equals the declared one.
   - The gaps are m2 and M1's witness.
5. Docs: accurate, apart from the "no declared censoring node" wording (M1), the roadmap status (M3) and the share limitation (m1).
