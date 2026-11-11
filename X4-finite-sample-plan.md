# X4-finite-sample plan: the `both_correct__n_2000` cell of `longitudinal-sdr`

Planner: Opus (high), 2026-11-11. Code at cleverly-tmle `3fa0ff10` (origin/main). Probe scripts
and their outputs are in `/tmp/claude-0/x4probe/` on the planning VM (`current.py`, `verify.py`,
`timing.py`, `search.py`, `describe.py`, `pilot.py`, `*.json`, `*.csv`). They are not committed.
No library code changes.

## 1. Summary

The red cell is a design error of the study, not an estimator defect. On the family law the cell's
n of 2,000 sits below the exact-law tail size of its own quantity ($n_\kappa$ = 2,326), so the
project's Wald-regime rule (X39, `WALD_REGIME_FACTOR` 2) would never gate a Wald interval there.
The recommended fix is route (b): keep the law, and declare every Wald-gated cell of the family
at the smallest n on a 400 step with $n \ge 2 n_\kappa$. That moves exactly two cells,
`both_correct__n_2000` and `P_C__n_2000`, to n = 4,800. Every other family cell, the controls and
the law stay as committed. A pilot on probe streams reads coverage 0.942 and 0.9475 at n = 4,800,
and the two new cells pass together with probability 0.995 at 1,500 replications each.

## 2. The diagnosis, verified

Every number below was recomputed in this session (`current.py`, `verify.py`).

| quantity | value |
| --- | --- |
| always-path cell W=1, A1=1, C1=1, L2=1, A2=1, C2=1 | probability 0.5 x 0.25 x 0.75 x 0.25 x 0.25 x 0.25 = 0.001465, so 2.93 rows at n = 2,000 |
| its inverse weight | 1 / (0.25 x 0.75 x 0.25 x 0.25) = 85.3 |
| its share of the EIF variance | p w^2 Q(1-Q) = 0.001465 x 7,282 x 0.1875 = 2.00 of 7.40, so 27% |
| draws where that cell is empty or all its Y are equal | 528 of 1,000 diagnostic draws (analytic 0.538); SDR coverage 0.835 there, 0.979 in the other 472 |
| registered cell, coverage by SE quartile | 0.824, 0.856, 0.976, 0.988; corr(estimate, SE) 0.285 |
| same at n = 8,000 | 0.892, 0.988, 0.972, 0.948; coverage 0.950 |
| empirical SD over EIF SD | 0.0687 / 0.0608 = 1.13 at n = 2,000; 0.0309 / 0.0304 = 1.02 at n = 8,000 |
| kappa of the contrast's EIF | 146.36, $n_\kappa$ = 2,326 (arms: never 1,484, always 5,853) |
| $n_\kappa$ of each pattern's exact-law curve | both_correct 2,326; P_A 84; P_B 150; P_C 1,572; P_D 730 |
| $n_\kappa$ of the controls' curves | node-2 both-wrong 190; LTMLE P_D 623 |
| the other static law (`discrete_law_longitudinal.py`) | $n_\kappa$ 346 |
| x4 diagnostic | SDR and LTMLE both cover 0.903 on the same 1,000 draws |

With saturated cell means, a degenerate always-path cell has a zero residual, so the plug-in
influence-curve variance drops the 27% that cell carries. The estimate and its SE then move
together. The n = 2,000 cell is below even $n_\kappa$, and the n = 8,000 cell is at 3.4
$n_\kappa$ and covers 0.950. P_C at n = 2,000 sits at 1.27 $n_\kappa$ of its own curve; it passed
at 0.933, but its lowest SE quartile covers 0.840. The diagnosis stands as stated in the brief.

## 3. Routes weighed

| route | what changes | merit | verdict |
| --- | --- | --- | --- |
| (a) new family law, quarter-grid search with the tail criterion | all 11 fit sets, the controls' limits, the design test | in-regime cells at n = 2,000, but the search lands on milder laws: the best laws cut the largest inverse weight from 85 to 42.7 or 14.2 | rejected: it weakens the law, the change the project's best-option rule forbids (X39 rev 4: "no law is weakened"; AGENT-BRIEF never-game list) |
| (b) keep the law, Wald-gated cells at $n \ge 2 n_\kappa$ | two cells move to n = 4,800 | the X39 precedent exactly (rev 4.3, Q-E3, C1: "a stricter regime, not a weaker test"); keeps the heavy law that stresses the SE; outcome-blind; named in the owner's closing text | recommended |
| (c) estimator-side small-sample correction | the SE of `SDR` | no correction fixes this without changing the estimator or its learner: see below | rejected |
| more replications at n = 2,000 | R | the true coverage near 0.91 is the problem, not its resolution | rejected (buys budget) |
| a wider gate | margins | moves a threshold to turn a row green | rejected |

