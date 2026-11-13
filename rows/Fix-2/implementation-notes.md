# Fix-2 implementation notes (plan rev 3.3, deef262; earlier notes written against rev 3.1, cf4f477)

Branch `claude/project-thread-obrtl5` of cleverly-tmle, from origin/main 1702164b (b80a8749 to 2ae81881).

## Deviations from the plan, with reasons

1. **`DoseResponseTMLE` takes no `band_reference`.** It takes neither `band_scale` nor
   `multiplier_kind` today; its band is the Mammen identity band by construction. Adding one
   keyword alone would be inconsistent. It stays on the normal reference.
2. **`constant_arm_band_refusal(names)` is a function, not a `CONSTANT_ARM_BAND_REFUSAL`
   constant.** The refusal text names the estimates (`NO_CONSTANT_ARM_BANDS.format(names)`).
3. **Tests 11 and 13 (band-family rule) use stand-in statuses.** No builder sets
   `"constant_arm_cell_plugin"` or `"out_of_range_plugin"` on main; the tests monkeypatch
   `CONSTANT_ARM_CELL_STATUS` / `OUT_OF_RANGE_STATUS` to existing statuses. Tests on real
   stratified fits that set the statuses are blocked on Fix-3.
4. **Test 4's limit is checked through `_t_quantile`** (at nu = 1e11 and at inf with scipy
   disabled) plus one n = 1e6 band, not a separate mapping function.
5. **The summary prints the Reference header and df column only under `"t"`**, so the default
   output is byte-identical to main.
6. **The longitudinal and structural summaries were also updated** (constant-cell line and
   `band_member` for the withheld check), beyond the TMLE summary the plan names.
7. **`SurvivalCTMLE` refuses a non-default `band_reference`** (with the existing band-option
   refusal), as it refuses other non-default band options.
8. **T30's texts and T13 stay unchanged** until licensing lands; only T14's default licence
   (Q5) and the empty `T_BAND_CELLS` ship now.
9. **`band_shape(...)` keyword order** at the call sites puts `cluster=data.cluster` last, so
   the existing source-mutation anchor `"cluster=data.cluster,"` in
   `test_structural_nested_mean.py` stays unique.
10. **Primary scenario.** The plan names none. The record uses the shipped `TMLE()` default fit
    of `default-simultaneous-bands` with `band_reference="t"` (n = 1,000, R = 1,000): the t band
    moves no pointwise row. Open for the design review.
11. **Study not added to `registered()`**, following the score-assessment declaration pattern.
    The method-evidence page, the evidence-index and grid rows, and the roadmap owner rows
    (`band-finite-sample`, `strata-boundary-mean`, D2 wording) wait for the run.
12. **Constant-arm copy is replicate-level.** `constant_arm_cells` returns the constant
    (stratum, arm) cells of the frame; any one refuses the replicate. This equals the
    per-estimate rule on these shapes because each banded family holds a contrast of both arms
    in every stratum it reports. On `cde_z0` the weighted rows are `Z = 0` with `Delta = 1`.
13. **Model-assisted df (D3 b)** uses each row's cell over every non-outcome column, as
    `diag/dfpass.py` does; on continuous covariates it reduces to Kish.
14. **The multivariate-t arm (D3 d)** uses each replicate's own curve correlation and 20,000
    common random numbers (seed 20261113), not the oracle correlation of `diag/commondf.py`.
15. **Reference control accounting.** Added `simultaneous_rule(reference_thresholds=...)` and a
    clause `S7r` mirroring `S7s`; the shared `FAMILY_RULES` entry is unchanged.
16. **Docs build:** `nox -s docs` would build a fresh venv; ran the same `sphinx-build -W
    --keep-going` in the project venv after installing the `docs` extra with uv.
