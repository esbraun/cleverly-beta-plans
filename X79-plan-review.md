# X79 plan review (Opus 5.5, medium effort, 2026-10-21)

Verdict: option A (independent second draw, rule U >= 1) is right and statistically valid; four
major fixes before the declared run, none changing the design.

1. minor: exact null holds (CrossFitPlan.seeds via SeedSequence; deterministic learners;
   test_longitudinal_repeats.py:142 shows draw r == repeats=1 at its seed). Plan's "random_state = 0"
   premise is wrong for stability fits (they use the per-trial base). Paired bootstrap of
   independent arms is valid.
2. minor: declare 0.99 per control as the computed value (percentile interval first-order; pilot
   kurtosis 2.4-5.3; sim miss rates 0.003-0.012). Joint bound >= 0.95 (Bonferroni), add family
   joint probability to RED_CELL_POLICY rule 11.
3. minor: collapse witness: refuse per trial when repeats[1] folds equal draw 0's. Keep the point
   refit equality check against repeats[1].psi["ate"].
4. minor: no better design. Publish lower endpoint; rule 7: control with L > 1 is a seed or
   exchangeability defect suspect, reported not gated.
5. major: property_passed grouping: longitudinal rule needs group="label" + PROPERTY_GROUPS
   (pattern clustered_crossfit_ltmle_properties.py:341); point study group="family"; update
   docs/development/method-benchmarking.md:212.
6. major: longitudinal share leg contradicts control fills; make share its own clause on all
   three rows (one_repeat at mean, SE max); positive and control clauses ratio-only.
7. minor: spread_ratio_clause(side="lower") works (side picks fills only). Add a shared
   upper-endpoint at-or-above judge with a nonzero witness in test_property_failures.py; fix the
   side docstring.
8. minor: unlisted files: point docstrings, CONFIGURATION seed_streams, test name at
   test_repeated_crossfit.py:335, longitudinal docstring table, document.py:516 boundary
   direction, test_method_evidence.py ~1286 group by label, claims.py:519 no change.
9. major: inherit --check must keep checking three_repeats and one_repeat (mapped from
   one_repeat_control) at rtol 1e-12 / atol 1e-14 with identical verdicts and ratios; exclude
   only second_draw_control; FITTED adds stability_d/i; new X79 section in
   provenance-revisions.md.
10. major: point study: full rerun replaces the seed-repair composite (no --reuse-subject).
    Pre-declare drift: discrete columns and verdicts exact, floats within 1e-9 (REPLAY_TOLERANCE),
    report max; beyond is a defect suspect. Confirm
    test_targeted_composites_attribute_carried_and_replaced_evidence passes on the plain manifest.
11. minor: drop the empirical design-test check; add an analytic control row to declaration().
