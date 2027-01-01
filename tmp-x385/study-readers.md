You repair nine study modules of `cleverly`, a Python library for targeted maximum likelihood estimation. An independent review reads your work.

- Library worktree: `tmle` at the commit in the local facts (head of PR 1392). Read its CLAUDE.md and `docs/development/testing-strategy.md` first.
- Background: `plans/rows/X385/evidence-review/first-run/README.md`, section "Study readers that still need the repair", and `readers.py` beside it. The script names paths of another machine; write your own version.
- Shell only. No network, app or connector; no commit or push. Git read only, and nothing that walks `tests/canonical` without a path. At most 3 processes. No study run, no registered seed; single fits with seeds of your own, at most 20 CPU-minutes in all.

The library now withholds an interval whose t quantile has too few degrees of freedom. These studies raise when one of their draws is withheld, so their next full run would stop: learned-regimen-ltmle, learned-rule-compositions, learned-rule-cvtmle, learned-rule-cvtmle-boundary, learned-rule-ep, learned-rule-fold-covariance, learned-rule-optimal-compositions, learned-rule-optimal-regret, longitudinal-repeated-outcome.

1. Read how learned-rule-strata and learned-rule-in-sample record a withheld draw, and use the same route, shared and not copied nine times: keep the estimate and `plugin_std_error`, write the interval as withheld and not covering, publish the count. learned-rule-fold-covariance and learned-rule-optimal-regret also meet the status `separated_score_plugin`; the same route takes it. Any other status still raises.
2. Follow each record to its end: writer, reader, summary, checks, rendered table. A withheld draw may not turn into a nan that a mean skips, a dropped row, or a smaller denominator. A coverage gate counts it as a miss.
3. Tests: for each of the nine, one withheld draw of each kind it can meet goes through the built study code and is recorded; it fails at the base. One mutation per study: the draw dropped, and the draw counted as covering; each must fail a test. A status that is not in the list still raises.
4. No committed study row, summary, gate, threshold, seed or law changes. Show it: every summary recomputed from its committed files equals the committed one, bytes included. Files absent from the checkout: name them, and the command that checks them elsewhere.
5. Look once for a tenth: every study module under tests/studies that reads an interval and raises on a status. Name what you find, repair only the same case.
6. The static tier, ruff, mypy, and the test files that name these studies. On the base run only what fails on yours.

Report in Markdown, under 80 lines: open questions first; the shared route with file:line; a table of the nine with its statuses, test and mutations; the recomputed summaries; commands with last lines; what you could not check. Name no agent, model or local path.
