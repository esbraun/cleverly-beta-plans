# X99 handoff state

Kept current by the X99 row thread so a successor can resume from git alone. Updated 2026-11-30 20:1x UTC.

## Branches

- cleverly-tmle `claude/project-thread-dg0dco` @ 0956b2b2: estimator PRs 1-3 (BlipProjection core, pre-node targeting, survival/competing/repeated/eliminate=/horizons), each with an implementation review and a clean re-review (`impl-review-1*.md`, `-2*.md`, `-3*.md`). Draft PR bodies `pr-body-1.md` to `pr-body-3.md`. No cleverly-tmle PR is open yet: the project rule is that the PR opens once the study passes and is committed.
- cleverly-tmle `claude/x99-study-wt` (from 699cbf61, merged with 0956b2b2): study `blip-projection` and its ladder record `blip-projection-ladder` (declaration, laws, sizing, properties, drivers, sharded run, design and run tests, committed local pilots under `tests/studies/blip_projection_pilot/`). This branch merges into `claude/project-thread-dg0dco` before the PR.

## Decisions on record

- Eric 2026-11-30 15:28Z (decision card): learned cells use the study Super Learner at 5 outer folds. Eric 15:30Z: CatBoost allowed in studies with reduced iterations or early stopping; it is the booster member.
- P-is is a reporting cell; `G66.end_of_study`'s in-sample configuration reads experimental (in-sample CellMeans curve shrinks residuals; diagnosis in progress.md PR 4c).
- V-cf runs at n = 16,000 (node-3 sparsity; exact-EIF diagnosis in progress.md PR 4c addendum).

## In flight (as of this update)

- Study re-review 2 (`study-design-review-2.md`: fix first, 3 majors) being remediated on `claude/x99-study-wt`: N-sl nuisance-error columns for every node, arm and stage B (blocks the cloud pilot); the size rule across cells (Q-cf diagnostic at 16,000); plan rev 6.6 text; catboost moved to its own extra outside `dev`; D-* 2,000-draw local pilot.
- Then: the cloud runner brief `runner-brief-nsl-pilot.md` (5-fold cloud smoke, N-sl plain pilot 400 and extended pilot 2,000); ask the coordinator for Sonnet 5.5 medium runners.

## Next after the pilots

Read steps 3-4 of the pilot path (plan 5.4), local paired oracle-nuisance N-sl run, declare, sharded cloud run (plan 5.6), register, evidence page, `G66` rows, roadmap edit, docs review (`tests.docs_impact`), open the cleverly-tmle PRs, merge on green CI (merge commits).

## Open items routed elsewhere

- Main's cache-budget census failure (`learners/library.py`, from #935): reported to the coordinator for X94.
- Library perf: weighted HistGB binning in the default library (58% of a learned fit): reported to the coordinator as a candidate row.
- P-in-sample variance fix (in-sample CellMeans curve): roadmap follow-up candidate, not owned yet.
