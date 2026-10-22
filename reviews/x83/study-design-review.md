# X83 pre-queue study design review (2026-10-22, Opus medium)

Code branch: cleverly-tmle `claude/project-thread-aatzp5` at 015da7c1 (study scaffolded, not declared).

## Verdict

APPROVE WITH CHANGES. Do not declare drtmle-foldwise until a sizing pilot has run.

- The claim (TC ±0.25 SD at n=3000) stays. Pooled passes it; P1 foldwise is about 0.40× pooled.
- Production foldwise replays the P1 prototype exactly (TC draws 0–3, n=2000: psi and SE diff 0.0),
  so P1 is valid planning data.
- The scaffold pilot's TC ey1 0.68 is draw noise: pooled on the same 16 draws reads 0.80.
- The scaffold's predictive figure 0.282 treats shared planning errors as independent.
  A joint model gives 0.52–0.63. The limit is planning precision, so the fix is a pilot, not more R.

## Required changes (owner thread, after the pilot)

1. Size with the arm-pooled joint predictive rule from 400 pilot reps per arm
   (tau at its 80% upper bound; rows of one fit correlated; smallest multiple of 400 with
   family-wise pass ≥ 0.95). Fallback if no R ≤ 8000 reaches 0.95: raise n for that arm. Never
   widen the margin. Pin the rule and pilot constants in the design test.
2. Leak control at n=1500, not 2000 (pooled ≈ 0.36, foldwise ≈ 0.15, ~0.11 headroom each side).
3. Add `double_robustness/ate__both_wrong` (paper law, foldwise, n=3000, R=400) and its
   `bias discriminated` binding row.
4. Move or add `bivariate` under outcome_correct (the eq (10) slab tilt is load bearing when g is wrong).
5. Rename `adaptive_reduced` to `spline_reduced`; add a limit line that capped boosting and kNN
   reduced learners reach max_outer=100 in both constructions on the paper law; file a roadmap item.
6. Stratified: gate TC if the pilot shows foldwise ≲ 0.12, else a D03 limit line quoting the pilot.
7. Generalise the `fold_locality` claim text to "learned functions" (re-render learned-rule-cvtmle page).
8. Pin `stratified_fit` against canonical-stratified `fit_cleverly`; fix the descriptions comment nits.

Open questions 6 (C1/C2 not separated by the study; mutation tests cover it) and 7 (SE-ratio and
coverage clauses non-binding at R ≥ 2000) are accepted. CPU estimate for the declared study:
about 50–60 CPU-h.

## Reruns under the foldwise default

| study | budgets and margins |
| --- | --- |
| clustered-unequal-cvtmle | valid; large headroom |
| drtmle-one-wrong | valid; conservative SE ratio is a first-order property the leak term does not change |
| clustered-few-cluster-tmle | valid; reporting policy with owner F28; a red J=10 cell is a finding |

The declared run form accepts only `--output`, `--jobs`, `--fresh`, so each rerun is a full
declared run. Few-cluster needs the R ltmle image (docker plus CRAN access).

## Sizing pilot

`reviews/x83/sizing_pilot.py` (not declared; writes nothing into the code tree).
