<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zqDAo3neWwJsXbMqT5tp8V3t)_

A coefficient of a working model or projection had a short interval when the rows that decide it all share one outcome value, such as a small group without an event. Its residuals there vanish, so the variance left the group out.

- An estimate loses its interval (`few_deciding_units_plugin`) when more than 10% of its variance would lie in such rows, and takes `sparse_arm_plugin` from 1% to 10%. No estimate, influence curve or standard error changes.
- The rule holds for `LTMLE`, `SDR`, `IPSI`, hazard and blip fits, point working models with a discrete or continuous dose, effect-modification projections, and the calibration coefficients of a score.
- Good intervals are lost too, most in hazard fits over several visits. The docs state how many.

Docs-waiver: docs/development/pull-requests.md: the change to `tests/tiers.py` adds one module to a list. The page describes the tiers and not their members.
Docs-waiver: docs/development/testing-strategy.md: the change to `tests/tiers.py` adds one module to a list. The page describes the tiers and not their members.
Docs-waiver: docs/technical-reference/point-treatment-tmle.md: the page sends the coefficients of a working model to `inference.md`, which holds the new rule. The memory check it describes keeps its form, with one more term for the record of the outcomes.
Docs-waiver: docs/user-guide/longitudinal-estimators.md: the page compares estimators and says nothing on the intervals of working-model coefficients.
Docs-waiver: docs/user-guide/results-assessment.md: the page lists the operations of a result, and none was added or changed.
Docs-waiver: docs/user-guide/run-time-and-memory.md: the page names the coefficients of a working model among what the check counts, and it still does.
Docs-waiver: docs/user-guide/survival-competing-events.md: the page fits no working model.
Docs-waiver: docs/user-guide/survival-fitting.md: the page lists fit settings, and none was added or changed.
Docs-waiver: msm_received: an internal field that carries the received dose from the estimator to the report. No user sets or reads it.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4YsC9XkiuoU8aDxihF
