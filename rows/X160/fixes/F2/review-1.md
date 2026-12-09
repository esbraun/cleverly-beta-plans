# X160-F2 plan, review 1 (independent)

Reviewed: `plan.md` rev 1, against cleverly-tmle `origin/main` = `6547af18` (unchanged since the
pin), the finding, audit README sections 1 and 4, `CLAUDE.md` and `docs/architecture-invariants.md`.

## Verdict

The chosen design (b) is sound and is the right option. It makes the retained memory linear in m,
and at R0 with m = 100 it lands under the 3 GB and 8-design lines. Bit identity holds by
construction for the cases the brief lists:

- **Names are unique.** `CausalData` refuses colliding covariate names
  (`data/causal_data.py:3231`), so a name-keyed store cannot merge two columns.
- **The encoding, constant drops and duplicate drops are decided per column, on the same rows.**
  The candidates cannot have missing values, and `_same_rows` checks the row count. A duplicate
  drop only removes a name.
- **Weights, clusters, delta, `dropped_covariates`, `duplicate_covariates`,
  `added_covariates` and `encodings` stay on the stripped `CausalData`.** `CausalData` has no
  `__post_init__`, and `n` reads `outcome` (`:1163`), so a `(0, 0)` design is safe inside the
  module.
- **`TMLEResult` has no `__post_init__`, and its only `init=False` field is `assessment_cache`,**
  which the plan carries across.

Two majors need plan changes before implementation. The rest are minor.

## Major

### M1. The composers rebuild each design many times per call, and the plan leaves this uncosted and untested

Change 2 says the 14 `_facades` call sites "then read the cached records", and that only
`_invoke`, `planned_refits` and `_template` need a live facade. That is wrong for the passes that
depend on the arguments, which cannot be cached ahead of time:

- `_capability_for_arguments` (`_exposure_ranking_assessment.py:154-158`);
- `_require_call` (`:261-270`);
- `_validated_arguments` (`:220-232`, one candidate after another);
- `_effective_arguments` and `_bind_arguments`, through `_template`;
- `assessment.py:6337` (`_interpreted`, one rebuild per candidate per report row).

So one composed call rebuilds every candidate's design 3 to 5 times, and `validate()` and
`assess()` multiply that by the number of operations. At R0 with m = 100, about 30 passes give
about 3,000 fresh 0.35 GB allocations and gathers, roughly 1 TB of copying. That is hundreds of
seconds, against the "diagnostic with no refit" line of max(60 s, 0.5 x fit wall). `R0-rank20`
is tighter, because its fit wall of 125 s puts the line at 62 s. Nothing in the plan bounds the
count.

**Fix:**

- Restructure each composed call by candidate. Run the refusal side for one candidate on one
  rebuilt fit: validate the arguments, `_require_call` and `_capability_for_arguments`. Then rebuild
  each candidate once more in `_invoke`, and interpret its report in the same loop, so that
  `_interpreted` needs no third rebuild. This keeps "every refusal before any refit" with at most
  2 rebuilds per candidate per operation.
- Cache only the rows that do not depend on the arguments (`_gated_map`, `_capability_map`,
  `_names`, `_estimand_candidates`).
- Add a test that counts calls to `_CovariateStore.design`. It asserts at most 2m per executed
  operation for `ranking.validate()`, `ranking.assess()` and one `ranking.diagnostics.*` call.
- Add the `R0-rank20-validate` and `R0-rank100-assess` cells to the rerun table. Their acceptance
  line is report wall < max(60 s, 0.5 x fit wall).
- If it is still too slow, run the gate passes on a fit with a zero-stride read-only placeholder
  design. Do that only with a test that every gate row equals the full fit's row, for every
  operation.

### M2. The strip is proven complete for one L0 TMLE fit only, and the absolute bound is circular

The attribute walk covered `ranking.fits["a0"]` of a plain, non-cross-fitted TMLE. But a
ranking accepts TMLE, CTMLE and DR-TMLE templates, with or without cross-fitting (the
`exposure_ranking` family methods, `assessment.py:370`). A fit holds other places a design could
live:

- `NuisanceEstimates.companion` holds a `CausalData` (`_nuisance.py:591, 875`);
- CTMLE's `_Selector` holds `self.data` (`ctmle.py:5152`);
- the result holds `estimator=self`.

Replacing only `result.data` would leave any such reference pinning the full design, and nothing
in the plan would notice. Test 1's absolute bound sums "the nbytes of the arrays that one stripped
fit holds, summed from the result itself", so a leaked design raises the allowance by the same
amount and passes. The plan's test 4 also tracks only `_prepare` and `store.design` outputs. A
cached answer from a refit, or a report that holds a rebuilt fit, can pin a design that was built
by another route, and the cache now persists across accesses.

**Fix:**

