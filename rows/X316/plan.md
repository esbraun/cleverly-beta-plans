# X316 — Calibrate the arm risks that no study scored
Rev 1, 2026-12-24

## 0. Sources read

Plans base `fd3a9e34793d`. [Scope](scope.md) defines the acceptance set. [Inventory](inventory.md)
is the target-by-target appendix to this revision. The library pins below and there are at
`b8da26d12e79`. Paths beginning `S/` expand to `tests/studies/`, `U/` to `tests/unit/`,
`R` denotes `src/cleverly/_support_rows.py` when followed by a line number.

* R:9368–9510 and `src/cleverly/_support.py:3419–3447` give the declaration and matching rule.
  `U/test_measured_target_inventory.py:50–283,514–558,613–759,831–852` gives the actual
  primary and property evidence, descriptor resolution and red checks. Start from this snapshot,
  not the older counts in the issue. Reconcile changes before coding and before registration.
* `docs/roadmap.md:225–249,364–380`, `docs/architecture-invariants.md:10–73` and
  `CLAUDE.md:39–48,66–109` distinguish independent checks, calibration and comparisons.
  `docs/development/contributing.md:273–291`, `testing-strategy.md:443–446` and
  `method-benchmarking.md:437–555,613–625` in that directory give registration and control rules.
  `guide/studies.md:8–33,231–364` governs design review, reruns, family sizing and red cells.
* The law, fitting, correction and truth sources are pinned in §§2 and 5. This is an audit of
  existing estimates against their generating distributions. No new paper result, identification
  argument or comparator equivalence is assumed. The existing theorem's limitation matters for G51.

## 1. Scope and choice of study

Use **new registered companion studies**, with one common specification and one record per compatible
law/size and inference design. Reuse the owners' generators, fit settings and exact laws. Several
rows can share a record and an actual fit can supply every requested coordinate. Keep distinct
targeting, splitting and mechanism configurations distinct. This isolates fresh confirmatory evidence,
allows the new joint sizing rule and preserves every prior verdict, including adverse ones. Adding
cells to old runs would mix declarations and require reconstituting quantities they never stored.
Every existing study on these paths is **unaffected**. Neither its inputs nor its computations change.
No entry in reruns-pending, no regeneration, no re-stamping. Reclassify if a defect is discovered.

The unit of work is a missing **level** × visit × cause × interval kind on the named row and its
studied plans. Include G14.end_of_study at its sole endpoint, the repeated means, G11/12.nodes4
Wald levels and G50/G65 points. Score every missing visit directly so a bad interior result cannot
hide behind interpolation. A rule identical to a static plan up to a given visit takes that prefix's
target once. Check both printed estimates where both exist. Inventory reference differences and
retain them as separate diagnostics only. No new difference, other contrast, band, ratio, RMST,
bootstrap, method, key, interval type, refusal or numerical output changes. All other end-of-study
rows remain outside this list. An unsupported estimate keeps the existing experimental explanation,
updated only for what its own row now measured. Do not change a user fit to request more horizons.

## 2. What is being calibrated

At visit k the estimand is the intervention mean of the reported response, or the probability
of an event by k of cause j in the presence of the other causes. Under consistency, sequential
exchangeability for treatment and observation given recorded history, positivity on intervention
histories and independent sampling units, integrate the history transitions under the plan with
censoring removed. For a hazard law sum over t ≤ k the expectation of the cause-j hazard times
the preceding product of one minus the **all-cause** hazard along the intervened path. Use actual
grid widths. A held treatment is drawn once. A repeated mean is evaluated at k without a hazard
product. Tilt baseline averaging by w/E(w) for fixed weights. Use the owner's policy kernel, induced
dose distribution or odds tilt, including its dependence on the observed treatment law.

For fixed plans the usual longitudinal curve is the centered baseline continuation plus the sum
of successive regression innovations weighted by cumulative intervention/observed densities and
inverse retention on the appropriate risk sets. For fixed weights multiply the centered contribution
by w/E(w). See `S/point_survival_common.py:1–19,254–308,360–438`. Use the released estimate's
own curve and interval, including cluster sums and t reference. Verify against independent law
calculations. Do not replace an estimated-law tilt or shift's extra treatment contribution by the
known-plan formula, an SDR pseudo-outcome by a TMLE fluctuation, a G29 stacked score and simulation
contribution by an efficient bound, or a projected point by its unprojected value. The level's error
cannot be recovered from a difference because common drift cancels.

Taking a coordinate of the existing finite stack takes that same coordinate of its influence
curve and remainder. For the ordinary sequential fits the nuisance products must still be negligible
at root independent-unit scale, together with the owner's empirical-process or splitting, overlap,
targeting, model and regularity conditions. No new reduced-index remainder is introduced. No
regularity claim at an isotonic tie, no interval from G50 selection or G65 trimming, and no
general claim for misspecified parametric simulations.

**G51 is exceptional.** `docs/technical-reference/dr-tmle/theorem.md:731–784` gives
D − D_L − D_R − D_A and the linear term left when an estimated index breaks level sets in a
one-wrong branch. G51.estimated measures both nuisance sides consistent under the stated rates.
G51.declared has all mechanisms known, hence zero drift even with a wrong hazard. With only one
consistent side a valid reduction needs the corresponding H1 residual restriction or H2 level-set
preservation and remaining rate conditions. Partial declaration alone is insufficient. Include
the non-H1 diagnostic in §5. No one-wrong estimated-index interval is licensed by this work.
If current support/status cannot express the necessary condition, withhold the new declaration
(experimental, with the precise reason) and route any existing incorrect claim as a bug before
continuing. No new inference status or change to the estimator is authorized.

