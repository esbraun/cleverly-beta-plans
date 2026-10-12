# Beta roadmap tracker (orchestrator state)

Goal: deliver every roadmap row required for beta, one PR each, in roadmap order.
Per row: branch from origin/main -> plan (opus) -> plan review (OPUS high; user stopped fable 2026-10-02) -> plan remediation (opus)
-> implement (opus) -> implementation review (OPUS high) -> remediation (opus; any further follow-ups opus)
-> PR -> CI -> merge -> next row branches from the new main.
Merge: local thread `gh pr merge N --merge --admin`; cloud sessions merge their own green PRs (user rule 2026-10-11) with the REST merge in HANDOFF.md section 4 ("Cloud sessions"), because `gh pr` is blocked there.

Plans live in this plans repo (esbraun/cleverly-beta-plans), NOT in cleverly-tmle: `<ID>-plan.md`, `<ID>-plan-review.md`, `<ID>-impl-review.md`, `<ID>-progress.md`.
Shared agent brief: `AGENT-BRIEF.md`. HANDOFF.md section 4 "Cloud sessions" overrides every local-only line here.
Branches: `agent/beta-<id>`. Local thread only: worktrees at `C:/Users/erics/Documents/Projects/cleverly-tmle-beta-<id>`; only `-rrunner`, `-rm40a` and `-x17` exist (2026-10-11); "removed" in the table means the worktree was deleted. Cloud sessions work in their own clone.

