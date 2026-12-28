# Batch E: fix of the independent review findings

## Open questions

None. The repairs are complete in both worktrees. Nothing was committed or pushed.

All 11 findings reproduced. **501 tests passed** across the six changed test modules. The new cross-design test passed in 15.11 seconds in the combined run and 25.69 seconds independently, both in one process.

## Findings

| # | Reproduced | Repair | Regression coverage |
|---|---|---|---|
| 1 | Yes | Shared the sampling-design declaration checks with the listing, preserving engine validation order. | `test_crossed_catalog_matches_previews` |
| 2 | Yes | Shared the longitudinal replicate exclusion for all three baselines. Fixed doses with BRR now list no available method. | `test_catalog_design_exclusions`, `test_fixed_dose_gformula_control` |
| 3 | Yes | Asserted every design row’s availability and exact `only` value independently. The hint translator rejects unconsumed text. | `test_catalog_design_exclusions`, `test_unknown_alternative_is_not_an_advertised_plan` |
| 4 | Yes | Shared the OAT treatment-pool restriction. Excluded impossible projections and retained feasible in-sample alternatives. | `test_crossed_catalog_matches_previews` |
| 5 | Yes | Applied the composite-indicator restrictions, including in-sample fitting, per-arm OAT and incompatible clusters. | `test_crossed_catalog_matches_previews` |
| 6 | Yes | Weighted estimated declarations on difference projections now require `guard=()`, explicitly identified as ordinary TMLE. | `test_crossed_catalog_matches_previews` |
| 7 | Yes | Excluded continuous log ratios with negative observed outcomes. The reason identifies the difference scale as a different question. | `test_negative_outcome_precludes_log_ratio_even_in_sample` |
| 8 | Yes | Qualified clustered recommendations by target, family, projection and missing treatment. Preserved clusters and weights. | `test_cluster_alternatives_keep_the_declared_question` |
| 9 | Yes | Narrowed both API docstrings and the refusal guide. Updated the clustered advice in the technical reference. | Preview matrix and documentation review |
| 10 | Yes | Replaced the per-stratum scans with grouped live-PSU counts, preserving empty strata and fold resolution. | `test_live_psu_counts_and_fold_draws` |
| 11 | Yes | Restored exact settings, requested strategies and complete alternatives in the five shared test locations. | Shared assertions and focused M6 mutation test |

### Mutation results

| Mutation | Original tests | Repaired tests |
|---|---|---|
| Fabricated availability with `only="cross_fit=False"` | Passed fixed, case and phase | All three failed |
| Appended `or strategy='greedy'` to paired-BRR advice | Passed | Failed |

The independent four-fit g-formula control also passed.

## Further wrong rows found

- Restricted treatment adjustment also invalidated incremental-mean TMLE. The listing now shares the engine’s refusal.
- EP without a fixed projection model also advertised impossible zero-based bounds for negative outcomes. Fixed and tested.
- Fixed-dose designs with replicates reached the baseline replicate refusal before the fixed-dose refusal for g-computation and IPW. The listing now preserves that precedence.
- Missing treatment with a continuous risk ratio reached the outcome-family refusal before the clustered OAT refusal. The listing now reports that first refusal.

No known incorrect row from the exercised matrix remains unresolved.

## Shared tests changed

| File | Reason |
|---|---|
| `test_clustered_ctmle_methods.py` | Restore full hint equality and exact clustered advice. |
| `test_point_targeting_settings.py` | Restore equality for the complete scale hint. |
| `test_fold_policy_rules.py` | Require the actual greedy strategy and complete alternative. |
| `_capability_sweep_support.py` | Require the actual OAT strategy and complete refusal text. |
| `test_group_a_experimental_fits.py` | Restore the actionable clustered alternative check. |
| `test_replicate_weights.py` | Verify grouped counts, empty strata, fold caps and assignments. |

The main catalog regression coverage is in `test_causal_study.py`.

## Before-and-after comparison

Compared the repaired library with `635c98ff` using a temporary source archive.

| Check | Result |
|---|---|
| Seven TMLE fits | Identical result tables and captured warnings |
| 48 method previews | Identical counts or refusal types and codes |
| 256 randomized PSU layouts | 180 identical fold draws and 76 identical refusals |
| 247 profiled listings | Zero observed training, planning, fold draws or warnings. Python and NumPy random states unchanged |

The fit comparison covered ordinary, clustered, missing-outcome, two-phase, case-control, paired BRR and unpaired BRR designs. It included estimates, standard errors, confidence intervals and support labels.

The grouped counting probe at 16,000 PSUs took approximately 1.03 ms after repair, compared with approximately 30 ms in the initial reproduction.

## Commands and results

