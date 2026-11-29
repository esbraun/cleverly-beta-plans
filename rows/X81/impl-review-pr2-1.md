**Verdict: merge after fixes.** 0 blocker, 1 major, 2 minor, 1 nit.

X81 PR 2 (part (b)) implementation review 1, 2026-11-29. Worktree `/home/user/x81-pr2`, branch
`claude/x81-pr2`, head 61a2c0d, reviewed as `git diff 90d4d53...61a2c0d` against plan rev 5.1
(sections 1, 2.2, 3.2, 4.2, 5.2 code only, 6, 7) and progress.md (2026-11-29 entry). Python
3.13.14, `cleverly.__file__` = worktree `src`. The study design is left to the parallel
reviewer. Not reported, as agreed: the study is declared but not run; the support rows, the
method-evidence page, `index.md` and the grid row are deferred until registration.

## Verified

1. **Plan conformance: no finding.** R17 and its `_check_iptw` branch are deleted
   (`iptw.py:248-251`, `:1112-1115`). R21 is unchanged. The in-sample row is renamed
   `AI.points_regime_missing.in_sample` in all five places: the owner map, the row,
   `support_cases`, `support_dispositions` and the method-evidence page. Its `points` options
   have no `splitting`, so a cross-fitted fit cannot match it. Two sweep kinds are added
   (plan section 6). Roadmap X81 (b) is deleted and F21 now says "and the regime keys". The plan
   points to a comment at `iptw.py:1013`, but at 197a7f5c that comment is about the part (d)
   replay, so leaving it for PR 5 is correct. Nothing outside the plan's file set changed beyond
   test helpers: `regression_target` and `curve` in `_adaptive_iptw_support.py`.
2. **Correctness: no finding.** I traced the `TWO` frame (missing `Delta` and `DeltaA`, three
   folds) through `_specs` (`iptw.py:1444-1486`). `composite_view` sets the treatment to NaN
   wherever $\Delta_A\Delta = 0$, so the rule indicator `where(recorded, chosen)` and the
   stochastic `onehot[arm]` are both $\Delta_A\Delta 1\{A=\cdot\}$. Then `composite_state` per
   fold gives `fold_propensity`, and `fold_mechanism = sum(fold_propensity * density)`
   (`:1736-1738`) feeds `_solve_key(fold_mechanism=…)`. W20 matches the test-side loop to
   1e-10 for the slab, $Q_{r,0}$, $Q_r$, $g$, $\epsilon$, psi and the curves. The status is
   `estimated_mechanism_plugin`, `std_error` raises, `plugin_std_error` is finite, and the
   support test checks the `experimental` label. R21 at `n_folds=2` and the untrainable
   $\Delta$/$\Delta_A$ pairs still refuse with zero fits on a regime key. I also checked
   `plan()` on the newly reachable route in a scratch run (cross-fitted regime with a missing
   outcome at K=3 and K=5, and in sample) with `_planned_fits_support.check`: the preview is
   exact.
3. **Tests: no finding.** 204 targeted tests passed: regimes, foldwise, refusals, untrainable,
   support, refute, and the design test. I ran two source mutations on a sha256-hashed copy of
   `iptw.py`, restored it, and verified the hash (6d0d6228…):
   - (A) regime and regime-arm keys with `fold_mechanism=None` on the composite route (a pooled
     design): **10 failed** (W20 ×8, RegimeSlab Delta and DeltaA).
   - (B) the rule key's fold slab reads arm 1's column (M3 in source): **6 failed**.

   **W20 judgment: sound.** With oracle factor learners every training set gives the law
   values, so slab entry $k$ equals the production composite, and a pooled design (M5) or a
   fold leak is invisible. Saturated `CellClassifier` fits are deterministic cell means that the
   test reproduces exactly, so the longhand stays exact and the fold structure is visible. The
   plan's at-truth checks survive for M1-M4 in `test_no_mutation_vanishes_at_the_law` (each
   ≥ 1e-3). The test's docstring explains why M5 is exempt. On the frame, M3 moves psi by only
   1.1e-4, but that still clears the plan's 1e-6, and source mutation B shows that the shipped
   tests catch a wrong column.
4. **Docs and docstrings: two minor findings below.** The other claims are backed. The
   instrument rows match the tests. The PR body numbers check out: 11 W20 tests; 10 and 6 for
   the source mutations, which match my A and B; 1.84 s per draw is 0.44 + 0.51 + 0.89; and the
   budget is ceil(15 × 1912 s / 3600) / 10 = 0.8.
5. **CLAUDE.md rules: no finding.** No compatibility shim was added. R17 is removed, not
   aliased, and its tests are rewritten. No 3.12-only syntax appears in the diff.
