# X94 D2 screen, stage A: reading (50 draws)

Run: cleverly-tmle 2a0cedeca, runner branch `claude/x94-sd2-stageA` (plans b6efac2a7bef), 2026-12-04
01:17Z to 03:30Z, no restarts, all three steps exit 0, no tracebacks. Rows and `stageA-reading.json`
are in `stageA/`.

## Kill rule (plan-d2 section 4)

A candidate continues only if paired Δ(cand − JS) ≤ −0.03 (pilot JS SD) at both ate_t5 and
risk_always_t5.

| arm | Δ ate_t5 (SE) | Δ risk_always_t5 (SE) | continues |
| --- | --- | --- | --- |
| H-lin | +0.016 (0.019) | +0.029 (0.017) | no |
| H2 | +0.009 (0.005) | +0.001 (0.007) | no |
| H4 | +0.018 (0.008) | +0.019 (0.012) | no |
| ISO | −0.023 (0.037) | +0.005 (0.048) | no |

Survivors: none. The H arms move the bias the wrong way or not at all. ISO cuts ate_t3 (−0.090,
SE 0.024) but not the five-step targets the rule reads.

## Readings

- Remainder: the exact R2 mean agrees with mean(JS − KS) on every target for JS, JI and JS0
  (JS ate_t5 R2 0.222 vs JS − KS 0.229). These 50 draws reproduce the pilot's JS bias (0.22 SD at
  ate_t5), and JS0 stays unbiased (within 0.055).
- D4: every candidate's Q error stays correlated with ρ at about JS's level, so binning on π̂
  takes out little of the product term. This is the plan's risk 2: g's error here is not a
  function of π̂.
- IC gap (H arms): the variance ratio is 0.005 to 0.023, so the floor or ceiling is not binding.

## Consequence (plan-d2 section 5)

No credible improvement. Fallback: run S-d's primary, with JS's ate_t5 bias registered as a
measured limit. The cost decision went to Eric (card, 2026-12-04).