| Command | Last line or result |
|---|---|
| `python -m pytest -q --durations=8` on all six changed test modules | `501 passed, 971 warnings in 148.56s` |
| `python -m pytest -q tests/unit/test_causal_study.py -k crossed_catalog --durations=1` | `1 passed, 178 deselected in 31.21s` |
| `python -m pytest -q tests/unit/test_capability_row_sweep.py -k 'M6 and reconfigured_ctmle_clustered'` | `1 passed, 3821 deselected in 7.78s` |
| `python -m pytest -q tests/unit/test_two_phase.py` with `MPLBACKEND=Agg` | `127 passed in 223.03s` |
| `ruff check .` | `All checks passed!` |
| `ruff format --check .` | `3954 files already formatted` |
| `mypy` | `Success: no issues found in 406 source files` |
| Scoped `tests.docs_impact` against `635c98ff` with the updated PR body | `PASS` |
| Scoped `git diff --check` in both worktrees | Clean |

Updated `plans/rows/X248/pr-body.md` with the corrected release notes and two additional documentation waivers for conditional-effects pages that already state the zero-bound requirement.

## What I could not check

- The offline Sphinx build stopped because `myst_nb` is missing. No network access was attempted.
- I stopped the additional full capability sweep at 17% after the changed modules and focused M6 mutation passed. The complete sweep has no verdict.
- The checkout is lean. I did not run the full repository suite or validation studies.
- The comparisons establish equivalence on the tested designs and settings, without establishing numerical identity for every possible fit.

No notebook output required regeneration. No threshold, seed, support label, study file, registry row or public option changed.

# Second fix

# X248 batch E repeat review fixes

## Open questions

No decision blocks these changes. A separate engine issue remains. Should per-arm OAT report a structured data refusal when no treatment-recorded row has a missing outcome? The engine still raises the original plain `ValueError`. The catalog reports the condition as an invalid declaration.

## Findings

All six reproduced on `codex/batch-e` at `f5e9ce24`. The changes are uncommitted.

| Finding | Reproduction | Change and regression test |
| --- | --- | --- |
| 1. False exclusions | Reproduced. All four old denial probes refused the continuous log ratio with missing treatment. Combining in-sample fitting and zero-based bounds planned 3 fits. | `test_crossed_catalog_matches_previews` runs the product below by design. `test_crossed_catalog_rejects_false_exclusion_with_joint_settings` pins the hint and falsifies this row in memory. |
| 2. Coincident missingness | Reproduced on 10 and 240 rows. Adaptive IPTW refused its default with `DataError`. The per-arm OAT offer raised `ValueError`. | The listing checks the recorded-treatment mask against outcome nonresponse, using the same mask operation and failure text as OAT. `test_coincident_missingness_requires_recorded_nonrespondents` checks the available set and the OAT condition. The crossing includes coincident, clustered and distinct indicators. |
| 3. Clustered advice | Reproduced for `ey_obs` and `ate, par`. Both received derivative advice that failed even in sample. | Advice checks the resolved request with `_reads_natural_course`, preserving the special handling of `all`. `test_cluster_advice_checks_every_missing_outcome_target` compares advice to actual derivative previews for single and joint targets, including an eligible ATE and risk ratio. |
| 4. Refusal order | Reproduced. An integer and a nested list raised `TypeError`, a bad projection raised `AttributeError`, and unknown or empty names gave the wrong advice. | Advice inspects plain names and validated projection types. `test_cluster_refusal_precedes_target_validation` checks plain ordinary-TMLE advice and `CapabilityError / implementation_gap / F22` for 42, None, unknown, empty, nested and mixed lists and a bad projection. |
| 5. Longitudinal scale | Reproduced. With bounds the one-visit TMLE, SDR, IPSI, g-computation and Riesz previews counted 30, 40, 40, 3 and 740 fits. All five defaults refused. | The listing shares the longitudinal engine's scale predicate and the point-treatment hint strings. TMLE, SDR and IPSI also accept in-sample fitting on the static regimens. G-computation with default learners and longitudinal Riesz need bounds. `test_longitudinal_scale_settings` and the crossing cover one and two visits, both BRR layouts, binary and event-time controls. The separable control keeps its hazard and one-step setting. |
| 6. Learned rules | Reproduced. Both two-phase and case-control binary studies had no available method and TMLE refused with X7. | The docstring now requires a design admitting the target and method. The crossing checks both learned-rule requests. |

### Ten-row ATE with coincident missingness

| Method | Preview |
| --- | --- |
| TMLE | `cross_fit=False` gives 4 fits |
| Adaptive IPTW | `cross_fit=False` gives 45 fits |
| DR-TMLE | `cross_fit=False` gives 310 fits |
| Collaborative TMLE | Unavailable. Only per-arm OAT passes the composite strategy restriction. It requires in-sample fitting and fails there for lack of a recorded nonrespondent. |
| SDR, IPSI, g-computation, IPW, parametric g-formula, Riesz TMLE, EP and adaptive TMLE | Unavailable across the settings tested |

## Mutation proof

