# X46 implementation review: repeated cross-fitting for longitudinal fits

**Verdict: merge after fixes.**

Scope: `git diff 300df99...4c6b800` (0393f19 library, 42f6a10 tests, 4c6b800 docs), reviewed in the
detached worktree `/home/claude/x46-review` against `X46-plan.md` rev 2.1 and the 20 decisions in
`X46-progress.md`. Stage 2 (study, grid rows, evidence page, roadmap edit) is out of scope. The
accepted points (median rule, Chernozhukov 2018 Def 3.3 / (3.14), matrix rule, longitudinal-only
scope, no comparator, no backward compatibility) are not re-raised.

| severity | count |
| --- | --- |
| blocker | 0 |
| major | 2 |
| minor | 7 |
| nit | 7 |

## Verified, no finding

- **Check 3, `repeats=1` bit-identity.** Own same-machine A/B, `ab_review.py`: 6 fits (LTMLE, SDR,
  IPSI at seeds 3 and 17), SuperLearners whose forest members consume `random_state`. Records:
  estimates, influence curves, folds, fold fingerprint, warnings, summary, `to_frame`, bands,
  mechanism arrays, support, nuisance, score frames, validate items, contrast, ratio, covariance,
  truncation curve. base vs base2: 0 differences; base (300df99) vs review (4c6b800): 0
  differences at rtol=0 (`_x46/implreview/ab_compare*.log`). Agrees with the implementer's 18-fit A/B.
- **New tests.** 94 pass on Python 3.13 (project venv) and on Python 3.11.17 with the locked stack
  (numpy 2.4.6, scipy 1.17.1, sklearn 1.9.0), golden records and the last-bit precondition included.
- **Changed sibling tests.** 328 pass on 3.11 lock. Documentation tests: 2353 pass.
- **Tooling.** `ruff check`, `ruff format --check` clean over the tree; mypy clean on 3.11.
  `python -m tests.prose`: 3 pre-existing findings, ledger current.
- **User-guide example** in `longitudinal.md` runs.
- **Save/load** through a file on a competing-risks R=3 fit: `n_repeats`, every psi and
  `incidence_total()` equal after `cleverly.load`.
- **CausalStudy band under `random_state=None`** reproduces from `config.multiplier_seed`
  (probe2 part 1). The code is right; the gap is a test gap (minor 4).
- **Few-cluster t reference** at R=3: status, `reference_df` (min over draws) and `band is None`
  match R=1; contrast keeps df.
- **Sensitivity routes**: every one is unavailable at R=1 and R=3 with unchanged reasons; repeats do
  not worsen the known `sensitivity.benchmark()` AttributeError.
- **Refusal texts** match plan 1.2 word for word.
- **Correctness of the combination paths**: preflight of every draw before any learner; per-draw
  seeds from `CrossFitPlan(...).seeds()`, learner seed = draw seed at R>1 and `random_state` at
  R=1; status precedence (`with_precedent_status`) before every median on estimates, contrast,
  ratio, `_linear`, `incidence_total`, covariance and bands; even-R conventions; transform applied
  per draw before the median; MSM model evaluated once (reads plan labels only);
  `_inference_status` reads no folds; `fold_fingerprint` covers every draw; draw-named errors via
  `_named_draw` and `refuse_sdr_scale(draw=)`.
- **Consumers of a longitudinal result** (row check): estimates, `to_frame`, summary, contrast,
  ratio, covariance, incidence_total, bands, CausalStudy `_narrow_bands`, `_estimate_longitudinal`,
  validate, assess (replayability = union over draws, nuisance item names the draw), score
  equations (`draw` column), truncation curve (per-draw replay), save/load, sensitivity
  (refuses with reason). All either combine draws or refuse explicitly, except the draw-1
  labelling in minor 1.
- **methods.py**: the repeats row leaves `_LONGITUDINAL_POINT_ONLY` (len 15, comment says 15);
  `repeats: cross.repeats` reaches `LTMLEMethod`, `SDRMethod`, `IPSIMethod`.
- **Mutation controls.** Implementer M1-M16: all RED (log reviewed). Own controls
  (`mutate_review.py`, each file restored and sha256 verified, `git status` clean):
  P_M3 (drop displacement term) RED; R5 (report draw 0) RED. P_M7, R1-R4 are GREEN: see major 1
  and minor 2.
