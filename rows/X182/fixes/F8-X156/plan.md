# X156-F8 fix plan (owner X182): shift-only rows license non-shift policies

Rev 2, after review 1 (review-1.md).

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

| T-point-mtp-tuning (6 rows: base, .strata, .missing, .intermediate, .atoms, .fitted) | point-mtp-tuning | `Shift` with a tuned cap (canonical_point_mtp_tuning.py:86); `.fitted` ran a `FittedPolicy` returning a shift (:251-255) |
| T-two-phase-tmle.shift.declared, .shift.fitted | two-phase-tmle | `Shift(DELTA, cap=None)` only (_two_phase_tmle_law.py:397) |
| T33.density, T33.classifier, T34 | vector-mtp | vector policies (flag-scaled and others); not `Shift`/`Scale` classes, left unrestricted |
| RZ03 | riesz-direct | already keyed by `policy_form` (direct representer); left alone |

That is every point row whose family holds P7 (listed from `registered_rows()` on main).

Longitudinal rows with the same defect (review 1): G41.* (9 rows; mtp-tuning and
mtp-tuning-extensions ran `Shift(1.0, cap=tuner)` and a `FittedPolicy` returning shifts) and
G61.density, G61.classifier, G61.cross_fitted (hazard-mtp ran shifts, with an all-identity
`ModifiedPolicy` as natural course). In scope. G10, G24.mtp, G39/G40, mtp-boundaries ran Scale or
ModifiedPolicy; categorical and vector rows run other policy classes; G29.g4 has no density ratio.

Judgment calls: T21 differs from T22 only in outcome, and T22 ran the Scale route with a known
density, so T21's restriction follows the exact-composition rule but is the weakest one
scientifically; keep it (the rule is the rule). The two-phase rows ran only uncapped shifts; a
capped shift is accepted there because the cap's held-region code is exercised by T21 and is
orthogonal to the sampling weights.

## Change

1. `_support_rows.py`, beside `STUDIED_G_BOUNDS`: `STUDIED_POLICY_MAPS: Mapping[str,
   frozenset[str]]`, the map kinds each restricted row's studies ran. `{"shift"}` for T21,
   T-point-shift-learned-density, the five tuned T-point-mtp-tuning rows, the two
   T-two-phase-tmle.shift rows and G61.density/.classifier/.cross_fitted; `{"shift", "fitted"}`
   for T-point-mtp-tuning.fitted and the G41 rows whose study declared a `FittedPolicy`,
   `{"shift"}` for the other G41 rows. A row not listed is unrestricted.
2. `_support.py`: `policy_map_kind(policy) -> str`: `"shift"` for a `Shift` (any cap), an
   identity policy (`is_identity_policy`) or a `ModifiedPolicy` of identity pieces only;
   `"fitted"` for an unresolved `FittedPolicy`; else `"scale"`, `"piecewise"`, `"modified"` or
   `"other"`. `policy_map_reason(kinds, studied)` names each unstudied kind, or `None`.
   `_with_policy_maps(classification, reason)` strips an earlier condition (opening constant
   `POLICY_MAP_OPENING`) and adds the new one.
3. Point: applied inside `classify` after the row match, as the truncation condition is, from
   `estimator.policies`. After the nuisances, where `without_truncation` re-reads the fit
   (`tmle.py` `_fit_single`, `retarget`, `base.py` effect_curve), each `FittedPolicy` is
   replaced by its fold-resolved maps (`nuisance.policies.fold_policies`) and the check reruns
   with `"fitted"` removed from the studied set, so a FittedPolicy resolving to a Scale reads
   experimental and the studied `.fitted` cell stays supported.
4. Longitudinal: applied in `classify_longitudinal_fit` beside `longitudinal_truncation`, from
   the estimator's policies at each node. A longitudinal `FittedPolicy` is resolved the same way
   if the fit keeps its resolved maps; if it does not, `"fitted"` stays accepted on the G41 rows
   that studied it, and the row's limits say a fitted policy is checked only by its declared
   form (residual recorded in progress.md).
5. Reason: "The policy <name> is a <kind> map; no cell of this row's studies fitted one, so its
   <density-ratio Jacobian | branch code> is not measured here." Alternative: "Fit additive
   shifts in a fit of their own, or fit this policy on a composition whose row measured it.
   The condition is fit-wide, so every estimate of this fit reads experimental."
   `Refusal(INFERENCE_GAP, roadmap=None)`.

## Tests (new module tests/unit/test_policy_map_label.py, in tests/tiers.py as the truncation module is)

- Classification-only witnesses (support_cases-style, no fitting): on T21, the learned-density
  row, a tuned row and a two-phase shift row, `Scale(1.2)`, a `Piecewise` and a
  `ModifiedPolicy` read experimental with the condition; `Shift` and identity policies stay
  supported.
- No over-reach: T22 with `Scale` stays supported; each restricted row's registered support
  case reads no policy-map condition.
- FittedPolicy: a fitted point fit on the `.fitted` composition resolving to shifts stays
  supported; one resolving to `Scale` reads experimental after the nuisances (small n).
- Mutation control: with the record emptied (monkeypatch) the Scale case reads supported.
- Record pins: every listed row exists and has P7 (point) or the longitudinal MTP family;
  completeness: every P7/MTP row with a density or classifier ratio is either in the record or
  in a named exemption set (T22, T33.*, T34, RZ03, G10.*, G24.mtp.*, G39/G40, mtp-boundaries,
  categorical, vector), so a new shift-only row cannot slip through.
- `test_planned_fits_parity.py`: `_with_policy_maps` joins `_CONDITION_BUILDERS`.

## Docs

point-shift-learned-density.md (lines 147, 153, 260: the row "reads neither ... the policy
kind"), each restricted row's limits ("additive shifts only"), user-guide/policies.md if it
states a label, and `tests.docs_impact`.

study moved: none (labels only; no study, threshold or artifact changes).
