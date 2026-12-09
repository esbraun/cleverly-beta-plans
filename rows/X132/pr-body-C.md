<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zqXAEZp1yfSWURxkBaP79mGt)_

DRAFT (X132 Part C families PR). Filled in at PR time.

Docs-waiver: docs/user-guide/refutation.md: routed through `_learner_assessment.py`, whose change adds the inverse-weight members to the calibration family of the family fits; the page describes no calibration check
Docs-waiver: docs/user-guide/sensitivity.md: routed through the balance-over-time modules; the page's only balance sentence (bounds and the treatment-model checks) is unchanged in meaning
Docs-waiver: docs/user-guide/survival-exact-times.md: routed through the survival engine for the streamed step records, which change no estimate, interval or option the page describes; balance and the calibration check are described in assessment.md and continuous-time-survival.md, both updated
Docs-waiver: censoring_steps: a record field the inverse-weight reading reads; internal storage, described in validation-methods.md by its module `survival/_censoring_steps.py`
Docs-waiver: step_runs: a record field the inverse-weight reading reads; internal storage, described in validation-methods.md by its module `survival/_step_runs.py`
Docs-waiver: retention_at_time_other: a record field the band centre reads; internal storage
Docs-waiver: chi_square_sandwich: the compatibility member's reference name, described in validation-methods.md (chi-square with the empirical variance)
Docs-waiver: endpoint_redraw: the reference name of the endpoint redraw, described in validation-methods.md
Docs-waiver: randomization_ipcw: the band reference name of the joint and censoring rows, described in validation-methods.md
