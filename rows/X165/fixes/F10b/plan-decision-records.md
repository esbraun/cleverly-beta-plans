# X165-F10b follow-up plan, rev 1: decision-study records, and the `G42.repeated` support row

Status: rev 1, for plan review. Nothing implemented. Written 2026-12-17 against tmle
`claude/x165-few-folds` at f24838c2 (worktree `.../scratchpad/x165ff`). Library code read there;
it carries the D9 (b) learner redraw on top of `main` at 29eb23d4.

Question: the few-fold study (`tests/studies/snmm_few_folds.py`) passed every declared gate
(`actions.single_split = floor_5_measured`, `actions.repeated = repeats_supported`), but it is a
decision-file study, so no support row may cite it and repeated SNMM fits still read
`experimental`. This plan covers option (b): a narrow evidence-framework kind, the *decision
record*, that a support row may cite. Then the `G42.repeated` rows, the support-key options they
need, whether the F10 cell-floor study should become a decision record too, and the comparison
with (a) a standard record and (c) documentation only.

**Recommendation: (b), conditional on D1 (below). If Eric declines D1, do (c).** Register F10
as a decision record in a follow-up PR (section 8). Do not do (a).

## 0. What was verified (and where the implementer's analysis needed correcting)

Reproduced from the committed files, with no refit (scratch script
`.../scratchpad/timing.py`):

- From the committed `primary/kept/<arm>.csv.gz` tables plus each law's exact `truth` from
  the declaration, the `covered` flag of all 2,419,200 kept fits recomputes with 0 mismatches.
  The `(kept, covered)` counts of all 912 cells of `cells_final.csv` match exactly. Every
  reading in `g2.json` (pairs, difference, pass) matches exactly, including the variants built by
  `variant_rows`. A single-threaded naive pass takes about 32 s and peaks at 5.2 GB RSS. The
  peak is from holding every arm and variant at once (section 6.4 streams per arm).
- Gated arms (`glm_k5`, `spline_k5`, `glm_k2_r11`, `spline_k2_r11`): 192/192 G1 cells pass at
  R = 7,200 kept fits per cell. Every arm floor and both reference floors read 5. G1 passes for
  all four, and G2 at n = 500 passes for all four. Lower ends of the paired 99% interval:
  glm_k5 -0.00097, spline_k5 -0.0024, glm_k2_r11 +0.0050, spline_k2_r11 +0.0222. The margin
  is -0.005.
- Witnesses fail as declared. `glm_k2` reads -0.0064 (low -0.0073) and `spline_k2` -0.0142.
  The draw-0 variants read -0.0070 and -0.0143. Both `indep` variants fail G1 in all 48 cells.
  `inconclusive = []`, `return_to_review = []`, `repair_credit = aggregation`: the no-spread
  variants pass G1 and G2 (lows -0.00012 and +0.0071).
- The repeated spline arm over-covers at n = 500: cell coverage runs 0.9575 to 0.9724
  (exact 99% upper end at most 0.9771, so no cell needs the declared conservative reading). Its
  paired median interval width is 1.05 to 1.13 times the 10-fold arm's. At n = 2,000 the figures
  are 0.9458 to 0.9606 and 1.01 to 1.05. The GLM repeated arm reads 0.9378 to 0.9603, with
  widths 1.00 to 1.05.
- **Correction 1 (direction of the (a) problem).** The implementer expected the conservative
  repeated spline arm to read red against the framework's calibration SE band [0.93, 1.07]. That
  arm is the *best* inside the band: 19/24 cells at n = 500 and 13/24 at n = 2,000, and no cell is
  wholly above 1.07. The arms the band would turn red are the single splits, including the
  10-fold references, which are the configuration the shipped `G42` rows already support. Count
  of cells whose 99% bootstrap SE-ratio interval lies inside the band:

  | arm | inside, n = 500 | inside, n = 2,000 | wholly below 0.93, n = 500 / 2,000 |
  | --- | --- | --- | --- |
  | glm_k10 | 8/24 | 6/24 | 4 / 7 |
  | spline_k10 | 3/24 | 3/24 | 12 / 8 |
  | glm_k5 | 7/24 | 6/24 | 4 / 7 |
  | spline_k5 | 3/24 | 3/24 | 13 / 9 |

  The reason is by design: the Wald SE ratio is anti-conservative at small Satterthwaite df, and
  the shipped skew-t interval makes up for it (`snmm_cell_floor.se_gate`). Both studies declared
  that the SE ratio gates nothing.
- **Correction 2 (which band).** That band (`Margins.calibration_se_ratio`) is the
  *property* calibration rule, not the truth-row rule. Truth rows use the sanity band
  (0.80, 1.20) and the 0.90 coverage floor. Under the sanity band, eight spline single-split cells
  at n = 500 have a 99% lower end below 0.80. They are on the product, r04 and balanced laws
  (spline_k10 r04 6-12: 0.385), with coverage 0.933 to 0.947 each, from heavy-tailed spline SEs.
  The conclusion holds and is stronger than stated. Either rule would publish verdicts outside
  the declaration, and red ones on configurations that are already supported.
- **Correction 3 (support is fit-level and the study measured one estimand).** `support_for` is
  called once per fit (`structural.py` `_estimates`), so a row licenses every estimate of the fit:
  blips at every node, `ey_reference`, regimen levels and contrasts. The few-fold study measured
  one estimand per law: the node-2 blip coefficient of the least-informed cell. This is the main
  statistical question of the row, put to Eric as D1.