**Why (c) cannot help.** The correct outcome regression in this cell is the test's saturated
`CellMeans`, so a degenerate cell has fitted value equal to its outcomes. Any plug-in variance
(empirical IC, or Bernoulli $\hat Q(1-\hat Q)$) is zero there too. A nonparametric bootstrap
resamples the same degenerate cell and also reads zero, and the project licenses no bootstrap for
a cross-fitted fit (X20). Shrinking the cell mean changes the point estimate and is a learner
choice, not an `SDR` property. A warning when an estimated tail size exceeds n would be blind in
exactly these draws, because the empirical IC kurtosis also misses the degenerate cell. A
mechanism-only diagnostic (n times the smallest estimated path probability) would see it, but it
is a separate feature that would not close the cell; section 9 lists it as an optional follow-up.

**Why (b) over (a).** Both routes give cells at the edge of the Wald regime that cover about
0.94 (section 4). Route (b) keeps the law whose sparse path makes the cell a hard test of the
influence-curve SE, keeps every passing cell and both controls as committed, and moves only the
two cells the rule names. Route (a) changes every family result for a law chosen from many local
optima. The rule of (b) is the project's own rule for the same symptom, applied as written.

## 4. Feasibility

### 4.1 The rule and the sizes (route b)

A cell whose Wald coverage is gated (`both_correct` and `P_C`, the exact-ratio patterns) runs at
the smallest multiple of 400 with $n \ge 2\,n_\kappa$, where $n_\kappa$ is X39's
`Tail.n_kappa`: the larger of $n_\kappa$ of the contrast's EIF and $n_\kappa$ of the cell's own
exact-law curve, with `C_KAPPA` 0.25 (`tests/long_horizon_sampling_sd.py:kappa`, `n_kappa`).
The bias-only cells (`P_A`, `P_B`, `P_D`) and the controls gate no Wald interval, so the rule does
not move them. Their curves read $n_\kappa$ 84 to 730 anyway, all at most 1,000.

| cell | $n_\kappa$ (EIF, own curve) | 2 $n_\kappa$ | declared n |
| --- | --- | --- | --- |
| `both_correct` small | 2,326, 2,326 | 4,652 | **4,800** (was 2,000) |
| `P_C` small | 2,326, 1,572 | 4,652 | **4,800** (was 2,000) |
| `both_correct`, `P_C` large | as above | 4,652 | 8,000, unchanged |
| `P_A`, `P_B`, `P_D` | not Wald-gated | | 2,000 and 8,000, unchanged |
| both controls | not Wald-gated | | 2,000, unchanged |

At n = 4,800 the always-path cell holds 7.0 rows, and it is degenerate with probability 0.177
(0.538 at 2,000).

### 4.2 Pilot on probe streams

The pilot drew `sdr_law.sample(n, 300_000 + r)`, a range no declared stream reads, with
`sdr_family_fit` exactly as the study fits.

| cell | draws | coverage | SE ratio | bias / SD | coverage by SE quartile |
| --- | ---: | ---: | ---: | ---: | --- |
| `both_correct`, n = 4,800 | 2,000 | 0.942 | 1.005 | -0.012 | 0.842, 0.978, 0.980, 0.968 |
| `P_C`, n = 4,800 | 2,000 | 0.9475 | 0.986 | 0.011 | 0.888, 0.974, 0.988, 0.940 |
| `P_C`, n = 3,200 (own curve only, not proposed) | 2,000 | 0.942 | 0.992 | 0.007 | 0.850, 0.984, 0.982, 0.952 |

### 4.3 Pass probability and replicates

The coverage clause passes when the 99% Clopper-Pearson lower bound is at least 0.90: at least
925 of 1,000, 1,380 of 1,500, or 1,835 of 2,000 covered. The probabilities below average the
binomial pass probability over a Jeffreys posterior for coverage from the pilot (point value in
brackets).

