# Group C verdict (checkout 828bb2c7, v0.2.10)

| generator / option | keys checked | max \|gap\|/SE | verdict |
|---|---|---|---|
| make_sequential_offers + offers_truth (all policies, policy= cohorts) | law + 9 truth keys, identities, doc 0.072 | 2.26 law / 1.71 MC / 1.17 cohorts | pass (p60) |
| make_sequential_pricing + pricing_truth (natural, price_up/down, up_6, up_25, decomposition held keys) | law + 24 keys, doc -0.1003, quad (8,24)=(12,32) to 3e-13 | 2.47 seed 7 -> 1.05 seed 13 | pass (p61) |
| make_weekly_orders truth (all plans, tracking/missingness) | 24 keys; MC + IPW on own data | 1.76 MC / 1.48 IPW | pass (p62) |
| recovery (always/never/ate, 5 blips, recovery_score_truth, recovery_offer_count) | 8 keys + rule functions, closed-form blips, docs | 1.86 MC / 1.45 IPW | pass (p63) |
| readmission (always/never/offer_only, ate, team_readmission_truth) | 5 keys, clustered MC + IPW, quad 64=128 nodes | 1.38 MC / 2.08 IPW | pass (p64) |
| make_two_decision_rules (4 fixed plans, ey_best_rules, cutoffs) | 11 keys, MC + adaptive quad | 1.66 MC; quad gap <= 9e-6 | pass (p65); best-rule navigation cutoffs off by ~4e-5 (below 1e-3) |
| learned_regimen_truth (LTMLE LearnedRegimen, 10 and 5 folds) | fold rules refit (0 mismatches), quad + MC | ~1.5; quad gap <= 1.4e-5 | pass (p66) |
| make_treatment_rules | law (49 cells) + ey_all/none/best_rule/natural_course/ate/cutoff; quad, MC, IPW | 2.88 law / 2.05 MC / 0.66 IPW; quad gap <= 7e-12 | pass (p67) |
| treatment_rule_value / treatment_rule_effect | 6 policies (threshold, multi-switch, random, constant, g), effect curve, doc 0.7197/[0.0,0.134]/0.0434 | 1.83 MC; trapezoid gap <= 1.1e-6 | pass (p67) |
| learned_rule_truth (10-fold fold-eval, stacked, in-sample, 5-fold) | independent refit (0 mismatches), quad, MC 2 seeds, fold weights | 1.84 (seed 555) / 1.09 (seed 9091); quad gap <= 3.3e-7 | pass (p68) |

Confirmed discrepancies: none.

Minor notes (not candidates):
- offers.py `_LOGGED` comment says consent chances "fall with tenure"; the coefficient is +0.3, so they rise.
- two_decisions: best-rule navigation cutoffs 0.23426522/0.32495903 vs independent 0.23430305/0.32500161 (brentq xtol 1e-12 on a gap accurate to ~4e-5).
- All truths invariant to n/seed; seeds reproduce.