- **Correction 4 (keys reached).** I fitted `glm` at 2 folds x 11 splits on one draw of each
  law. r04, complement, product and balanced reach the `G42.two_nodes` key. additive reaches
  `G42.covariate_feature`.
  three_level reaches `("2", "3")`, which **no** `G42` row covers even at 10 folds: its 10-fold
  fit reads experimental today ("differing on treatment"). Each now reads "Nearest row:
  G42.two_nodes (structural-nested-mean), differing on splitting".
- The key point of the implementer's support-key analysis stands. Today a repeated key is
  `splitting=("cross_fitted", "repeated")` with no fold count, split count or n. The
  classification runs after `_draws` (`structural.py` line 1628), so realized folds are known
  when the key is read.
- Provenance already in the run: `run.json` `key.code` holds the git tree hashes of `src`
  (926e2a8c) and `tests/studies` (386cbdd1). They equal the trees at the run head df6db2e7 and
  at f24838c2, with `"tree": ""` (clean). The declaration commit 1d13fcf3, review fixes 396027b0
  and 1d1f5d2b, and the slim layout df6db2e7 all precede the pilot results (6b597c39) and the
  primary results (f24838c2). Both stages ran on df6db2e7. The raw chunks are *not* committed
  (slim layout). Only their SHA-256 is recorded (`decision.json` `checkpoint`), and the chunks
  live on `claude/x165-few-folds-ckpt`.

## 1. D1 first: may a repeated row license the whole fit?

A row licenses every estimate of a fit, and the study measured one node-2 blip per law. Two
honest readings:

- **License, with a stated transfer (recommended).** The row cites both studies:
  `structural-nested-mean`, for absolute calibration of every estimand kind at 10 folds on this
  key, and the few-fold record, for paired non-inferiority of 2 x 11 against 10 folds (G2) and
  the absolute cell rule (G1) on the hardest estimand. The median rule (Chernozhukov et al. 2018,
  eq. 3.14, Theorem 3.3) holds per estimand, and the code applies it per estimand
  (`median_estimates`; levels and contrasts are per-draw medians). The excess it repairs is split
  noise in the nuisance remainder, which is largest in the thin cell the study targets. So no
  theory is missing. The transfer is an argument, not a measurement, and the row's limits say
  so in one sentence.
- **Do not license.** Keep repeated fits experimental until a study measures levels, contrasts
  and node-1 blips. That needs refits, so it is a new study, and (c) applies meanwhile.

If D1 is "do not license", the framework has no consumer that justifies its cost now; do (c).

## 2. The record kind

### 2.1 What a decision record is

A study whose gates, witnesses and outcomes (actions) are declared in its own module before the
run, whose committed *decision files* hold every fit-level reading the gates read, and whose
verdicts the fast suite recomputes from those files with the module's own gate functions and
without a refit. It is gated only: a decision record with a non-empty `inconclusive` or
`return_to_review` licenses nothing.

New framework module `tests/studies/evidence/decision.py`:

- `DecisionRecord`, a frozen dataclass separate from `StudyRecord`. The 70-odd consumers of
  `registered()` keep reading standard records only. Its fields are:
  - `name`, `slug`, `artifacts` (`tests/canonical/snmm_few_folds`), `document`, `anchor`;
  - `module` (the declared study module) and `adapter` (section 2.3);
  - `modules`, the declared and driver modules that ran, for the manifest;
  - `stages` (`("pilot", "primary")`);
  - `licenses`, mapping an action unit and its licensing value to the support-row ids it may back,
    for example `{("action/repeated", "repeats_supported"): ("G42.repeated",
    "G42.repeated_covariate_feature")}`;
  - `constants`, mapping a dotted library constant to the unit and value that set it (section 2.5);
  - `depends_on`, the decision records whose decision this one reads (section 8).
- `registered_decisions()`, and `evidence_slugs()` = standard and decision slugs, which the
  support tests read.
- `write(record)` (CLI: `python -m tests.studies.evidence.decision --write <slug>`). It runs the
  adapter on the committed files and writes `verdicts.csv` and `manifest.json` (section 2.4). It
  runs once at registration. A later run is only ever a comparison.

### 2.2 What it must commit

Already committed by the run, and to be hash-pinned:

- `primary/decision.json`, `primary/g2.json`, `primary/cells_first.csv`, `primary/cells_final.csv`;
- `primary/failures.csv`, `primary/folds.csv`, `primary/refusals.csv`, `primary/run.json`;
- `primary/kept/<arm>.csv.gz` (8 files, 216 MB);
- every file under `pilot/`, including `sizing.json` and `pilot/kept/` (12 arms);
- `tests/canonical/snmm_cell_floor/tune/tuning.csv`, which the module already pins as
  `TUNING_SHA256`.

New, written at registration:

- `verdicts.csv`: one row per *unit* (section 2.3), with `unit`, `kind`, `arm`, `law`, `n`,
  `band`, `role`, `status`, `green`, the gate numbers (`kept`, `covered`, `coverage`,
  `coverage_low`, `coverage_high`, `failure_share`, `width_ratio`, `pairs`, `difference`, `low`,
  `high`, `se_ratio`) and `measured` text. Committing it keeps the citation test and the page
  generator cheap. A fast test checks that it equals the recomputation.
- `manifest.json`, with these blocks:
  - `sha256` of every file listed above and of `verdicts.csv`;
  - `declaration`, the snapshot of section 3 (G1 below);
  - `run`, copied from `primary/run.json`: the code tree hashes, libraries, lock hash, head and
    clean flag;
  - `study_module_sha256` of the modules that ran (`snmm_few_folds.py`, `snmm_few_folds_run.py`,
    `snmm_cell_floor.py`, `snmm_cell_floor_run.py`). They are taken from git at the run head,
    and their bytes are unchanged since: same `tests/studies` tree;
  - `checkpoint`, copied from `decision.json` (the chunk digest);
  - `declared_at` (1d13fcf3) and `results_at` (f24838c2).