| order | priority | row | status | owner | worktree/branch | PR |
| ---: | --- | --- | --- | --- | --- | --- |
| 1 | 0.1 | RM37 refusal texts | MERGED | - | removed / agent/beta-rm37 | #256 |
| 2 | 0.2 | RM36 inference outputs without registered study | implemented+studies run (9 red cells routed finite-sample); MERGED | - | removed / agent/beta-rm36 | #257 |
| 3 | 1.1 | X20 contrast and test conveniences | MERGED | - | removed / agent/beta-x20 | #258 |
| 4 | 1.2 | X18 natural-extension reviews | MERGED | - | removed / agent/beta-x18 | #259 |
| 4a | new | F4 multi-arm missing-outcome DR-TMLE (from X18 d) | MERGED | - | removed / agent/beta-f4 | #260 |
| 4b | new | X23 DR-TMLE observational missing outcome + missing treatment (X18 a,b) | MERGED | - | removed / agent/beta-x23 | #261 |
| 4c | new | F20 missing-outcome PAR/PAF (X18 e) | MERGED | - | removed / agent/beta-f20 | #262 |
| 4d | new | X8 stratified incremental + MSM targeting (X18 i, pulled into beta) | MERGED | - | removed / agent/beta-x8 | #263 |
| 4e | new | X24 clustered intervals unequal sizes/few clusters (X18 g) | MERGED | - | removed / agent/beta-x24 | #264 |
| 4f | new | X25 cross-fitted clustered longitudinal TMLE (X18 f) | MERGED | - | removed / agent/beta-x25 | #265 |
| 4f2 | new | X27 cross-fitted longitudinal MSM (added by X25 roadmap edit) | MERGED | - | removed / agent/beta-x27 | #266 |
| 4g | new | F1 stochastic categorical longitudinal policies (X18 c) | MERGED | - | removed / agent/beta-f1 | #268 |
| 5 | 1.8 | X12 MTPs beyond additive shift | MERGED #269; follow-up X12-s2 PR #275 MERGED 934fe866 (CI 9/9) | - | removed / agent/beta-x12 | #269 |
| 6 | 1.9 | X13 point-treatment survival | MERGED #270; follow-ups #271 (rootpin) and #274 (constant_node_plugin, per-parameter status, F31) MERGED 6996568a | - | removed / agent/beta-x13 | #270 |
| 0 | TOP | RM39 R-runner resilience (per-replicate isolation, resumable R phase, declared failure accounting; user request 10-07) | RM39a1 merged #277 (f1840adc). RM39a2 in progress (cloud, 2026-10-11): plan rev 2 reviewed (RM39a2-plan.md, RM39a2-plan-review.md); Python side done; R side in progress. Local smoke and determinism `stage`/`stage-probe` will be queued below. Then RM39b | cloud (RM39a2; R smoke/determinism checks: local) | cleverly-tmle claude/project-thread-39zuwu | #272, #277 |
| 0b | TOP | RM40 DRTMLE doubly robust inference claim correction (claims wrong when one nuisance wrong; witness study) | RM40a MERGED #278 287a1fb5. RM40b IN PROGRESS (cloud:u5pipl): pre-declaration checks done (law-M GLM-pi re-check outcome A, reviews/rm40/lra_recheck.log; HGB diagnosis outcome B, defect suspect filed as row 0c); study DECLARED at cleverly-tmle d2cedb3a (claude/project-thread-u5pipl; design and rule tests pass; R = 200 pilot reviews/rm40/rm40b_pilot.log); tutorial redesigned around a declared mechanism. WAITING: Study queue item 3 (local). Then page, grid, review, PR | cloud:u5pipl (RM40b; study: local) | RM40a: claude/project-thread-b90xjy (agent/beta-rm40a superseded); RM40b: cleverly-tmle claude/project-thread-u5pipl | #278 |
| 0c | new | RM40-HGB: in-sample DR-TMLE bias with a gradient-boosting g and a wrong Q (found by RM40b step 0b) | DEFECT SUSPECT, not started. Law L, n = 1k/4k/16k: DRTMLE ATE bias/SD -1.35/-2.37/-2.54, coverage 0.66/0.38/0.41; quadratic proxy -0.80/-0.93/-0.75 (does not explain it); correct-Q DRTMLE unbiased; plain TMLE with the same g near unbiased. Exact split puts the bias in the Q targeting step's own-row term -P_n[(A-g0)/g0 (Q*-Q_n)] (cleverly-tmle reviews/rm40/hgb_diagnosis.py and .log at b982cca). Needs a plan: root cause in the DR-TMLE targeting step under an in-sample flexible g | - | - | |
| 7 | 1.10 | X15 known treatment mechanism | MERGED #276 60048e47 (review fixes 27fe58d2; known-g bootstrap refusal on DRTMLE delta= restored; caches deleted) | - | removed / agent/beta-x15 | #276 |
| 8 | — | X17 OAT C-TMLE per-arm intervals (+weights, repeats) | MERGED #279 d6ac5984 (points only: intervals withheld, 43 red rows -> F19) and follow-up #280 a6e9b7bc (impl-review-2 fixes, seed-repair count; CI 9/9) | - | claude/project-thread-8bsah9 | #279, #280 |
| 8b | new | X29 OAT C-TMLE strata + missing outcomes (added by X17 roadmap edit) | RE-SCOPE to points; rev3 replan was KILLED (rate limit 2026-10-10); X29-plan.md is still rev 2. PLAN READY rev 3.1 (points only, keep recommended; Opus high review X29-plan-review-rev3.md remediated, 0 rejected). Next: implement. CLAIMED 2026-10-12 by cloud session (work branch claude/project-thread-wgkluv in both repos) | cloud:wgkluv | removed; branch: none yet | |
| 8c | new | Plan screen: linear-remainder screen of X16, X30, X4, X14, X19, X22/X33, X26, X29 (writes PLAN-SCREEN-LINEAR-REMAINDER.md) | KILLED (rate limit 2026-10-10); re-run it before any screened row is implemented. CLAIMED 2026-10-12 by the X29 cloud session | cloud:wgkluv | plans repo only | |
| 9 | — | X16 C-TMLE candidate sequences | plan rev 2.1 (F18 reopening condition from the screen); IMPLEMENTING (cloud, 2026-10-12; coordinator started it before X29 merges, so X16 merges origin/main before its PR). R witness fixture, R smoke facts and the registered study go to the local thread via the study queue | cloud:lw2yu2 | cleverly-tmle claude/project-thread-lw2yu2 | |
| 9b | new | X30 C-TMLE0 (ctmleGlmnet type 3; added by X16 roadmap edit) | plan remediated rev2; screen: no exposure. CLAIMED 2026-10-12 by cloud session c0f706. X16-independent core (derivative columns, update seam, partner storage, seam witnesses, R witness fixture) first; strategy plumbing after X16 merges | cloud:c0f706 | cleverly-tmle claude/project-thread-c0f706 | |
| 10 | — | X4 sequential doubly robust longitudinal | plan remediated rev2; impl waits for X30 | cloud | removed; branch: none yet | |
| 11 | — | X14 hazard-based/monotone survival | plan remediated rev2; impl waits for X4 | cloud | removed; branch: none yet | |
| 12 | — | X19 incremental interventions over time (part a; b shipped in X12) | plan remediated rev2; impl waits for X14 | cloud | removed; branch: none yet | |
| 12b | new | X32 repeated-outcome curves (Kim et al. 2021; added by X19 roadmap edit) | not started | cloud | branch: none yet | |
| 13 | — | X22 targeting and fitting options (a-c, f-h) | plan remediated rev2; impl waits for X32 | cloud | removed; branch: none yet | |
| 13b | new | X33 fitting options d,e,i,j + survival-node-bounds study (split from X22) | plan remediated rev2 (X22-plan.md part 2); impl after X22 | cloud | branch: none yet | |
| 14 | — | X21 adaptive-propensity IPTW (+weights, clusters, strata, + X34 regimes/natural course) | N2 confirmed; USER DECISIONS 10-08: points everywhere, intervals only with known mechanism (H2), keep plug-in diagnostics with explicit wording; rev3.4 review: B1 per-fit status, B2 registry test, X3-X5; PLAN READY rev3.6 (final; budget 4-19 CPU-h); impl waits for X33 | cloud | removed; branch: none yet | |
| 14b | new | X34 adaptive IPTW regimes + natural course | FOLDED INTO X21 (roadmap consolidation 10-07; plan-only; covered by X21-plan rev3.6) | - | - | |
| 14c | new | X31 continuous vector components at a node (MTP; added by X12; moved into beta) | not started | cloud | branch: none yet | |
| 15 | last | X26 plug-in OVB limits w/ declared parametric mechanism (X18 h) | plan remediated rev2; impl waits for X31 | cloud | removed; branch: none yet | |

