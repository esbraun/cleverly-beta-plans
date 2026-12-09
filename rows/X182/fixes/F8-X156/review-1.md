# Review 1 of the X156-F8 fix plan (plan review, 2026-12-07)

Verdict: not ready as written. Findings, ranked; each is addressed in plan rev 2.

1. HIGH: `FittedPolicy` would read "other" and turn T-point-mtp-tuning.fitted's own studied fit
   experimental; a `FittedPolicy` resolving to a `Scale` is equally unstudied. Classify it from
   its fold-resolved maps after the nuisances. The `:251` citation is the `.fitted` cell's
   root shift; the tuned shift is at `:86`.
2. MEDIUM: longitudinal rows share the defect: G41.* (9 rows, mtp-tuning and extensions, shifts
   and a FittedPolicy returning shifts) and G61.density/.classifier/.cross_fitted (hazard-mtp,
   shifts plus an identity ModifiedPolicy natural course). G10, G24.mtp, G39/G40, mtp-boundaries,
   categorical and vector rows ran other forms; G29.g4 has no density ratio.
3. MEDIUM: apply the condition in `classify` (as truncation is), so support-case
   classifications see it; reach via classify_point_fit covers TMLE, CV-TMLE, retarget,
   effect_curve, two-phase. Give it an opening constant and strip-and-replace.
4. MEDIUM: tests need an own-study over-reach check, a completeness pin with named exemptions,
   tuned and two-phase witnesses, `tests/tiers.py` and `_CONDITION_BUILDERS` entries.
5. LOW-MEDIUM: the reason text misstates piecewise-of-shifts and unit-slope modified policies
   (Jacobian 1; the gap is the unexercised branch code); make the alternative generic and say
   the condition is fit-wide.
6. LOW: identity policies (`is_identity_policy`, all-identity ModifiedPolicy) read as shift.
7. LOW: docs: point-shift-learned-density.md (147, 153, 260) says the row reads no policy kind;
   add "additive shifts only" to row limits; check user-guide/policies.md.
8. LOW: `policy_form` is taken (RZ03's key option): rename. State the T21 judgment (T22 ran the
   Scale route with a known density, binomial outcome) and the two-phase capped-shift
   generalization.
