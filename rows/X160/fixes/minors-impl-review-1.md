# X160 minors (F1, F3, F4, F5): implementation review 1

- Branch: cleverly-tmle `claude/x160-minors` at `ee1187ee` (worktree `/tmp/x160minw`), reviewed
  as `git diff origin/claude/x160-f2-keep-fits...HEAD` (one commit).
- PR body draft: `/tmp/x160-minors-body.md`.
- Verdict: **ready after the minors below**. No blocker, no major.

## What was verified

### F1, statistical correctness

- Validity unchanged. `_canonical_step_down` (`src/cleverly/exposure_ranking.py:1130-1154`)
  permutes the p-values and takes `correlation[np.ix_(order, order)]`, which is the correlation
  of the permuted rows, then runs the unchanged `_null_draws` and `_step_down` and scatters the
  result back with `restored[order] = adjusted`. `N(0, P R Pᵀ)` is the law of `P Z`, so the
  procedure is the same step-down max-T on a relabelled family: FWER control is unaffected.
- Order invariance. The row order fed to the draws is a function of the set of labels only.
  Ties in t are broken by `np.argsort(-t, kind="stable")` in `_step_down`, now over the
  canonical order, so tie-breaking is also order-free. Several parameters per candidate are just
  more labels (`Z: ate[1.0 vs 0.0]`, `Z: ate[2.0 vs 0.0]`), sorted by the same key.
- `_canonical_key` is a total order on all strings. `re.split(r"(\d+)", s)` always has odd
  length with text at even and digit runs at odd indices, so positions compare like with like;
  `int()` accepts every Unicode `Nd` digit that `\d` matches; the trailing `label` element breaks
  `X01`/`X1` ties. Distinct labels never tie.
- Duplicate labels: candidates are distinct strings and parameter names start with the estimand
  stem, so `f"{candidate}: {parameter}"` cannot collide in practice (see nit N1).
- `variable-importance` study: its fit order is canonical. Checked directly:
  `sorted(fit_labels, key=_canonical_key) == fit_labels` for `X1..X10, Z: ate[1.0 vs 0.0],
  Z: ate[2.0 vs 0.0]`, the order of `law_module.NAMES` that `independent_max_t`
  (`tests/studies/variable_importance.py:256`) recomputes in. The identity gate therefore
  still holds at `rtol=1e-12`, and `test_variable_importance_design.py` (which runs
  `check_identity` live) passes. No rerun owed; no manifest touched.
- No other committed artifact reads `rank_exposures` adjusted p-values: `tests/canonical/` has
  none, and the only docs output is `docs/examples/ranking-exposures.ipynb`.
- Tutorial: five candidates; the canonical order (`followup_booked, home_health_referral,
  medication_review, teach_back, transition_navigation`) differs from the fit order, so the
  draws were reassigned. Moves are 0.0001-0.0021, inside the Monte Carlo error at
  B = 10,000 (about 0.0035 at p = 0.14). Estimates, raw p-values and intervals are unchanged;
  every prose quote (0.1364, 0.9093) matches the outputs, and no conclusion changed. The
  `booking follows` row's adjusted value moved 0.0002 -> 0.0001 and is not quoted in prose. The
  stamp's `dependency_lock_sha256` change is a refresh: the new value equals the base branch's
  own `uv.lock` hash, so the base stamp was stale.

### F3, F4: before any fit, in run and plan

- `_check_adjustment` refuses a negative seed under both adjustments, and the plan and the run
  share it. The F4 presence and NaN loop (`exposure_ranking.py:1320-1336`) runs before
  `engine()` and the per-candidate `prepare`. The tests assert `NeverFit.calls == 0`.
- Behaviour change worth a line in the PR body: `adjustment="bh", multiplier_seed=-1` used to
  run and is now refused. The body says "under either adjustment", which covers it.

### Mutation controls, re-run by hand

In a scratch copy (`/tmp/x160mut`, code untouched in the worktree):

