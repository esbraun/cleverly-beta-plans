# X99 handoff state

Kept current by the X99 row thread so a successor can resume from git alone. Updated 2026-12-01 (after the declared run).

## Branches

- cleverly-tmle `claude/project-thread-dg0dco` @ 0956b2b2: estimator PRs 1-3 (BlipProjection core, pre-node targeting, survival/competing/repeated/eliminate=/horizons), each with an implementation review and a clean re-review (`impl-review-1*.md`, `-2*.md`, `-3*.md`). Draft PR bodies `pr-body-1.md` to `pr-body-3.md`. No cleverly-tmle PR is open yet: the project rule is that the PR opens once the study passes and is committed.
- cleverly-tmle `claude/x99-study-wt` (declared at 08459dcf; run brought in at 2eb5a552) (from 699cbf61, merged with 0956b2b2): study `blip-projection` and its ladder record `blip-projection-ladder` (declaration, laws, sizing, properties, drivers, sharded run, design and run tests, committed local pilots under `tests/studies/blip_projection_pilot/`). This branch merges into `claude/project-thread-dg0dco` before the PR.

## Decisions on record

- Eric 2026-11-30 15:28Z (decision card): learned cells use the study Super Learner at 5 outer folds. Eric 15:30Z: CatBoost allowed in studies with reduced iterations or early stopping; it is the booster member.
- P-is is a reporting cell; `G66.end_of_study`'s in-sample configuration reads experimental (in-sample CellMeans curve shrinks residuals; diagnosis in progress.md PR 4c).
- V-cf runs at n = 16,000 (node-3 sparsity; exact-EIF diagnosis in progress.md PR 4c addendum).

## In flight (as of this update)

- Declared run done at 08459dcf: main `claude/x99-declared-main` @ c620cfac, ladder `claude/x99-declared-ladder` @ 2a678f0f, shard branches `claude/x99-main-shard-{1,2,3}` and `claude/x99-ladder-checkpoint` kept until the registration PR merges. 0 failed fits; every gate passes (75/75 gated property cells, 5/5 primary rows; the ladder reports). Gate readings and cloud rates against budget: `progress.md`, 2026-11-30 PR 4d, step 9.
- Registration on `claude/x99-study-wt` (see progress.md step 10 for the commits): registry, descriptions, support rows `G66.*` with support cases, the evidence pages `method-evidence/blip-projection.md` and `blip-projection-ladder.md`, the grid, matrix and index rows, the technical page's status, evidence.md, the roadmap edit (X99 to delivered; X82 part L already present).
- Tests at c68c67e1: full `test_method_evidence`, support rows, provenance, links, prose, comparator-pending, both audits, red-cell ledger, design and run modules pass; `sphinx-build -W` clean.
- Still on synthetic rows: the property differential (`SYNTHETIC_MODULES`/`UNCOMMITTED_MODULES`); a `--bindings` search and a `clause-bindings.csv` splice move it to the committed rows (CI `property-differential` job).
- The record names became "Longitudinal blip projection" and "Longitudinal blip projection: the learned cell's size ladder" (grid rule: a method cell of at least 20 characters), and the ladder got its own page (the title rule reads a page's first heading). The manifests keep the run-time names.
- Eric 2026-11-30 22:39Z paused all work except the release and studies, so the cleverly-tmle PRs wait.

## PR stage (2026-12-02, thread "Ship history-dependent effects (X99)")

- One combined PR: cleverly-tmle #974 from `claude/project-thread-q15ffy` (the study branch, which already held the estimator, merged with main f87df5c7).
- Merge renumbering: main took X82 part L (mediation) and natural-extension parts (aw)-(ay), so the blip refutation item is X82 part M and its verdict part (az).
- Review of the registration and the merge (Opus medium): 1 major (X130's `learners` read the blip family as available and crashed; now refused as X130 part D with a test), 2 minors and 2 nits on user-guide numbers and a docstring; narrow re-review found one doc minor, fixed. Also fixed: the stale record-test assertion (G66 now exists) and the capability-map row.
- Property differential: `--bindings` found 8 witnesses for the committed `blip-projection` rows (ladder: none), spliced into `clause-bindings.csv`; the synthetic module stays, as for mediation.
- Next: CI green, admin-merge, tell the coordinator, then close the row (`tools/plans.py close-row`) and delete the runner/shard branches named above.

## Open items routed elsewhere

- Main's cache-budget census failure (`learners/library.py`, from #935): reported to the coordinator for X94.
- Library perf: weighted HistGB binning in the default library (58% of a learned fit): reported to the coordinator as a candidate row.
- P-in-sample variance fix (in-sample CellMeans curve): roadmap follow-up candidate, not owned yet.
- Proposed guide line (not yet routed): `guide/decisions.md` could say a property cell may declare its own n and the record n is the primary's.