6. **Sibling defects: see M1.** `composite.py:558` already exempts `adaptive_iptw`. No other
   R17-shaped branch remains in `src/`, and no doc names R17.
7. **Exemptions: no finding.** `test_sweep_coverage`, `test_plotting_result_matrix` and
   `test_adaptive_iptw_surface` passed (1406), and no exemption was added. The list additions
   are:
   - `UNCOMMITTED_MODULES` (`test_method_evidence.py:5024`). It adds the module to the
     verdict-writer check, which is more scrutiny, not less.
   - `SYNTHETIC_MODULES` (`property_differential.py:221`). It follows two precedents.
   - Four rows in `clause-bindings.csv:1741-1744`.

   Each one is needed (the module has no committed rows) and pinned by
   `TestTheRecord::test_the_differential_runs_the_module_on_synthetic_rows_until_it_registers`.
   `property_differential.py -k regime_missing_crossfit` gave 69 passed, so every clause binds a
   witness, and none of the entries games a test.
8. **Docs impact: no finding.** It returns PASS with two waivers. The `cv-tmle.md` waiver is
   routed by PR 1's `_nuisance.py` and the reason is true. The `index.md` waiver matches the
   accepted deferral. The tool reports the other pages ok.

## Findings

**M1 (major): the declared record's `modules` omits `tests/studies/adaptive_iptw_properties.py`.**
- **Where:** `tests/studies/adaptive_iptw_regime_missing_crossfit.py:261`.
- **Problem:** the properties module imports `adaptive_iptw_properties` as `gate_properties`,
  for `convergence`, `convergence_reading` and `CONVERGENCE_COLUMNS`.
  `test_study_provenance._required_from(STUDY.runner_module, STUDY.properties_module) -
  set(STUDY.modules)` = `{'tests/studies/adaptive_iptw_properties.py'}`.
  `manifest.study_module_hashes` hashes exactly `record.modules`. So the run's manifest would
  carry no hash for those bytes, and
  `test_study_provenance::test_the_manifest_names_every_study_specific_module` fails at
  registration. That leaves a rerun or a `KNOWN_GAPS` entry as the only ways out.
- **Failing input:** register the study after the declared run.
- **Smallest fix:** add `"tests/studies/adaptive_iptw_properties.py"` to `modules`. Also add an
  assertion to `TestTheRecord` that `_required_from(...) <= set(STUDY.modules)`, so an
  unregistered study is checked before it runs.

**m1 (minor): the (am) and (ao) verdicts give no label for the cross-fitted case.**
- **Where:** `natural-extension-verdicts.md:73` and `:75`.
- **Problem:** both verdicts say "shipped", but a cross-fitted regime with missing data reads
  `experimental` until its study registers.
- **Fix:** follow the (ap) precedent: "shipped; cross-fitted with missing data `experimental`
  until `adaptive-iptw-regime-missing-crossfit` runs".

**m2 (minor): the driver docstring gives a stale cost.**
- **Where:** `tests/canonical/adaptive_iptw_regime_missing_crossfit/regenerate.py:9-10`.
- **Problem:** it says "about 0.7 CPU-hours … (the design test's budget)". The declared budget
  is `BUDGET_CPU_HOURS = 0.8`, and the work is 0.53.
- **Fix:** write "about 0.5 CPU-hours of work; the declared budget is 0.8".

**n1 (nit): no committed `plan()` variant covers the newly reachable route.**
- **Where:** `tests/unit/test_planned_fits.py:779-809`.
- **Problem:** no variant exercises a cross-fitted regime with a missing outcome. The preview is
  exact (verified above), but nothing pins it.
- **Fix:** add `"iptw_regime_missing_cross_fit": (AdaptiveIPTW, _iptw(estimands=None,
  interventions=[Static(0, …), Static(1, …)]), _missing_frame, MISSING, {})`.


## Remediation (2026-11-29)

| finding | outcome | commit | reason |
| --- | --- | --- | --- |
| M1 | fixed | daef9e12e | `tests/studies/adaptive_iptw_properties.py` added to `modules`; `TestTheRecord::test_the_record_lists_every_study_specific_module_before_the_run` asserts `_required_from(...) <= set(modules)`. Control: the test failed on 61a2c0d before the module was added |
| m1 | fixed | 67c4b98df | (am) and (ao) read "shipped; cross-fitted with missing data `experimental` until the `adaptive-iptw-regime-missing-crossfit` study runs" |
| m2 | fixed | 67c4b98df | driver docstring: about 0.5 CPU-hours of work, declared budget 0.8 |
| n1 | fixed | 67c4b98df | `iptw_regime_missing_cross_fit` variant in `test_planned_fits.py` (Static never/always, cross-fitted, missing outcome); both variant tests pass |