## 3. Implementation boundary

1. Under `tests/studies/` add `curve_levels` specification, law adapters, primary runners and
   property modules. Freeze explicit records `curve-levels-<design>` with row, owner fit,
   law/size, scenario, full printed name, resolved prefix, visit, cause index, kind, truth,
   nuisance arm, gate and seed namespace. Use a checked-in independent expected set from the
   appendix. Never generate expectations from the new declarations. Use `StudyRecord`
   (`S/evidence/registry.py:124–158,586–594`), registry entries, descriptions, regenerate
   entry points, property failure rules, expected cells, transitive module lists and manifest
   hashes. Commit all harness outputs under `tests/canonical/`, including valid empty equivalence
   files where appropriate. Keep one n per record. No shared change to the verdict engine.
2. Fit all needed horizons together on the original full follow-up. For restricted fits explicitly
   request the union with old horizons in the **study adapter**. Check the resulting key, algorithm,
   warnings, inference status, plans and target names with a live fit. Where joint targeting,
   projection or selection depends on the reported set, also score the missing horizon alone
   where the API permits it, on paired draws. Gate both designs and size for both. Never splice
   two fitted curves. A scope mismatch or an unidentified/degenerate coordinate receives a named
   hold, never a nearby fit's evidence.
3. After registration add the actual companion slug and checks to the affected `long_row` entries
   (e.g. R:6028–6057,6121–6141,6290–6304,8467–8498,9134–9159,9262–9287), keeping qualifiers,
   bounds, kinds and old evidence. Add only earned levels in R:9368–9510. Use maximal contiguous
   covered ranges per descriptor, cause and kind. Split around any unlicensed hole. Keep
   R:5546–5571 restricted calibrations unchanged. Audit each companion fit's bounds against
   R:10485–10494 so no truncation threshold moves.
4. Place primary and property cells once apiece in `U/test_measured_target_inventory.py`,
   matching actual slugs, positive roles and exact names. Include every point-only scenario
   explicitly, including all G65 variants. Index new evidence by study, scenario/cell and target
   to prevent two identical names hiding a red. Extend the reverse check to distinguish a
   scored, explicitly **unlicensed** red from a declaration. Require a unique owner, failed gate,
   recorded reason and absence from matching ranges for each such case. For a study with no
   licensable row use the reasoned, stale-checked mapping at R:10068–10073. Never use a wildcard
   skip or count a reporting-only diagnostic. Existing RED at lines 514–526 stays intact.

## 4. Tests that should fail on the wrong implementation

* Reproduce the finite laws by forward mass propagation independent of the fitted predictions.
  Verify mass conservation, a nonzero hazard and censoring contribution, cause sums plus survival,
  and agreement with the original truths at shared coordinates. Mutate cause order, competing
  survival, at-risk timing, visit, grid width, final-only indexing and a repeated mean read as
  cumulative. Use deliberately unequal probabilities. Reverse a tilt, redraw a held policy,
  use the observed dose in a shifted slot, lose previous treatment or L, and swap rule branches
  after their common prefix. Require a nonzero population discrepancy for each mutation.
* For G15/G31 compare normalized and unweighted truths and a common rescaling of weights. Drop the
  normalization in a mutant. Inject the same positive offset into two estimates and demonstrate
  bias failure despite the unchanged difference. Check the sign against the known risk. Exercise
  nonzero within-cluster covariance, a binding projection, active bounds and trim, differing
  stopping iterations, nonzero G29 Monte Carlo variation, each drift subtraction and a nonzero
  stack weight. Retain an inactive comparison for each. If the owner law cannot expose a branch,
  use a distinct exact witness, never claim the calibration exercised it.
* Add `U/test_curve_levels_design.py` and live fit cases to the support-row fixtures. Test both
  directions from independent expectations through committed artifacts to a real result. Remove
  a boundary and an interior cell, change role, kind, row, truth, plan, pass flag or owner and
  require failure. Replace the newly true negatives at `U/test_measured_target_inventory.py:887–901`
  with removed-evidence mutants. Update `U/test_measured_targets.py:105–131,217–232,664–720,985–1025`
  and `U/test_gformula_rule_support.py:30–40` only for verified changes. Retain wrong-family,
  sparse, truncation, percentile/Wald and unmeasured plan negatives, with an independent mutant
  for every gate. Test the reference table's complete partition (inventory test lines 942–958).
* Compare before/after support records on the full row/plan/visit/cause/kind grid, aliases,
  reversed differences, derived estimates, alternate references, subset horizons and neighboring
  options. Assert an exact label-change allow-list and numerical identity of estimates, curves,
  SEs, intervals and warnings on identical inputs. A measured Wald target also covers the
  no-interval view of that same estimate. Check this explicitly. If any other label changes
  indirectly, block that declaration until isolated. Target these modules, study provenance,
  support rows, truncation, red-owner and evidence tests with required sparse paths. Map new
  modules in `tests/tiers.py` and `tests/docs_map.py`, respect CI budgets and list every shared
  test change with its retained counterexample in the PR. No full local/cloud suite.
