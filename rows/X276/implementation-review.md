**Verdict: merge after fixes** (wording and one note condition; no label, status or estimate is wrong)

Reviewed `ac229ecb...f159db0a` against plan rev 4. Counts: blocker 0, major 0, minor 3, nit 1.

## Verified, no finding

- **Plan conformance.** Every item of plan section 4 is built. Nothing outside the plan changed.
- **Key and statuses.** `_estimated_censoring` agrees with the nodes `paper_view` holds. Traced by
  fits: empty and corrected guard; all estimated; treatment declared; all declared; visit 1 estimated
  beside declared visits; no censoring at all; horizon 3 on a grid of 5; `g_bounds="auto"`. At horizon
  3 with a mixed panel the corrected fit reads no row, and the empty one has native's key.
- **Tilted declaration.** It needs weights, and `drift_design_refusal` refuses weights under both
  guards, so that state cannot be reached. An estimated treatment with declared censoring is refused too.
- **Other readers** of the class name, `_support_engine`, `_boundary_kind` and `drift`: the summary,
  memory guard, truncation refusal and restricted means already read the guard or `result.drift`.
- **Refusal.** The text is the plan's. It fires after the shared setting refusals, and the corrected
  guard keeps the base text.
- **Tests.** `test_survival_guard_support.py` and `test_boundary_node_variance.py`: 96 passed.
  Sweep coverage, `test_survival_drtmle.py`, scope, support key, known nodes, tiers, budgets, docs
  map, docs impact and prose: 405 passed. Own mutation: `_estimated_censoring` returning `()` gives
  the mixed panel `G51.declared` and an empty, treatment-declared fit the `drtmle` engine, both of
  which T1, T4 and T5 assert against. The parity tolerances compare fits of one process, so
  they do not depend on the platform or library version.
- **Sibling pattern.** Native `LTMLE` also cannot tell an absent factor from an estimated one in its
  key (`known_censoring@1` on `G45.*`), but no native survival row is measured with every factor
  declared, so no label is wrong. The native mixed panel reads experimental. `SurvivalCTMLE` refuses
  declared mechanisms, no `RieszLTMLE` case was found, and point `DRTMLE` holds `guard` in its key.
- **Plots.** No new exemption. **Docs impact.** Exit 0, and the waivers checked are true.
  **Shared tests.** Both edits are needed and weaken nothing. **Nuisances.** No learner class is read.

Not run here: mypy, `sphinx-build`, the 7,712-test set the PR body reports, other interpreters.

## Findings

### M1, minor: the evidence table is false on a panel without censoring
`docs/technical-reference/dr-tmle/theorem.md:792-793` (table rows 1 and 2), and the `guard` text at
`src/cleverly/longitudinal/drift.py:1599-1603`.
Input: a panel where nobody is censored. Its key holds `missing=("complete",)`, and both `G51` rows
hold `("censoring",)`. Observed: with the treatment declared, both guards read
`("experimental", None)`, not `G51.declared`. With it estimated, the corrected fit reads no row, not
`G51.estimated`. "Declared or absent" invites exactly this reading, and the general caveat below the
table does not name it. The labels themselves are right.
Fix: say that both rows need a panel with some censoring, "absent" meaning absent at single visits,
and that a panel with none reads no `G51` row. In the docstring, say "can read" the declared row.

### M2, minor: "on the same settings" is false at the default horizons
`docs/technical-reference/dr-tmle/theorem.md:786-788`.
Input: `horizons=None` with no event at visit 1. `SurvivalDRTMLE._horizons` (`drift.py:1880`) keeps
only the visits where both arms have an event, under either guard. Observed: native reports t = 1 to
5 and the empty guard t = 2 to 5. Every parity test passes explicit horizons, so none shows it.
Fix: write "at the same `horizons=`", and say that the default leaves out a visit at which an arm has
no event. No code change: the default horizons are not in the plan.

### M3, minor: a correction note still prints where nothing fluctuated the mechanism
`src/cleverly/validation/_weight_longitudinal.py:1145`.
Input: a corrected fit with every factor declared. `result.drift` is a record there, so the condition
passes and the summary says "the initial out-of-fold mechanism, which the drift correction
fluctuates". Every mechanism epsilon of that fit is exactly 0, and the mechanism is held. The code
follows the plan, and the text predates this change, but it is the defect this row removes: a note
that describes the class and not the fit.
Fix: print it only when a drift record subtracts a mechanism term (`"D_R"` or `"D_A"` in
`curve_terms`), with a declared-fit case in T8. Or record it as a follow-up.

### N1, nit: the placebo test has no positive control
`tests/unit/test_survival_guard_support.py`, `test_a_placebo_verdict_measured_on_another_form_is_not_read`.
`passed is None` would also hold if the panel left the calibrated scope for another reason. Checked
by hand: native reads `True` on this panel, and so does the empty fit once its method is mapped to
`LTMLE`, so today the test passes for the right reason.
Fix: also assert that the native fit's verdict is not `None`. X320 will then change that line.

## Remediation

| finding | decision | change |
| --- | --- | --- |
| M1 | fixed | theorem.md table and the sentence under it; `guard` docstring |
| M2 | fixed | theorem.md and the `guard` docstring say "at the same horizons" and state the defaults |
| M3 | fixed | the note prints only when `curve_terms` holds `D_R` or `D_A`; a new test fails on the old condition |
| N1 | not changed | a control would pin the open fault X320; checked by hand that hazard `LTMLE` reads "passed" there |

No fix touched theory or a study, and the review had no blocker or major, so the loop ends here.
