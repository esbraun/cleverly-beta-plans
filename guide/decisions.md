# Standing decisions

Eric's decisions that still bind every thread, newest first. Each line gives the date, the
decision and, where it helps, the reason. Eric's project instructions (project settings) hold
the rules on models and effort, study runs, local runs, choices, pull requests, merging, testing,
dependencies, upkeep and progression. They win over this file, and this file does not repeat them.

A decision that applies to one row only lives in that row's plan, not here. When Eric changes a
decision, edit its line here and delete the old one in the same plans PR.

| date | decision |
| --- | --- |
| 2026-12-02 | X130's learner checks report a confident fail or nothing, for every outcome type: `passed` is False or None, never True, and no check prints that a nuisance pipeline is adequate. A check can show a problem; it cannot prove a nuisance valid (Eric, decision card "Show fails, never a pass" in thread "Continue X130 after part A"; supersedes the same day's "readings only for yes/no outcomes"). Docs quote the measured yes/no detection rates. |
| 2026-11-30 | Nuisance validation tools (X130 to X133) cover TMLE estimators only: `TMLE` and its presets, `CTMLE`, `DRTMLE`, `LTMLE`, `SDR`, `IPSI`, the continuous-time TMLEs, ATMLE and `MediationTMLE` (X5, once it merges). On a non-TMLE fit (`AdaptiveIPTW`, the SNMM, sequential g-computation, IPW) they refuse with `API_REDIRECTION` to a TMLE method, applying the 2026-11-14 line to these tools (Eric, decision card in thread "Plan and build nuisance validation tools"). The parametric g-formula takes only fixed nuisances, so the tools have nothing to read there. |
| 2026-11-30 | Nuisance estimators belong to the user: bring your own nuisance estimator, own its validation, and use the library's tools to validate it (Eric: "bring your own nuisanxe watimator, own the validation of your nuisance estimator, and provide the user tools needed for validation"; and X129 card 2: "only fundamental parts of estimators or estimators that dont accept arbitrary nuisances should be tracked"). So the library does not track nuisance estimators: no support row, study, label rule or failure list certifies, pins or singles out a nuisance learner class or its settings, the default library included, and a measured learner failure goes in docs or row limits as information. What stays tracked: theory conditions of the estimator (Donsker for every in-sample fit (B2), read from a declared marker; stacked parametric scores), the few-cluster regime gate, parts of an estimator itself (the binned density and its bins, the classifier ratio route, X94 C's joint path), estimators that take only fixed nuisances (parametric g-formula), and the validation tools (X130), which are validated like estimators. Docs and plans lead with the three principles: a page that describes learners says that the user picks and validates them, and points to the tools. Estimator studies validate the estimator, not a learner: a correctly specified arm, and, where the claim covers adaptive fits, an adaptive arm with a learner the row declares (`guide/studies.md`, "Nuisances in estimator studies"). Decided 2026-11-29 as Path B with B2. Detail in `guide/x129-assessment.md` and `plan.md`. |
| 2026-11-30 | X130's learned plasmode is withdrawn from Part A: a pilot read a misspecified pipeline as adequate on a binary-outcome law. Part A ships the other tools; the redesign is Part A3, which must pass a separating pilot before any study ([X130 plan](../rows/X130/plan.md), rev 27). |
| 2026-11-27 | A study runs where it reaches a registered result soonest, estimated from measured throughput, the Study queue's backlog and whether a launch needs Eric; the rule is in `guide/studies.md` ("Where a study runs") rather than the project instructions ("whatever is most efficient. it also can be dropped from the instructions and put elsewhere"). |
| 2026-11-27 | Lighter path for low-risk work (decision card in thread "Align PR workflow with plans repo"): docs-only rows with a `scope.md` skip the plan and plan review; runner threads and subagents read only their brief; review prompts drop checks the row's kind leaves nothing to check; the statistical-claim review runs only when a diff adds or changes a claim. Rules in `guide/process.md` and `guide/step-prompts.md`. |
| 2026-11-27 | Claude's pull requests are assigned to Eric but never sent to him for review; they merge on green CI by the merge rules in `guide/step-prompts.md` ("we dont need me to review Claude's PR's"). |
| 2026-11-26 | Every new tutorial joins one topic page under `docs/examples/topics/` and that topic's list in `docs/examples/index.md` (topic navigation, cleverly-tmle #864); `tests/unit/test_examples_navigation.py` enforces it. |
| 2026-11-25 | Example notebooks keep the main-path word limit (2,000 words; 2,600 for the four multi-analysis pages). A notebook over it is trimmed, and new checks and analyses go after its "Go deeper" heading (decision card in thread "Audit docs and add priority roadmap rows"). |
| 2026-11-23 | Releases run end to end on one local thread with no per-step approvals and no wait for a typed OK: Eric's standing permission covers the release PR merge, the tag push, the environment approvals and the GitHub release ("the end to end release permission should be a standing rule"). Release notes skip the examples. |
| 2026-11-14 | No new work extends a non-TMLE estimator (sequential g-computation, IPW, the parametric g-formula, the structural nested mean model) unless a TMLE row needs it as an auxiliary: "we dont need non tmle methods to add". X71, X72, X73, X74, F35 and F36 left the roadmap; their refusals redirect to `LTMLE`, `SDR` or `IPSI`. |
| 2026-11-13 | A change that only seeds randomness (or another change of that size, such as a solver ordering) does not trigger a study rerun or a check run; the committed run stays, with a README note that it predates the change, until a more substantial change moves the study (Fix-11: "we should wait for a more substantial change than seeding to rerun studies"). |
| 2026-11-12 | Pointwise Wald intervals for every unclustered binary-outcome mean and difference default to the range-logit scale (the default band's map), library-wide, not only in small strata (Fix-3 decision E1; `git show 6019021:rows/Fix-3/plan.md` 8.9). |
| 2026-11-11 | From the causaltune review (X97): adopt none of its selection scores (energy distance, CODEC, Frobenius, BITE, policy risk; ERUPT, Qini and the R-score are already covered by TMLE forms), and do not add cross-validated selection of CATE learners by a DR or EP risk: no published theorem covers it and benchmarks find it unreliable (`rows/X97/sources.md`, now archived: see `archive/INDEX.md`). |
| 2026-11-11 | Plans repo layout: sessions read `README.md`, then `TRACKER.md`. The priority order lives in `TRACKER.md`. Finished rows leave the tree and are listed in `archive/INDEX.md`. The layout is enforced by `tools/plans_check.py` in CI and by Claude Code hooks. |
| 2026-11-11 | Fixes first: after the work in flight finishes, the fix rows take threads and study compute before any feature row (`TRACKER.md`, Priority). |
| 2026-11-10 | Do not repeat a long run just to re-register a known-acceptable result. |
| 2026-11-09 | One thread per new tutorial. New tutorials follow "Which checks a page runs" in `docs/development/example-notebooks.md`. |
| 2026-11-08 | CI must stay under 1.5 hours, and its checks must stay meaningful. |
| 2026-11-07 | Deep-learning methods use PyTorch through the optional extra `cleverly[torch]`, imported lazily; no lightning, pycox or optuna. |
| 2026-11-07 | TMLE first. Non-TMLE estimators enter only as utilities or auxiliaries a TMLE method needs, and the plan names the role ([science](science.md)). |
| 2026-11-05 | HAL is out of scope for this repo. No basis-learner row; the `hapc` requirement is dropped. |
| 2026-11-05 | The roadmap gate "P1, R1 and R2 move forward only when they reduce a concrete implementation burden" is lifted. |
| 2026-11-05 | Eric does not want a local copy of the JCI PDF; do not ask again. |
| 2026-11-04 | No "alpha" or "beta" wording in README or docs; the 0.x version is enough. Releases are v0.2.N. |
| 2026-10-30 | Example titles read "<plain subject>: <method>", under their sidebar section. |
| 2026-10-23 | Be choosy about reruns of long studies. One red row in a family of about 20 gated rows has a designed chance of a few percent; diagnose cheaply first and rerun at most the affected cell, only for a code defect ([studies](studies.md)). |
| 2026-10-23 | Notebooks run their refit cells in the slow test tier. |
| 2026-10-23 | Open a pull request only when it is meant to merge. Reviews happen on branches. |
| 2026-10-15 | Every estimate carries a support label, supported or experimental, with no opt-in. The standard is `SupportRows` in `src/cleverly/_support_rows.py`. |
| 2026-10-14 | Python studies gate a merge; R comparator studies follow in later PRs and never block, and a missing comparator never blocks a method, study or release ([science](science.md#theory-and-comparators)). |
| 2026-10-12 | Changes reach `main` of either repo only through a pull request. |
| 2026-10-12 | Cleanup of finished scratch, caches and merged worktrees is allowed without asking. Check that a worktree is clean and its HEAD pushed first. |
| 2026-10-07 | Red cells: fix genuine defects and rerun under a fresh declaration; never game a test ([studies](studies.md)). |
| 2026-10-07 | Be generous with natural extensions built from standard steps, never with anything that needs a new fundamental proof ([science](science.md)). |
| standing | Plans never enter a cleverly-tmle commit or PR: that repo is public and the plans are private. |
| standing | A registry floor or threshold changes only when a review finds it wrong on its own terms, never to pass a draw ([studies](studies.md), red cells). |
| standing | Never send the user's email or other identifiers to an external service. |
| standing | Keep the tag `rm18-slopes-declaration`; it marks the RM18 slopes pre-registration. |
