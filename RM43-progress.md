# RM43 progress log

- e9a5ad8: code re-citations (ledger §4), pre-fit pins, point bootstrap licence narrowed.
  Bootstrap test sweep (all tests using n_bootstrap): 2114 passed; 1 transient source-scan
  failure from a concurrent edit, passes on rerun. No study depends on a cross-fitted point
  bootstrap being inferential (boot_ate_point_tmle uses 1 fold; known_mechanism_properties
  uses cross_fit=False).
- Choices: composite learned-rule reason cites X53 (it waits on the cross-fitted composite);
  learned rule with delta= cites F27 (not X11); CTMLE per-arm cross-fitted composite cites X53;
  X11 lettering (i) repeats mean, (j) intermediate, (k) weights, (l) id, (m) strata,
  (n) OVB after X9, (o) simulated confounding and refute.
- Pending: docs (review page, roadmap, cross-references, inference.md, references), checks.

## 2026-10-14, session close

- Commits on claude/project-thread-tfriq0: e9a5ad8 (code re-citations, point bootstrap licence),
  a6a2205 (review page, roadmap X47-X57, research queue, docs cross-references, references.md).
- Coordinator reference corrections applied on the review page, the roadmap and references.md
  (Schnitzer abstract-only; Wang PMC11795269; VanderWeele 2010 context for X49; Coyle 2017
  dissertation Theorem 9; Stensrud et al. 2021 LIDA Section 6.2 Eq. (19)).
- Checks: ruff format/check clean; mypy clean; tests.prose has no unjudged finding, --update leaves
  the ledger unchanged; targeted tests 3406 passed, links/registry/prose rerun 2225 passed.
  nox -s docs: 149 warnings, all intersphinx references (no network for objects.inv); no
  warning from a Markdown page.
- Not done: full fast suite (session runs it). Titles of Shen et al., Fang et al. and Ballinari
  and Wehrli are not in the dossiers and the network is blocked, so their references.md entries
  carry no title.