17. **A band shortfall binds the default band only (registration).** The plan licenses
    `("mammen", "logit", "t")` on rows whose default band is red (`G08.in_sample`, `T30`,
    `T13`), but a row-level `("<row>", "band")` entry in `SHORTFALLS` bound every band option,
    and `test_support_dispositions.py` requires that shortfall. `band_support` in
    `src/cleverly/_support.py` therefore drops the row's band shortfalls when the requested
    triple is not `DEFAULT_BAND_OPTION` and the row lists it in `band_options`; the triple has
    cells of its own (`T_BAND_CELLS`). An unlisted triple, and a listed `t` band of a clustered,
    weighted or repeated shape, still read `experimental`. The rule is sound only while every
    band shortfall is a default-band reading:
    `tests/unit/test_band_cell_mapping.py::TestBandShortfallsReadTheDefaultBand` requires each
    one to say "default band" and its row to name a default-band cell in `UNMAPPED_BAND_CELLS`
    that carries it, with mutation controls; `tests/unit/test_band_reference.py` holds the
    rule's own witness and mutation control. The plan did not anticipate this source change.

## Findings

- With an 800-replicate pilot, `carries_witness` selects a second-group cell only when its pilot
  gain is roughly 0.02 or more (0.01 with SD sqrt(g(1-g)) fails the formula). On the planning
  gains (0.0023 to 0.010) none of the six second-group cells would carry the witness, so the
  "up to 9 clauses" sizing row effectively carries the three red magnitude clauses only. The
  sizing still reproduces 3,600 and 5,200 because the formula is evaluated as declared.
- Smoke readings agree with the plan's planning reads: lowest-coordinate Kish medians 69
  (categorical), 14 (cde), 13 (strata), 7 (strata n = 1,000, floor binding at 5 on most fits),
  71 (six_regimens), 288 (ordinary_binary); constant-cell share 3/100 at n = 1,000.

## Blocked on Fix-3

- Real `constant_arm_cell_plugin` / `out_of_range_plugin` statuses on fits (tests 11, 13 on
  stratified fits).
- The design-test agreement of `constant_arm_cells` with Fix-3's `constant_outcome_cells`
  (skips until it exists).

## Design-review fixes (review 2026-11-13, "ready after fixes")

- **B1.** The held-out `strata_n1000` cell, its two controls, the df arms and the floor-2/10
  arms moved to a companion study `band-t-reference-held-out`
  (`tests/studies/band_t_reference_held_out.py`, `..._held_out_properties.py`,
  `tests/canonical/band_t_reference_held_out/regenerate.py`), `publication_policy="reporting"`,
  seeds 20263623/20263624, pilot stream `band-t-reference-held-out/pilot`, its own pilot CSV,
  run at band-t-reference's declared R. Shared gates and tests are untouched. The
  `REPORTING_ROWS` entry is removed. `UNMAPPED_BAND_CELLS` gains
  `band_t_reference_held_out:simultaneous_coverage/strata_n1000__t_band` ("licenses no row").
  Because that study has no artifacts yet, `test_band_cell_mapping.py`'s "an unmapped cell is
  published" check now accepts a positive t-band cell of a declared, unregistered
  band-t-reference study (`declared_t_band_cells()`); this edits a test this branch already
  extended, not a shared gate. Primary scenario of the companion: the same t-band default fit,
  R = 1,000 on its own seeds (open question: a smaller primary would do for a reporting study).
- **Engine refactor.** `band_t_reference.Declaration` carries record, cells, R, pilot stream and
  path, smoke labels; the property engine's `payloads`, `seed`, `smoke`, `run_pilot`,
  `summarize`, `property_cells_of`, `declared_thresholds` take it. Main smoke labels are now
  `strata` and `ordinary_binary`; the held-out smoke fits `strata_n1000`.
- **M1.** Both records list the full set `_required_from` computes (76 and 78 modules) plus the
  evidence modules; the design test asserts it and seed uniqueness against `registered()`.
- **M2.** The row module asserts the package's `critical_values` equal its own `c_j`
  (rel 1e-12) and runs the expansion gate, widening, union term and `beyond` on the package
  values; `t-band-replicates.csv` gains a `critical_values` column. Control: one package `c_j`
  replaced by `c` raises.
