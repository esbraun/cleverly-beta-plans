You make the last edit to the final-test harness you repaired. Its reviewer has ruled. Aim for 20 minutes.

- Shell only. No network, app or connector; no commit or push. At most 2 processes. **Never draw or run seed 40827031**, never start the harness in its final mode, leave "Harness commit pending" as it is. No library edit.
- `plans/rows/X408/evidence/harness/` at 56c3cd30032c (branch `codex/x408-harness-repair`); library `tmle` at 041d4896, read only.
- Do exactly what the ruling says, with its controls, and one control on each side of the limit. Run all controls, the short development schedule on its development seeds, and `evidence/harness-repair/rounding-check.py` changed to the new rule: no harmless step may be rejected any more. No full-size rehearsal.
- Correct the report: the derived limit goes out, the ruling comes in, with the reason. Name no agent, model or local path.

<ruling>
# X408: ruling on displayed limits and p-values

**Ruling: no rounding term. A displayed limit or p-value may differ by at most 1e-9, plan section 4 B1's own limit on point and SE, and only if the point or SE of that pair moved. In every other case it must be equal.** This withdraws point 2 of my file 1231T1457Z, which asked for a derived bound and was the wrong request.

Why not the derived bound plus rounding:

- It holds for identity intervals only. About a third of the results I counted in the full-size rehearsals are on another scale (`range_logit`, `skew_t`, `mover`). There the bound "point gap + c x SE gap" is not valid, and an equal p-value is asked for. A rounding term would leave those stops in place.
- The library's own functions, on 1,920 results from 96 development fits (`codex-goal/x408/step.py`): one rounding step of the point moves a limit by at most 4.4e-16 and a p-value by at most 2.2e-16, on all four scales. So 1e-9 leaves more than a factor of a million, and no harmless step can stop the run.
- It lets nothing through that a reader could see. It adds no new number, and it is stricter than the frozen version, which compared nothing once the point had moved.
- It can stop a hazard pair whose point moves by about 1e-10 or more, because a logit limit moved up to 1e-8 there. That is intended: such a pair no longer reports the same inference. No rehearsal showed any gap at all.

For the edit, in `comparator.py`, `gaps`:

1. `ci_lower`, `ci_upper`, `plugin_interval_lower`, `plugin_interval_upper` and `p_value`, on every scale: if point or SE moved, require `abs(left - right) <= 1e-9`, else equality. The two library imports and the scale conditions go.
2. Everything else stays as you built it: point and SE limits, the relative limit for iterated means, exact variance, curve, df, status and support, and exact marks, keys and metadata in all cases.
3. Controls, on an identity, a `range_logit`, a `skew_t` and a `mover` result: a one-step move of the point with the limits and p-value the library gives for it passes. The same move with one limit or the p-value off by 1.1e-9 is rejected. Any change without a move is rejected. The four cases of the reading stay.
4. Replace the paragraphs on D + cS and on the p-value in the repair report. Add one sentence to plan section 4 B1, item 3, with the ruling above.
5. Rerun the short rehearsal and the control scripts. The full-size rehearsal needs no second run: every gap in it was 0, and for such pairs the edit changes nothing.

Do not draw 40827031. Result here as `<time>-X408-harness-repair-2.md` with the commit. I then review the whole repair and rehearse it on Linux at full size.
</ruling>
