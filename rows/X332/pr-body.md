Row: X332

Docs-waiver: docs/api/plotting.md: the plots draw the reported interval as before; no plot option or default changed
Docs-waiver: docs/development/pull-requests.md: the change adds a study and edits no step of the pull request procedure
Docs-waiver: docs/development/testing-strategy.md: the change adds test modules to existing tiers and changes no rule of the strategy
Docs-waiver: docs/technical-reference/collaborative-tmle.md: CTMLE takes no learned rule, so its variance and labels are unchanged
Docs-waiver: docs/technical-reference/dr-tmle/index.md: DR-TMLE takes no learned rule, so its variance and labels are unchanged
Docs-waiver: docs/technical-reference/dr-tmle/supported-estimands.md: DR-TMLE takes no learned rule; the page's one mention names a refusal that stands
Docs-waiver: docs/user-guide/assessment.md: the checks it describes read the same quantities; learned rules have their own page
Docs-waiver: docs/user-guide/data-design.md: no declaration of the data changed
Docs-waiver: docs/user-guide/estimands.md: the page names no learned-rule label or interval; learned-rules.md holds them
Docs-waiver: docs/user-guide/plots.md: no plot changed for a user beyond the interval it draws
Docs-waiver: docs/user-guide/policies.md: the page covers known policies, whose variance and labels are unchanged
Docs-waiver: docs/user-guide/results-assessment.md: the page names no learned-rule result
Docs-waiver: docs/user-guide/sensitivity.md: its one passage on learned rules, about the average over splits, is unchanged
Docs-waiver: critical_rule: a field that records which critical value a band used; inference.md documents the rule itself
Docs-waiver: fold_transfer: an internal helper; inference and the reference page document the stored FoldTransfer

Shared test edits to list in the PR:

- `tests/unit/test_summary_contract.py`, `WIDER_THAN_WIDTH`: the all-experimental contrast of a learned rule prints 79 columns against 78.
- `tests/prose-report.md`: two accepted findings on `treatment-rules.ipynb`.
- `tests/unit/test_method_evidence.py`: the per-row rule of the study's gated families (`FOLD_COVARIANCE_PROPERTIES`), and its two reported families in `DIAGNOSTIC_PROPERTIES`.
- `tests/studies/evidence/`: the study's registration, descriptions, printed statistics and audit entry.
- `tests/canonical/`: one row in each audit screen and 11 in `clause-bindings.csv`.
