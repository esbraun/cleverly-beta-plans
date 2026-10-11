# Beta roadmap merge map (2026-10-07)

Scope: beta rows only (TRACKER queue rows not yet merged), per the user's scope change. Rows
X13, X15 and X17 are frozen and were not touched. Read at origin/main `30fa501e`.

Outcome: **no PR.** No merge between two rows that exist on main is appropriate (section 3). One
plan-only merge is appropriate (section 1). The worktree
`C:/Users/erics/Documents/Projects/cleverly-tmle-beta-roadmap-merge` (branch
`agent/beta-roadmap-merge`, venv installed) is clean at `30fa501e` and was never pushed. It can be
removed.

## 1. Merges

| absorbed ID | surviving ID | kind | reason |
| --- | --- | --- | --- |
| X34 (IPTW indicator reductions: deterministic regimes and the missing-outcome natural course) | X21 (adaptive-propensity IPTW) | plan-only | (1) One code path: the same `AdaptiveIPTW` estimator and the same armwise mechanism tilt (`solve_armwise_bounded_mechanism`), with a different indicator column, `1{A = d(W)}` or `Delta`. (2) One validation story: two truth-calibrated cells added to X21's own registered study `adaptive-iptw` (no pinned comparator fits either reduction, so no second comparator is needed). (3) Eligibility: both reductions are an indicator reduction, a standard step; both rows are beta. (4) Size: the X21 study is about 16,000 fits; two cells at R = 800 add about 1,600 (about 10%), plus two exact-law witnesses with a nonzero tilt and two mutation controls. (5) Dependencies: X34 sat directly after X21 (14 then 14b), so nothing reorders |

Why the split no longer holds: the X21 plan (1.1) opened X34 because "neither reduction is cheap
here". The plan review (finding 7, decision Q1) then folded weights, clusters and strata into X21
as cheap, and it repurposed X34 only to keep X21 bounded. The two reductions reuse the S1 and S3
machinery that X21 already builds (indicator reduction, composite indicator on `Delta`), so the
marginal cost is two indicator routes and two cells, not a new estimator. The reason recorded was
cost, not a theory or comparator boundary.

### Plan files to combine, and queue position

| merge | plan files | what the combined plan needs | queue position |
| --- | --- | --- | --- |
| X34 into X21 | `X21-plan.md` only (X34 has no plan; TRACKER says "not started") | Drop refusal R2's deterministic-regime and natural-course text and the "X34" pointer (X21-plan 1.1, 2.6 R2, 2.x keyword table row for `interventions`/`regimes`). Add the two reductions to the scope table and to `natural-extension-verdicts.md` rows. Add per reduction: an exact-law witness with a nonzero tilt, a mutation control that drops that tilt, and one truth-calibrated positive cell in `adaptive-iptw` (laws: a deterministic `d(W)` on law P; MAR `Delta` on the composite laws). Re-run the budget estimate. Drop roadmap edit E2's "Add X34" bullet; the X21 PR deletes X21 only. Remove 14b from TRACKER | unchanged: X21 stays 14, after X33 |

Suggested acceptance text for the X21 contract (for the plan, not for main):

- for each indicator reduction, an exact-law witness with a nonzero tilt, and a truth-calibrated
  cell in the same registered study.

## 2. Candidates considered and rejected

