"""Add the post-run remediation to the X15 PR body."""

from pathlib import Path

p = Path("C:/Users/erics/Documents/Projects/cleverly-beta-plans/X15-pr-body.md")
s = p.read_text(encoding="utf-8")

old = "| complete-data `DRTMLE` admits a declared mechanism at every guard and reduction, in sample, cross-fitted and nested, and with `n_bootstrap=`. The estimator-held array and its refusals are gone | `estimators/drtmle.py`, `estimators/composite.py` |"
new = "| complete-data `DRTMLE` admits a declared mechanism at every guard and reduction, in sample, cross-fitted and nested, and with `n_bootstrap=`. The estimator-held array is gone. With `delta=`, a guarded fit on declared data refuses `n_bootstrap=` (see the remediation) | `estimators/drtmle.py`, `estimators/composite.py` |"
assert s.count(old) == 1
s = s.replace(old, new)

remediation = """## Post-run review remediation

The post-run review (CI 9 of 9 green, every run verified, nothing moves) found one high, one
medium and six low findings. Each is fixed here. No study result moves, and nothing is
regenerated.

| finding | fix |
| --- | --- |
| H1: "consistent for any outcome regression, exact curve, not conservative" reached missing outcomes and the CDE | every such claim is scoped to fits where every mechanism the fit divides by is declared (complete data, no `intermediate=`): `point-treatment-tmle.md`, `data-design.md`, `inference.md`, the `TMLE.fit` docstring and the `known_mechanism` module docstring. Missing outcomes and the CDE get their own row: the declaration replaces `g_A` only, the second mechanism is estimated, and the ordinary product-rate conditions apply. `inference.md` also names the `"Q"`-guard curve of `DRTMLE` |
| M1: the DR-TMLE `delta=` route on declared data was not marked | `theorem.md` (known-mechanism section, as a table, and the conditions row), `known-mechanism-dr-tmle.md` (a fourth limit, "no missing-outcome path") and the `DRTMLE(randomized=)` docstring now state a theory gap: a declared `g_A` leaves `g_Delta` estimated, so with a wrong outcome regression the remainder is linear in its error (Díaz and van der Laan 2017, the equation (21) step of Appendix A.1). The audit's simulation with a known `g_A` measured coverage 0.85 at n = 16,000 with a growing bias |
| M1: the lifted `n_bootstrap=` | **restored as a refusal** for a guarded `DRTMLE` with `delta=` on declared data (`KNOWN_MISSING_OUTCOME_BOOTSTRAP_REFUSAL`). A full-refit bootstrap resamples the same estimator, so its validity rests on the same remainder. `guard=()` (the ordinary missing-outcome TMLE, product remainder) keeps the bootstrap. Tests: `test_bootstrapping_the_randomized_route_on_declared_data_is_refused` with a no-bootstrap control, and the unguarded bootstrap test. The refusal taxonomy row names it. `randomized=True` with `delta=` and `n_bootstrap=` (an estimated `g_A`) was admitted before X15 and stays admitted; it has the same gap and is RM40a scope |
| L1: the variance-direction rows printed one ratio twice | each row prints its own empirical SD and SE ratio (declared 1.0249, parametric 1.0372); the ratio 0.9888 (0.9803 to 0.9975) prints once, on the estimated-mechanism row. The page says the parametric SE ratio exceeds the declared one, as the conservative reading predicts |
| L2: "usual double-robust conditions" for estimated censoring | `longitudinal-tmle.md` and the LTMLE page: the censoring factor must be consistent; with a wrong outcome regression the interval is conservative for a correct parametric censoring model and not established for a flexible learner |
| L3: shared `ARMS` prefixes carried X15 text | "three arms" and "two-node SMART" moved out of `ARMS` into the X15 cell descriptions |
| L4: matrix row omitted the point-TMLE source | Moore & van der Laan (2009) added |
| L5: no pass probability for the R = 2,000 calibration cell | `test_the_calibration_cell_passes_with_high_probability_at_its_declared_size`: a normal approximation that reproduces the brief's anchors to within 0.04 gives 0.936 at R = 2,000. Recorded after the run, because the declaration predates the rule |
| L6: `--cache` reuse checks the count only | not changed here. RM39a1's resume key (RM39 plan, section 3.6) supersedes it: the Python-phase and reference reuse paths will require an equal key over the commit, the seed and the inputs |
| I1: `cleverly_worktree_clean: false` | every X15 manifest records `false`, because each run wrote its artifacts into the study directory while it ran (the non-declared run form), as 55 other manifests do. The tree was clean at each launch, and the review reproduced replicates 0, 1, 537 and 999 of every scenario bit for bit at HEAD |
| I2: `point-treatment-tmle.md:28` routes one-inconsistent to DR-TMLE | pre-existing; RM40a scope |

"""
s = s.replace("## Checks\n", remediation + "## Checks\n", 1)
p.write_text(s, encoding="utf-8")
print("ok")