- Add a reference-walk test (recursive over dataclass fields, dicts, tuples and
  `gc.get_referents`) over every stripped fit. Run it for each `FIXTURES` template plus a CTMLE
  template and `cross_fit=True`. Assert that no reachable ndarray has `ndim >= 2`,
  `shape[0] == n` and `shape[1] >= 2`, except an explicit allow-list of narrow arrays. Also
  assert that no reachable `CausalData` other than the stripped one has a non-empty
  `covariates`.
- Run the same walk over every stripped fit's `assessment_cache` after `validate()`, `assess()`
  and one sensitivity call.
- Make the absolute bound independent of the result. Use R(32) - R_nokeep(32) <= store bytes +
  32 x c_max x 8n, with a fixed c_max of about 30 vectors.

## Minor

1. **The guard is weaker than the claim.** `np.array_equal(..., equal_nan=True)` accepts
   `-0.0` against `0.0` and any NaN payload. To match the "byte for byte" claim, compare the
   bytes instead (`a.view(np.uint64)` equality, or `tobytes()`).
2. **The peak arithmetic leaves out the learner's transient.** `R0-rank100-nokeep` already
   shows 0.64 GB above the data for the live design plus learner copies. With the store and the
   kept fits, the last fit's peak is about 0.35 + 0.64 + 1.0 to 1.3 = 2.0 to 2.3 GB above the
   data, not 1.8 to 2.1. The acceptance line "at most 2.3 GB above data" can then fail on a
   correct fix. Expect 2.0 to 2.6 GB, and judge the cell by the section 4 lines (3 GB, 8 designs).
3. **Do not leave the `keep_fits=False` path to the implementer.** Take the unified path: one
   code path, no `muted()` branch, and 0.35 GB is well inside the lines.
   `test_a_second_preparation_that_shows_its_warnings_is_caught` monkeypatches `muted`, so it
   becomes vacuous; delete it. `test_the_user_sees_each_warning_as_often_under_both_settings`
   and `test_the_fits_recorded_warnings_are_unchanged` keep the guarantee. Update the docs
   sentence "prepared a second time" accordingly.
4. **Simpler API.** The field rename to `kept` and the public `KeptFits` class are not needed.
   Keep `kept_fits: Mapping[str, TMLEResult]` and hand it a private `_KeptFits`. This avoids
   edits to the public-name lists (`tests/unit/test_estimator_contract.py:138, 523`),
   `docs/api/object-index.rst` and the release notes' API section. Note that `kept_fits` is
   `compare=True` today and the plan makes it `compare=False`. Say so, or keep the comparison.
5. **The mapping methods that rebuild everything.** `_KeptFits` must also override `__eq__`,
   because `Mapping.__eq__` builds `dict(self.items())`, which is m designs at once. Test 6's
   count of `design` calls should cover `in`, `len`, `keys()` and `==`.
6. **Equality in test 6.** "Equal in every field" cannot use the dataclass `==` on a
   `TMLEResult`: the arrays inside `estimates` and `repeats` make it ambiguous, and
   `assessment_cache` is a compared field. Compare field by field, by bytes, as the
   bit-identity test does.
7. **Robustness of the regression test.** After the fix, any linear cost gives
   R(32)/R(8) <= 4, so the main assertion is robust. `tracemalloc` is per process, so xdist
   does not affect it. But the control's margin depends on the per-candidate overhead c,
   measured in n-vectors, and Python object graphs at n = 1,500 inflate c. The reverted ratio is
   4(38 + c)/(14 + c): 7.4 at c = 14, but 5.5 at c = 50.
   - Use n = 5,000, as the existing test does, or m = 8 against 48.
   - Compute the baseline measurements once in a module fixture shared by the controls, and keep
     the module on one `loadgroup`.
   - Clear control 2's module-level list in a `finally` block.
   - The "about 20 s" budget is optimistic: the existing two-run test alone takes 9.9 s
     (`tests/ci-durations.json:2159`). Re-estimate it, and record it in `tests/ci-durations.json`.
8. **Pickling.** `setflags(write=False)` does not survive pickling. Add one `pickle` round trip
   of a kept-fit ranking, with the bit-identity assertions on `fits[c]` after it, so that the
   store keeps its contract under joblib or `copy.deepcopy`.
9. **Docs.**
   - The `ranking-exposures` notebook reads `run.fits[name]`, so run its slow test, as planned.
   - If `KeptFits` stays public, add it to `docs/api/` and to `tests/docs_map.py`.
   - The `docs/architecture-invariants.md:687-693` paragraph should also state the
     rebuild-count bound from M1.
   - `R1-rank100` at 100 CatBoost fits may run past the session limits. Mark it as
     extrapolated, under the README section 4 rule, if it cannot run.

## Over-engineering check

Option (b) is the minimum that clears the lines under both settings. The rejected options are
correctly costed. The only simplification of equal merit is minor 4: no new public type, and no
renamed field. The heaviest part of the plan is change 2. M1 makes it a candidate-major loop
rather than a cache layer, which is also simpler.
