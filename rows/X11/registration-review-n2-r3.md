# X11 (n2) registration re-review, round 3: learned-rule-ovb-limits

Reviewer: fresh narrow re-reviewer. Worktree `/home/user/cleverly-tmle-n2s`, branch
`claude/x11-n2-study`, head `3337c4133`, previous reviewed head `ddbfc3299`. Scope: the one
commit `3337c4133`, checked against N1 to N5 of `registration-review-n2-r2.md` and for new
blockers or majors. I did not touch the worktree. Tests, mutations and probes ran on `git archive`
copies of both heads in the session scratchpad (`r3/`, `r3base/`, `mut3.sh`, `p3.py`, `p4.py`),
with bytecode writing off.

## What I ran

- On the head copy, unmodified:
  - registry, check-summaries, limit-coverage registry, `test_learned_rule_bound_limits.py`, `test_sensitivity_summaries.py`, `test_omitted_variable_part_g.py`, `test_omitted_variable_repeats.py`, `test_optimal_rule_sensitivity.py` and `test_serialization.py`: 608 passed.
  - every `test_omitted_variable_*.py`, `test_summary_contract.py`, `test_summary_coverage.py`, `test_summary_and_message_accuracy.py`, `test_diagnostic_summary_stability.py`, `test_learned_rule_ovb_limits_design.py`, `test_sensitivity_multi_arm.py`, `test_sensitivity_units.py`, `test_estimator_contract.py`, `test_plotting_core.py` and `test_documentation_api.py`: **3 failed**, 5067 passed (NF1, NF2).
- On the `ddbfc3299` copy: `test_summary_contract.py` 3458 passed. `TestReplaceKeepsTheStoredLimits` 19 passed. The three failures are new in this commit.
- Nine source mutations, one at a time, against the registry, check-summaries, bound-limits, sensitivity-summaries and part-G files (398 tests).
- Probes: `dataclasses.replace`, a pickle round trip and equality of a learned-rule bound. The full summary and `to_dict()` of the `bounds_learned_rule` and `bounds_optimal_rule` summary fixtures.
- The NF1 fix (below) on the copy: summary contract, registry, check-summaries and limit-coverage registry gave 3724 passed.

## Prior findings

| finding | status | evidence |
| --- | --- | --- |
| N1 (major): bound's RVa licensed at the user's strength | fixed | `omitted_variable.py:1768-1777` adds `_rva_strength` = abs(rho) rva / sqrt(1 - rva), with `None` outside [0, 1). The bound (`:3656`) and `robustness_value()` (`:4560`) both call it with the same `rva` from `_robustness_values` and the same `rho`. The two surfaces agree: the summary note (`_summaries.py:433-436`) and its full-detail evidence line (`:479-483`) both read `rva_reading`, and `to_dict()` adds `rva_limit_licensed` and `rva_limit_sentence` (`omitted_variable.py:3386-3390`). `test_the_bound_reads_its_robustness_value_at_its_own_strength` pins the licence, the sentence and the rva against `robustness_value()` on the S1 fit. The new field is the last dataclass field with a default and is in the public `__init__` (`:3125`, `:3160`, `:3194`), so `replace()` and pickle carry it. I checked both: they round-trip equal, and the bound equals its replace. `limit_reading` and `rva_reading` both join equality, which is consistent. `SensitivityBounds(` has one construction site in `src`. No `replace(bound, ...)` in `src` drops it. `serialize.dumps` does not take bounds. The assessment's omitted-confounding and robustness items print neither licence, as before. The summary prints the RVa note only when the limits themselves read licensed (`elif`). When the limits are descriptive, the "one-sided limits" note already covers the RVa, and `to_dict()` still carries `rva_limit_licensed`. Two fast-suite tests now fail (NF1, NF2). |
| N2 (major): no control on the strength value or the RV call site | fixed | `test_each_strength_cap_is_the_calibration_strength` (rel 1e-12), a widening at 1.01 x the cap, `test_a_fit_just_inside_or_outside_the_cap` and `test_the_robustness_value_licence_reads_its_strength`. Mutation results are in the table below. |
| N3 (minor): monotone-coverage interpolation | fixed | Page `:337-344`, the `_LR_STRENGTH` comment (`_interpretation.py:1704-1708`), the row sentence (`:1863-1865`) and validation-methods `:1449-1451` now say what was measured: 0.274, plus zero, where the limits are the estimate's own interval. Strengths in between rest on Theorem 4 at each fixed strength and were not measured. Coverage need not be monotone. That is true. I found no leftover of the old "carries less of it" argument. |
| N4 (nit): level of the zero-strength witness | fixed | "the estimate's own interval at the matching level" on the page, in the row sentence and in validation-methods |
| N5 (nit): `None` strength called stronger | fixed | `_interpretation.py:804-808` says "strength None (no single strength)", and `:2427-2431` says "no single confounder strength". The `_WIDENINGS` entry pins the text. |

