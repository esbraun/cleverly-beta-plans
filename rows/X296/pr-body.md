## What this changes

X296 addresses EFA-113. Start with `src/cleverly/riesz/dictionary.py`. Direct fits used to retain a sorted copy of every continuous training column in every outer fold, even for a declared raw basis. The fitted dictionary now reconstructs detached columns from the observed history and fold indices. Saved fingerprints detect edits before replay. The guard counts those fingerprints, the verification buffer and each active fold's support before applying the margin. A tight budget can therefore refuse a fit earlier.

## Evidence

The regression tests compare owned storage with an eager reference, check the appendix start and default empirical transforms, and exercise both serialization paths. The shared direct, persistence and memory guard tests extend existing coverage without a new exemption.

The four registered studies are classified as unaffected subject to paired numerical verification. `riesz_direct` uses the same observed and policy designs and appendix starts. The direct arms of `riesz_point` and `riesz_weak_overlap` use the same fold transforms. `riesz_regimen` still restricts each node to training rows at risk. Analytic arms bypass this path. None sets a binding memory budget or measures retained buffers. No evidence files changed.

## Docs

Updated the Riesz technical reference and docstrings to explain reconstruction, inspection cost and memory accounting.

Docs-waiver: docs/technical-reference/scope-and-refusals.md: The catalog refusals and R-D4 column ceiling are unchanged. The sizing calculation is documented in the Riesz reference.
Docs-waiver: docs/user-guide/capabilities.md: The supported targets, learners and assessment operations are unchanged.

## Checks

Verification in progress.