| candidate | kind | criterion that fails | reason |
| --- | --- | --- | --- |
| X30 (C-TMLE0, type 3) into X16 (C-TMLE candidate sequences) | plan-only | 1, 2 in part, 4 | Same module (`ctmle.py`) and same comparator (`ctmle` 0.1.2, same R image), but a different construction: X30 adds a `2K`-column derivative submodel in `fluctuation/submodel.py`, a mechanism partner in `_nuisance.py`, OVB and variable-importance admissions, and the ordinary `TMLE` inference status, while X16 builds selector paths under `working_mechanism_plugin`. Two separate studies (`canonical-ctmle-sequences`, about 7,600 fits; `ctmle-derivative`, about 11 CPU-h) and two R witness fixtures. Merged, the PR would be one of the largest in the queue. The orchestrator split (X16 decision Q1, review finding 19) still holds: it gave each published type its own row so X16 stays reviewable |
| X33 (longitudinal fitting options d, e, i, j and `survival-node-bounds`) back into X22 | plan-only | 1, 2, 4 | X22 Part I changes the targeting loop of every engine (best iterate, stopping rule, step bound, per-arm outcome fit, patience, treatment covariates) and has no registered study. X33 changes longitudinal nuisance and ratio construction (ratio trim, Markov windows, node bounds, pooled hazards) against `lmtp` and `survtmle`, with a new 3,000-4,000-replicate study. The review (finding 11, split boundary) requires X33's pins and bounded fluctuation to be taken on the post-X22 main. The split reason (size, and a sequencing dependency on X22's stopping rules) still holds. Note: on main, X22's section still lists (d) and (e); the X22 PR moves them to X33 as planned |
| X32 (repeated-outcome curves) into X19 (incremental interventions over time) | plan-only | 1, 4, 5 | X32 changes the `LongitudinalData` outcome declaration and must be fitted or refused by `IPSI`, `LTMLE` and `SDR`, so it spans three estimators and depends on X4 as well as X19. Its study is truth-calibrated with no comparator, while X19 pairs with `npcausal` in two studies. X19 is already two registered studies. The X19 review (finding 12, 6.11) placed it in its own row for this reason, which still holds |
| X29 (OAT C-TMLE strata and missing outcomes) into X17 | plan-only | constraint | X17 is mid-implementation; the brief requires X29 to stay separate |
| X29 into X16 | plan-only | 1, 2 | X29 changes the OAT path and its `generated_design` status; X16 changes the selector paths. Different studies and status rules |
| X33 parts (i) and (j) into X14, and parts (d) and (e) into X4 | plan-only | not a merge | This would re-split X33 across two parents and break its single `survival-node-bounds` study and its dependency on X22's stopping rules. X14 is already a large row (two targeting constructions, two pinned archived comparators) |
| X22 part (g) (C-TMLE patience) into X16 | main | not a merge | Moving one option of a row is a re-split, not a merge. Part (g) has a fixture and no study, and it fits X22's single-PR option set |
| X4 (SDR) with X31 (vector nodes) | main | 1, 2 | Both pair with `lmtp` 1.5.4, but X4 adds a second longitudinal estimator, and X31 adds a joint-policy ratio in the data and regimen layers plus a point vector treatment in `CausalData`. Separate studies and witnesses |
| X4 (SDR) with X19 (IPSI) | main | 1, 2 | Different estimators (X19 is an `IPSI` sibling class following X4's pattern) and different comparators (`lmtp` against `npcausal`) |
| X14 (hazard and monotone survival) with X13 | main | constraint | X13 is frozen |
| X21 (IPTW) with X26 (plug-in OVB limits) | main | 1, 2 | Unrelated code paths (estimator against sensitivity bound) and comparators |
| X31 (vector nodes) with X12 follow-up (S2 redesign) | main | not a row | X12-s2 is a study re-run branch, not a roadmap row |

## 3. Rows on main

Beta rows on main and not yet merged: X13, X15, X17 (frozen), X16, X4, X14, X19, X22, X21, X31,
X26. No pair among the unfrozen eight shares one code path and one validation story (section 2),
so no main-row merge is appropriate and no roadmap edit was made.

## 4. Checks run

- Plans read: X16, X30, X19, X22 (both parts), X21, and the X21 and X22 reviews; the roadmap's
  Eligibility, grid, X16-X31 sections, and Red-cell owners.
- A trial X21 edit was made, then reverted at the coordinator's instruction (plan-only rows get no
  roadmap edit). While it was in place: `python -m tests.prose` and `--update` gave no new
  finding, and `pytest -n 2` on `test_documentation_links.py`, `test_red_cell_ledger.py` and
  `test_documentation_prose.py` passed (1,933 tests). No red-cell owner row was affected by any
  candidate.