### N2 mutation results (398-test set)

| mutation | result |
| --- | --- |
| `_LR_STRENGTH` x 2.5 | 18 failed (caught) |
| `_LR_STRENGTH` x 3.2 | 19 failed (caught) |
| `robustness_value` reads at strength `0.0` | 3 failed (caught) |
| `robustness_value` reads at `rva`, inversion dropped | 2 failed (caught) |
| `_rva_strength` returns `rva` (both surfaces) | 1 failed (caught) |
| bound's `rva_reading` read at the bound's own strength | 3 failed (caught) |
| bound's `rva_reading=None` | 4 failed (caught) |
| summary's RVa descriptive note dropped | 1 failed (caught) |
| `to_dict()` `rva_limit_licensed` forced True | 1 failed (caught) |

All four mutations from the earlier review now fail, and so do the five new ones.

## New findings

### NF1 (blocker): the bound's summary prints a 16-digit float, and the fast suite fails on it

`src/cleverly/validation/_interpretation.py:807` formats the strength as `{fit.strength!r}`.
Before this commit, a learned-rule bound's printed evidence sentence carried the user's strength,
such as 0.05, whose repr is short. The bound now also prints `rva_reading.sentence`
(`_summaries.py:479-483`), and that strength is computed: abs(rho) rva / sqrt(1 - rva).

Failure scenario: `tests/unit/summary_fixtures/sensitivity.py:226-240` (cf 0.05/0.05 on the
small learned-rule and optimal-rule fixtures). `bounds.summary(detail="full")` prints
"Evidence for the robustness value of the limit: ... strength 0.8068712492943871 (above
0.2739)", and the optimal-rule fixture prints 0.8509229594904331. The same text goes to
`to_dict()["rva_limit_sentence"]`. `test_summary_contract.py:215` (`_HEX`) rejects it, and
`test_the_text_holds_no_library_internals[full-sensitivity:bounds_learned_rule]` and
`[full-sensitivity:bounds_optimal_rule]` fail. Both pass on `ddbfc3299`. The same unrounded
number already reached `robustness_value()`'s full summary (`_summaries.py:597-598`) on a
learned-rule fit from `ddbfc3299` on, but no summary fixture covered that path.

Fix: write `f"strength {fit.strength:.4g} (above {self.strength_max:.4g})"`. On the copy this
passes the summary contract, the registry, check-summaries and limit-coverage registry (3724
passed). The `_WIDENINGS` texts ("strength 0.9", "strength ") still match.

### NF2 (blocker): the pinned public signature of `SensitivityBounds` was not updated

`tests/unit/test_omitted_variable_refusals.py:1127-1158` pins `PUBLIC_PARAMETERS`, which ends at
`"natural_course"`. The commit adds `rva_reading` as the last constructor parameter
(`omitted_variable.py:3160`). `TestReplaceKeepsTheStoredLimits::test_the_public_signature_is_unchanged`
(`:1226-1230`) fails with "Left contains one more item: 'rva_reading'". It passes on `ddbfc3299`.

Fix: append `"rva_reading"` to `PUBLIC_PARAMETERS`, and change the `[:-15]` slice at `:1230` to
`[:-16]` (the new parameter has a default).

The remediation reported "7308 passed" on the re-review's sets. Neither failing file was in
those sets, and the fast suite (`pytest -q -n auto --dist loadgroup`) was not run. Run it before
handing off.

No other new findings. The docs passages and docstrings match the code. The docstring order
differs from the signature, but that was already true before this commit, and `PR03` is not
among the enabled checks (`docs/conf.py:86-94`).

Verdict: needs fixes
