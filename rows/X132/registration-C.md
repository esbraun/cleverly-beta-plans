# X132 Part C registration (2026-12-09)

Declared runs at tmle `7f60fe2863` (`brief-declared-C.md`), results on `claude/x132-partc-run`
(C 0cd50002a1, A 31a6fcf827, B 1663f9d0fb), merged into the row branch `claude/project-thread-ht43c5`.

## C: `inverse-weight-calibration-families`

47 gated cells pass, 11 readings. Oracle members 0.043 to 0.058 at 0.05 (compatibility 0.0568);
oracle families 0.019 (S), 0.028 (SI), 0.036 (CS). Correct fits 0.007 to 0.035 (F-CL 0.035 at
ceiling 0.075). Detection 0.973 to 1.0 (D-S-c 0.989, D-CL-a 0.985, M-CS-tie 0.973). Readings:
R-S-g 0/400, R-CL 0.045, R-AT 0.060, R-AT-c 0.085, D-S-c's treatment 0/1000.

## A: `inverse-weight-calibration` rerun

Every gate passes. Per-fit rows moved in L0_logit, L1_logit, LH_logit, L0_flex (declared) and
also in L0_oracle, LC_oracle, LW_oracle (not in section 6's list). **Diagnosis:** the oracle groups
fit a ten-fold cross-fitted `TMLE` whose treatment *learner* returns the true propensity, so the
member's role is "estimated" and its groups are now cut within folds (the same reason O-LB5c moves
in B). The groups stay a function of (score, fold), and the fold is independent of A given W, so
the redraw stays exact: S1 0.0518, S3 0.0462, S4 0.0497, all within ceiling. Unmoved: L1_large,
large, L2_logit (balance only). Balance cells unchanged.

## B: `inverse-weight-calibration-longitudinal` rerun

Every gate passes (106 pass, 28 readings). Per-fit rows moved in exactly the declared list:
D-IPSI, D-LB1, D-LB1-4000, D-LB4, D-LB5, F-IPSI, F-LB0, F-LB5c, O-LB5c. B-F groups did not move
(balance only). Every O group but O-LB5c, every T and B group unchanged.

## Docs

Families page, grid row, evidence row, matrix link, validation-methods and roadmap text; A and B
pages, Result text and limitations (groups cut within folds, moment sums over folds) refreshed.
