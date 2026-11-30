# X5 implementation review 4: the witness's directional condition (cleverly-tmle 3dbe7311b)

Scope: `git diff 5c94c6990..3dbe7311b`, the remediation of review 3. It covers the verdict and rule in
`tests/studies/evidence/property_verdicts.py`, the new unit test and mutation in
`tests/unit/test_mediation_static_design.py`, and the docstring in `mediation.py`. The plan
reference is plan 5.3 (`submodel_witness`).

**Verdict: merge.** 0 blockers, 0 majors, 1 minor, 0 nits. The minor can be fixed in this change or
in a follow-up.

## Verified (no finding)

1. **The review-3 major is closed.** `coverage_witness_verdicts` now evaluates
   `inside if positive else not inside and below`. Python parses this as
   `inside if positive else ((not inside) and below)`, which is the intended reading. `below`
   compares the control row's point `coverage` with the positive row's, which is plan 5.3's
   "with the mutation arm's coverage below the shipped arm's". The review-3 failing inputs
   (0.982, 0.990) and (0.975, 0.985) now return (True, False, False).
2. **Neither arm can now pass for the wrong reason (verdict).**
   - **Shipped arm.** Its reading is unchanged: the arm passes when its exact interval lies inside
     (0.92, 0.98), and the pair passes only when both rows pass.
   - **Mutation arm.** Both arms are read on the same fits (`pooled_arm` re-targets the shipped
     fit), so their survivor counts match. At a fixed n, the Clopper-Pearson upper endpoint
     increases with the hit count. So a control whose coverage is below the shipped arm's has an
     upper endpoint below the shipped arm's, and that endpoint is already below 0.98. The control
     can then fall outside the band only through its lower end (below 0.92), which is the
     under-covering side the mutation is meant to show. If the control alone lost many more
     replicates, its interval would widen and it could straddle 0.98 while it sits just under the
     shipped arm. `FAILURE_BOUND` is 0.01 at R = 4,000, so that is not reachable in practice.
3. **The rule matches the verdict.** `coverage_witness_rule` has three S2 clauses:
   - shipped arm in the band;
   - mutation arm not in the band;
   - mutation coverage below shipped coverage. Its `reads=shipped_cell` registers the shipped
     cell as a source, so the accounting covers the shipped cell's losses too.

   Their conjunction is the verdict. The rule test checks the new clause's `reads`
   (`S_iie__shipped`), its rejection of an over-covering control, and its 11 candidates at k = 10.
4. **The unit test and mutation.**
   - `test_a_mutation_arm_above_the_shipped_arm_fails` covers the two review-3 inputs and one
     passing control (not inside and below).
   - The new monkeypatch arm drops `and below`, and (0.982, 0.990) then passes again as
     (True, True, True). The mutation witnesses the conjunct.
   - The existing directional and swapped mutations were updated to the new source string, so they
     still apply. `mutate` would fail on a missed replacement.
5. **The docstring.** `mediation.py:26-27` now reads "so the rows with the largest density ratios
   carry less of a tilt's information", which matches plan 2.3 step 3.
6. **Tests.** `tests/unit/test_mediation_static_design.py` and `tests/unit/test_property_failures.py`
   give 498 passed and 3 skipped. They ran on one core in a detached worktree at 3dbe7311b, with
   `PYTHONPATH` pinned to that tree.

## Findings

### minor: the below-shipped clause's candidates hold the shipped arm at its complete case

**Where:** `tests/studies/evidence/property_verdicts.py`, `below_candidates` and `compare` in
`coverage_witness_rule`.

**What is wrong.** The clause reads the shipped cell, but its candidate set splits only the
control's lost replicates, over (hits + j) / (survivors + k). It compares each split with the
shipped arm's coverage on its survivors, hits_s / survivors_s. Because the arms share fits, a lost
draw is usually lost in both arms. The least favourable case is then the shipped arm's lost draws
uncovered and the control's covered, so the shipped arm reads hits_s / (survivors + k).

The leg is labelled `support`, which claims that the candidates span every split with no
assumption, so its `worst_case` slack is overstated. The analogous cross-row clause in
`property_failures`, the S5 control-reads-positive clause, does impute the positive arm's lost
replicates.

**Probe.** The scratchpad script set n = 3,800 survivors and k = 200 lost in each arm, with
shipped at 0.950 and control at 0.900. Every candidate passes, with a minimum slack of +0.045. The
true worst split gives -0.0025, which fails.

**Effect at the study's sizes.** `FAILURE_BOUND` is 0.01, so k is at most 40 at R = 4,000. The
overstatement is then about 0.95 k / (n + k), roughly 0.009 at most, against an expected gap of
about 0.04 (0.948 against about 0.91). No realistic run flips, so this is a correctness gap in the
accounting, not in the verdict.

**Smallest fix.** Make the candidates the pairs over both arms' splits. Taking the extremes is
enough, because the comparison is monotone in each arm's hit count. Compare
(hits_c + j) / (n_c + k_c) with (hits_s + i) / (n_s + k_s), and take k_s from
`ctx.k(shipped_row)`. Add a rule-test case with a shipped arm that lost replicates.
