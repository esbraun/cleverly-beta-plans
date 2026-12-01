# X99 handoff state

Kept current by the X99 row thread so a successor can resume from git alone. Updated 2026-12-01 01:30 UTC.

## Branches

- cleverly-tmle `claude/project-thread-dg0dco` @ 0956b2b2: estimator PRs 1-3 (BlipProjection core, pre-node targeting, survival/competing/repeated/eliminate=/horizons), each with an implementation review and a clean re-review (`impl-review-1*.md`, `-2*.md`, `-3*.md`). Draft PR bodies `pr-body-1.md` to `pr-body-3.md`. No cleverly-tmle PR is open yet: the project rule is that the PR opens once the study passes and is committed.
- cleverly-tmle `claude/x99-study-wt` @ 08459dcf (from 699cbf61, merged with 0956b2b2): study `blip-projection` and its ladder record `blip-projection-ladder` (declaration, laws, sizing, properties, drivers, sharded run, design and run tests, committed local pilots under `tests/studies/blip_projection_pilot/`). This branch merges into `claude/project-thread-dg0dco` before the PR.

## Decisions on record

- Eric 2026-11-30 15:28Z (decision card): learned cells use the study Super Learner at 5 outer folds. Eric 15:30Z: CatBoost allowed in studies with reduced iterations or early stopping; it is the booster member.
- P-is is a reporting cell; `G66.end_of_study`'s in-sample configuration reads experimental (in-sample CellMeans curve shrinks residuals; diagnosis in progress.md PR 4c).
- V-cf runs at n = 16,000 (node-3 sparsity; exact-EIF diagnosis in progress.md PR 4c addendum).

## In flight (as of this update)

- N-sl cloud pilots done (three runners, 2,400 fits, 0 failed, 48-66 s a fit). Plan 5.4 steps 3-4 pass over all 37 gated rows (no leg confirmed; c-hat 0.505, lower bound 0.485 against the 0.6387 stop); the oracle-nuisance N-sl run (plan 5.5) reads as N-sl does. Readings under `tests/studies/blip_projection_pilot/declaration-reading/` and `nsl-cloud/`.
- `blip-projection` declared at cleverly-tmle 08459dcf (status "declared 2026-12-01, not run").
- Declared run: `runner-brief-declared-run.md`, four Sonnet 5.5 medium cloud runners (A1-A3 main shards, B the ladder), about 124 CPU-h. Requested from the coordinator 2026-12-01.
- Eric 2026-11-30 22:39Z paused all work except the release and studies, so the cleverly-tmle PRs wait.
- Not yet run on the study branch: `nox -s docs` (four edited docs pages).

## Next after the declared run

Read every gate (reds against `RED_READING`), register, evidence page, `G66` rows, roadmap edit, merge `claude/x99-study-wt` into `claude/project-thread-dg0dco`, docs review (`tests.docs_impact`), open the cleverly-tmle PRs, merge on green CI (merge commits). The last four wait until Eric lifts the pause.

## Open items routed elsewhere

- Main's cache-budget census failure (`learners/library.py`, from #935): reported to the coordinator for X94.
- Library perf: weighted HistGB binning in the default library (58% of a learned fit): reported to the coordinator as a candidate row.
- P-in-sample variance fix (in-sample CellMeans curve): roadmap follow-up candidate, not owned yet.
- Proposed guide line (not yet routed): `guide/decisions.md` could say a property cell may declare its own n and the record n is the primary's.
