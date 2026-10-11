# X18 implementation progress

- 2026-10-02: started. Worktree at origin/main 6a55f038; RM36 and X20 not merged yet.
  Venv OK (cleverly from worktree src).
- Probe (_x18_probe.py, _probe2, _probe3 in plans dir; status patched to TMLE's): every configuration
  CTMLE accepts is identical to TMLE within 1e-14 (point, curve, se, ci, p, band, bootstrap draws):
  in-sample/cross-fit (binary; gaussian with q_bounds), multi-arm (in-sample, cross-fit), weights,
  target_weights, screen_treatment, delta= in-sample, ey/ate/rr/or, bands, repeats=3, n_bootstrap,
  permuted candidate order. delta= cross-fit, clustered, gaussian cross-fit without q_bounds are refused
  by CTMLE/TMLE before any fit, so nothing to admit there. Decision: admit every accepted configuration.
- Part (j) code + tests committed 459962eb. Design note: refit rule uses new CausalData.added_covariates
  (set by with_extra_covariate) because a discrete list need not cover every covariate, so "unnamed" !=
  "added" without a record. variable_importance: admitted only where each exposure's adjustment set is the
  declared candidate (explicit rule via the status); otherwise refuses before the first fit.
- Next: docs (verdict page, collaborative-tmle.md, scope-and-refusals, etc.), references, first-hand reads.
- Docs committed 01be530a (verdict page, collaborative-tmle contract, F1/F4 rows -> not written yet,
  references: Wang first-hand (Assumption 1(b), mu_I, Sec 5 m/(m-5) + t_{m-5}, Remark 3), Diaz Sec 2/4
  randomizer quotes (verified in _x18_diaz.txt incl. "not generally possible ... depend on P"), drtmle
  composite-indicator lines (estimate.R subset is 1177-1178), BCvdL preprint App. D on printed page 26).
- Source note: plan said Wang Sec 5 "t with m-5 df"; source also multiplies variance by m/(m-5).
- RM36/X20 NOT merged at 2026-10-02 (origin/main still 6a55f038). Full fast suite deferred (CPU ~82%).
- Remaining work is scripted (validated from a clean tree: 13 files):
  1. git fetch && git merge origin/main (after beta-rm36 and beta-x20 merge).
  2. .venv/Scripts/python.exe <plans>/_x18_roadmap_apply.py "<RM36 strata-study link from main>"
     (each replacement asserts its anchor; fix any drift from RM36/X20 edits by hand).
  3. .venv/Scripts/python.exe <plans>/_x18_dependent_apply.py  (doc rows citing X23-X26, refusal messages,
     _inference_status reopened_by F22->X24, verdict-page links, two pinned test strings).
  4. ruff format/check, mypy, prose --update, sphinx -W, full fast suite.
  5. post-merge re-checks: grep is_selector_strategy|collaborative_tmle|fitted_method; run X20 C-TMLE tests
     (logistic_plugin stays diagnostic on admitted fit); re-grep selector studies for random_common_cause.
  6. commit "Restructure the roadmap around the natural-extension verdicts".
  Backup of the exact diff: _x18_final_step.patch (vs 01be530a).
- Impl review remediated: f16ecc25 (per-candidate refit rule + test, F1/F4/F20 links on verdict page,
  references F20 wording). Scripts updated: F22 section replaced from _x18_roadmap_f22.md (C-TMLE row only)
  + grid needs cell narrowed, future-investigations intro names the Eligibility route, F5 line wrap,
  unequal-cluster reason "holds the work", cluster-status test docstrings X24/X25. Scripts re-verified on
  f16ecc25 (15 files; 2041 targeted tests pass; prose 0 undecided; sphinx -W clean); patch refreshed.
- 2026-10-03: merged origin/main e681bdc0 (4644b325; resolved references.md + longitudinal-tmle.md), applied both scripts (priority renumbered to start at 1.1 since X20 left), logistic_plugin docstring + test, committed 8684f438. Full suite 14051 passed / 195 skipped; nox docs ok; prose 0 undecided. Not pushed.
