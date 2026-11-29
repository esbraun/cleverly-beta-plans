# X7 implementation review 3 (two-phase and case-control sampling)

**Verdict: accept.** 0 blockers, 0 majors, 0 minors, 0 nits.

This is a narrow repeat review. It covers only the remediation commits c7e8352 (source) and
4361c87 (tests) on `claude/project-thread-w0dhq8` (head 4361c87), after e4c94f8. It checks them
against review 2 and its Remediation table. I worked in a worktree of 4361c87, with a second clean
worktree of 4361c87 for the comparisons and one of the branch's merge base with main (9517ded).
I confirmed that each one imported its own copy of `cleverly`. I ran targeted tests only. At head,
`test_two_phase.py`, `test_case_control.py` and `test_post_fit_assessment_battery.py` pass
264/264, and `test_refusal_codes.py` passes 73/73. Ruff format and check are clean on the seven
changed files, and mypy is clean on the four changed source files. For each revert I applied it
in the worktree, ran the targeted files, and restored `src` with `git checkout`. The tree was
clean at the end. Scratch scripts and logs are in `/tmp/claude-0/x7impl3/scratch/`, and the
comparison script and its outputs are in `/tmp/claude-0/x7impl3/cmp/`.

## Review-2 findings: each fix checked

| finding | check | result |
| --- | --- | --- |
| M1 | Review 2's probe (`/tmp/claude-0/x7impl2/probe/p4.py`) at head and at main | Both read "229.9/564 Kish-equivalent mask rows (40.8%; **28.7% all**; ...)". The regression is gone. |
| M1 | Revert: pass `loads.shape[0]` to `score_load_row` | fails `test_the_group_load_of_a_missing_outcome_counts_every_row` |
| minor 1 | Revert `_group_score_load` to unrestricted loads and `data.n` | fails `TestReport::test_the_group_load_and_the_capped_note_count_phase_two` |
| minor 1 | Revert `_capped_note` to the cohort count | fails the same test |
| minor 1 | Revert the `share_fact` restriction (`_summary/_data.py`) | fails `TestReport::test_the_study_preview_reads_the_recorded_doses` |
| nit 1 | Read the code | `_clipped_fraction` returns `Truncation.fraction`, `nan` with no arms, unless the fit is two-phase and has arms. The docstring holds again. |
| nit 2 | `TARGETING_REFUSAL.alternative` | names `targeting_scheme='pooled'` and `target_weights=False`. Asserted by `test_the_targeting_refusal_names_its_remedy`. |
| nit 3 | Revert the two-phase branch, then the case-control branch, of the note | each fails its `test_the_weighted_population_note_names_the_design` (both designs) |

Every new test fails when its fix is reverted, which confirms the Remediation table's controls.

### Review 2's mutations and reverts, re-run at head

I ported every review-2 script in `/tmp/claude-0/x7impl2/scratch/` to the new worktree. The four
whose code the remediation changed (`r_gsl`, `r_capn`, `r_share`, `r_clip`) I rewrote against the
new lines. All 30 runs applied and every one is caught. The failing tests match review 2's tables
cell for cell, apart from the three that now fail tests that review 2 found missing (rows above):

- Mutations: `m_a0`, `m_centre`, `m_full`, `m_mask`, `m_mask2`, `m_retarget`, `m_samp`.
- Reverts: `_clipped_fraction` (fails `test_two_fills_agree[booster, glm]` and
  `test_the_default_library`), `group_clipping`, the positivity warning, `_first_pass`,
  `_treatment_fact`, the isolated-cluster doses, `recorded_dose_rows`, TARGETING, `target_weights`,
  SAMPLE_WEIGHT, CERTAIN_PROBABILITY, REGIME, VECTOR, the discrete classifier, the `to_frame` NaN,
  the design line, and the design-weights label.

## Ordinary fits: byte-for-byte against main

The script `/tmp/claude-0/x7impl3/cmp/dump.py` prints `summary(detail="short")`,
`summary(detail="full")`, `repr(diagnostics.support())`, `support().summary()`, `str` and
`repr` of `validate()` with each item's detail, and `truncation_curve(r, [0.05, 0.2])`. It runs on
these fits:

- an ordinary binary fit, n = 800, `g_bounds=(0.1, 0.9)`, so that the truncation fraction is
  nonzero (18.4%);
- the same fit with 30% of outcomes missing under `delta=`, and a mechanism `truncation_curve`
  as well;
- the same binary fit with observation weights, which takes the `is_weighted` branch of
  `_fit_notes` and prints the plain `weighted_population` note;
- a shift fit, continuous dose, `Shift(0.5)` with `density_bins=8`. Its `truncation_curve`
  refuses with the same `CapabilityError` on both trees.

The two 880-line outputs, at 4361c87 and at main, are identical (`cmp`). Neither
`WEIGHTED_POPULATION_DESIGN` nor the `_clipped_fraction` change moves an ordinary fit. On a fit
with no design, `_clipped_fraction` returns `.fraction` as it did on main, and the note keeps
`NOTE_TEXTS["weighted_population"]`.

## Other checks, no finding

- The case-control note's "at the declared case prevalence" is accurate. `CaseControl` always
  takes the prevalence as declared. An independently estimated one is declared with
  `prevalence_se=`, and design I refuses a missing one.
- `n_total` on a two-phase fit is the phase-two count. The two-phase designs refuse missing
  outcomes, so there the score mask is every row and `loads[design]` indexes rows that match.

## Accepted, not reopened

- Review 2's accepted items: `evalue("ate") == evalue("rr")` for minor 2, and
  `_mechanism_overlap` and `_composed_excluded` left unrestricted.
- The implementer's note that the `CausalStudy` preview still prints "Design: one treatment
  decision" and "Weights: weights" for a two-phase study. Review 1's minor 11 covered only the
  result summary.
