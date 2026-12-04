## What this changes

**What was wrong.** Survey replicate weights worked only for point treatments. A longitudinal,
survival or long-panel design with `replicates=` refused with an interim `implementation_gap` (X2).
A survey analyst fitting treatment over time therefore lost the design's variance.

**What changed.** Read `src/cleverly/longitudinal/estimator.py` first.

- **Data.** `LongitudinalData.from_frame`, `from_long_panel` and `from_time_to_event`, and the
  `LongitudinalTreatment`, `LongPanel` and binned `TimeToEvent` designs, take `replicates=`.
  Every replicate column must be constant within a unit, and a long panel whose column varies
  within a unit raises `DataError`. The PSU groups become the fit's clusters for its folds and its
  support key, never for its variance.
- **Linearized route (default).** `LTMLE`, `SDR` and `IPSI` stamp every estimate from their stored
  curves: regimen means, contrasts, ratios (`ratio_contrast` reads the shared replicates),
  restricted means, working-model coefficients, competing-risk totals, the hazard path and
  separable effects. A repeated fit stamps each draw before the median.
- **Refit route.** `replicate_variance="refit"` refits in-sample `LTMLE` with parametric roles once
  per column, on the full fit's split and seed. A refit that fails withholds the interval of each
  estimate that reads it (`replicate_refit_plugin`). No df floor applies to the LTMLE refit (see
  `replicate-weights.md`). `planned_fits()` and the memory guard count the refits.
- **Centring check.** The linearized route checks each estimate's curve mean against the bound
  its targeting's stopping rule implies (span × Σ tol × score scale), and warns above it. The
  check is skipped on the refit route.
- **Reporting.** A replicate fit takes a t reference on the design df, so it builds no default
  band. The full summary names this (`NO_REPLICATE_T_BANDS`).
- **Refusals.**
  - The sequential baselines and `StructuralNestedMean` redirect to `LTMLE`, `SDR` or `IPSI`
    (`api_redirection`).
  - `SurvivalDRTMLE` (X62), `SurvivalCTMLE` (X51) and learned regimens (X11 (b2)) refuse with
    their own rows.
  - The `SDR` and `IPSI` refit and a cross-fitted refit refuse.
  - The targeting curve on replicates now points to X92.
- **Merge resolution with main (X94 joint learner).** The longitudinal support key keeps the
  replicate options beside `joint_learner`. `_jackknife_data_refusal` keeps main's jackknife
  wording and gives the refit wording on `replicate_variance="refit"`.

## Evidence

**Validation study S2 (`replicate-weight-ltmle`, gated, registered).**
- **Design.** In-sample `LTMLE` with two binary treatment nodes and a binary end-of-study outcome,
  on one two-stage survey law at 31 strata of two PSUs (n = 2,480).
- **Review and pilot.** The design passed three Opus design reviews. A pilot of 4,000 and 400
  draws read `extend`. Its declared extension, to 8,000 and 800 draws, read `declare`.
- **Declared run.** It ran from `5a7d6609` on 4 cores in about 40 minutes, with no relaunch.
- **Primary.** It passes 3 of 3 tests. Coverage runs from 0.950 to 0.964, and the worst
  standardized bias is 0.040.
- **Properties.** All 7 property rows pass at 5,600 draws.
  - (L) BRR and (L) JKn: SE ratio 0.981, coverage 0.942. They are identical by the two-PSU
    identity.
  - (R) BRR: SE ratio 0.991, coverage 0.927. It withheld 95 draws to half-sample separation,
    within the allowance of 106.
  - (R) JKn: SE ratio 0.982, coverage 0.943.
  - The controls failed their paired positives as declared: IID 0.681, cluster witness 1.239,
    JKn mutation 1.403.
- **Support rows.** Rows `G67` cover the linearized and refitted routes on BRR and JKn, in
  sample, with fixed weights, no censoring, two binary nodes, a binary end-of-study outcome and
  static regimens.
- **Reviews.** The round-3 pre-run review found a crash on withheld draws in the paired summary,
  also latent in S1. It is fixed, with a test. A registration review followed, and its findings
  are fixed.

**Gate.**
- `tests/unit/test_replicate_weights_longitudinal.py` (59 tests: witnesses, mutation controls,
  the centring bound, refusals, planned fits, the memory guard).
- `tests/unit/test_replicate_weight_ltmle_design.py` (19 tests).
- `tests/unit/test_replicate_weights.py`.
- `test_support_rows` checks the G67 cases.
- `test_method_evidence` recomputes the S2 verdicts and the measured values from the committed
  artifacts.
- Targeted runs only in the cloud session; CI runs the suite.

**Shared-test and allow-list edits (pre-approved; listed for review).**
- `tests/tiers.py` adds `replicate_weight_ltmle_design` to the once tier, as the tier rules
  require for a module that imports study code.