The final table has 479 effects and 5,748 rows. Each row was flipped once in memory and passed to the same row checker used by the test. A false exclusion carried a fabricated refusal and no hint. It counted as caught only when a real preview succeeded and triggered the explicit test failure. A false offer carried neither refusal nor hint and had to fail its default preview.

| Flip | Failed as required | Survived |
| --- | ---: | ---: |
| Available to unavailable | 839 | 0 |
| Unavailable to available | 4,909 | 0 |

Every denied row gets the default split, explicit cross-fitting on and off, each with absent, zero-based and covering bounds. The product includes the applicable method options. These are greedy, ordered, discrete, lasso, learners, derivative and both OAT designs, ordinary and empty guards crossed with default and pooled reduced fits, the analytic representer, and hazard with one-step targeting. A binary outcome explicitly rejects supplied bounds with a plain `ValueError`. The test recognizes that case and the specific OAT defect without swallowing other unexpected errors.

To repeat the flips, run this in the library with `src`, `tests/unit` and the library root on the Python path.

```python
import dataclasses
import pytest
import test_causal_study as t
from cleverly._refusal import Refusal, RefusalReason
from collections import Counter

check = t._check_crossed_row
counts = Counter()


def flip(effect, row):
    fake = dataclasses.replace(
        row,
        available=not row.available,
        only=None,
        refusal=Refusal(RefusalReason.INVALID_DECLARATION, "Fabricated refusal.")
        if row.available
        else None,
    )
    try:
        check(effect, fake)
    except pytest.fail.Exception as exc:
        if not row.available or "accepts" not in str(exc):
            raise
        counts["available to unavailable"] += 1
    except t.CleverlyError:
        if row.available:
            raise
        counts["unavailable to available"] += 1
    else:
        raise AssertionError((effect.estimand, row))


t._check_crossed_row = flip
test = t.test_crossed_catalog_matches_previews
for design in test.pytestmark[0].args[1]:
    with pytest.MonkeyPatch.context() as m:
        test(design, m)
print(counts, counts.total())
```

## Further checks and comparison with `635c98ff`

- The same coincident-missingness error affected the binary risk ratio, odds ratio and counterfactual mean. The mask check fixes them too. The distinct-indicator control still allows per-arm OAT when it has recorded nonrespondents. No additional incorrect rows survived the expanded crossing.
- The reference sources came from `git archive --format=zip 635c98ff src` in scratch space. Six in-sample ordinary TMLE ATE fits matched exactly on estimates, standard errors, intervals and support records. Designs were plain, clustered, missing outcome, clustered missing outcome, missing treatment and coincident missingness.
- Across those designs, 72 previews matched on counts or exception type, reason and roadmap. The comparison covered TMLE, adaptive IPTW, DR-TMLE and greedy, per-arm OAT and derivative C-TMLE with cross-fitting on and off. Eight additional direct clustered previews also matched on refusal identity. The two output files had identical SHA-256 digests.
- A second comparison exercised 135 requests across clustered, two-phase, case-control, restricted-adjustment and missing-treatment designs with CTMLE, TMLE and DRTMLE. All outcomes matched the reference on acceptance or exception type, code and roadmap. The clustered CTMLE cases used the fit entry point. Other cases used previews. Malformed projections still raise `AttributeError` in ordinary TMLE and DR-TMLE on clustered and restricted designs, as on the reference. These are pre-existing engine validation defects outside the advice path. Changing their types would violate the requested limits.

## Commands and last lines

The shell used the sibling Python environment and scratch directory. The module list came from `git diff --name-only 635c98ff -- tests/unit/test_*.py`.

| Command | Last line or result |
| --- | --- |
| `python -m pytest -p no:cacheprovider -q tests/unit/test_causal_study.py -k crossed_catalog --durations=8 --tb=short` | `25 passed, 199 deselected in 53.08s` in one process |
| `python ../tmp/flip.py` | `Counter({'unavailable to available': 4909, 'available to unavailable': 839}) 5748` |
| `python -m pytest -p no:cacheprovider -q --durations=8 @modules` | `737 passed, 975 warnings in 380.41s (0:06:20)` |
| `ruff check .` | `All checks passed!` |
| `ruff format --check .` | `3954 files already formatted` |
| `mypy` | `Success: no issues found in 406 source files` |
| `tests.docs_impact.main` with `--base 635c98ff --worktree --body-file ../plans/rows/X248/pr-body.md` and Git diffs scoped to src, docs and tests/unit | `PASS` |
| `Get-FileHash` on the two pairs of comparison outputs | Matching digests in each pair |
| Scoped `git diff --check` in both worktrees | No output |

## Limits

The checkout is lean. No full repository suite, validation study or notebook rerun was attempted. The offline environment lacks `myst_nb`, so the Sphinx build is unverified. The settings product covers the advertised routes. It cannot establish success for every draw, learner or fitted result. No support label, seed, threshold, registry row, study file or public option changed. No commit or push.
