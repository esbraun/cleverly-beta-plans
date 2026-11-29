# Fix-18 default-change plan review (Rev 1, Opus medium, 2026-11-28)

Verdict: revise. 2 blockers, 7 major, 3 minor, 1 nit.

1. Blocker: a trigger inside `classifier_ratio` on `SuperLearner(library=None)` also catches the
   discrete path (`_nuisance.py` ~2784 calls `evaluate_by_classifier`, then `classifier_ratio`
   at `policy.py:4574`), and the planner is shared by the discrete (`:3433`) and continuous
   (`:3358`) roles. Fix: a caller-supplied `dose_columns` argument to `classifier_ratio` and
   `plan_classifier_ratio`, passed only on continuous, vector and mixed nodes; empty means no
   candidate; covers `nominal_folds`.
2. Blocker: on vector and mixed designs `component_design` interleaves atom indicators and
   one-hots (`causal_data.py:1334`). Pass the continuous columns' indices.
3. Major: the trigger misses a `ScreenedLearner`-wrapped default (`_nuisance.py:2594`); it also
   catches user `SuperLearner()` (the study's `default_stack()`), so "used exactly as given" is
   false. Keying on `library=None` is right (it means the package default); document it. Rebuild
   the library through `_resolve_library(None, task, random_state=sl.random_state)` plus the
   candidate, keeping `n_folds`, `clip`, `meta_learner`. `WithoutW1(default_stack())` is opaque.
4. Major: the a²·h block is zero at the truth on the homoscedastic continuous law; no witness sees
   it, nor the a_j a_k block.
5. Major: end-to-end witnesses at n = 4,000 do not fit the fast tier. Use component tests:
   analytic log-odds recovery on heteroscedastic-normal stacked data (deleting a²·h fails; d = 2
   correlated, deleting a_j a_k fails), and `classifier_ratio` with a cheap patched base library
   cutting band MSE by a declared factor with positive weight (main-terms mutation fails).
6. Major: the regenerated `mtp-density-tails` rows have one n and no oracle; apply the declared
   readings to law H only and report the regenerated scale rows under the registered rules.
7. Major: the n = 2,000 margin of 0.05 was set after 4c read +0.032; derive it from user impact
   (SE ratio 1/√(1+δ); δ = 0.05 gives coverage ≥ 0.945), apply it to every arm, justify or drop
   the 0.03 lower-bound clause, and disclose the continuous law is not blind.
8. Major: check 1 at 8,000 is a coin flip (4a 0.0240 against 0.0246); report it or recast it in
   the net form; compute family pass probabilities from Stage 4 data now.
9. Major: the default question is comparative: decide on paired non-inferiority of H2 against H1
   plus absolute readings 1 to 5. Say whether law H cells are gated (R = 400 violates the sizing
   rule) or decision readings. Run a declared H1/H3 pilot (about 50 draws) and freeze the law
   before any H2 or H4 draw.
10. Minor: law H truth needs Gauss-Hermite in W2 and Legendre in W3 (4-D with A1, A2), split at
    cap preimages and truncation edges; specify truncation and "capped"; record `ratio_max` and
    ESS.
11. Minor: centre a before powers; skip a·atom products; fixed C = 100 is defensible (inner CV
    would split a unit's copies), or two candidates C ∈ {1, 100}, declared now; raise `max_iter`,
    add a near-separable witness; check whether the default lasso's ungrouped inner CV leaks a
    unit's copies on the stacked design and fix it within the row if so.
12. Minor: law H is about 90 CPU-h; a gated regression follows the red-cell procedure; confirm
    `declared_run` supports cells from a separate run or give law H its own study.
13. Nit: scope right once 1 is fixed; record the audit (no other registered study uses the
    default classifier ratio); add docs/api learners, the `classifier_ratio` and
    `resolve_learner` docstrings, release notes, the `tests/docs_map.py` area, and the list of
    affected estimators.

## Re-review of Rev 2 (2026-11-28)

Revise (minor); answered in place. 1: the pilot's SE-ratio rule is noise at 50 draws; decide on
the curve rule only. 2: reading 5 needs a paired non-inferiority margin on the SE ratio (99%
upper bound ≤ 0.02). 3: name the lasso grouping mechanism, keep the discrete path unchanged, build
H1 as the explicit pre-change default. 4: the family pass probability is about 0.7 on the matched
law (H4 reading 1 about 0.80, reading 3 about 0.92); raise R before the freeze if the pilot
predicts under 0.90. 5: bootstrap lower bound for the rate; near-zero share rule. 6: cover C = 1
in witness 1. 7: measure witness tolerances on two seeds and versions.