- Optional but recommended, `primary/draws.csv.gz` (D4). It has one row per drawn draw and arm
  (`stream, law, n, gen_band, draw, arm, status, k_eff, credited/band admission`), about 2.5
  million rows and a few MB gzipped. It is derived *without refits* from the checkpoint chunks,
  whose digest `decision.json` already records. The derivation script checks that digest first.
  With it, the fast suite recomputes the kept-fit admission (`floor.kept_rows`) and the failure
  shares instead of trusting `failures.csv` (section 2.3, trust boundary). It adds an audit file
  derived from the run's own output. It changes no gate.

Not committed and not emulated: `replicates.parquet`, `summary.csv`, `properties.csv` and
`equivalence.csv`. The kind does not pretend to be a standard record.

### 2.3 How the fast suite recomputes the verdicts without trusting `decision.json`

The adapter is a new module `tests/studies/snmm_few_folds_record.py`. It imports the declared
module and calls its gate functions on committed files, so no byte of the declared module
changes. The adapter is a reader, like the framework's verdict recomputation, so the manifest's
module list does not name it. Inputs are the kept tables, the law truths
(`LAWS[law].truth`), the failure aggregates, `pilot/sizing.json` and, under D4, `draws.csv.gz`.
It never reads `decision.json`, `g2.json`, `cells_*.csv` or `verdicts.csv` as input. The steps:

1. **Fits.** Read each arm's kept table (only the columns a gate reads). Recompute `covered`
   from `ci_lower`, `ci_upper` and the declared truth. The stored `covered` column is ignored.
2. **Variants.** `study.variant_rows` for each repeated arm builds the descriptive and mutation
   virtual arms.
3. **Cells.** For each `(law, n, band, arm)`: `kept`, `covered`, the exact 99% Clopper-Pearson
   interval (`clopper_pearson`), `failure_share` from `failures.csv` (from `draws.csv.gz` under
   D4), the paired `width_ratio` against the reference (`study.paired`, `study.width_ratio`),
   and the point SE ratio that the `indep` witness reads. Then `status =
   study.gated_status(...)` for gated and repeated arms, and `floor.cell_status` for the others.
   Every cell must hold exactly `R` kept fits, where `R` is the pilot's sizing (step 6).
4. **G1.** `study.arm_floor` and `study.g1_outcome` for every sized arm and variant.
5. **G2 and witnesses.** `study.g2_reading` at n = 500. `study.inconclusive_reasons`,
   `study.repair_credit`, `study.actions`, `study.decisive_unresolved` (must be empty: no
   top-up), and the confirmation rule (must be empty: no sized arm fails G1).
6. **Sizing chain.** Recompute the pilot cells from `pilot/kept/` the same way, then
   `study.sizing(cells)["replicates"]` must equal 7,200, the per-cell `kept` and
   `decision.json` `replicates`. If `sizing` costs too much for the fast tier, check the stored
   `sizing.json` value instead and note it on the page.
7. **Compare.** The recomputed units must equal the committed `verdicts.csv`: exact on statuses,
   counts and actions, and floats within a 1e-9 relative tolerance (CP intervals go through
   `scipy.stats.beta`, whose rounding may move under floating versions; CLAUDE.md). Separately, the
   recomputation must equal every gate field of `decision.json` (`floors`, `g1`, `g2`, `actions`,
   `inconclusive`, `return_to_review`, `repair_credit`, `failing_cells`, `conservative_cells`,
   `topped_up_*`, `confirmed`, `replicates`) and every committed cell's gate columns in
   `cells_final.csv`. A disagreement fails, and its message names the file. `decision.json` is
   therefore only ever an output that is checked, never an input.

Descriptive columns of `cells_final.csv` that need a 10,000-draw bootstrap per cell (the SE-ratio
interval, `ratio_spread`) are hash-pinned and published as reported, not recomputed. No gate
reads them. The page labels them as descriptive.

**Trust boundary without D4.** The kept set (which draws were admitted to which band) and the
failure counts are committed aggregates. The fast suite then checks consistency only:

- each cell holds exactly R kept rows, and every kept row's `k_eff` lies in its band;
- the lower-half share is at or above `floor.LOWER_SHARE`;
- G2 pairs come from one stream;
- `failure_share <= floor.FAILURE_BOUND` (largest committed share 0.0035).

The seed audit (section 3) ties kept rows to the published streams. With D4, admission and
failure shares are recomputed too, and the boundary is the checkpoint digest, as it is for every
other study.

### 2.4 What a cited "cell" is

A decision record publishes *units*, each with a `green` flag set by the declared reading for its
role. Unit ids are `/`-separated:

| unit | example | green when |
| --- | --- | --- |
| G1 cell | `g1/glm_k2_r11/r04/n500/5-10` | `pass`, or `conservative` for a repeated arm (the declared reading) |
| G1 arm outcome | `g1/spline_k2_r11` | `pass` |
| G2 reading | `g2/glm_k2_r11` | `pass` (lower end >= -0.005) |
| witness | `witness/glm_k2`, `witness/spline_k2_r11:draw0`, `witness/glm_k2_r11:indep` | the witness *fails* as declared: G2 for the unfixed arms and draw0, G1 plus SE ratio < 0.5 in every cell for indep |
| action | `action/repeated` | its value is a licensing value in `DecisionRecord.licenses` (`repeats_supported`) |
| study | `inconclusive`, `return_to_review` | the list is empty |
| descriptive | `g1/spline_k2_r11:mean/...`, `g1/glm_k2/...`, threshold and stratified pilot arms | never green or red: `role = descriptive`, not citable |

So both are units: the `(law, n, band, arm)` G1 cell and the arm-level G2 reading. Neither alone
licenses. A row that cites a decision record must cite:

