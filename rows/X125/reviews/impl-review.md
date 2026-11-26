# X125 implementation review

Reviewer: independent implementation reviewer, 2026-11-26.
Under review: branch `claude/x125-max-t` (`/home/user/x125`), commits `c3506b20f`, `608dbfea6` and
`1fafef773` on merge base `a44b1c330`. `origin/main` has moved to `0784003e8`. The branch merges
cleanly onto it, and on the merged tree `test_study_seed_roots.py`, `test_examples_navigation.py`
and the design test pass.
I read the code against `sources.md` (§2, §3b), `design.md` rev 2, `reviews/design-review.md` (Rev 2),
`runner-briefs.md` and the draft PR body. Scratch scripts are in
`/tmp/claude-0/-home-user/37f8b428-7150-5ff7-8314-4d34ef093393/scratchpad/x125rev/`.

## Verdict

**Approve with changes.** The max-T procedure is correct. The step-down, the null set at each
step, the monotonicity, the floor, the `isf` edge and the cluster-aware correlation all match an
independent reference and the closed forms. They also match DvdLP Part II Thms 1, 3 and 6 as
computed. Three findings block the merge:

- B1: a fast-tier test fails because of the new study module.
- B2: the cluster argument of the correlation has no witness, and its mutation survives.
- B3: the docs overstate the BH claim in three places.

All three are small fixes.

## What I ran

| check | result |
| --- | --- |
| `tests/unit/test_variable_importance_max_t.py` | 60 passed |
| `test_variable_importance_design.py`, `test_study_provenance.py`, `test_registry.py` | 391 passed |
| `test_method_evidence.py -k "TestDeclaredRules or TestPropertyDifferential"` | **1 failed** (B1); passes at the merge base |
| `test_documentation_runtime.py -k ranking-exposures` | 9 passed; with `-m slow` 1 passed |
| `test_documentation_prose.py`, `test_documentation_api.py` (subset) | 27 passed |
| `python -m tests.docs_impact --worktree --body-file pr125.md` | PASS |
| merged with `origin/main`: `test_study_seed_roots.py`, design test, `test_examples_navigation.py` | 68 passed |
| independent reference (`ref.py`) | see finding R1 |
| mutations of a copy of `src/cleverly` (`mutate.sh`) | see finding R2 |
| pre-existing failures at `a44b1c330` (scratch worktree) | all three confirmed (N9) |

I did not run the full `test_method_evidence.py` (12,413 tests). I stopped it after 20 minutes
and ran the classes that read property modules instead.

## Findings

### B1. BLOCKING. A fast-tier test fails: the new property module writes verdicts that no registered or uncommitted module reaches

`tests/unit/test_method_evidence.py:5045-5056`
(`TestDeclaredRules::test_every_verdict_writer_is_read_by_a_property_module`) fails on the
branch:

```
Left contains one more item: 'tests.studies.variable_importance_properties'
```

It passes at the merge base. The PR's handoff gate is the fast suite. The PR body lists only the
three pre-existing failures, so this one went unnoticed because the run was targeted.