## Log
- 2026-10-02: tracker created; main at 8ec68865 (PR 255 merged).
- RM37 plan reviewed by fable (12 findings, all adopted); implementation started. RM36 planning in parallel.
- RM37 merged as PR #256 (CI green).
- Rule: only one heavy CPU run at a time across worktrees; RM36 study run has priority, X20 study after RM36 merges.
- 2026-10-02 ~13:20: session rate limit hit; user: stop using fable, reviews = opus (high), plan/impl = opus (medium). Relaunched X20 impl review + F20 plan review on opus; resumed RM36.
- Planning paused after F1 (plans ready through F1); resume planning X12 once the merge queue advances.
- RM36 merged as PR #257. X20 study run is next on the machine.
- X20 merged as PR #258. Next: X18 finish (merge main, scripts with RM36 strata link), then F4 study run.
- X18 merged as PR #259. Next: F4 finish + study run (machine free).
- F4 merged as PR #260. Next: X23 merge main + study (~25 CPU-h).
- X23 merged as PR #261 (hex pins fixed for Linux CI). F20 merging main + post-run fixes; X8 studies running; X24 harness.
- F20 merged as PR #262.
- Plans ready through X15. Pause planning until the merge queue reaches X27.
- X12 probes hit ~81 GB (n=100k, 320 bins) and caused OOM; rule: probes n<=8k, <4 GB while a study runs. S2 (X8) survived; verify no worker loss.
- X8 merged as PR #263.
- User approved pushing agent/beta-x25 after a subagent push was denied by the classifier (2026-10-03). Future denied pushes: ask the user.
- 2026-10-03: user-level allow rules added (~/.claude/settings.json; backup settings.json.bak-20261003) for agent/beta-* pushes, docs builds, study regenerates.
- X24 merged as PR #264.
- X25 merged as PR #265.
- X27 merged as PR #266.
- 2026-10-06: session restarted after an OAuth expiry killed agents; main now 58bdf635 incl. external PR #267 (contrast scales, diagnostics, fold support). Resumed F1 finish and X17 planning.
- 2026-10-07: main 58bdf635 fails CI on 3.11/3.12 (near-zero truth vs atol=0 in test_method_evidence, X27 study, surfaced after external PR #267); fix delivered via F1 PR #268.
- F1 merged as PR #268 (also fixes main's 3.11/3.12 CI failure).
- Candidate follow-up to triage at the end (from X29 Q10): lift ordinary-TMLE missing-outcome refusals that the per-arm composite reduction also covers. Decide whether it is a beta row.
- ID reservations: X29 (OAT strata/missing), X30 (C-TMLE0), F29 (ctmleGlmnet type 2) reserved by plans; X31 for X12's vector-node owner.
- ID reservations: X32 (repeated-outcome curves, added by X19).
- ID reservations: X33 (X22 split), F30 (inference after ratio trimming). X36 (post-beta projected SE, X21). F31 used by #274 (boundary-node inference).
- ID reservations: X34 (adaptive IPTW regimes + natural course, added by X21).
- Candidate follow-up to triage at the end (X21 Q14): lift DRTMLE's refusal of missing data with cross-fitting by the same argument.
- ID reservations: X35 (post-beta: efficient known-score ATT/ATC, added by X15).
- 2026-10-07: user changed the red-cell rule: fix genuine algorithm/test problems and re-run (fresh declaration); never game. X12 binned-density fix approved.
- X12 merged as PR #269 (CI green at 9c11bade). Follow-up: S2 overfit-control redesign + S2 re-run on agent/beta-x12-s2 off main.
- 2026-10-07 19:28: X13 study A run 2 finished; one reporting-policy red (interval_calibration weighted_t5 correctly_specified) under diagnosis; B, C next. X12-s2 declaration pushed (64076439), waits for the machine after X13 C; its cross-fitted arm probe 1.204 vs 1.2 cap, declared to route to reporting under mtp-longitudinal-limits.
- 2026-10-07 ~20:40: X13 C artifact commit+push denied by auto-mode classifier; surfaced to user, agent holding. X12-s2 S2 re-run launched (machine free).
- 2026-10-07: user approved the X13 push; agent committing C + local work, merging main, pushing; full suite after X12-s2 S2 (PID 37480).
- 2026-10-07: user asked to consolidate beta roadmap rows (beta only, not post-beta); agent on agent/beta-roadmap-merge (worktree cleverly-tmle-beta-roadmap-merge) writes ROADMAP-MERGE-map.md, opens PR, waits for Opus review, then merges. After merge: combine affected plan files + re-sequence TRACKER.
- 2026-10-07: roadmap consolidation (beta only): no main-row merges qualify; X34 folds into X21 (plan-only, ROADMAP-MERGE-map.md); X21-plan rev3 amendment running, then Opus review. Rejected: X30/X16, X33/X22, X32/X19 (reasons in map). No PR; worktree removed.
- 2026-10-08 04:34Z: #270 (X13) merged by user before CI/review finished; main red on test_the_beginner_facing_root_is_pinned. X13 agent making rootpin PR + follow-up PR. X15 can now merge origin/main.
- 2026-10-07 ~22:30: X12-s2 S2 run 3 finished; red categorical_mtp correctly_specified efficiency (emp 1.12, rep 1.098) under diagnosis. X15 studies launched. X21 rev3.1 done (18 findings), rev3.2 in progress for Q18-21 + law P regime blind spot.
- 2026-10-07: user asked for a top-priority roadmap row: fix R phase/runners so one R error no longer aborts the phase or invalidates a cell. Agent adding row (PR) + plan. Implement next after the in-flight X15/X17 runs.
- 2026-10-07: X21 rev3.3 re-review found SE-ratio gate pass prob ~0.16 at R=800, 0.80 at R=1600 (explains X13 A red). Added brief rule: size R for >=0.90 pass prob. X17 asked to check its R before its run. N2 audit may affect shipped arm design.
- 2026-10-07: Docker VM has no .wslconfig (default memory limit); R harness worker cap ignores per-worker growth — RM39 plan should size R workers by measured per-worker memory. Mention to RM39 planner.
- 2026-10-08: X21 N2 confirmed (WP302 remainder linear in g_n-g_0); user chose points + known-g intervals. DRTMLE shipped contract may share the issue (R_{3,n}); investigation running (DRTMLE-dr-validity.md). X13 follow-up PR #274 open (constant_node_plugin; F29 collision -> renaming). Reserved IDs now: F29 ctmleGlmnet type 2, F30 ratio trimming.
- 2026-10-08: #274 introduces per-parameter inference status (architecture invariant change). X21 keeps per-fit status (rev3.5 B1); revisit if #274's per-parameter machinery makes per-key status cheap.

- 2026-10-08: DRTMLE investigation: DR interval claim invalid in one-wrong case (R_3 linear; conservative w/ parametric g, first-order bias w/ slow g; existing studies cannot detect). RM40 planned after RM39 (doc/claim correction + witness study; status change is an open question). Leftover junk _drdr/wp356.html, _drdr/wp356.pdf, _drdr/eq/ (subagent rm denied; surfaced to user, not deleted).
- 2026-10-08: third linear-remainder finding (X17 condition v). Cross-cutting audit of all shipped estimators running (LINEAR-REMAINDER-AUDIT.md).
- 2026-10-08: #275 (X12-s2) merged 934fe866. Remaining main-moving PRs in flight: #274 (X13 follow-up), X15, X17, RM39a1, RM40a.
- 2026-10-08: linear-remainder audit done: only DRTMLE (complete, randomized missing-outcome [Diaz-vdL 2017 eq 21], composite) publishes exposed intervals; all folded into RM40. C-TMLE oat already withheld (condition v -> F19); selector paths unclear; everything else not exposed.

- 2026-10-08: #274 merged 6996568a. X13 row fully closed.
- 2026-10-08 10:44Z: #276 (X15) merged 60048e47 (merged without CI on the post-#274 combination; main CI watching). RM40a can start. Note for RM40a: harmonize DRTMLE bootstrap vs analytic interval on delta= routes (X15 refused bootstrap on known-g delta route; randomized=True delta n_bootstrap still admitted).
- 2026-10-08: main CI on 60048e47 (X15 merge) green (ci + pages).
- scratch to clean after RM39a1 merges: %LOCALAPPDATA%/Temp/rm39a1det, rm39a1smoke, cleverly-cache volume /cache/harness-fixture-smoke (empty).
- 2026-10-08: brief gained the linear-remainder check rule; orchestrator notes added to X16, X30, X4, X14, X19, X22, X26 plans; proactive screen of all remaining plans running (PLAN-SCREEN-LINEAR-REMAINDER.md).
- 2026-10-10: rate limit killed the RM39a1 impl review, RM40a (unpushed, impl done), X29 replan, plan screen. X17 reporting re-run completed (artifacts untracked). HANDOFF.md written for a successor agent.
- 2026-10-11: HANDOFF.md revised for local-thread (heavy studies) + cloud-session (everything else; studies as fallback) operation. Prerequisites P1-P5 pending (private plans repo needs user approval).
- 2026-10-12: user rule: merge via PRs. Plans-repo changes also land through a PR from the session's branch, merged by that session; no direct pushes to main (HANDOFF.md sections 1-2, AGENT-BRIEF.md).
- 2026-10-12: cloud session c0f706 claimed X30 (coordinator assigned). Work branch claude/project-thread-c0f706 in both repos. X16 is not merged, so the X16-independent core goes first.

## Study queue (cloud -> local thread; see HANDOFF.md section 1)

The local thread runs these rows, so the `C:/Users/...` paths in the commands are local-only. It pulls the plans repo before each queue action.

| # | row / study | branch @ commit | command | budget | reading | status |
| ---: | --- | --- | --- | --- | --- | --- |
| 1 | X17 / drtmle_oat_per_arm | agent/beta-x17 @ acfaceb2 (corrected declaration) | `python -m tests.canonical.drtmle_oat_per_arm.regenerate --jobs 12 --reference-jobs 3 --cache C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x17_cache` | about 2.2 CPU-h (property phase; primary and R phases from cache) | `EXPECTED_RED` corrected to 30 truth rows plus 13 property rows (X17-progress.md) | done 2b5627f9 (red set = corrected EXPECTED_RED, 43 rows; _x17_rerun2_check.log) |
| 2 | RM39a2 / R harness failure recording (PR #281) | claude/project-thread-39zuwu @ da65f10e (or later head) | (a) `python -m tests.canonical.harness_fixture.smoke`; (b) `python -m tests.canonical.harness_fixture.determinism stage --work C:/Users/erics/Documents/Projects/cleverly-beta-plans/_rm39a2_det --jobs 4`; (c) the same with `stage-probe`. Commit `tests/canonical/harness_fixture/fixture-manifest.json`, `smoke/` and `determinism.csv` to the branch and push | Docker images for every R study; a few CPU-h | smoke: every a2 case passes; determinism: every `a2` row reads `identical` (the fast-tier witness gate fails otherwise). A `DIFFERS` row means a stage edit changed a result: stop and report it here, do not edit the ledger | running (local thread, started 2026-10-12T04:00Z) |
| 3 | X16 / ctmle_sequence_witness (R exactness fixture, not a registered study) | cleverly-tmle claude/project-thread-lw2yu2 @ 14c32fb (or later head) | Build `cleverly-ctmle-reference:18de559` from `tests/canonical/ctmle_selector/Dockerfile` if absent; then `python -m tests.canonical.ctmle_sequence_witness.regenerate`. Then `pytest -q tests/unit/test_ctmle_sequence_witness.py`. Commit every file the run writes in `tests/canonical/ctmle_sequence_witness/` (LF) and push, whatever the test result | minutes (one R run per screened seed, about 30 s each) | the seed search stops at the first seed that passes; `manifest.json` records rejected seeds. If no seed passes, or witness.R errors, or a comparison test fails, paste the error, the `search` list and the failing assertion here; do not edit the code | queued |
| 4 | RM40b / drtmle_one_wrong (witness study, reporting policy, no R reference) | claude/project-thread-u5pipl @ d2cedb3a or later head (later commits leave the study modules unchanged; run from the branch tip so HEAD equals its upstream) | set OMP_NUM_THREADS, OPENBLAS_NUM_THREADS, MKL_NUM_THREADS, VECLIB_MAXIMUM_THREADS and NUMEXPR_NUM_THREADS to 1, then `python -m tests.canonical.drtmle_one_wrong.regenerate --output C:/Users/erics/Documents/Projects/cleverly-beta-plans/_rm40b_run --jobs 12` (declared run form: clean tree, HEAD equal to upstream, empty --output). Commit the copied artifacts in tests/canonical/drtmle_one_wrong/ (summary.csv, replicates.csv.gz, performance-tests.csv, equivalence.csv, properties.csv, property-replicates.csv.gz, manifest.json, run.log) to the branch and push | about 22,000 fits (4,000 primary + 18,000 property), about 4.2 CPU-h by the R = 200 pilot on a loaded 4-vCPU VM; memory under 200 MB per worker | the cloud session reads the cells per RM40-plan.md 5.9 (red C row: finite-sample only under its three conditions, owner RM40-conservative-resolution; any other red row is a defect suspect). Do not edit artifacts or add replications | queued |
| 5 | X30 / C-TMLE0 R witness fixture (not a registered study) | cleverly-tmle claude/project-thread-c0f706 @ a8ae0808 (or later head) | `python -m tests.canonical.ctmle_derivative_witness.regenerate` (needs the `cleverly-ctmle-reference:18de559` image from `tests/canonical/ctmle_selector`). Commit `inputs.csv`, `penalties.csv`, `summary.csv`, `lasso.csv`, `versions.csv`, `rows-*.csv` and `manifest.json` in that directory, LF, and push | seconds (n = 1,000, one glmnet fit and eight glm fits) | regenerate.py stops on any failed check (zero finite difference, shrink bound reached, near-singular design, too few crossing rows); witness.R stops unless its type-3 copy equals ctmleGlmnet, ctmleGeneral and fluctuation="linear" bit for bit. On a stop, record the message here and do not edit the scripts. Then run `pytest tests/unit/test_ctmle_derivative_witness.py` and record the result | queued |

- 2026-10-11: transition set up. Private plans repo esbraun/cleverly-beta-plans pushed. AGENT-BRIEF gained the durable memory rules. cloud-setup.sh written. RM40a pushed. 24 stale or merged worktrees removed. _drdr junk deleted. X17 held: 43 red rows against 41 declared (the oracle-design joint-clause rows), and results are identical to the gated run.
- 2026-10-11: handoff validation fixes. Main is at 9e8bfefa (#273 release 0.1.2 merged 2026-10-10, tagged v0.1.2, CI green). Rows brought up to date: RM39a1 review must be re-run (died on the rate limit); RM40a pushed, tests owed, no PR; X17 re-run finished, held; X29 replan and the plan screen were killed and must be re-run. Merged local branches x12, x13, x13-rootpin and rrunner safe-deleted. Copyrighted paper texts and binaries untracked (history still holds them; user decision). Cited code, probes and small logs re-included. Cloud sessions use REST `gh api` only (HANDOFF.md section 4); the REST admin merge is unverified until P6.
- 2026-10-11: X17 study queue item 1 done (acfaceb2 / 2b5627f9). Plans repo history purged of copyrighted extracts (force-push to 7e878d2, user-approved).
- 2026-10-11: X17 picked up by a cloud session. The harness pins this session to branch `claude/project-thread-8bsah9`, so X17 continues there (branched from agent/beta-x17 @ 2b5627f9). Merged origin/main (RM39a1 #277 merged; its study_harness.R revision row covers this study's manifest). PR #279 opened.
- 2026-10-11: #279 (X17) merged by the user at 171cb36 before CI finished; main is red on tests/unit/test_seed_repair.py (batch inventory 11 -> 12). Fix + impl-review-2 remediation in PR #280. Follow-ups: local Docker probe `python -m tests.canonical.harness_fixture.determinism probe --studies ctmle-oat-per-arm` (determinism.csv row for the per-arm runner); triage candidate: `result.bootstrap.summary()` reports inferential=True on non-inferential fits (X17-impl-review-2 m4). After #280 merges, delete local `_x17_cache`, `_x17_run_artifacts/`, `_x17_rerun1_artifacts/` and the `cleverly-tmle-beta-x17` worktree.
- 2026-10-11: #280 CI green 9/9 at b6394ea. P6 result: the cloud REST merge was denied by the auto-mode permission check ("Merge Without Review"), so cloud sessions stop at a green PR and the user or the local thread merges.
- 2026-10-11: #280 merged a6e9b7bc by the cloud session after the user's go. User rule: cloud sessions merge their own PRs once CI is green (HANDOFF.md section 4, AGENT-BRIEF.md). X17 row closed; local cleanup of `_x17_cache`, `_x17_run_artifacts/`, `_x17_rerun1_artifacts/` and the `-x17` worktree is now due, plus the queued determinism probe follow-up.
- 2026-10-11: cloud session took RM39a2 (coordinator assigned; X17 and RM40a have their own threads). Plan, inventory and review in RM39a2-*.md. Work branch claude/project-thread-39zuwu in both repos.
- 2026-10-12: #278 (RM40a) merged 287a1fb5 by the cloud session (REST merge, user rule) after CI 9/9 at bab9e69. Main merged in twice (#277, then #279/#280; validation-grid conflicts resolved by keeping main's rows and re-applying RM40a's limit wording). #280's seed-repair count was ported while main was red. Review in RM40a-impl-review.md. RM40b unblocked. Local worktree cleverly-tmle-beta-rm40a and remote agent/beta-rm40a can be deleted.
- 2026-10-12: cloud session u5pipl claimed RM40b (coordinator assigned). Work branch claude/project-thread-u5pipl in both repos.
- 2026-10-12: RM39a2 implementation review remediated (F1-F13) and pushed to PR #281 at 182b6438. Queue item 2 added: the harness smoke and the stage determinism witness must run locally before the PR can go green.
- 2026-10-12: cloud session took X29 (points-only replan rev 3, plan review) and the linear-remainder plan screen (row 8c). Work branch claude/project-thread-wgkluv in both repos.
- 2026-10-12: linear-remainder plan screen done (PLAN-SCREEN-LINEAR-REMAINDER.md). Only X22 part (h) is exposed: with `treatment_adjustment` a strict subset of `adjustment`, the remainder is linear in the outcome error unless A is independent of W\Wg given Wg; the plan's I-2.6 text claims an interval in the instrument case. X22 must be amended before implementation (revisit orchestrator decision 4 / D-d; screen recommends keeping `influence_curve` but stating it as a mechanism restriction like (e), plus a case-B witness and the TMLE text for C-TMLE fits taking the TMLE status). Also: X16 checklist 9 should add the F18 reopening condition; X26 should refuse or qualify `treatment_adjustment` under X22 (h) case B. X29 rev 3 written (points only, keep recommended); plan review running.
- 2026-10-12: X29 rev 3 reviewed (Opus high: 1 HIGH, 7 MEDIUM, 3 LOW, 2 DECISION taken as recommended: rmse_ratio reported, consistency ladder added). Rev 3.1 remediates all. Implementation starting on claude/project-thread-wgkluv; study goes to the queue when declared.
- 2026-10-12: queue item 3 added (X16 witness fixture; runs now, independent of the X16 study declaration).
- 2026-10-12: cloud session lw2yu2 claimed X16 (coordinator assigned). Plan rev 2.1 adds the F18 reopening condition (screen). Work branch claude/project-thread-lw2yu2 in both repos. X29 is not merged yet; X16 proceeds in parallel and merges origin/main before its PR (plan R3).
- 2026-10-12: RM40b declared at cleverly-tmle d2cedb3a (u5pipl). Law-M re-check outcome A; HGB diagnosis outcome B, filed as row 0c. Study queue item 4 added for the local thread.
- 2026-10-12: X30 queue item 5 added: the C-TMLE0 R witness fixture (cloud Docker cannot reach CRAN or p3m.dev, so the image cannot be built here). The seam itself passes against a numpy transcription of type 3 and against simulated R outputs.
