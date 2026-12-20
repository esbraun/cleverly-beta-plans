# A supplemental check of documented calls

At `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`, run `python -B probes/A/signatures.py PATH_TO_CHECKOUT` from the audit directory with each interpreter. See [checkout](../runs/A/signatures-env.jsonl) and [PyPI](../runs/A/signatures-wheel.jsonl). Both Python 3.13.18 environments used cleverly 0.2.11, seed 72113 and one native thread per pool.

Both scans parsed 189 Python fences on 40 Markdown pages and 452 code cells in 28 notebooks. Of 819 cleverly import occurrences, 818 resolved. Across 211 distinct direct targets, 1,234 of 1,235 call sites bound to the installed signatures, including eight manually traced argument shapes at four sites in the separable-effects, survey-nonresponse and trial-with-external-data notebooks. Both scans detected planted missing imports, missing attributes, a missing argument and a bad keyword. A valid unpacked call bound.

The sole blocked import and call were for `TDTransformerModule` in `docs/user-guide/methods-learners.md:977,985`. Both environments lacked torch, which the guide explicitly requires at line 883. The installed source in both declares `__init__(self, spec, generator, *, encoder=None)` at `learners/torch/_transformer_module.py:130`, consistent with the example. No additional defect identified.

This checks direct names and dotted targets rooted in explicit cleverly imports in page order. No guide setup or examples were executed. It excludes inferred instance methods, runtime dispatch, value checks, results and printed output. For 26 calls with `**kwargs` signatures, binding alone cannot establish keyword validity inside the function.
