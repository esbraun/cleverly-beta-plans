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

## 2026-10-14, review remediation (code-review.md, doc-review.md)

- Commits (local, not pushed): bd5ff69 (code), 5a43068 (docs).
- Bootstrap: DRTMLE and every CTMLE strategy override `_bootstrap_inferential` to False; only an
  in-sample TMLE keeps the inferential interval. Tests in test_ltmle_bootstrap.py (4 cases; each
  fails when the override is reverted to the TMLE answer); the cross-fitted test now reads the
  flag (code L1). No study reads `.inferential` (studies fit TMLE and call bootstrap.summary()).
- code H1: per-arm OAT with estimated weights is unreachable (`per_arm_design_admits` reads
  OAT_PER_ARM_INFERENTIAL=False), so the status text names X50 for DRTMLE and F19 for the per-arm
  fit; test added in test_estimated_weight_status.py.
- code M1: cross-fitted per-arm CTMLE with a missing treatment cites F19 (point scope: in-sample
  per-arm only); learned rule with a missing treatment cites F27 (not in X11 or X51 per ledger).
- code M2: eight pins added; L2 IPSI call form; L3 CTMLE incremental cites F5 (pinned); L4 rename
  and comment. L5 (fold-targeting docstring is a method-claim change): record in the PR body.
- docs: all HIGH/MEDIUM and L1-L20 applied. M5: the o_P(1/n) order is kept as the local read and
  flagged for confirmation against Theorem 9 before X55 (c) ships (not re-read here).
- Checks: ruff format/check clean; mypy clean; tests.prose 0 undecided after splitting two
  paragraphs, --update leaves the ledger unchanged; 74 test files 9951 passed, 304 skipped;
  sphinx -W: 149 warnings, all intersphinx targets (no network), none from Markdown.
