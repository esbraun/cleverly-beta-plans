# X431: independent reading of the stopped plan

**Verdict: do not close. 0 blockers, 1 major.** The [report](plan-report.md) describes the cause
correctly, but it left out half of the rule that X387 ships. With that half, the interval covered
the truth in every one of 1,078 selected samples.

## What holds

The shift is real. Where everyone treated and at risk had the event, the fitted risk of the
treated is 1 and the estimate lies too high: .062 in `rare_mid` at visit 3 here, .063 in the
report. X353 already pays the variance at both extremes, so a mirror of it would add nothing.

## The major

The report adds only the score part of the allowance: its `screen.py` calls `_level_shift` with a
plan mass of 0. The rule of X387 takes the larger of the score part and P·h, where P is the
plan's mass on the treatment level, h = 1 − (α/2)^(1/m), and m counts the followers at the last
visit. P·h is the part that answers this shift:

- The estimate is too high by P·S, where S is the true survival of the treated to the visit.
- S is at most 1 − b, where b is the treated hazard at that visit.
- All m followers have the event with probability b^m. Among hazards that give this at least
  α/2, 1 − b is at most h. So the shift is at most P·h.

It takes a common hazard for the followers of a level, as P·h does in X387. It reads only the
follower count and the plan, so the sample gives it.

## The trial

`rule.py` drew 1,000 samples a law from four laws of `thin-node-supplement`, on a root that no
study uses, and read every visit where the interval is hidden today. Coverage, with the mean
length in brackets:

| law | visit | samples | ordinary | score part, as in the report | X387's rule |
| --- | --- | --- | --- | --- | --- |
| `light` | 1 | 4 | .500 (.08) | 1.000 (.14) | 1.000 (.16) |
| `light` | 2 | 35 | .600 (.07) | .943 (.11) | 1.000 (.15) |
| `light` | 3 | 83 | .843 (.06) | .964 (.10) | 1.000 (.15) |
| `rare` | 1 | 27 | .741 (.32) | 1.000 (.51) | 1.000 (.59) |
| `rare` | 2 | 117 | .709 (.19) | .966 (.33) | 1.000 (.50) |
| `rare` | 3 | 183 | .852 (.17) | 1.000 (.29) | 1.000 (.50) |
| `rare_mid` | 1 | 11 | .455 (.26) | 1.000 (.41) | 1.000 (.49) |
| `rare_mid` | 2 | 46 | .370 (.20) | .913 (.32) | 1.000 (.44) |
| `rare_mid` | 3 | 68 | .618 (.18) | .941 (.28) | 1.000 (.43) |
| `rare_high` | 1 | 59 | .831 (.22) | 1.000 (.38) | 1.000 (.43) |
| `rare_high` | 2 | 221 | .855 (.13) | .991 (.23) | 1.000 (.38) |
| `rare_high` | 3 | 224 | .969 (.13) | .996 (.21) | 1.000 (.39) |

These are trial draws, not a study.

## What the plan should settle

1. **Length.** The interval is long because S is bounded by 1 − b alone. Multiplying P by the
   survival before the visit would shorten it, but that survival is itself estimated from few
   people. Leaving out the last visit's own X353 payment shortens it too, and fails at visit 1
   (.545 in `rare_mid`). Keep that payment unless a count of both says otherwise.
2. **Levels without an event.** X353 pays those. Show that a fit with both kinds pays each once.
3. **The mass P** for a plan that depends on covariates, with unequal hazards inside a level.
4. **A study** that can fail for each part, with its design review.