- the action unit, which carries the composition-level conclusion from G1, G2 and the witnesses;
- every witness unit, and the `inconclusive` unit;
- the G1 and G2 arm units of each gated arm the action reads;
- the G1 cells of the laws that reach the row's key, as `/`-bounded stems such as
  `g1/glm_k2_r11/r04/`.

G2 has no finer unit: it was declared pooled over laws and bands at n = 500, so a per-law G2 is
not a unit and cannot be cited. Reading it as a gate now would change the instrument after the
result.

Resolution rule (`test_support_row_citations`, extended): a citation `<slug>:<unit>` of a decision
record resolves when it is a unit id of `verdicts.csv`, or a stem that ends at `/` and covers at
least one unit. The standard records' `_`-boundary stems are not used here, because `g1/glm_k2`
would also match `g1/glm_k2_r11`. A new test requires every unit a decision citation expands to
be green and citable (not descriptive). Unlike a standard record, a decision record has no
shortfall route: a red cited unit means no row.

### 2.5 Constants a decision record sets

`DecisionRecord.constants` binds library constants to the decision. For the few-fold record:

- `structural._MIN_SINGLE_SPLIT_FOLDS == 5`, from `action/single_split = floor_5_measured`;
- `structural._MIN_REPEATS == 11`, the repeated arms' `REPEATS`, from
  `action/repeated = repeats_supported`.

For F10 (section 8): `structural.CELL_INFORMATION_FLOOR == 5`. A fast test asserts each
equality. This makes the existing hand-written F10 check generic.

## 3. The guarantees, and how this kind keeps each one

| guarantee for standard records | how a decision record keeps it |
| --- | --- |
| **Pre-declared gates** (`Margins` in the record, manifest `configuration.margins` compared with the record) | The adapter exposes `declaration()`, a JSON snapshot of every constant a gate reads. From the study module: `G2_MARGIN`, `G2_RECORD`, `CONSERVATIVE_WIDTH`, `INDEP_SE_RATIO`, `LEVEL`, `REPEATS`, the arms and roles, `VARIANTS`, `CANDIDATES`, `REGISTERED_FLOOR`, `CLAIM_SCOPE`, the seed roots. From the floor module: `MARGINS.calibration_coverage`, `FAILURE_BOUND`, `LOWER_SHARE`, `NOMINAL`. Also `TUNING_SHA256`. `manifest.declaration` stores it at registration, and a fast test requires equality. Logic changes that move an outcome fail the recomputation in step 7. A result-neutral refactor passes, as for standard records. That the declaration predates the results is checked once at registration, from git: the run head df6db2e7 descends from the declaration 1d13fcf3 and precedes both results commits, and `run.json` `key.code` equals the trees at the run head. CI checkouts are shallow, so the fast tier checks the recorded `declared_at`/`results_at` and the tree hashes, not the ancestry |
| **Provenance hashes** | `manifest.sha256` covers every decision file, and any difference fails (the `sha256` group). `study_module_sha256` is recorded and not gated, as for standard records. The decision record joins `test_study_provenance.py`: the import walk from `snmm_few_folds_run.py` must equal `modules`. The run environment (libraries, lock hash, clean flag) is recorded from `run.json`. Do not rewrite a recorded hash. A result-neutral edit to the declared module goes in `provenance-revisions.md` |
| **Seed audit** | (1) `test_study_seed_roots.py` already scans `*_SEED` constants under `tests/` statically. The decision record becomes an owner (its `module` is treated as a runner), so its roots 2026121001 to 2026121006 must stay distinct from every other owner, F10's 2026120901 and up included. (2) An analog of `test_each_study_draws_from_the_seed_it_publishes`, with no fit: for two kept draws per `(law, n, band)` (96 draws), redraw the data with `study.draw_data(stream, law, n, band, draw, c)` and the declared tuning `c`, recompute `k_eff` with `floor.node_information` (counts, no learner), and require it to equal the kept row's `k_eff`. (3) Paired arms share a draw by design, as the study declares. G2 needs it. No other registered study may hold the same `(stream root, law)` |
| **No post-hoc change to the instrument** | The record publishes only the declared gates. It has no `Margins`, no truth rows, no property families, and no framework SE band, which is the reason for the kind. A fast test refuses a decision record that defines any of them. `licenses` may name only action values the declaration's `actions()` can return, and `CLAIM_SCOPE` must name the rows' key limits. The row ids themselves are new, but the module docstring declared before the run that `repeats_supported` means "a G42.repeated row" |
| **Red-cell owner** | `red_cells.red_rows` gains a decision branch. A red *gated* or *reference* unit is a red row. That covers a G1 cell of a gated arm that fails or is unresolved, a G1 or G2 arm outcome that does not pass, a witness that passes, and a non-empty `inconclusive`. Each needs an owner in the roadmap's Red-cell owners table. Descriptive, threshold and stratified units are never red, like diagnostic rows. Today the few-fold record has no red row, so it appears in the "gated, no red" part of the ledger. Since the kind is gated-only, a red unit after a future regeneration also blocks `licenses` (section 2.4): an owner row records the work, and the support row goes |
| **Comparator state** | No comparator: the page and grid say "none claimed; paired against `cleverly`'s own 10-fold fit". The kind has no `pending_reference`, and a test refuses one. Theory and comparators: a missing comparator blocks nothing |

## 4. Support-key changes

### 4.1 New options, on repeated SNMM keys only

`structural_key` (`_support.py`) gains, **only when `splitting == ("cross_fitted",
"repeated")`**, three options after `covariate_features`:

| option | value on the fit | value on the row | comparison |
| --- | --- | --- | --- |
| `outer_folds` | the realized fold count of the splits, read from `draws` (they share it; take the minimum to be safe) | 2 | equality |
| `repeats` | the number of splits combined (`len(draws)`) | 11 | range: the fit has at least the row's (`option_covered`, like `cluster_count`) |
| `units` | `data.n` | 500 | range: the fit has at least the row's |

Single-split and in-sample keys are unchanged, so no `G42` row and no other estimator's key moves.
Plumbing: `classify_structural_fit` takes `outer_folds` and `splits` from `fit` (line 1628, after
`_draws`) and from both refit paths (lines 2080 and 2356), never from the requested `n_folds`.
A capped split (10 requested over 3 clusters) reads 3.

In `_support.py`:

- add `repeats` and `units` to `RANGE_OPTIONS`, not to `_ROW_ONLY_RANGE_OPTIONS`, so a fit with
  either matches no row that lacks it;
- `option_covered`: `int(fit) >= int(row)` for both;
- `range_reason` gains three sentences:
  - "The fit has {n} units; the nearest row's study measured no fewer than {row}."
  - "The fit combines {R} splits; the nearest row's study measured no fewer than {row}."
  - `outer_folds` is an equality option, so `_named_axis` already prints `outer_folds=5`. Add
    "The fit's splits have {k} folds; the nearest row's study measured repeated fits of
    {row} folds only." so a reader learns the measured value.

### 4.2 Which fits get `supported`

Rows, in `_structural_rows`, mirroring the base rows whose keys the few-fold laws reach:

| row | key | few-fold cells | base cells |
| --- | --- | --- | --- |
| `G42.repeated` | `G42.two_nodes`'s key with splitting `("cross_fitted", "repeated")` and options `covariate_features=False, outer_folds=2, repeats=11, units=500` | r04, complement, product, balanced | `structural-nested-mean:` cells of `G42.two_nodes` |
| `G42.repeated_covariate_feature` (D2) | `G42.covariate_feature`'s key, the same way | additive | `structural-nested-mean:` cells of `G42.covariate_feature` |

`evidence = ("structural-nested-mean-few-folds", "structural-nested-mean")`. The decision slug
comes first because `support_for` names `evidence[0]` in "Nearest row" text. `kinds = _LONG_WALD`
(point and Wald), as for `G42`: the study fits no band, so a repeated fit's band stays
experimental through `band_support`. Limits are the `G42` limits plus:

- "Measured at two folds with 11 splits, at n = 500 and 2,000, on i.i.d. unweighted data with
  binary nodes, GLM and spline nuisances (structural-nested-mean-few-folds)."
- "The few-fold study measured the node-2 blip coefficient of the least-informed cell on each law;
  the other estimates rest on the median rule's theory and on the ten-fold rows."
- "With a spline learner at n = 500 the interval is conservative: coverage 0.958 to 0.972 and
  intervals up to 13% wider than a ten-fold fit."
- "More than 11 splits was not measured." (D3)

The numbers are quoted through the claims module, not typed by hand (section 5).

**Supported:** a cross-fitted SNMM fit inside one of those two keys, with 2 realized folds, at
least 11 splits and at least 500 units.

**Still experimental**, each with the generated reason:

- 3 or 4 folds with repeats >= 11: "Nearest row: G42.repeated (structural-nested-mean-few-folds),
  differing on options (outer_folds=3). The fit's splits have 3 folds; the nearest row's study
  measured repeated fits of 2 folds only."
- 5 or more folds with repeats > 1: same, `outer_folds=5`. Theory holds, but nothing was
  measured, as the plan rev 3 said.
- 2 folds x 11 at n < 500: "... differing on options (units). The fit has 300 units; the nearest
  row's study measured no fewer than 500." The study's `CLAIM_SCOPE` says the defect is larger
  below 500.
- three_level and any other treatment key, dose, three nodes, categorical, weighted, clustered:
  "differing on treatment" (or on weighting or dependence). The three_level law was measured, but
  its base key has no row even at 10 folds, so a repeated row there would license a fit whose
  single-split version is experimental on the strength of one blip. Recorded as a limit.
- 2 folds with fewer than 11 splits stays refused (`_refuse_few_fold_split`), unchanged. The
  `repeats` range is defence in depth: if `_MIN_REPEATS` ever drops, the label does not follow
  it silently.

**Refusal text.** No new refusal. The few-fold refusal message and its row in the refusals table
of `structural-dynamic-effects.md` replace the pilot figures (0.942 and 0.931 against 0.951 and
0.948) with the primary's: unfixed 2-fold G2 offsets of -0.0064 (GLM) and -0.0142 (spline) at
n = 500, against 10 folds. They also say that the repeated route at 2 folds is measured and
supported on the `G42.repeated` keys.

### 4.3 Consistency note

Other repeated rows (`C05.repeated`, `C11.repeated`, the `G41` repeated rows, `AI.*.repeated`)
key only `repeated`. These SNMM options are scoped to SNMM because only the SNMM refuses few folds
and has a measured few-fold defect. Do not retrofit them elsewhere in this row. The D7 audit
(the plan rev 3) owns the other estimators.

## 5. Documentation

Run `python -m tests.docs_impact --worktree --body-file <draft>` and `nox -s docs` before
handoff.

- **Evidence page** `docs/technical-reference/method-evidence/structural-nested-mean-few-folds.md`.
  Its level-one heading is the record name in sentence case. Its sections:
  - claim and scope;
  - design (arms and roles, laws, bands, R and the sizing chain, seeds);
  - gates as declared, with links to the module functions;
  - generated blocks between sentinels, which `python -m tests.studies.evidence.document` fills
    from `verdicts.csv` through a new decision branch: the G1 cell table per arm and n
    (passing/total, coverage range, CP range, width ratio), the G2 table, the witness table, the
    actions table, the constants table;
  - descriptive readings (no-spread, mean rule, `between_df`, the threshold and stratified pilot
    arms, the redraw difference-in-differences), labelled descriptive;
  - a measured-values table resolved through the claims module;
  - limitations, including the D1 transfer sentence and the trust boundary of section 2.3.
