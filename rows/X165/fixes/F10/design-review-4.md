# X165-F10 study design review 4 (post-pilot amendment), 2026-12-10

Opus, medium effort, independent of the author. Subject: cleverly-tmle `claude/x165-f10` at
e9e3010f (the floor family gated on `glm_k1`, `glm_k10`, `spline_k10`; the 2-fold arms reported
from the pilot; a `resize` stage that sizes the primary from the committed pilot cells).

Verdict: the primary can run as declared once the majors are fixed. The gating code is correct
(no path lets a 2-fold cell move K, the size, a top-up or the boundary), and every number in the
declaration was recomputed from the code and matches.

| item | finding | remediation (bfac8d8c) |
| --- | --- | --- |
| M1 | "no trend in `k_eff`" is false: the 2-fold arms worsen as cells thin (spline_k2 0.931 at [5,10) vs 0.940 at [10,20), z about 4); glm_k2 is at nominal on three laws | declaration describes an offset plus a smaller thinness trend; K is scoped to `n_folds` 1 and 10; the 2-fold fix's study re-reads the floor on 2-fold arms rather than inherit K |
| M2 | arms dropped after seeing the pilot | stated as a post-pilot amendment; fresh primary seed stream, so no cell's error rate is inflated |
| M3 | the boundary control reads only arms that look calibrated near [5,10) and may not confirm | risk stated: the plan then returns to review. Power: screen detects 0.90 with 0.98, confirmation detects 0.92 with 0.9996 |
| minor | pilot refusal message counted all arms | counts gated cells |
| minor | `FOLD_LOSS` discount applies to gated arms | budget says nearer 24 than 32 CPU-h; caps looser, harmless |
| minor | thick-cell gate reads `spline_k2` | kept; comment says the gate checks learner bias, which the 2-fold interval defect does not touch |
| minor | primary did not check its sizing file's family | refuses a sizing file without `family_cells` = 144 |
| minor | pilot cost 10.3, not 7 | fixed |
| minor | "r04 at 0.94" sizing case unpinned | pinned at 2,800 |
| minor | deleted merge-leftover assert in `test_structural_nested_mean.py` | not restored: the line was a stray copy of an assert from main's own test (still present), not part of the documented-example test |

Checks that hold: resize gives rule pooled, R = 2,400, family pass 0.997, 1.70 expected topped
cells, 1.69 CPU-h of top-up; at-target family pass 0.9615; false pass at 0.92 is 0.0049 (final
0.0092); plug-in family pass 1.2e-6 is binomial noise (heterogeneity chi-squared 143.9 on 126 df,
p = 0.13), so pooling is justified. Pilot reuse is valid for sizing: code changes since its pin are
not exercised by these laws, and `C=inf` matches `penalty=None` on scikit-learn 1.9.1.
