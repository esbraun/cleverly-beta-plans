# X156-F8 fix plan (owner X182): shift-only rows license non-shift policies

Finding: external-review/library-audit-2026-12-06/findings/X156-F8.md (plans branch
claude/project-thread-u9vq1a). Blocker: a point MTP fit with `Scale(1.2)`, a `Piecewise` or a
declared `ModifiedPolicy` on the composition of `T-point-shift-learned-density` reads
`supported`. Its study ran only additive shifts, whose density ratio carries a Jacobian of 1, so
no registered cell exercises the Jacobian term a scale or modified policy adds.

## What each P7 density row ran (checked on main 4e57880a)

| row | study | policies its cells fitted |
| --- | --- | --- |
| T21 | shift-policies | `Shift(delta, cap)`, capped and uncapped (canonical_shift_policies.py:135) |
| T22 | policy-point-mtp | natural course `Shift(0)`, `Scale(1.25, cap)`, a `Piecewise` of shifts, a `ModifiedPolicy` |
| T-point-shift-learned-density | point-shift-learned-density | `Shift(+0.5)` capped and uncapped, `Shift(+1.0)` |

| T-point-mtp-tuning (6 rows: base, .strata, .missing, .intermediate, .atoms, .fitted) | point-mtp-tuning | `Shift` with a tuned cap only (canonical_point_mtp_tuning.py:251) |
| T-two-phase-tmle.shift.declared, .shift.fitted | two-phase-tmle | `Shift(DELTA, cap=None)` only (_two_phase_tmle_law.py:397) |
| T33.density, T33.classifier, T34 | vector-mtp | vector policies (flag-scaled and others); not `Shift`/`Scale` classes, left unrestricted |
| RZ03 | riesz-direct | already keyed by `policy_form` (direct representer); left alone |

That is every point row whose family holds P7 (listed from `registered_rows()` on main).

## Change

1. `_support_rows.py`: `STUDIED_POLICY_FORMS: Mapping[str, frozenset[str]]`, the policy forms each
   restricted row's studies ran: `"shift"` for T21, T-point-shift-learned-density, the six T-point-mtp-tuning rows and the two
   T-two-phase-tmle.shift rows. A row not listed is unrestricted (T22 ran every form; the vector
   rows run vector policies; RZ03 has its own `policy_form` key option). Placed beside `STUDIED_G_BOUNDS`.
2. `_support.py`: `policy_form_name(policy) -> str`: `"shift"` for a `Shift` (any cap), else
   `"scale"`, `"piecewise"`, `"modified"` or `"other"`. `policy_forms_reason(forms, studied)`
   returns the condition text naming the unstudied forms, or `None`. `point_policy_forms(
   classification, estimator)` adds the condition (a `Refusal(INFERENCE_GAP, roadmap=None)`, the
   group-A pattern of the truncation fix) when the matched row is in the record and a declared
   policy's form is outside it; it strips an earlier one first so a refit never stacks it.
   Called in `classify_point_fit` after `classify`, so every point engine that reads P7 (TMLE,
   CV-TMLE, retarget) gets it. Why a condition and not a key option: a key option must equal the
   row's, so T22, which covers every form, would split into new rows with new ids; a condition
   keeps ids, keys and the nearest-row logic unchanged, as STUDIED_G_BOUNDS does.
3. Reason: "The policy <name> is a <form>; the studies of this row ran only additive shifts,
   whose density ratio has no Jacobian term. Its interval rests on theory the row did not
   measure." Alternative: "Fit the policy on a row that measured it (a known density, row
   T22), or treat the interval as experimental."

## Tests (new module tests/unit/test_policy_form_label.py)

- Witness: on the learned-density composition (Gaussian bounded outcome, learned density on 40
  bins, cross-fitted, small n), `Shift(0.5)` reads supported and `Scale(1.2)`, a `Piecewise` and
  a `ModifiedPolicy` read experimental with the condition; the same on T21's composition.
- T22's composition with `Scale` stays supported (no over-reach).
- Deliberate-mutation control: with `STUDIED_POLICY_FORMS` emptied (monkeypatch) the Scale fit
  reads supported, so the test sees the record.
- Record pin: every row in the record exists and has P7 in its family; each listed form is one
  the study's declared policies contain (read from the study modules' policy lists).
- `test_planned_fits_parity.py`: the new builder joins `_CONDITION_BUILDERS`.

study moved: none (labels only; no study, threshold or artifact changes).