- **Placement.** Rule 1 of "Adding a method row" puts a cross-cutting option in its option's
  family, so the page goes in the "Cross-fitting and CV-TMLE" toctree of
  `method-evidence/index.md`. The grid row goes in that family. Plan review should confirm this
  against the alternative, the longitudinal family beside `structural-nested-mean`.
- **Grid row** in `validation-grid.md`. The decision kind derives its columns from `verdicts.csv`:
  - canonical implementation: "none claimed; paired against `cleverly`'s ten-fold fit on the
    same draws";
  - accuracy vs known truth: "192/192 gated cell tests pass the cell rule (exact 99% coverage
    interval inside [0.92, 0.98]) at 7,200 fits per cell";
  - `cleverly` vs canonical: "0/0 external comparisons; 4/4 paired offset tests (G2) pass";
  - theory properties: "6/6 declared witnesses fail as declared; aggregation alone repairs the
    split (no-spread variant)";
  - design: "7,200 kept fits x 48 cells per arm, n = 500 and 2,000, six laws";
  - limitations.

  `test_method_evidence`'s "one row per registered study" test reads `evidence_slugs()`. A new
  decision-grid check derives and compares those strings, and the standard grid derivation is
  not touched.
- **Matrix** `docs/technical-reference/index.md`: the "Structural nested mean model" row
  (line 42) adds "gated [few-fold decision study](...)".
- **`docs/technical-reference/evidence.md`**: the SNMM row (line 599) names the decision record
  under its repeated-sampling column.
- **Technical-reference SNMM page** `structural-dynamic-effects.md`:
  - "Repeated splits" (lines 264-265): replace "A repeated fit reads `experimental` on its
    splitting" with the supported scope and the reasons above;
  - "Support label": the new options;
  - "Refusals" row (line 414): primary figures;
  - "Validation": a W12 row for the label tests (section 6.3) and a paragraph on the decision
    record.
- **User guide** `docs/user-guide/longitudinal-estimators.md` line 291: "A repeated fit reads
  `experimental`, since no registered study covers it" becomes the supported scope.
- **Release notes** `release-notes-0.2.11.md` lines 117-119 if 0.2.11 is still unreleased when
  this lands (it is untagged today), else the next version's notes. Text: "A
  `StructuralNestedMean` fit of two folds and at least 11 splits at n >= 500 reads `supported` on
  the two-node binary and covariate-feature keys; other repeated fits read `experimental`, and
  the reason names the fold count, the split count or n." Also add the evidence-framework note
  under development changes.
- **Development docs:**
  - `method-benchmarking.md`: new section "Decision studies". It states what one commits, how the
    fast suite recomputes it, the unit table, the citation rule, gated-only, no shortfall route,
    constants, and the registration command.
  - `testing-strategy.md`, "The two checks": decision records are recomputed from their decision
    files.
  - `architecture-invariants.md`, under Validation and evidence: "A decision record licenses only
    what a declared action names". *Reconsider when* the framework's property families can express
    paired-against-own-arm gates.
- **Generated pages:**
  - `red-cells.md`: regenerated, with the record listed as gated with no red;
  - `navigation`: no off-grid entry, since the record is on the grid.
- `tests/studies/evidence/descriptions.py`: plain-English entries for every arm, variant, law,
  band, unit kind and action of the record.
- `tests/docs_map.py`: the new modules join an area (evidence framework; SNMM).
- Plans repo: `guide/studies.md` gains a short "Decision studies" paragraph that points to
  `method-benchmarking.md`. That is a separate plans PR.

## 6. Tests

All new modules that read committed artifacts go in `tests/tiers.py` `ONCE`.

### 6.1 Framework controls on a toy decision record (fast, `tests/unit/test_decision_records.py`)

A fabricated two-law, two-arm decision study in `tmp_path`: a tiny declared module, kept tables,
`decision.json`, `verdicts.csv`, `manifest.json`. Each control must make the check fail:

1. **Decision edited to pass while the cells fail.** Lower one gated cell's coverage below 0.92
   in the kept table, keep `decision.json` and `verdicts.csv` saying `pass`. The recomputation
   disagrees on that cell, on G1 and on the action. The manifest check also fails.
2. **Decision edited, cells intact.** Flip `g2.<witness>.pass` to `true` in `decision.json`.
   The comparison fails, naming `decision.json`.
3. **`verdicts.csv` edited.** A status flipped fails both the hash and the recomputation.
4. **Cited cell missing.** A row citing `<slug>:g1/arm/lawX/n500/5-10` (no such unit) fails
   resolution, and so does a stem that ends inside a name (`g1/glm_k2`).
5. **Cited cell red.** A row citing a descriptive unit, or a G1 cell that fails, fails the
   greenness test.
6. **Row without its action.** A row citing G1 cells but not `action/...` fails. So does a row
   whose action value is not in `licenses`.
7. **Gate flipped.** Monkeypatch the toy `G2_MARGIN` from -0.005 to +0.01. The declaration
   snapshot differs from the manifest and fails. Separately, with the manifest re-written, the
   recomputed action changes and disagrees with `decision.json`.
8. **Witness neutralized (nonzero witness, CLAUDE.md).** Replace the toy `draw0` variant with
   the repeated arm's own interval. The witness passes G2, `inconclusive` becomes non-empty, and
   the licensing check fails.
