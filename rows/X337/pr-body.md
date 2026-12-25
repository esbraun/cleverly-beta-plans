<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zqFypUTcKwxBLo8oa8ZB6EC1)_

Row: X337

## What changes for a user

`submodel_alpha` (and `alpha` on the engines) now defaults to `"auto"`. The limit on predicted outcomes follows the observed outcomes instead of a fixed 0.0005 of the declared range. **Estimates and intervals can change** where an outcome is rare or `q_bounds` is wide; where no predicted outcome reaches the old limit, they do not change. `submodel_alpha=0.9995` gives the old fit, which now reads experimental. An estimate whose own correction step has no solution withholds its interval (`separated_score_plugin`), and other estimates of that fit read experimental, unless the cause is a treatment group whose yes/no outcome takes one value.

## Docs

Docs-waiver: docs/development/pull-requests.md: one test module joined a tier list; the procedure is the same
Docs-waiver: docs/development/testing-strategy.md: one test module joined a tier list; the tiers are the same
Docs-waiver: docs/technical-reference/index.md: an index of pages; no page was added or renamed
Docs-waiver: docs/user-guide/capabilities.md: no method, estimand or setting was added or removed
Docs-waiver: docs/user-guide/conditional-effects.md: names neither the setting nor its value
Docs-waiver: docs/user-guide/estimands.md: tells the user to declare the known range, which stays the advice
Docs-waiver: docs/user-guide/learned-rules.md: names neither the setting nor its value
Docs-waiver: docs/user-guide/longitudinal-estimators.md: names neither the setting nor its value
Docs-waiver: docs/user-guide/longitudinal-plans.md: tells the user to declare the known range, which stays the advice
Docs-waiver: docs/user-guide/longitudinal.md: names neither the setting nor its value
Docs-waiver: docs/user-guide/mediation.md: tells the user to declare the known range, which stays the advice
Docs-waiver: docs/user-guide/policies.md: names neither the setting nor its value
Docs-waiver: docs/user-guide/results-assessment.md: the new score-equation columns are described in assessment.md
Docs-waiver: docs/user-guide/survival-competing-events.md: names neither the setting nor its value
Docs-waiver: docs/user-guide/survival-fitting.md: names neither the setting nor its value
Docs-waiver: docs/user-guide/survival.md: names neither the setting nor its value
Docs-waiver: drawn_probability: a helper of the engine that no user calls
Docs-waiver: floor_outcome: a helper of the engine that no user calls
Docs-waiver: outcome_floor: a field of an engine record; its values are documented as the score-equation columns
Docs-waiver: rooted: a field of an engine record; the pages describe what it causes, `converged=False` and `separated_score_plugin`
Docs-waiver: start_from: a helper of the engine that no user calls

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4YFYXvAGgDYsT9a5mb
