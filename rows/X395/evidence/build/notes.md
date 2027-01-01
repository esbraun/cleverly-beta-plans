# Release note for the next changelog

For two fixed treatment levels with a binary outcome, `rr` and `result.ratio()`
can widen one confidence limit when few people in one group lack the outcome.
The p-value inverts the reported interval. The estimate, standard error and
support label stay the same. A custom function keeps its existing interval.

Docs-waiver: docs/development/pull-requests.md: assigning a design module to the existing tier changes no pull request instructions.
Docs-waiver: docs/development/testing-strategy.md: the tier rules, execution budget and selection procedure stay unchanged.
Docs-waiver: docs/technical-reference/adaptive-iptw.md: stratum embedding preserves the identity of the fitted target and leaves the adaptive fit and variance unchanged. The inference page owns interval selection.
Docs-waiver: docs/user-guide/sensitivity.md: the sensitivity options, estimands and interpretation stay unchanged. The inference guide explains selection of the widened interval.