9. **Truth enters.** Add 0.05 to the toy law's truth. Coverage moves and the recomputation
   disagrees. This guards against a recomputation that reads the stored `covered`.
10. **Seed.** Shift a kept row's `draw` index by one. The `k_eff` redraw check fails.
11. **Kind purity.** A `DecisionRecord` that sets margins, a comparator, or an empty
    `licenses` key fails construction.
12. **Inconclusive record licensing.** A record with `inconclusive != []` cited by a row fails.
13. **Ledger.** A failing gated unit appears as a red row and needs an owner. A failing
    descriptive unit does not.

### 6.2 The real few-fold record (`tests/unit/test_snmm_few_folds_record.py`, ONCE)

- Manifest hashes. Declaration equality. Constants (`_MIN_SINGLE_SPLIT_FOLDS == 5`,
  `_MIN_REPEATS == 11`).
- The full recomputation (section 2.3) equals `verdicts.csv`, `decision.json` and the gate
  columns of `cells_final.csv`. It reads one arm at a time with gate columns only and
  categorical keys, and builds G2 pairs per `(arm, reference)` at n = 500 only. Target: under
  1.5 GiB over the worker start and about 30 s. If the measured rise is over 1.5 GiB, split the
  test by arm (parametrized, one `xdist_group`) or list it in `HEAVY` with its rise.
- Sizing chain to R = 7,200 (or its consistency fallback).
- The `k_eff` redraw on 96 draws. Its cost is one data draw and one `node_information` per draw,
  with no learner.
- Real-data mutation controls, done in memory, not on disk:
  - flip the `covered` truth for 5% of one gated cell's rows: the cell and the action change;
  - shift `G2_MARGIN` to 0: glm_k5 and spline_k5 fail G2 (their lows are -0.00097 and -0.0024),
    and `action/single_split` changes;
  - drop the spread term (use `nospread` as the shipped arm): it still passes. Recorded as the
    `repair_credit = aggregation` reading, not as a control. A control must fail, and this one
    cannot.

### 6.3 Support key and rows

- `support_cases.py`: one case per new row and evidence slug. `G42.repeated` uses r04 and
  `G42.repeated_covariate_feature` uses additive, both at 2 folds x 11, n = 500, GLM, read
  through the real `classify_structural_fit`. The cases also cover the other evidence slug, as
  `test_each_row_has_a_case_for_each_evidence_slug` requires.
- `test_structural_support.py` (W12), each with its reason text:
  - supported at 2 x 11, n = 500;
  - supported at 2 x 13 and at 2 x 12 (the even split count, D3);
  - experimental at n = 499;
  - experimental at 3 x 11, 4 x 11, 5 x 11 and 10 x 11;
  - experimental at 2 x 11 on three_level;
  - experimental at 2 x 11 weighted and clustered;
  - a capped split (10 requested, 3 clusters, repeats 11) reads `outer_folds=3`.
- Mutation controls. Each must fail when its condition is removed:
  - remove `units` from the `G42.repeated` key: the n = 300 fit reads `supported`;
  - remove `outer_folds`: the 5-fold repeated fit reads `supported`;
  - make `repeats` an equality option: the 2 x 13 fit reads experimental (pins the range
    semantics);
  - read `n_folds` instead of the realized count: the capped-cluster case reads `outer_folds=10`.
- `option_covered` and `range_reason` doctests and unit tests for `units` and `repeats`. A
  boundary witness: 500 is covered and 499 is not.
- Existing gates that must keep passing: `test_no_two_longitudinal_rows_cover_the_same_fit` (the
  new rows differ on `splitting` from the `G42` rows), the citation tests, the dispositions table
  (no positive red row), and the sweep and plotting matrices if they enumerate SNMM keys.

## 7. Effort and risks

Honest effort, in agent working days with reviews:

| part | days |
| --- | --- |
| framework kind: dataclass, registry union, manifest writer and reader, unit table, citation and greenness tests, red-cell ledger branch, constants, seed-audit hook, controls on the toy record (section 6.1) | 2.0 to 2.5 |
| few-fold adapter, memory-bounded recomputation, sizing chain, `k_eff` redraw, registration (`verdicts.csv`, `manifest.json`), real-record tests; D4 `draws.csv.gz` from the checkpoint branch +0.5 | 1.0 to 1.5 |
| support-key options, two rows, support cases, label tests and controls | 1.0 |
| docs: evidence page with generated blocks, grid derivation for the decision kind (the gnarliest part: `test_method_evidence` is 6,478 lines), matrix, evidence.md, SNMM page, user guide, release notes, `method-benchmarking`, invariants, descriptions, claims, docs-impact, `nox -s docs` | 1.5 to 2.0 |
| plan review, implementation review, CI fixes (tiers, budget, memory) | 1.0 to 1.5 |
| **total** | **6.5 to 8.5** |

Two PRs, stacked on the few-fold results PR, which must merge first (it also carries the D9 (b)
library change):

- PR-A: the kind and the few-fold registration, with no label change;
- PR-B: the key options, the rows and the label docs.

F10 (section 8) is PR-C, at +1 to 1.5 days.

Risks:

- **D1 transfer.** The main scientific risk. One estimand per law licenses a whole fit. It is
  mitigated by theory, by the worst-case choice of estimand, by citing the base study and by a
  stated limit, but it is still an extrapolation. If a later study of levels and contrasts reads
  red, the row goes and the label falls back.
- **Framework creep.** A second evidence kind tends to grow toward the first. Keep it narrow: no
  emulated standard artifacts, gated-only, no shortfall route, licensing only through declared
  actions, a fixed unit grammar. Review against that list.
