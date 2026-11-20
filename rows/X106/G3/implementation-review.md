# X106 G3 implementation review

Independent Opus medium subagent, 2026-11-20, on cleverly-tmle `claude/x106-part-g3` at
`314621883` against [the comparison plan](comparison-plan.md) rev 4.

**Verdict: READY AFTER FIXES** (no major findings).

Checked and found correct: the resume is bitwise (the `_run_empirical_refits` / `_empirical_draw`
split keeps the old loop's logic: family-mismatch raise, preparation failures raised unless
retained, records and failures in replicate order, the ratio filter after the merge); the JSON
round trip changes no value or type (every record field is a Python int, float or str); progress
is called after `os.replace` and outside both `except Exception` blocks, and no caller catches a
broad exception around it; the W2 and W5 mutation controls fail when their component is wrong;
`_invoke` strips both keywords from the cache key and the alias filing.

## Findings

1. minor: the preview's refusal on an unseeded call differed from `refute`'s: it raised the seed
   refusal before checking the estimator, data, estimates and estimand, and its wording differed.
2. minor: `run_all` kept the two keywords in its own cache key and in each item's `arguments`
   (a lambda there made the report unpicklable).
3. minor: an object-dtype array inside a learner's settings crashed the key walk.
4. minor: no witness for the address-repr refusal, nor for the estimates part and the weights and
   cluster additions of the data part separating fits on their own.
5. minor: `request.json` was written before any draw, so a call stopped during draw 0 left a
   directory that refused any changed request.
6. minor: concurrent calls on one directory can lose per-test parts; the temporary name used only
   the pid.
7. nit: `RefutationProgress.failed` counts before the ratio filter, unlike its docstring.
8. nit: a variable-importance cache hit still writes `candidates.json`.
9. nit: a bound method keys by name only, and an object without `get_params` or fields by its
   repr.
10. nit: docs wording (the data fingerprint is not about commits; a 7-sentence paragraph; "can
    run for hours").
11. nit: W1's first position stops after one draw, not before any.

## Resolution (commit after `314621883` on the same branch)

1. Fixed. The preview opens the same session as `refute`, with the seed part marked drawn, so it
   checks every part in `refute`'s order and raises the seed refusal at the seeds part. `refute`
   now words a drawn seed's refusal the same way ("this call draws a fresh one"). W9 asserts the
   two messages are equal for another estimator and for the same unseeded fit.
2. Fixed. `run_all`'s key and `_effective_arguments` go through `_cache_arguments`. New witness
   `test_w5_run_all_leaves_the_keywords_out_of_its_key`.
3. Fixed. An object array keys by its shape and the walk of its items. Witness in
   `test_w3_an_addressed_setting_refuses_by_path_and_an_object_array_keys`.
4. Fixed. That witness also asserts the address refusal names `outcome_learner.params['tag']`.
   `test_w3_a_fit_that_differs_only_in_its_weights_refuses` refuses at the data part, and its
   mutation control (data part without the additions) refuses one part later, at the estimates.
5. Fixed. A directory with no draw file takes a new request (and a test with no draw file takes
   new parts). Witness `test_w3_a_directory_with_no_draw_takes_a_new_request`, which also covers
   finding 11's empty directory.
6. Documented: one call per directory at a time (class docstring and technical reference). The
   temporary name adds a uuid. No lock file: the plan does not call for concurrent writers.
7. Fixed: the docstring says what is counted.
8. Kept, documented in the facade docstring ("a variable-importance run still records its
   candidates' names"). Recording the name before the cache lookup is harmless.
9. Documented in the technical reference; the estimates part separates such fits.
10. Fixed.
11. Covered by the finding 5 witness.
