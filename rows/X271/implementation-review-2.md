merge after fixes

Blockers 0, majors 0, minors 1, nits 0.

Static repeat review against X271 revision 3, library 870164a6ad3..f0ae5a4befc. Scope is review 1 remediation and touched sections only. GCP verification remains separate. No local tests, mutation runs, study runs or docs-impact command.

## Verified, no finding

1. inference/results.py:900–902 now gates the combined record for every requested kind. test_point_callback_kinds.py:8–25 first proves the ordinary parents grant each of derived, point and wald. The reciprocal difference loses the result row and citation in each case. The sibling ratio helper already gates all kinds.
2. estimators/base.py:1384–1386,1416–1514 checks actual folds and repeats and compares both stored and reconstructed targets through the same interval check at lines 150–194. Reconstruction projects forward saved arm curves per draw, computes the ratio reference and centring, combines draws and applies report leverage from the saved variance mechanism and targeted outcome. Composition routes keep their unscaled report. The iid reference shift, missing corrections and clustered minimum-reference mismatch have positive controls in test_point_contrast_support.py:285–338. Lines 340–380 isolate split failures and explain why the final repeated report stays experimental even with matching split estimates. Its registered variance has a correction absent from the post-fit median. Keeping the registered positive, split comparisons and independent variance assertion justifies replacing the prior repeated positive.
3. _support_rows.py:488–490 reuses _support.py:5443–5456, which requires the analytic representer. test_point_ratio_routes.py:13–186 compares fitted and means-only routes, including T02 analytic RR and OR, RZ01 direct RR and the direct OR restriction. test_point_ratio_evidence.py:44–171 checks unique scored coverage fields and positive roles where applicable, removes the cited cell and substitutes an unrelated real T31 cell. It checks inventory completeness separately from fitting.
4. test_point_contrast_arithmetic.py:281,318–379 separates a supported cap-only case from the experimental finite-reference witness. The latter reconstructs the adjusted covariance, requires a binding ratio reference and distinguishes the limits at the cap, J minus two and the input minimum. The separate supported means-only reference mutation exercises refusal without relaxing any cluster floor.
5. tests/tiers.py:284,511 follows the module policy at lines 1–25. The committed artifact inventory runs once and the fitted procedures using study fixtures run on every interpreter. No existing test moved, no threshold or floor fell, and no plot exemption or learner-dependent gate was added. docs/technical-reference/inference.md:518–531 distinguishes curve scaling from refit covariance. The revised learner conditions at lines 1793–1800 avoid a blanket learner-class claim.

## Finding

- Minor — rows/X271/pr-body.md:7–13. At review time the shared-test disclosure lists only the three original modules. Add the two tests/tiers.py entries and their rationale above before opening the PR. The tier edits themselves are necessary and preserve validation.

## Remediation

Adopted the minor finding. The [draft](pr-body.md) now discloses both new tier entries and their reasons.
