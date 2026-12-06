# X172-F2 fix plan: a null placebo on case-control fits

Finding: [X172-F2](../../../../external-review/library-audit-2026-12-06/findings/X172-F2.md).
Code branch (cleverly-tmle): `claude/project-thread-hl16lg`, one PR with X172-F1.

## Change

`_permuted_treatment` (`validation/refute.py:921`) sends every case-control fit to
`_design_permuted_treatment`, which permutes within outcome strata (design I) or within matched
sets (design II). Replace both case-control branches with one unrestricted permutation of the
treatment column. Keep the two-phase branch (permutation among phase-two rows), which is a null:
the phase-two indicator is a function of phase-one data and the permutation is uniform over
phase-two rows.

Why the unrestricted permutation is an exact null on both designs. Let `A' = A_pi` for a
uniform permutation `pi` independent of the data. Then `A'` is independent of `(W, Y, M, set)`
in the sample. The design-I weights are a function of `Y` and the prevalence; the design-II
weights (van der Laan 2008, Definition 1) are functions of `(Y, M)`. So under the weighted
(target-population) law `A'` is still independent of `(W, Y)`, and
`E_w[Y | A', W] = E_w[Y | W]`: every contrast is exactly 0, and its ratio exactly 1. The outcome
counts, matched sets and weights do not change, so the refit meets the same design declaration.
Within-stratum permutation (design I) keeps `P(A' | Y) = P(A | Y)`, so `A'` is not independent
of `Y`; within-set permutation (design II) is the conditional randomization null only when the
adjustment set is the matching variable, and leaks through the unit's own treatment in a set of
size `J + 1` otherwise (findings review 1).

The matched-set variance (sets as clusters) is untouched: the refit computes it as it does on the
real treatment.

## Tests (targeted)

1. Exact-law witness (`tests/unit/test_case_control.py`, replacing
   `test_placebo_permutes_within_strata`): a seven-row design-I sample and a design-II sample with
   two sets of one case and two controls, both with a covariate that predicts the treatment and
   the outcome. Enumerate all `7!` (and `6!`) permutations; under the design weights, the pooled
   placebo law gives `E_w[Y | A', W] = E_w[Y | W]` within `1e-12`. Mutation controls: the
   within-outcome permutation (design I) and the within-set permutation (design II, covariate
   beyond `M`) break the equality by more than `1e-3`.
2. A draw-level test: on a case-control fit `_permuted_treatment` returns a permutation of the
   whole treatment column, and the two-phase branch still keeps phase-one rows.
3. `rows/X172/repros/f2_case_control_placebo.py`: the placebo mean is within 3 Monte Carlo SE of 0
   at the default 20 draws (reported in the PR, not a unit test).
4. Run: `test_case_control.py`, `test_two_phase.py -k placebo`, `test_refute_sampled.py`,
   `test_planned_refits.py`.

## Docs

The `_permuted_treatment` and `_design_permuted_treatment` docstrings; TR "Refutation operations"
gains one sentence (the placebo on a sampling design: two-phase permutes among phase-two rows,
case-control permutes the whole column, so `A'` is independent of the outcome under the design
weights). `python -m tests.docs_impact` decides the rest.

## Studies

None registered reads the case-control placebo (all point placebo rows are on unsampled designs),
so no study reruns.
