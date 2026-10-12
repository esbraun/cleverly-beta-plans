# RM40a progress

Worktree: C:/Users/erics/Documents/Projects/cleverly-tmle-beta-rm40a, branch agent/beta-rm40a from
origin/main 60048e47 (X15 merged). Own venv (.venv, Python 3.13).

## Steps

| step | status | note |
| --- | --- | --- |
| setup | done | worktree + venv |
| X15 bootstrap refusal review | done, lifted | refusal reason is generic (same remainder; PR #276 body says the estimated-g_A route "has the same gap and is RM40a scope"). No known-g-specific reason. Constant, call site, taxonomy clause removed; test replaced by an admission test |
| step 0: Appendix A read | done | PMC5793673 images M378-M398, M404-M410 fetched anonymously from the PMC CDN into `_rm40a_src/appA/`. (A1) outcome branch; M389 defines Q̄_{0n,r} without A = 1 ("abuse of notation"); M388's first equality needs the A = 1 tilt. Rate list M392-M398 matches theorem.md. Appendix B M424-M436 read: R̃_5n and R̃_6n print (Q̄_0 − Q̄_n). (A2) M404-M407 = bivariate mirror |
| Benkeser §3.2 / §6 | done | published one-wrong claims quoted -> recorded as a source defect |
| step 0c: Diaz & vdL eq. (21) read | done | `_f4_diaz2017.txt` (arXiv v1): A.1 eqs. (14)-(19) p. 26, (20)-(21) p. 27, the "(21) is O_P" sentence p. 28, Lemma 1 p. 29, Lemma 2 p. 30, Condition 3 p. 15, Theorem 2 p. 20 |
| fast tests 4.1, 4.2 | done, afd31525 | 33 + 12 tests |
| source mutations (backup protocol) | done | backup `_rm40a_backup_influence.py` sha c62f6bb4...; (a) sign flip: 13 failed; (b) denominator 1: 13 failed; restored hash-verified |
| probes under reviews/rm40/ | done, 4da8ce36 | pooled 1.1441 ± 0.0148 from the 3-decimal log (plan said ± 0.0153) |
| theory, docstrings, runtime text, refusal lift | done, f5788574 | |
| docs, notebooks, references, roadmap | done, 0c95386c | |
| prose | done | 8 paragraph findings fixed by splitting; ledger unchanged after --update |
| nox -s docs | done | build succeeded (-W); log RM40a-docs.log |
| ruff, mypy, eol | done | clean |
| targeted tests -n 2 | 2,607 passed (DR-TMLE/refusal/link set); evidence+documentation set running | |
| push, PR body | PR body written (RM40a-pr-body.md); push pending | |

## Status 2026-10-11 (orchestrator)

- Branch `agent/beta-rm40a` pushed at 0c95386c. It is behind main; merge origin/main first.
- Still owed: the targeted evidence and documentation tests at `-n 2`. Then open the PR from RM40a-pr-body.md (cloud: use the REST `gh api` route in HANDOFF section 4), run the Opus high implementation review, remediate and merge.

## Status 2026-10-12 (cloud session)

- Branch `claude/project-thread-b90xjy` = agent/beta-rm40a + origin/main (f1840ad). PR #278 opened from it.
- Opus high implementation review: RM40a-impl-review.md. 0 blocking, 9 should-fix, 19 nits. All fixed in `Fix review findings on the DR-TMLE claims` except N19 (optional replicate-count assertion). S7: the bootstrap lift is now a deviations row in the PR body.
- Main merged again after #279 and #280 (validation-grid conflicts). #280's seed-repair count ported while main was red.
- Targeted tests on the merged tree (-n 4): 6,021 passed, 291 skipped. CI 9/9 at bab9e69.
- MERGED #278 at 287a1fb5 (REST merge).
