# X388 scope

Opened on 2026-12-30 from X381, section 5 of `findings.md` in its folder at plans commit `4603ade1`. Seen at cleverly-tmle `3447345d`.

**Problem.** A working model with a covariate in extreme units stops with the message that its terms are collinear, though they are not. `MSM.linear` and the linear conditional effect over `W` refuse at units 1e-8, 1e-12, 1e8 and 1e12. At 1e-4 and 1e4 the results agree with unit 1 to 3.2e-13. `probes/neighbours.py` in the same folder shows it.

**Cause.** `check_projection_rank` (`src/cleverly/msm.py:210-241`) reads the reciprocal condition number of the raw Gram matrix, which depends on the units of the terms. `effect_modification.py:655-658` uses the same rule. Other readers: `longitudinal/msm.py:284`, `longitudinal/blip.py:733` and `:1564`, `estimators/_strata.py:586`, `msm.py:1388`.

**The work.** Judge the rank after each term is brought to unit size, then check that the solve itself is stable in the units given. Truly collinear terms must still be refused, with the same message. Results in ordinary units must not change.

**Severity.** S3. The refusal is wrong but no wrong number is shown, and a user can rescale the covariate.

**More cases** (2026-12-30, from [X356](../X356/independent-plan-review-check.md), [rank.py](../X356/evidence/after-X359/rank.py), cleverly-tmle `fcae02df9`). The origin of a covariate triggers the same refusal at its ordinary unit: with an intercept, body temperature in kelvin (310 ± 0.5), year of birth (1950 ± 10) and calendar year (2015 ± 3) are refused as collinear. Bringing each term to unit size does not repair these, since the term stays nearly parallel to the constant. The check has to read the terms after the constant is taken out, or the condition of the column-scaled design and not of its square.
