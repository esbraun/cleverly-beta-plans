## What this changes

X296 addresses EFA-113. Start with `src/cleverly/riesz/dictionary.py`. Direct fits used to retain a sorted copy of every continuous training column in every outer fold, even for a declared raw basis. The fitted dictionary now reconstructs detached columns from the observed history and fold indices. Saved fingerprints detect edits before replay. The guard counts those fingerprints, the verification buffer each active fold's support and the policy start backing arrays before applying the margin. A tight budget can therefore refuse a fit earlier.

## Evidence

The 1,000-row, ten-fold Linear witness with 100 continuous columns and five selected features drops from 7,200,000 bytes of sorted training arrays in the eager reference to zero retained sorted bytes. Of the original bytes, 6,840,000 came from unselected columns. The measurement covers owned arrays only.

Paired fits reproduce complete stage records, estimates, influence curves, inference decisions and learner counts for arms, missing outcomes, policies and censored regimens. Weighted policies preserve the original strides and low moments for both one-column and wider appendix starts. Replay checks cover pickle and trusted save/load.

The shared direct, persistence and memory guard tests now cover allocation, alias mutation, replay and budget boundaries. The longitudinal population fixture forwards the metadata flag and uses the training rows at risk in each fold. Both folds contain the full population law. No assertions, tolerances or exemptions were relaxed.

The four registered studies are classified as unaffected. `riesz_direct` uses the same observed and policy designs and appendix starts. The direct arms of `riesz_point` and `riesz_weak_overlap` use the same fold transforms. `riesz_regimen` still restricts each node to training rows at risk. Analytic arms bypass this path. None sets a binding memory budget or measures retained buffers. No evidence files changed.

## Docs

Updated the Riesz technical reference and docstrings to explain reconstruction, inspection cost and memory accounting.

Docs-waiver: docs/technical-reference/scope-and-refusals.md: The catalog refusals and R-D4 column ceiling are unchanged. The sizing calculation is documented in the Riesz reference.
Docs-waiver: docs/user-guide/capabilities.md: The supported targets, learners and assessment operations are unchanged.

## Checks

GCP ran 23 targeted files with 2,932 passes and one fixture failure on `8bdf35b65`. After the test-only correction, the failing population check passed on `1bab4a79a`. Three isolated controls detected using all rows for training support, disabling the history check and dropping support bytes from the guard.

- [x] Ruff lint and format checks
- [x] mypy
- [x] Targeted pytest checks, with the full PR profile left to CI
- [x] Documentation impact with this body
- [x] Prose report
- [x] `nox -s docs`

CI covers package builds and installation. No study artifacts or roadmap entries changed.
