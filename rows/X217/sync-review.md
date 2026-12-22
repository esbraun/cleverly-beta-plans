Merge after the remaining gates. No fixes required by this repeat implementation and statistical claims review.

0 blockers, 0 majors, 0 minors, 0 nits.

## Verified, no finding

- Reviewed the interactions introduced by merging 4940e26bc9f into d0b4feaac9c at 7c274e0354b. The stable zero-context patch ID of X217 against the old merge base and against the new main is identical (b91c1945f748574ba27770be71733e671441b51b). The eleven-file change still matches the plan.
- The only change from the prior reviewed option-outcome-by-arm.md is the opening recorded-before notice. Its heading anchor, F5 and F18 scope, one-draw probe, factors 0.996 to 1.023 and rescaling conclusion agree with tests/canonical/recorded-before.md. That sensitivity check does not extend the measured targets. The study code and option artifacts are unchanged by the sync.
- The limitations section has five top-level entries. The paragraph excluding ATT and other settings belongs to the fourth. validation-grid.md line 205 retains “five declared limits”, which test_method_evidence.py parses as 5. The same row retains 3/3 primary checks, 0/0 comparisons, 14/14 properties, bias 0.0266 and coverage 0.9464. The six pages still distinguish binary in-sample mean evidence from ATE calibration and exclude ratios and stacked means from interval support. Both index and inference waivers remain accurate relative to the new main.
- Traced a stacked binary P1 fit through _support_rows.py, inference/influence.py and _support.py. A regular Wald ATE remains eligible. Either mean incurs the ATE-only reason. Adding RR or OR still loses the whole T53 match. The new leverage and propensity calculations belong to main. In _arm_leverage.py line 787 the sparse stamp passes the estimate name, retains the mean restriction and labels even the ATE experimental with the sparse reason and F44. Withheld intervals keep precedence. No calculation, status rule or learner check changes relative to main.
- The unchanged witness module checks the regular fit without sparse suppression, the sparse reason and evidence separately, all four row registrations and the per-estimate expectations. That shared assertion is necessary for the mixed stacked labels. No weakened threshold, exemption, allow-list or new support route.

## Findings

None. Static review only. The parent handles executable checks separately.