- **Precedent.** Decision studies are cheaper to declare than standard records. The kind must
  not become a way around the framework's calibration rules. Mitigations:
  - the record requires witnesses that must fail, a recorded design review (the plans review
    files) and empty inconclusive;
  - `method-benchmarking.md` says a decision record fits when the claim is a *decision* (a
    floor, a paired non-inferiority against the shipped default, a constant), not an absolute
    calibration claim the standard properties already express.
- **CI cost.** About 30 s and, if done naively, 5 GB. Streaming per arm is a requirement, not an
  optimization. The 216 MB of kept tables are read once per CI run in the `once` tier.
- **Float drift.** CP intervals and `norm.ppf` go through floating library versions. Use
  tolerances on floats and exactness on counts and statuses. Flip-prone variant `covered`
  values (about 0.002 expected flips over two million rows, per the `slim` docstring) touch
  only descriptive variants, so the comparison of variant G2 readings needs a tolerance of a
  few pairs, or variants compared at the status level only.
- **Trust boundary without D4.** Admission and failure counts are aggregates. This is mitigated
  by consistency checks and the seed audit. D4 closes it.
- **Dependency on F10.** The bands are centred on F10's floor and use its tuning. If F10 is ever
  regenerated with another floor, this record is stale. `depends_on` plus a test that
  `REGISTERED_FLOOR` equals F10's recomputed floor makes that visible (simplest with section 8).
- **Spline efficiency cost.** It is not a validity risk. Users choosing 2 x 11 with flexible
  learners at n near 500 get intervals up to 13% wider than 10 folds. The limits say so. 10 folds
  remains the default and the cheaper valid choice.

## 8. Should F10 (cell floor) become a decision record?

Yes, as PR-C after the kind lands, not as row evidence. Reasons:

- It sets a library constant (`CELL_INFORMATION_FLOOR = 5`) that every supported SNMM fit sits
  behind. The few-fold record's bands and its inconclusive check read that floor.
- Its only fast check today (`test_registered_primary_sets_the_shipped_floor`) recomputes
  statuses from the committed cell *readings*, so it trusts their coverage counts. As a decision
  record it recomputes from `primary/kept.csv.gz` (28 MB) and the committed chunks (full layout:
  59 MB, so admission is recomputable without D4), and hash-pins everything.
- It uses `constants` and `depends_on` (section 2.5), so the few-fold record's dependency on its
  floor becomes a checked relation.

It licenses no support row, so it joins `EXEMPT_STUDIES` with the reason "sets a refusal constant
and licenses no label". Effort: 1 to 1.5 days, mostly its adapter (boundary and confirmation
stages) and its page. It is a stand-alone improvement. If PR-C slips, PR-A and PR-B do not depend
on it, except for the `depends_on` check, which then reads F10's `decision.json` floor as a pinned
value.

## 9. Comparison

| | (a) standard record, truth rows reported-only | (b) decision record (this plan) | (c) document only |
| --- | --- | --- | --- |
| instrument | the framework's truth rows and calibration property rule, which the study never declared. G2 (paired against the shipped 10-fold arm, margin -0.005) has no framework analog: paired rows are against an external implementation with margin -0.025. Witnesses that must *fail* G2 have no analog. The k_eff band admission and crediting have no analog in `replicates` | exactly the declared instrument | exactly the declared instrument, unrecomputed by the label system |
| post-hoc risk | high. Truth rows and the SE band must be declared reported-only after the result, or they publish red (section 0: most single-split cells, including the 10-fold references that `G42.two_nodes` already supports) | none: snapshot, recomputation and pre-run declaration | none |
| statistical strength of the label | weaker than (b): loses G2 or mis-maps it | full declared strength, recomputed from fits on every CI run | no label |
| user-visible result | `supported`, on an instrument that is partly post hoc | `supported` on the two measured keys, `experimental` elsewhere with a precise reason | `experimental`, with a reason that can cite the study ("measured, no support row") |
| effort | 4 to 7 days: reshape 2.4 million kept rows into replicates, invent scenario and property mappings, plus owners for the red rows it creates | 6.5 to 8.5 days, plus 1 to 1.5 for F10 | about 0.5 day: page section, SNMM docs, release note, reason text |
| reuse | none: the next decision study hits the same wall | F10 now, and the D7 audits of LTMLE, SDR, IPSI and TMLE at 2 folds are likely decision studies | none |

On statistical merit, (b) is the only option that both licenses the label and keeps the
instrument as declared. (a) is strictly worse than (b): it is post hoc, loses G2, and publishes
red verdicts on supported configurations. (c) is fully honest and cheap, and the right answer
whenever the claim behind the row (D1) is not accepted. On engineering merit, (b) costs about
7 days. That buys F10's stronger check, a constants binding, and a route for the likely D7 audit
studies. Spent only to flip one label, it would be expensive.

## 10. Open decisions for Eric (recommended first)

- **D1 transfer:** license the whole repeated fit (blips, reference mean, levels, contrasts) on
  the measured keys, citing both studies with the stated limit (recommended); or do not license,
  and do (c).
- **D2 covariate-feature key:** add `G42.repeated_covariate_feature` from the additive law's
  cells under the pooled G2 (recommended); or license the two-node binary key only.
- **D3 split count:** `repeats >= 11`, odd and even, as a range (recommended: the median rule
  stays valid as S grows, and the limits say only 11 was measured); or 11 only.
- **D4 draws table:** commit `primary/draws.csv.gz`, derived from the checkpoint chunks with
  their digest checked, so admission and failure shares recompute (recommended); or accept the
  aggregate trust boundary.
- **D5 F10:** register the cell-floor study as a decision record in PR-C (recommended); or leave
  its hand-written check.
- **D6 grid family:** "Cross-fitting and CV-TMLE" by the placement rule (recommended); or the
  longitudinal family beside `structural-nested-mean`.
