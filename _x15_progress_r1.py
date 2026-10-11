from pathlib import Path

p = Path("C:/Users/erics/Documents/Projects/cleverly-beta-plans/X15-progress.md")
s = p.read_text(encoding="utf-8")
start = s.index("## Remaining steps (exact)")
s = s[:start] + """## Implementation-review remediation (X15-impl-review.md, 1 H, 5 M, 4 L)

- H1: `_refuse_unidentified_regimens` (sequential.py), called from `preflight_known_mechanisms`,
  refuses before any learner a regimen whose at-risk rows (followed through t-1, at risk at t) need a
  declared zero: the assigned arm at a label/rule node, an arm with q > 0 at a stochastic node, a
  level an MTP sends a unit to, or a zero retention of a unit that took the plan's arm. DataError
  names the regimen, the node and the row count. Tests: SMART certainty ('early' refused, always and
  never fitted), stochastic policy on a declared zero, zero retention on followers. Docs sentence and
  table in "Known node mechanisms". Mutations M12 (check dropped) and M7c (check reads the observed
  arm) killed. M7b (fit_mechanism reads the observed arm) stays equivalent, as the review found.
- M2: `preflight_mechanism_support` skips a declared node; test with one rare level at a declared
  3-level node under n_folds=3; mutation M16 killed.
- M3: simulated confounding carries `flipped_mechanism(g0, s) = (1 - s) g0 + s g0[:, ::-1]` on
  every cell that flips the treatment; field renamed `known_mechanism_carried`; population line
  reworded. Test spies `with_known_mechanism` and pins the four carried matrices, NeverFit treatment
  learner, |displacement| < 0.02 at s = 0.01. Mutations M15 (carry dropped) and M15b (unflipped g0)
  killed. The placebo refuter keeps its drop (docs say why).
- M4: discrete point MTP lifted (known branch evaluates PolicySet at the declaration; only
  `ratio="classifier"` is refused, new KNOWN_POLICY_CLASSIFIER_REFUSAL); categorical LTMLE MTP at a
  declared node lifted (`_mtp_numerators` shared by the fitted and the declared branch;
  KNOWN_NODE_POLICY_REFUSAL deleted; continuous nodes cannot be declared). Tests: E4 point MTP at two
  and three arms, exact-law MTP truth at two and three arms, E4 LTMLE flip MTP on the SMART, held
  3-level MTP E4. Mutations M13 (node numerator uniform) and M14 (targeting ratio at a uniform
  mechanism) killed; M14b (PolicySet.evaluate off the declaration) is equivalent, because targeting
  rebuilds the ratio from the bounded propensity in `PolicySet.design_at`.
- M5: TARGETING_WITNESS_FLOOR and `targeting_displacement` on the DR-TMLE pairing (0.005, `ate` per
  guard, `ate[2.0 vs 0.0]` at three arms) and the LTMLE pairing (0.001, contrast at smart_q_wrong);
  the design test checks all three studies (skips until results exist) and reads the witness on the
  2-replicate smoke. The ltmle runner's intercept-only initial was NaN (a one-row coefficient matrix
  drops its names); fixed with drop = FALSE. Smoke (20 reps): DR-TMLE 0.075 per guard and 0.018 at
  three arms on both sides; LTMLE 0.0029 on both sides; point 0.0767 on both sides.
- M6: rejected candidates recorded in the study docstrings and REFERENCE_METADATA (tmle3 LF_known
  multi-arm -> three-arm drtmle scenario; learned-rule cell -> E7 test; ltmleMSM -> msm E4 case).
  New scenario `three_arm_guard_none` in known-treatment-mechanism-drtmle (drtmle a_0 = 0:2, one Qn
  and gn per level, guard NULL); 20-rep smoke: all five pairs equivalent. Three-arm E4 test added.
- L8: KNOWN_EVALUATION_REFUSAL names the CausalData-companion remedy; zero retention on a unit that
  stayed is a contradiction DataError (mutation M17 killed).
- L9: E4 tests on a held survival design, competing risks, and a from_time_to_event container
  (follow-up (a): `from_time_to_event(treatment_probabilities={level: column})` and
  `TimeToEvent(treatment_probabilities=)`; mutation M18 killed); simulated-confounding field pinned;
  `LongitudinalConfig.known_factors` and a summary line; "attains" reworded to "by the remainder
  algebra above" with the abstract-only caveat.
- L10 timings (20-replicate primary-only smoke, --jobs 2 --reference-jobs 2, X12 study running
  alongside): DR-TMLE 43 s, LTMLE 10 s, point 12 s, Python plus R. The property phases were not
  smoked at size. The plan's budget stays about 14.5 CPU-h with a 24 CPU-h cap. Run the three
  studies only after X12's run finishes, never alongside it.
- Follow-ups: discrete point MTP, categorical LTMLE MTP and TimeToEvent shipped in X15
  (natural-extension part (n) added; "fourteen compositions"). X35 (efficient known-score ATT/ATC)
  added to docs/roadmap.md as post-beta priority 2.2 (X2 renumbered 2.1) with its section after X2.
  Known continuous densities stay refused.
- Mutation table (`_x15_mutations.json`, 22 entries, sha256 backups verified, tree clean after):
  20 killed; M7b and M14b equivalent, as recorded above.
- Bit-identity of the 26 default-path pins after the remediation: 0.0.
- Commits: c88c4b77 code + tests; 25f12b37 studies; 356eff14 docs + X35; then one test commit.

## Remaining steps (exact)

1. When agent/beta-x13 gains commits: `git merge agent/beta-x13` in this worktree; re-run
   `pytest -q -n 4 tests/unit/test_known_treatment_mechanism.py tests/unit/test_known_node_mechanisms.py
   tests/unit/test_known_mechanism_study_design.py tests/unit/test_drtmle_missing.py` and the
   bit-identity compare (`python ../cleverly-beta-plans/_x15_bitid.py
   ../cleverly-beta-plans/_x15_bitid/before.pkl compare`; re-pin on the new base first if X13 moved a
   default path).
2. After X13 lands, roadmap edits: delete the X15 row and its section, and fix every `#x15-...`
   link. X35 is already added. Add no MTP or TimeToEvent candidate rows: they shipped here.
3. Push agent/beta-x15 (standing permission) once the stack is current.
4. After X12's study run finishes (never alongside it), run the three studies once, last, at full
   budgets: `python -m tests.canonical.known_mechanism.regenerate`,
   `python -m tests.canonical.known_mechanism_drtmle.regenerate`,
   `python -m tests.canonical.known_node_mechanisms.regenerate` (jobs per the CPU rule). Red cells
   follow the declared reporting policy (owner X15-known-mechanism); never retune margins, floors or
   budgets. The design test's targeting-witness cases then stop skipping.
5. Write docs/technical-reference/method-evidence/known-treatment-mechanism.md with the three study
   anchors, add the validation-grid rows and the evidence links, then `python -m tests.prose --update`.
6. Final: full fast suite (`pytest -q -n auto --dist loadgroup` when the machine is free), ruff, mypy,
   `nox -s docs`. The PR body notes the deviations, including the wrong outcome regression that omits
   W2.
"""
p.write_text(s, encoding="utf-8")
print("ok")
