**Verdict: implement.**

# X224 plan rev 2: review 2 (narrow)

Plans commit read: `0bafc3471` (`rows/X224/plan.md` rev 2), diffed against `fbb18158`. Code read at
cleverly-tmle `4940e26b`. Unchanged sections were not reviewed again.

New findings: **0 blockers, 0 majors, 0 minors, 0 nits.** All seven findings of review 1 are resolved.

| finding | severity | resolved | ground |
| --- | --- | --- | --- |
| 1. The mutation of `ratio` survives | major | yes | Section 4 checks the reason and the evidence in `test_a_ratio_helper_agrees_with_the_result`, whose experimental branch already asserts both. Check A: the mutation gives `NO_ROW_DERIVED_REASON` and evidence `()`, so the case fails. The case also fits that branch's assertion on `ratio_contrast`, whose reason is `NO_ROW_DERIVED_REASON` |
| 2. `smooth_contrast` does not change | minor | yes | Section 1 drops it from item 2. The new sentence is true: `smooth_contrast` passes no `quantity`, so `combine_support` downgrades it; `contrast` always goes through `_unmeasured` |
| 3. Scale sentence and repetition | minor | yes | The sentence presupposes no law. It is true for all six fits of check A, a continuous outcome with Z included. `ratio` adds it alone, and it appears once beside the configuration sentence. Removing the continuous branch loses no label, and no test or doc pins its text |
| 4. Assertions that break or empty | minor | yes | Section 4 names all three assertions and the doctest. The other pinned substrings (`test_mediation_refusals.py:289`, `:335`; `test_mediation_result.py:155`; `test_support_reason_text.py:320`) hold under the new wording |
| 5. The tie from table to study | minor | yes | Check B: the stated rule, applied to both studies, gives the six entries of section 3 with their studies and scales. `mediation_registry` is already in a tier list (`tests/tiers.py:248`) |
| 6. Documentation details | minor | yes | Section 7 makes each edit definite, and the cited lines match |
| 7. Loaded results | nit | yes | Section 6 |

## Checks run

A. Section 3 was applied to a scratch copy of `src` at `4940e26b` (deleted), with 400-row fits, two
folds and `random_state=0`. Unmutated:

| fit | blocks | effects | `result.ratio` | `ratio_contrast` |
| --- | --- | --- | --- | --- |
| interventional, no Z, binary, ratio | supported | experimental | experimental, `("X5",)`, scale sentence once | experimental |
| interventional, no Z, binary, difference | supported | supported | experimental, `("X5",)`, scale sentence once | experimental |
| natural, no Z, binary, ratio | supported | experimental | experimental, `("X5",)`, scale sentence once | experimental |
| interventional, Z, binary, ratio | supported | supported | supported | supported |
| interventional, no Z, continuous, difference | experimental | experimental | experimental, both sentences once | experimental |
| interventional, Z, continuous, difference | supported | supported | experimental, scale sentence once | experimental |

Each mutation of section 4 changes something the planned tests assert:

| mutation | what changes on the no-Z interventional binary fit |
| --- | --- |
| `confounder=True` in `_result` | the three ratios and `ratio_contrast` read `supported` |
| `confounder=True` in `ratio` | the reason becomes `NO_ROW_DERIVED_REASON` and the evidence `()`; the label does not move |
| unconditional `derives` | `ratio_contrast` reads `supported`; nothing else moves |

B. The licensing rule of section 4 was computed from `mediation_static.CALIBRATION_LAWS`,
`CALIBRATION_LABELS`, `mediation_incremental.LAWS` and the laws' `has_z` and `continuous`. The
result equals the planned table.

Not run: the test files themselves, which do not exist yet.
