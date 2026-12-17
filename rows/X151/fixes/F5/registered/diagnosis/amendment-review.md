# Opus design review of the wrong_arm amendment (2026-12-17)

Verdict: CHANGES. All findings are remediated below, except the sign-off, which needs Eric.

| # | Finding | Remediation |
| --- | --- | --- |
| Major 1 | The note and the docstring claimed rule 4' files D7's list "the same way". This study's rule 4' also needs point coverage under 0.92, so `SATT0.015_3`, `SATT0.02_4` and `mix6_noid` ATT are not filed. | Note and docstring corrected (tmle 8956c8f2). |
| Major 2 | `scale_L0.0065_{id,noid}` ATE/EY1 under-cover on supported fits (0.913-0.919, SE ratio 0.85-0.89). This was not forecast and no finding covered it. `S0.01_4` reads under the plan's documented limit. | X151-F18 filed (plans `claude/x151-resume` 44d1f4c2). F16 extended. Both go to Eric. |
| Should-fix 3 | D7's twelve-cell pool fails D7's rule 2' on fresh seeds ([F_att, 2F_att) 0.938, p = 0.00025). | Stated in the note. Reported only under E1, and it holds the filed families. Goes to Eric. |
| Should-fix 4 | Post-hoc status. The registered verdict must stay fail; a deviation record is needed; Eric signs off. "Same defect class" and "changes only power" were inaccurate. | Deviation record added and wording corrected. Sign-off asked by decision card. |
| Minor 5 | The forecast input is a proxy, and power is sensitive to it. | Inputs source labelled as a proxy, citing D3 (tmle 8956c8f2). |
| Minor 6 | No `wrong_arm` witness for `NEWLY_SUPPORTED_MIN`. | Test case with 199 newly supported fits added (tmle 8956c8f2). |
| Minor 7 | Other readings as expected; `mix6_noid` EY0 0.930 is worth mentioning. | Mentioned in the note. |

The reviewer's mutant check passed: when the mask is applied only to `att_weight`, the new
`wrong_arm` test fails.