The mtp-density-tails precedent (`b053ebca2`, "Declare the mtp-density-tails study up to its
pilots") fixed this when the study was declared:

- the property module joined `UNCOMMITTED_MODULES` (`test_method_evidence.py:4962`);
- it joined the differential's `SYNTHETIC_MODULES` (`tests/canonical/property_differential.py:104-107`);
- its clauses got binding witnesses.

I tried adding `tests.studies.variable_importance_properties` to `UNCOMMITTED_MODULES` in a scratch
merge. Two tests then fail:

- `test_every_verdict_family_resolves_to_a_rule` fails because `declared_cells()` calls
  `requested()`, which raises before `DECLARED_REPLICATES` is set
  (`variable_importance_properties.py:393-398`, `:754`).
- `test_the_differential_lists_every_committed_study` fails because `UNCOMMITTED_MODULES` must be a
  subset of `SYNTHETIC_MODULES`.

The fix has four parts:

1. Make `declared_cells()` computable before the declaration, for example from
   `PROVISIONAL_REPLICATES`. Keep the refusal in `requested()` and in the generators, so the
   property phase still refuses to run.
2. Add the module to `UNCOMMITTED_MODULES` and to `SYNTHETIC_MODULES`.
3. Add the `clause-bindings.csv` rows and `descriptions.py` entries that design §13 lists. None
   exists for `fwer_calibration`, `family_wise_error`, `false_discovery`, `correlation_error` or
   `adjustment_witness`.
4. Run the differential's synthetic case for the module.

This matters before the pilot, not only before merge. A framework check that first sees the
rules after the declared run would force a change to a declared study.

### B2. BLOCKING. The cluster codes in the correlation have no witness; dropping them survives every test

The mutation `_row_correlation(estimates, labels, cluster)` →
`_row_correlation(estimates, labels, None)` (`variable_importance.py:1268`) passes all 60 tests.
The only clustered run, `test_forty_clusters_run` (`test_variable_importance_max_t.py:504`),
checks the label alone.

The difference is real. My `clus.py` uses 80 clusters of 15 with a cluster-level confounder. The
shipped run reads the cluster-sum correlation, and its diagonal equals each estimate's variance
exactly (ratio 1.000). The row correlation differs, and its diagonal is off by up to 30%:

| entry | cluster-sum correlation (shipped) | row correlation |
| --- | --- | --- |
| R̂[X1, X3] | 0.295 | 0.018 |
| R̂[X1, X2] | −0.238 | −0.344 |

CLAUDE.md ("Scientific changes") requires a nonzero witness when a guard or block can vanish
silently. Add a clustered test with these properties:

- R̂ equals `influence_covariance(curves, cluster)`;
- R̂ differs from the row correlation by a stated amount;
- each diagonal of the cluster covariance equals `estimate.variance`.

The configuration reads experimental, but its p-values ship, and the clustered path is the one
place where "scaled to match each estimate's SE" depends on the argument.

### B3. BLOCKING. The BH claim is overstated in three places

The code's `BH_REASON` (`variable_importance.py:111-114`) is accurate. Three pages go further:

- `docs/technical-reference/validation-methods.md:4296-4297`: "two-sided tests of correlated
  estimates satisfy neither";
- `docs/references.md:2433-2434`: "positive regression dependence, which two-sided tests of
  correlated estimates lack";
- `docs/user-guide/variable-importance.md:128`: "two-sided tests of related estimates are neither".

Two-sided p-values can be PRDS. When |Z| is MTP2, BY 2001 Theorem 1.2 covers BH. Design §3's own
MTP2 table puts `independent_null`, `negative_pairs_null` and `collinear_pair` under that cover.
The accurate statement is that two-sided tests of correlated estimates need not be PRDS. PRDS is
known only for special structures (|Z| MTP2, BY Case 3), and the fits give no such guarantee.
CLAUDE.md requires every statistical claim to be accurate. Fix all three, in reader words on the
user-guide page.

### R1. NON-BLOCKING (confirmation). Max-T correctness

- **Step-down** (`_step_down`, `variable_importance.py:798-815`). Rows are ranked by t
  descending. Step k reads the reverse cumulative maximum over ranks k..m, which is the correct
  null set (the hypotheses not yet rejected). A running maximum in rank follows, then a floor at
  p_j, then a cap at 1.
  - The floor keeps monotonicity, because p_j is monotone in rank.
  - Ties take a stable order and get equal adjusted values after the running maximum.
  - This is the Westfall-Young / Romano-Wolf max-T of DvdLP Part II.
- **Theorems.** N(0, R̂) is a consistent estimate of Q0 = N(0, R), the null law of the
  studentized statistics (Thm 3's construction with unit variance). Its successive maxima are
  Thm 1's step-down, and Thm 6 gives consistent cut-offs.
  - R̂ comes from the curves centred at each estimate, so it is consistent whether or not each
    row is null.
  - The sign of a correlation does not change the law of |Z|.
  - The floor and the margin-reduced t (`|t| − margin/SE`) are conservative and keep control.
- **Correlation scale.** I checked the influence-curve diagonal against each estimate's SE
  (correlation itself is scale-free):
  - centred, unclustered: equal (`test_fixed_weight_curves_carry_their_weights` with fixed
    weights; the design probe without weights);
  - clustered: the cluster-sum covariance diagonal equals `estimate.variance` (ratio 1.000, `clus.py`);
  - ratio rows: the log-scale curve is the RD curve divided by a positive constant, so the
    correlation is unchanged.
- **Independent reference** (`ref.py`). My reference uses its own draws
  (`multivariate_normal(method="eigh")`, 200,000 draws) and an explicit loop. Over 30 random
  correlations, m from 2 to 12, with mixed signals, the largest standardized gap from the code at
  B = 10,000 was 2.31 Monte Carlo SE across about 200 rows, which is consistent with noise.
  Other checks against a known R:
  - m = 3 first step: exact (scipy) 0.00873, code 0.0079, MC SE 0.0009;
  - complete-null FWER: 0.0477 (20,000 replicates, SE 0.0015);
  - partial-null FWER: 0.0413.
- **`isf` edge** (`variable_importance.py:775-784`). p = 1e-320 gives t = 38.3, which is finite
  and ordered. p = 0 gives t = inf, an exceedance of 0 and an adjusted value of 0 (= the floor),
  so no NaN appears. Tested at `test_variable_importance_max_t.py:193-207`.
- **Monte Carlo error.** At B = 10,000 the SE at 0.05 is 0.0022, as the docstring says
  (`:1134-1137`). At the minimum of 1,000 draws it is 0.0069 (`MINIMUM_MULTIPLIER_DRAWS`). The
  error is acceptable. It is reported only in docstrings and the technical reference (see N2).

### R2. NON-BLOCKING (confirmation). The mutation controls fail as they should, except the one in B2

Each mutation was made to a copy of `src/cleverly` and run against the branch's test file:

| mutation | failing tests |
| --- | --- |
| identity correlation in the draws only (`_null_draws(np.eye(m), ...)`) | 2 (`test_the_adjusted_p_values_follow_the_procedure`, `test_the_identity_correlation_mutation_changes_the_run`) |
| `_row_correlation` returns the identity | 3 |
| single step (no step-down) | 8 |
| no running maximum | 6 |
| no floor | 2 |
| `ppf(1 − p/2)` in place of `isf` | 1 |
| estimated-weights refusal removed | 2 (run and plan) |
| correlation shrunk toward the identity | 3 |
| **cluster codes dropped** | **0** (B2) |

Nonzero witnesses exist. Correlation lowers the first step below Šidák's. Correlated rows beat
Bonferroni. BH beats max-T on many small p-values. The Z contrasts have R̂ > 0.2. The hand-built
witness exercises the floor, the running maximum and the step-down at once.

Each refusal is tested:

- unknown `adjustment`, fewer than 1,000 draws, and a non-integer seed;
- before the fits, for both the run and the plan, with `NeverFit.calls == 0`: estimated weights
  (`:458`) and fewer than 40 clusters (`:476`);
- after the fits: a t-reference row, identical candidates, a constant curve and a near-singular R̂;
- BH runs where max-T refuses.

The pre-fit refusals sit where design §2.2 and review R2-3 put them.

### R3. NON-BLOCKING (confirmation). Support labels

- `PENDING_REASON` (`variable_importance.py:105`) holds every max-T configuration at
  experimental. It is appended only when no other reason applies (`:269-270`), and the test checks
  that the covered key reads exactly `PENDING_REASON` (`test_..._max_t.py:578`).
- BH returns `BH_REASON` first (`:210-211`), whatever the key.
- `n >= MEASURED_N` is in place (`:241-247`), with its reason, and is tested at `MEASURED_N − 1`.
  Once the pending reason clears, the landed fixture shows the in-sample and cross-fitted keys
  reading supported.
- A study fit (`one.py`) reads experimental with the pending reason in sample. Cross-fitted it
  reads "A candidate's own estimate is experimental" (Z rows have no support row), so the
  supported cross-fitted key covers binary-only runs, as design B3 intends.

### R4. NON-BLOCKING (confirmation). Study modules

- **Truths.** Null rows have β = 0 under a main-terms logistic outcome, so the controlled ATE is
  exactly 0. Non-null truths and Σ come from enumeration and quadrature
  (`variable_importance_law.py`), with no estimator involved.
- **Gates.** `check_shape` and `check_identity` run in every replicate (`variable_importance.py`
  `_replicate`; `variable_importance_properties.py:fit_replication`), and their failures raise.
  - `statistics()` also checks that the margin-reduced Wald statistic reproduces the shipped p.
    It held on MOVER-scale rows of two laws in both configurations (`one.py`).
  - The identity gate compares the module's own correlation, draws and loop with `rtol=1e-12`.
    Rounding at 1e-16 in R̂ could flip one draw comparison only with probability near 1e-11 per
    fit, which is acceptable.
- **Seeds.** Entropy 2026112601/2 appears nowhere else under `tests/`, `docs/` or `src/` (grep).
  The design test asserts distinct primary, property and pilot seeds. The merged tree's new
  `test_study_seed_roots.py` scans module `SEED` constants and passes.
- **Property phase.** `requested()` refuses gated laws until `DECLARED_REPLICATES` is set
  (`variable_importance_properties.py:393-398`). `generate_property_artifacts` refuses too
  (design test `:257-268`).
- **Registration state.** The study is unregistered, with `PENDING_REASON` set and `EXEMPT_REASON`
  held for later. That matches the mtp-density-tails declared state, except for the generic
  checks in B1.

### N1. NON-BLOCKING. The roadmap's X125 entry is now false

`docs/roadmap.md:719-724` still says the function "adjusts the p-values by Benjamini and
Hochberg". The PR body defers it to registration. Two sentences now would keep it true: max-T is
the default, the study is declared, and BH reads experimental.

### N2. NON-BLOCKING. Report the Monte Carlo error and seed dependence where users read the result

The ±0.002 at 0.05 and the dependence on `multiplier_seed` appear only in docstrings and the
technical reference. Add a clause to the `multiple_testing` note (`_summary/vocabulary.py:4021`)
or the user-guide section. The release note must state both the default change and the seed
dependence (review R2-7).

### N3. NON-BLOCKING. User guide: "rows" means two things

`docs/user-guide/variable-importance.md:115-116` says the guarantee "holds as the number of rows
grows". On the same page, "row" means a result row, so a reader can take this as "as candidates
are added", which is false: the theorem holds at a fixed number of candidates. Say "as the number
of people grows, with the list of candidates fixed".

### N4. NON-BLOCKING. Notebook sentence garbled

`docs/examples/ranking-exposures.ipynb:592`: "A simulation script kept with this page's review
records repeats both runs ..." merges two sentences. It also points readers to a path in the
plans repository that they cannot open (design §15 replaces it later).

### N5. NON-BLOCKING. Stopping-rule fits: the code departs from design §2.2

Design §2.2 lists stopping-rule (`rule_widened`) fits as experimental. `AdjustmentKey` does not
key them, and neither do `simultaneous`, `g_bounds` or `cv_evaluation`. For `rule_widened` this is
defensible, because the margin-reduced statistic stays conservative in the joint maximum.
Either key the option or state the reason in the technical reference.

### N6. NON-BLOCKING. Covariance refusals from `estimate_covariance` surface without the max-T alternative

`_row_correlation` calls `estimate_covariance` (`variable_importance.py:825`), which can raise for
mixed or `switched` covariance rules after every fit. Its messages do not name
`adjustment='bh'`. `cluster_variance="jackknife"` is refused at TMLE construction today, so I
found no reachable case. Consider wrapping it if a new rule appears.

### N7. NON-BLOCKING. A `numpydoc` style slip in a test module

`tests/studies/variable_importance_law.py` lists `a_z, c_z : float` and `b0, gamma : float` as
single entries. Sphinx does not build this module, but CLAUDE.md asks for one entry per name.

### N8. NON-BLOCKING. Recommendation on the open decision: keep the controls inside each fit

The `shrunken_se` and `one_sided` controls need the fit's whole 12-row statistic vector, its R̂
and the same draws (`variable_importance_properties.py:154-161`, `:212`). `DERIVED_CELLS` builds
one cell's rows from another cell's rows (estimate, SE), and those rows do not carry that joint
information. Computing the controls in-fit on the identical draws, as declared `control` cells of
the key, is correct, and failures are accounted on the shared key.

Two follow-ups:

1. Update design §13, which still lists them under `DERIVED_CELLS`, and the evidence-page outline.
2. Add a re-summary check that recomputes both controls from `variable-importance-replicates.csv`
   (ψ̂, SE, margin, R̂). R̂ is stored to 8 digits (`CORRELATION_DIGITS`), so the check is a
   tolerance check, not `rtol=1e-12`.

Keep the calibration controls in `DERIVED_CELLS`, as they are.

### N9. NON-BLOCKING (confirmation). Pre-existing failures

All three fail identically at the merge base `a44b1c330` (scratch worktree) and on the branch:

- `test_model_summaries.py::test_no_section_redeclares_a_note_code`;
- `test_few_cluster_reference.py::TestNoSecondNormalQuantile::test_only_the_allowed_modules_read_a_quantile`,
  which flags only `datasets/two_decisions.py` on the branch, because the branch allow-lists
  `variable_importance.py`;
- `test_documentation_runtime.py::test_tutorial_semantics_at_documented_size[learner-choice]`.

B1 is not among them.

### N10. NON-BLOCKING. The notebook's stored outputs match

The fast and slow `ranking-exposures` tests pass. The adjusted p-values move as the PR body says
(navigation 0.0794 → 0.1385; nulls 0.7214 → 0.9074), and 0.1385 is close to the 3-row Šidák step
of 0.1364. The text's FWER reading is accurate.