| R per new cell | `both_correct` 4,800 | `P_C` 4,800 | both new cells |
| --- | --- | --- | --- |
| 1,000 | 0.9665 (0.989) | 0.9931 | 0.960 |
| **1,500** | 0.9952 (1.000) | 0.9995 | **0.995** |
| 2,000 | 0.9989 | 0.9999 | 0.999 |

The bias clause needs $|\bar b| / SD \le 0.25 - 2.576/\sqrt R$ (0.169 at R = 1,000). The pilot
reads 0.012, so it passes with probability above 0.9999. The SE screen is (0.1, 10). The other
nine family verdicts are inherited unchanged, so the family-wise pass probability is that of the
two new cells. Declare **R = 1,500** for the two new fit sets: R = 1,000 meets 0.95 only
narrowly (0.960). The brief's sizing rule sets R before declaration from the probe, which is not
buying a pass.

### 4.4 Route (a) for the record

`search.py` ran the X4 6.8 objective (maximise the smaller control limit at n = 2,000, floor 3)
by hill climbing over all 50 quarter-grid entries, with 8 to 16 restarts per scope. Every law
below keeps all five patterns exact (errors below 5e-15).

| scope of the tail constraint | best min limit | $n_\kappa$ contrast, P_C | largest inverse weight | sparsest regimen cell at n = 2,000 | truth |
| --- | --- | --- | --- | --- | --- |
| none (shipped law) | 4.535 | 2,326, 1,572 | 85.3 | 2.9 rows | -0.0625 |
| contrast and P_C (from the shipped law) | 5.14 | 993, 649 | 42.7 | 5.9 rows | 0.03125 |
| contrast, both arms, all five patterns | 4.89 | 227, 99 | 14.2 | 17.6 rows | 0.0 |

A pilot of the first constrained law at n = 2,000 (1,000 draws) read coverage 0.943 for
`both_correct` and 0.953 for `P_C`. So (a) is feasible and would pass, but only by lightening the
law, and the unconstrained optimum drifts to a null contrast with weights of 14. The original
search script is not in either repository's history (both clones were shallow; the plans repo's
`X4-progress.md` records only "quarter-grid search; control limits 4.535 and 4.578"). If the owner
chooses (a) anyway, use the "contrast and P_C" scope, rerun all 11 fit sets, recompute
`CONTROL_LIMITS` and `FAILURE_PROBE`, and declare a new seed tag for the family.

## 5. Study design for the rerun

**Cells.** Two new fit sets, `sequential_double_robustness/both_correct__n_4800` and
`sequential_double_robustness/P_C__n_4800`, 1,500 replications each, on the unchanged law. The
retired cells `both_correct__n_2000` and `P_C__n_2000` leave `FIT_SETS`, `PROPERTY_CELLS` and the
published summary. No other cell's design changes.

**Seeds.** `_seed(family, label, replicate)` hashes `("property_sample", family, label,
replicate)` through `stream_seed` with the study's `RESAMPLING_SEED`. The new labels have never
been drawn, so the new cells read fresh streams with no seed-tag change. The study seeds stay
20261081 and 2026108101, and `test_no_two_families_share_a_declared_stream` still holds. The
design probe of section 4.2 read seeds 300,000 to 301,999 of `sdr_law.sample`.

**Pre-declaration steps.** Run `failure_probe` on streams 0 to 1,999 of the two new fit sets and
record the counts in `FAILURE_PROBE`. Rerun the section 4.2 probe from a committed script (or
record its numbers as "a record, not a check" beside `DESIGN_PROBE`). Commit the declaration,
push the branch (run guard), then run.

**Regeneration scope.** The testing strategy allows a targeted rerun only under a fixed design,
and a re-declared size is a design change. The compliant route is therefore a complete Python
regeneration with the committed reference rows:
`python tests/canonical/longitudinal_sdr/regenerate.py --skip-reference`. Its other fit sets
redraw the same seeds and should reproduce their committed rows up to library rounding. The
orchestrator's "only the family" route needs a targeted-regeneration record and a new
family-scoped path in `tests/canonical/regenerate.py`; it is open question 1.

