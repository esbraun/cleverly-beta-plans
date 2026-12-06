# X172-F2 fix plan: a null placebo on case-control fits

Finding: [X172-F2](../../../../external-review/library-audit-2026-12-06/findings/X172-F2.md).
Code branch (cleverly-tmle): `claude/project-thread-hl16lg`, its own PR (F1 and F10 follow in a
second PR). Plan review 1 (2026-12-06) is folded in below.

## Change

`_permuted_treatment` (`validation/refute.py:921`) sends every case-control fit to
`_design_permuted_treatment`, which permutes within outcome strata (design I) or within matched
sets (design II). Remove the case-control branch from `_permuted_treatment`, so both designs (I and II, despite the
finding's first root-cause note on design II) fall through to the generic permutation, which keeps
the missing-treatment handling; `_design_permuted_treatment` serves two-phase only. Keep the two-phase branch (permutation among phase-two rows), which is a null:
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
   `test_placebo_permutes_within_strata`): a seven-row design-I sample and a design-II sample of two
   sets of one case and two controls, each with a **discrete** covariate whose levels hold both
   cases and controls (it varies within sets). Every permutation is enumerated; the pooled
   weighted law gives `E_w[Y | A', W] = E_w[Y | W]` within `1e-12`. Mutation controls: the
   within-outcome (design I) and within-set (design II) permutations miss by more than `1e-3`.
   (A continuous covariate would make the witness unable to fail: review 1, major 1.)
2. Draw-law test of the shipped `_permuted_treatment` on a design-I and a design-II fit: over 400
   draws, the slope of `P(A'_i = 1)` on the mean treatment of row `i`'s stratum or set is below
   0.2; the within-group permutation gives slope 1, and the test fails on the old code (checked).
   The two-phase branch keeps every phase-one fill (`test_two_phase.py`).
3. Refit-level readings, reported in the PR: design I (`repros/f2_case_control_placebo.py`) and
   design II (`repros/f2_design_two_placebo.py`, 300 matched sets) are within 3 Monte Carlo SE of 0.
4. Run: `test_case_control.py`, `test_two_phase.py -k placebo`, `test_refute_sampled.py`,
   `test_planned_refits.py`.

Unchanged by this fix and already nulls on case-control: the band-rank placebo (unrestricted
positions) and `placebo_mode="draw"`. `sample_limit` calls the same function. The known-mechanism
branch's comment ("A' is independent of (W, A, Y)") becomes true on case-control.

## Docs

The `_permuted_treatment` and `_design_permuted_treatment` docstrings; TR "Refutation operations"
gains a paragraph covering both case-control designs and two-phase (the placebo on a sampling design: two-phase permutes among phase-two rows,
case-control permutes the whole column, so `A'` is independent of the outcome under the design
weights). `python -m tests.docs_impact` decides the rest.

## Studies

None registered reads the case-control placebo (all point placebo rows are on unsampled designs),
so no study reruns.