- **M3.** `check_widening`: on every replicate with a finite Kish count,
  `max_j (c_j / c - 1) > 0` from the package values. Control: package and row module both at
  `c_j = c` (expansion gate disabled to isolate it) raises. Clause formulas unchanged.
  **Record:** at the planning gains `m*` is negative on all three red cells (-0.0052, -0.0015,
  -0.0050), so each falls to the 1e-4 witness, and `carries_witness` is false for all six
  second-group cells. R = 5,200 is therefore driven by the power of the 1e-4 witness on the red
  cells, not by magnitude clauses as plan 5.3 says, and the second group has no paired-gain
  clause on the planning values; the deterministic widening witness is what guards it.
- **M4.** The containment table now states the shipped pointwise rule only (Wald, z = 1.96,
  identity or log scale): both bands contain it on the identity/log scale when c >= 1.96; a
  logit band is not nested with it. The Fix-3 rows are dropped until Fix-3 lands.
- **Minors.** Docs: the floor "bounds the widening" (c_j <= the t_5 quantile at the tail); "two
  status rules"; no "on this branch"; no plan vocabulary. `_constant` reindexes over the full
  product of levels (an empty V x A cell counts; the cde copy passes the full frame's arm
  levels). `CONSTANT_ARM_BAND_STATUS` removed (no fit records band statuses; docs now say the
  refusal is an `inference_gap` that the summary names). New
  `tests/unit/test_band_family_gates.py`: stand-in statuses stamped on real TMLE, LTMLE and
  structural fits, the CausalStudy narrowed band and the LTMLE bootstrap band; each has a
  "gate dropped, other family banded" mutation control, and the out-of-range member's slice is
  checked at `c * plugin_std_error` with a `std_error` control. `_structural_summary` reads the
  constant cells over the band family (`structural.band_family`, shared with the gate).
  `REPLICATES` no longer runs the sizing on import: `DECLARED_REPLICATES` is committed by hand
  with the pilot, and the design test recomputes it.

## Plan addendum rev 3.3: gate coverage only (local branch `fix2-coverage-gate`, not pushed)

Why. On the committed pilot (b5feea18) the rev 3.1 sizing with the paired-gain clauses sizes no
R up to 8,000 (family pass 0.920). The red-cell gains are small against their spread:
`categorical_ltmle` reads gain 0.005 with SD 0.0706, so its witness clause alone passes about
0.91. Coverage is what licenses a row, and a gain clause that cannot be sized blocks the study
without testing the rule.

What changes.

- The paired gain of each normal-reference control (red magnitude/witness, second-group and
  held-out witness) is a reported reading. The summary carries its 99% interval and the row
  passes. `band_t_reference_properties.reference_readings` sets the interval beside the
  declared value. The declared values are still the rev 3.1 formulas on the pilot, committed as
  `REFERENCE_THRESHOLDS` in both study modules and recomputed by the design test. At R = 5,600
  every red `m*` is below the witness floor, so the three red cells declare the witness value
  1e-4. No second-group cell and not the held-out cell carries the witness.
- `PROPERTY_RULES` in both studies is `simultaneous_rule()` with no `S7r` clause.
- Still gated: the joint CP rule on each `t` band (inside (0.92, 0.98)), the pointwise joint
  control (upper limit below 0.95), and the deterministic checks inside `t_band_rows` (package
  `c_j` and df against the rule, the expansion bound, the widening witness).
- Sizing (5.3) is coverage only: the larger of the arm-pooled rule over the eleven licensing
  cells (2,400, pass 0.950) and over the three red cells (5,600, pass 0.957; 0.94998 at
  5,200). `DECLARED_REPLICATES = 5_600`. The held-out cell's unpooled pass at 5,600 is 0.990.
- Red-cell reading (5.5): a cell whose joint rule and pointwise control pass licenses the
  triple on its rows. A gain reading below its declared value is reported and diagnosed, and
  licenses or blocks nothing.

What this gives up. The study no longer shows, as a gate, that the `t` reference does work
over the normal band on the red cells; that evidence is the reported gain interval and the
deterministic widening witness. Coverage inside (0.92, 0.98) is the licensing claim.