- **M1-M16 and the five-table registry** conform to the plan, with the hole in minor 3.
- **The 20 decisions**: all acceptable. Notes: decision 3 (draw 0 read-through for `fits`,
  `mechanism`, `folds`) is fine because summary and assess name the draw; decision 8 (one
  multiplier seed for all draws) is the right call for a reproducible c_med; decision 11 (score
  rows stacked with `draw`) needs no change; decision 12 (truncation curve psi = median over
  per-draw replays, cell counts summed) is consistent with the estimator; decision 15 (one-name
  covariance through the scalar helper) is what makes the one-name equality exact.

## Findings

### Major 1. The median-critical-value test cannot see a draw-0 critical value

- **Where:** `src/cleverly/inference/multiplier.py:623`
  (`critical = float(np.median(critical_values))`), witnessed by
  `tests/unit/test_longitudinal_repeats.py:509`
  (`test_band_uses_split_adjusted_se_and_median_critical_value`).
- **Failing state:** on the R=3 LTMLE fixture the per-draw critical values are
  (2.5285, 2.5414, 2.4902). Draw 0's value is the median. The mutation
  `critical = float(critical_values[0])` passes all 94 tests (P_M7, `mutations2.log`). The
  implementer's M7 turned red only because it also swapped the SE. The doc claim that a mutation
  of "the median band" turns a test red is true of M7 but not of the critical-value half.
- **Gate impact:** a regression to draw 0's critical value passes the suite.
- **Smallest fix:** in that test, add the precondition
  `assert band.critical_value != band.draw_critical_values[0]` and pick a fixture seed (or R=4)
  where it holds; keep the existing `np.median` equality.

### Major 2. The theory text states the remainder rates without their conditions

