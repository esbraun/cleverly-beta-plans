Needs another review. 0 blockers, 1 major, 0 minors, 0 nits.

X186 statistical claims, plan rev 2, fbfcb13694e...9bbb86c60cc.

## Verified, no finding

- Targeting and estimator_kwargs in methods.py map the logistic bound, g_bounds and significance separately. TMLE and the canonical ordinary fit use 0.9995. The iterative solve shrinks the initial and updated logistic predictions. Linear corrections ignore it. A live EP rule can independently consume it, which _uses_submodel_alpha preserves. The observed-law-only path avoids a fictitious comparison.
- canonical_ctmle_derivative.py and the R runner use 0.995. All five C10 keys require it. The collaborative case test checks each row, including in-sample limits, multi-arm derived support and cluster restrictions. C09 Python constructors inherit 0.9995 for point-only support. The R sequence runner and fixed witness harness use 0.995.
- In tests/canonical/ctmle_derivative the performance tests pass 6/6, properties 21/21. Python declared-pair coverage is 743/800. The earlier performance tests at 33bf9458a08 give 741/800 and the C10.in_sample stated limit in _support_rows.py retains 0.9263, SE ratio 0.9318 and bias interval (-0.0030, 0.0013). equivalence.csv gives superior only for binary_constant_q and equivalent for both others. paired-tmle.csv passes both eligible parity witnesses.
- The change restricts which measurements license a fit. No numerical procedure, evidence threshold, inference or study input changed. No study rerun is warranted. No learner implementation, nuisance identity gate or learner certification was added. The EP loss is an estimator component.

## Finding

**Major M1.** docs/user-guide/settings.md:35, docs/technical-reference/collaborative-tmle.md:185 and docs/technical-reference/point-treatment-tmle.md:16 describe nuisance choices without telling users they choose and validate their learners. The general learner link in settings and the product-rate caveat in the point reference leave that responsibility implicit. This predates the patch, but guide/process.md step 6 requires checking each touched page under guide/science.md nuisance standard point 4. Add a sentence on each page assigning that responsibility and linking to methods-learners.md#choosing-and-checking-learners. The evidence table records a fixed study configuration and makes no learner recommendation.

## Remediation

| Finding | Resolution | Reason |
| --- | --- | --- |
| M1 | Fixed in `e45003a996b` | Settings, point-treatment TMLE and collaborative TMLE now assign learner selection and validation to the user and link to the validation tools. The point-treatment introduction leaves interval validity to the conditions in the adjacent table. |

Checks on the three pages

- `git grep -c 'methods-learners.md#choosing-and-checking-learners'` found no links at `9bbb86c60cc` and one per page after the edit.
- `python -m tests.prose` and `python -m tests.prose --update` passed with 24 accepted findings, none undecided and no ledger change.
- `ruff format --check` on the three files and `git diff --check -- docs` passed.
- `python -m pytest -q tests/unit/test_documentation_links.py tests/unit/test_documentation_settings.py tests/unit/test_documentation_prose.py` passed all 7700 tests.
- `nox -s docs` passed. No estimator, theory or study changed.