- `tests/unit/test_method_evidence.py`: the no-loss SE-ratio test reads the shown draws for a
  family that declares `SE_RATIO_SHOWN_FAMILIES`. It matches what the verdict reads; before this,
  a withheld draw's estimate entered the SD. S1 withheld nothing, so the test went live only with
  S2. No threshold moved.
- `tests/unit/test_refute_sampled.py` pins the sampled `replicate_sdr_brr` refusal (PSU-balanced
  cross-fitting needs two positive-weight PSUs per stratum in each fold). It is a data refusal on
  the sampled frame, not a skipped check.
- `tests/unit/test_longitudinal_repeats.py` names the repeat witness of `replicate_variance`
  (`test_t23_psu_balanced_folds_and_the_median_record`).
- `tests/unit/test_study_seed_roots.py` declares root 20261202 as shared by S2's `SEED` and
  `learned-weighted-tmle`'s `RESAMPLING_SEED`. The streams are disjoint by spawn-key length, so
  neither registered study is reseeded.
- `tests/studies/evidence/asymmetric_audit.py` lists S2 in `CURRENT` (run under the shipped
  intervals at `5a7d6609`), and both audit screens gain S2's row. The interval screen reads it
  neutral, with no flips or crossings.
- The settings documentation row (`replicate_variance` "point, over time") brings
  `test_documentation_settings` in line.
- The prose ledger is refreshed.
- `tests/canonical/provenance-revisions.md` gets three result-neutral entries: the S2 law beside
  S1's, the paired-summary fix in S1's properties module, and the registration edits.

**Known red not from this PR.** `test_test_tiers.py::test_a_module_that_imports_study_code_declares_its_tier`
is red on main (d816db67): `tests/tiers.py` on main lists neither `test_ep_hte3_*` module. Its fix
is in flight in another PR.

**What it does not do.**
- No comparator: an R comparison of the variance arithmetic follows in a later, non-blocking PR.
  Until then this is Python property evidence with comparator runs pending.
- `SDR`, `IPSI`, the other replicate types, cross-fitting, censoring, more nodes and survival
  read experimental.

## Docs

The new study page `method-evidence/replicate-weight-ltmle.md` comes with:
- its validation-grid row and placement in the longitudinal family;
- a Validation paragraph and the "Longitudinal and survival fits" section on
  `replicate-weights.md`;
- `longitudinal-tmle.md` ("Replicate-weight designs");
- the scope-and-refusals rows;
- inference.md, evidence.md, index.md, data-design.md, user-guide/longitudinal.md and
  settings.md;
- the X2 roadmap item, now open for the R comparisons only;
- the natural-extension verdict row (ay).

Docs-waiver: docs/development/pull-requests.md: tests/tiers.py only lists the new S2 design test module in the once tier; the CI procedure is unchanged
Docs-waiver: docs/development/testing-strategy.md: the tier rules are unchanged; tests/tiers.py only places the new S2 design test module as the rules require
Docs-waiver: docs/technical-reference/collaborative-tmle.md: SurvivalCTMLE now refuses replicates, which scope-and-refusals.md and replicate-weights.md state; the CTMLE method itself is unchanged
Docs-waiver: docs/technical-reference/structural-dynamic-effects.md: StructuralNestedMean only redirects replicate designs to LTMLE, stated in scope-and-refusals.md; the method is unchanged
Docs-waiver: docs/user-guide/estimands.md: no estimand changes; replicate weights change only the variance
Docs-waiver: docs/user-guide/longitudinal-estimators.md: estimator behaviour without replicates is unchanged, and replicate fits are covered in user-guide/longitudinal.md
Docs-waiver: docs/user-guide/longitudinal-plans.md: treatment plans are unchanged; replicate fits are covered in user-guide/longitudinal.md
Docs-waiver: docs/user-guide/methods-learners.md: the replicate_variance setting is listed on settings.md, which this change edits
Docs-waiver: docs/user-guide/results-assessment.md: the result objects keep their methods; the replicate record is described in inference.md
Docs-waiver: docs/user-guide/survival-competing-events.md: survival fits read replicates through the same linearized route described in user-guide/longitudinal.md; no output changes without replicates
Docs-waiver: docs/user-guide/survival-fitting.md: no fitting option changes; replicate designs on survival data are covered in user-guide/longitudinal.md
Docs-waiver: docs/user-guide/survival.md: no survival estimand changes; replicate designs are covered in user-guide/longitudinal.md and data-design.md

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes
- [ ] `pytest -q -n auto --dist loadgroup` passes (targeted tests only in the cloud session; CI runs the suite)
- [x] `python -m tests.docs_impact` passes: every affected page is updated, or waived above with a reason
- [x] `python -m tests.prose` findings are fixed, or carry `accepted: <reason>` in `tests/prose-report.md`
- [x] `nox -s docs` passes
- [ ] `python -m build`, strict Twine validation, archive checks, and clean install checks pass (CI)
- [x] regenerated artifacts carry matching manifest hashes and line-feed endings
- [x] `docs/roadmap.md` is updated: X2 stays open for the R comparisons only

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_015s36CmGUvMuGS8g9xXhskG