**Compute.** One SDR fit takes 0.047 s at n = 2,000, about 0.10 to 0.16 s at n = 4,800 and 0.11 s
at n = 8,000 on this VM. The two new fit sets cost 3,000 fits, about 0.1 CPU-h; the failure probe
4,000 fits, about 0.15 CPU-h. A complete Python regeneration costs about 9.5 CPU-h (the budget
that X4-progress.md records), about 3 h wall on 4 vCPUs, run once, last, in the background.

**Comparator.** The family has no R pairing. `lmtp` 1.5.4 pairs only the five primary scenarios,
and gates G1 and G2 read `discrete_law_longitudinal.py` and `discrete_law_survival.py`
(`tests/canonical/longitudinal_sdr/gates.py`). No R run, no Docker phase and no reference or
container hash changes, so `tests/canonical/provenance-revisions.md` needs no row.

**Declared red-cell route** (in the study docstring before the run). If both new cells pass,
`X4-finite-sample` closes and leaves every ledger. If a new cell is red, it is diagnosed under the
brief's reading rule: a finite-sample red (SE-ratio interval contains 1, coverage consistent with
0.95, no defect) keeps the owner `X4-finite-sample` with the new cell and a new reading; any other
red is a defect suspect and gets fixed and re-declared. No size, R, margin or law moves after the
reading.

**Linear-remainder check.** No interval or estimator changes. `SDR` was screened "not exposed"
(`PLAN-SCREEN-LINEAR-REMAINDER.md`).

## 6. Files the change touches

| file | change |
| --- | --- |
| `tests/studies/canonical_longitudinal_sdr.py` | replace `SDR_SIZES` with per-pattern sizes (two-size patterns (2,000, 8,000); `both_correct` and `P_C` (4,800, 8,000)) and a per-fit-set replicate count; `PROPERTY_CELLS`; the red-cell route paragraph records the re-declaration under the 2026-10-07 red-cell rule (a cell outside the Wald regime measured the wrong thing), what changed and why, citing the owner's closing text |
| `tests/studies/longitudinal_sdr_properties.py` | docstring table and rule text; `FIT_SETS`, `declared_cells`, `sequential_double_robustness_verdicts`, `PROPERTY_GROUPS`, `_sdr_rule` read the per-pattern sizes; the two-size clause keeps (2,000, 8,000); a `WALD_GATED_STEP = 400` constant beside the sizes |
| `tests/studies/evidence/descriptions.py` | `CELLS` for the family uses the per-pattern sizes (now `for size in (2_000, 8_000)` for every pattern) |
| `tests/unit/test_longitudinal_sdr_design.py` | `FIT_SET_SIZES`; `FAILURE_PROBE`; docstring; the new tail-size test and its witnesses (section 7); the probe record |
| `tests/discrete_law_longitudinal_sdr.py` | docstring only: record the tail sizes and that the Wald-gated cells run at 2 $n_\kappa$. Tables unchanged |
| `tests/diagnostics/x4_both_correct/run.py` | keep: the law is unchanged, so it reproduces. Rewrite the docstring as the below-tail-size reading at n = 2,000 that set the rule. Optionally add the degenerate-cell split (re-derived from the seeds, no refit) to `reading.csv` |
| `tests/unit/test_sdr_shortfall_reading.py` | rename to `test_sdr_below_tail_size_reading.py`; delete `test_the_owned_cells_are_the_red_ones` and `test_the_both_correct_cell_fails_on_coverage_alone` (they read retired cells; the red-cell ledger test covers the band); keep the LTMLE-shared test |
| `tests/studies/evidence/red_cells.py` | delete the `X4-finite-sample` entry (line 648) if both cells pass |
| `tests/studies/evidence/support_dispositions.py` | remove `X4-finite-sample` from `LIMIT_OWNERS` and its `DISPOSITIONS` row (line 713) |
| `src/cleverly/_support_rows.py` | remove the `X4-finite-sample` line from `MEASURED_LIMITS["G23.in_sample"]` (line 2505); the band line stays |
| `tests/canonical/longitudinal_sdr/*` | regenerated artifacts and manifest |
| `docs/technical-reference/method-evidence/sequentially-doubly-robust-estimation.md` | regenerate the generated tables (`python -m tests.studies.evidence.document --slug longitudinal-sdr`); rewrite the family paragraph (sizes and the tail-size rule), the red-cell section (one red cell, the band), the "both_correct at n = 2,000" subsection as a stated limit with the diagnostic's numbers, and the Limits row "two property cells are red" |
| `docs/technical-reference/method-evidence/red-cells.md` | regenerate (`python -m tests.studies.evidence.red_cells`) |
| `docs/technical-reference/evidence.md` (line 509) | "54/56 cells ... Two cells are red under `X4-finite-sample` and `band-finite-sample`" to the new count and the band owner alone |
| `docs/technical-reference/method-evidence/validation-grid.md` (line 106) | the cell count; `tests/unit/test_method_evidence.py` checks it |
| `docs/roadmap.md` | delete the `X4-finite-sample` paragraph (line 517) and owner row (line 554) |
| `tests/canonical/clause-bindings.csv` | rerun the `property-differential` job; refresh with `--bindings`/`--write` only if a longitudinal-sdr clause loses its witness |
| `tests/prose-report.md` | `python -m tests.prose`, judge each finding, `--update`, record `accepted:` reasons |