- **Where:** `docs/technical-reference/longitudinal-tmle.md:905-909` ("Why the median keeps each
  draw's expansion": "Its remainder ... is $o_P(n^{-1/2})$", "The displacement term is
  $o_P(n^{-1})$") and `docs/technical-reference/cv-tmle.md:171-174` ("Each draw is asymptotically
  linear with the same efficient curve ... That remainder is $o_P(n^{-1/2})$").
- **Failing state:** both are unconditional. They hold only under each single-draw row's own
  conditions: the product rate over both nuisances, or a known mechanism; SDR has no
  one-correct-nuisance interval, and boundary/few-cluster fits supply no interval at all. A reader
  of either page takes the median as asymptotically linear on every fit (usage-control case d).
- **Smallest fix:** in both paragraphs, add "Under the conditions that the single-draw row of the
  estimator states," before the expansion, and say that a draw whose status supplies no inference
  makes the median supply none (the code already does this).

### Minor 1. Support and stagewise rows read draw 1 and do not name the draw

- **Where:** `src/cleverly/assessment.py:2974` (`_support_item`) and `:3576`
  (`_support_warning`); `src/cleverly/validation/longitudinal.py:261-299`
  (`LongitudinalDiagnostics.to_frame`, `converged` column).
- **Failing state:** on an R=3 fit the support detail and the truncation-above-tolerance warning
  come from draw 1 only, with no draw label; the stagewise `converged` column is draw 1 while
  `result.converged` is over all draws. A truncation breach in draw 2 or 3 does not reach assess.
  Plan 1.1 says "say so with format_draw".
- **Smallest fix:** when `n_repeats > 1`, append the `format_draw` text to the support detail
  (as the nuisance item already does), and grade the warning on the worst draw.

### Minor 2. Four combination paths have no witness

- **Where:** `src/cleverly/longitudinal/estimator.py:2096` (incidence_total SE at R>1, R1),
  `:2578` (summary split-noise lines, R2), `:3697` (truncation warning over draws, R3),
  `src/cleverly/study.py:1987` (`_narrow_bands` seed under `random_state=None`, R4).
- **Failing state:** each mutation passes the 94 tests (`mutations.log`): SE halved; split-noise
  lines suppressed; warning computed on draw 0 only; band seeded from the runtime instead of
  `config.multiplier_seed`. The code is correct today (probe2).
- **Smallest fix:** one assertion each: incidence_total SE equals the `_median_adjusted_variance`
  of the per-draw totals; the summary contains the split-noise line; a fixture where only a later
  draw truncates warns; a `random_state=None` CausalStudy band equals `median_bands(...,
  random_state=result.config.multiplier_seed)`.

### Minor 3. Registry maps sensitivity routes to a test that skips available routes

- **Where:** `tests/unit/test_longitudinal_repeats.py:1112`, `:1120`, test at `:900`.
- **Failing state:** every `SENSITIVITY_ROUTE` maps to
  `test_unavailable_capabilities_keep_their_reason`, which skips available capabilities. A route
  that becomes available at R>1 keeps a green registry with no witness.
- **Smallest fix:** in that test, assert `not capability.available` for each mapped route, so a
  newly available route fails until it gets its own witness.

### Minor 4. The docs cite 16 mutations with no in-repo artifact

- **Where:** `docs/technical-reference/longitudinal-tmle.md:962`,
  `docs/technical-reference/evidence.md:382`.
- **Failing state:** "16 source mutations, each of which turns a named test red, in
  `tests/unit/test_longitudinal_repeats.py`". The mutations live in the implementer's scratch log;
  the test file holds the witnesses, not the mutations. A reader cannot rerun the claim.
- **Smallest fix:** say "16 source mutations during review (not committed) each turned a named
  test red", or commit the mutation table under `tests/` with the test each one hits.

### Minor 5. A precondition depends on platform last bits

- **Where:** `tests/unit/test_longitudinal_repeats.py:637` (`assert any(gaps)`).
- **Failing state:** passes on 3.11 lock and 3.13 here; a BLAS or numpy change that removes the
  last-bit gap fails the fast tier with no defect.
- **Smallest fix:** make the precondition a `pytest.skip` with the reason, or build the gap
  deterministically (construct candidates whose matrix route and scalar route differ by design).

### Minor 6. `covariance()` Returns text is wrong at R>1

- **Where:** `src/cleverly/longitudinal/estimator.py:1384`.
- **Failing state:** "it is the plug-in covariance of the reported curves" also describes R>1,
  where the plug-in case is the matrix rule over draws.
- **Smallest fix:** say "of the reported curves on a single-draw fit, and the matrix rule over the
  per-draw plug-in candidates on a repeated fit".

### Minor 7. `median_derived` Raises section is incomplete

- **Where:** `src/cleverly/inference/results.py:365`.
- **Failing state:** the function re-raises KeyError, TypeError and CapabilityError through
  `_named_draw`; the docstring lists only ValueError.
- **Smallest fix:** list the four types.

### Nits

1. "twelve designs": `longitudinal-tmle.md:961` and `evidence.md:382`; `support.DESIGNS` has 13.
2. `src/cleverly/longitudinal/estimator.py:281`: "combines the ratio per draw on the odds scale"
   also fires for a logit-scale contrast, which is not a ratio. Say "combines each draw on the
   {scale} scale".
3. `src/cleverly/inference/influence.py:1301`: `log_psi = parts[0].log_psi if scale == "ratio"`
   is dead in the transform branch (a transform excludes the ratio scale). Remove it.
4. `tests/unit/test_longitudinal_repeats.py:790`:
   `... == report.items or len(assessed.validation.items) > 0` makes the equality vacuous. Drop
   the `or`.
5. Overlong source lines in the new section, `longitudinal-tmle.md:887-955` (up to 267
   characters). Wrap to the page's width.
6. `longitudinal-tmle.md:968` links `roadmap.md#x46-...`, which `docs/roadmap.md:221` defines;
   stage 2 deletes that row, so the link must change in the same change (`nox -s docs -W` breaks
   otherwise).
7. `longitudinal-tmle.md:906` ("The same argument holds on any inference scale that is
   differentiable at psi_0") runs two ideas in one long line; split for STE.

## Artifacts

Scripts and logs in `/home/claude/cleverly-beta-plans/_x46/implreview/`: `ab_review.py`,
`probe1.py`, `probe2.py`, `mutate_review.py`, `ab_*.pkl`, `ab_compare*.log`, `mutations*.log`,
`tests_*.log`, `prose.log`, `ruff.log`, `mypy.log`, `lockvenv.log`.
