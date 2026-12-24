Merge after fixes

Blockers 0, majors 0, minors 0, nits 0.

X288 repeat implementation review, cleverly-tmle 64f8af7b961..55c38b040a5. Static review of the prior outstanding check and the intervening diff only.

## Verified, no finding

- docs/examples/msm-projections.ipynb records a clean worktree at 64f8af7b961031ca37cc4f1e0f5a668204b18623, the full reviewed base, and a refreshed package source digest. Note [3] retains the experimental 95% joint target across two rows, one treatment-type and effective-row explanation, the leverage caveat and about 38 (floor 160). No cell source or numerical result changed.
- tests/unit/test_binary_band_family.py now patches band_member on the imported module, avoiding the exported tmle function. An ineffective patch still fails the test because rr must remain estimated but disappear from the bands, with experimental status and both omission explanations.
- tests/unit/test_support_surfaces.py needed the shared assertion updated because the stored reason still repeats the opening. The test pins that input, removes exactly one leading copy and compares the entire displayed suffix. Leaving both copies, dropping the second member's opening or losing either distinct detail from the display fails. The experimental and bootstrap checks remain. Neither test change weakens validation or adds an exemption.

## Findings

None. Remote test results remain with the row thread. No tests or notebook execution performed in this review.