Checks: `ruff format` and `ruff check` over the tree, mypy, targeted tests
(`test_longitudinal_sdr_design.py`, `test_sdr_below_tail_size_reading.py`,
`test_red_cell_ledger.py`, `test_method_evidence.py -k sdr`, the support-row and disposition
tests), the fast suite in the background, and `nox -s docs`.

## 7. Witness and mutation control for the new guard

Add `test_each_wald_gated_cell_runs_at_twice_its_tail_size` to the design test. For each
Wald-gated pattern it computes $n_\kappa$ of `sdr_law.eif(ESTIMAND)` and of `_exact_fit`'s
influence curve, and asserts the declared small size is the least multiple of 400 at or above
twice the larger. Three witnesses keep it from being vacuous. First, the retired size fails the
rule for both cells (2,000 < 4,652), so the rule binds on this law. Second, the own-curve-only
variant gives 3,200 for `P_C`, not 4,800, so dropping the EIF term from the maximum fails the
test. Third, the pinned values ($n_\kappa$ 2,326 and 1,572, kappa 146.36) fail if a curve is
swapped or `C_KAPPA` moves. A record lists $n_\kappa$ of the bias-only cells and the controls
(84, 150, 730, 190, 623) to show the rule leaves them where they are.

## 8. Order of work

1. Code and design-test changes (section 6, first five rows); failure probe; probe record.
2. Declaration commit; push; `regenerate.py --skip-reference` once, last.
3. Artifacts commit; generated pages; ledger, support and roadmap removals (or the declared
   owner route if red); prose ledger; checks; independent review of the run.

## 9. Risks and open questions

1. **Regeneration scope (decision for Eric).** A complete Python regeneration is the rule-compliant
   route (about 9.5 CPU-h). A family-only targeted rerun saves about 9 CPU-h but needs new harness
   code, a targeted-regeneration record and a ruling that a size re-declaration of two new cells
   fits the "fixed design" condition. Recommend the complete regeneration.
2. **Appearance of relabelling.** `both_correct__n_2000` leaves the summary and
   `both_correct__n_4800` enters. The defence is that the size comes from an exact-law,
   outcome-blind project rule fixed before any new reading, the owner text names a re-declared
   size, and the n = 2,000 reading stays published through the diagnostic as a page limit.
3. **Residual shortfall at 2 $n_\kappa$.** Coverage near 0.942 is a real finite-sample effect
   above the 0.90 floor; R = 1,500 keeps a false red below 1%.
4. **A complete regeneration on a newer stack** could move a cell elsewhere in the study near its
   boundary. Read any change against the stack difference recorded in `generated_with`.
5. **The study docstring's "no law or size moves after a verdict."** The declaration must cite the
   2026-10-07 red-cell rule and the owner's closing text explicitly.
6. **Optional follow-up, not in this fix.** A user-facing, outcome-blind sparsity diagnostic for
   longitudinal fits (n times the smallest estimated regimen-path probability, or the largest
   inverse weight over n), since the IC SE undercovers here and nothing warns the user. File it as
   a roadmap item only if Eric wants it.
7. **If Eric prefers route (a)**, section 4.4 has the candidate law, its limits and a pilot, and
   the rerun becomes all 11 fit sets with a new seed tag.