- All three reverted together (draw in fit order; seed check off; presence and NaN loop off):
  11 of the 12 selected tests fail, namely the order-invariance test, all four negative-seed
  cases, all four later-candidate NaN cases and both absent-candidate cases. The one that passes
  is `test_the_adjusted_p_values_follow_the_procedure`, whose fixture's order is already
  canonical (expected; the invariance test carries F1).
- Only the polars `is_nan` clause reverted: exactly the two polars cases fail.

### Prose-report acceptance

The base branch fails `test_every_finding_carries_a_judgment` (verified in `/tmp/x160f2w`), so
the paragraph at `validation-methods.md:5692` came from #1114. This branch adds the judgement.
See minor M1.

### Tests run

`test_rank_exposures.py`, `test_rank_exposures_max_t.py`, `test_rank_exposures_retention.py`,
`test_variable_importance_design.py`: 195 passed. `test_notebook_freshness.py`,
`test_documentation_prose.py`, `test_documentation_runtime.py -k ranking`: 47 passed.
`python -m tests.docs_impact --worktree --base origin/claude/x160-f2-keep-fits`: PASS.

## Findings

### M1 (minor): the prose acceptance is for a base-branch paragraph, and its reason is weak

`tests/prose-report.md:34` accepts the 7-sentence paragraph at
`docs/technical-reference/validation-methods.md:5692` with "a break would separate the rule from
its cost". The paragraph covers four subjects: report shape, availability, status combination,
and rebuild cost. "A composed call rebuilds one candidate's fit at a time: ..." opens a separate
subject, the cost and order of the rebuild. Splitting there clears the finding with no ledger row.
The paragraph and the failing check both come from #1114, so the fix belongs there (or this PR
should say it repairs a base-branch failure).
**Fix:** split the paragraph before "A composed call rebuilds" (preferably on #1114) and drop the
ledger row. If the row stays, give a reason that holds.

### M2 (minor): new refusal prose breaks the sequence it sits in

`docs/technical-reference/validation-methods.md:5576-5578` (break at 5577, sentence at 5578): the paragraph break comes before "A
bare string names one candidate, and one covariate." That sentence is not a refusal, and it
separates "The estimator's fold-policy and declaration refusals then run once" from the list of
refusals that "then" follows. The comma in "one candidate, and one covariate" also reads oddly.
**Fix:** keep the refusal sequence in one paragraph. Put the bare-string sentence where the
inputs are described, or at the end ("A bare string for `candidates=` or `covariates=` names one
column.").

### N1 (nit): duplicate labels would fall back to input order

`_canonical_step_down` (`exposure_ranking.py:1145`) sorts by the joined label string. Two rows
with the same label would keep their input order (stable sort), and invariance would fail for
them. This cannot happen with today's labels. Sorting on the `(candidate, parameter)` pair, or
adding the candidate name as a secondary key, removes the dependence on the separator.
**Fix:** optional; at least drop "distinct labels never tie" from implying all rows are distinct.

### N2 (nit): "identical" holds to rounding, not to the bit

The correlation is computed from the curves in fit order and then permuted, and the audit
measured estimates that differ by about 4e-15 across orders. One exceedance comparison could
therefore flip at a threshold, a change of 1/B. The test's `atol=1e-12` passes, and the docs'
"unchanged" is fair. **Fix:** none required. If wanted, build the correlation from the curves in
canonical order.

### N3 (nit, pre-existing): integer column labels crash before the string-label refusal

`pd.DataFrame(array)` with `candidates=[0, 1]` gives `AttributeError: 'DataFrame' object has no
attribute 'is_null'` on both the base and this branch. narwhals reads an integer key as a row,
and the new `frame_view[candidate]` loop (`exposure_ranking.py:1326`) has the same exposure.
**Fix:** out of scope here. A follow-up can call `_require_string_labels` on the candidate
and covariate names before the presence loop.
