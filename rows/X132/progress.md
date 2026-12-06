# X132 progress

## Current state

- State: Part C families PR in progress. Thread "Finish X132 Part C" (cmsg_013CscbJrJhves7imeu355zqXAEZp1yfSWURxkBaP79mGt) took the row over on 2026-12-06 from the retired "Deliver roadmap row X132" thread. Parts A (#998) and B (#1003) merged.
- Branches: cleverly-tmle `claude/project-thread-ht43c5` (continues `claude/project-thread-nzzhpp` from a0c21e02; nzzhpp is no longer written). Plans `claude/project-thread-ht43c5`.
- Open PRs: none.
- Running jobs: Part C implementation review (Opus medium agent, writing `impl-review-C.md`).
- Open decisions: none.
- Next step: docs (plan C section 6), review remediation, P0-C harness and brief, study design review.

## Log

One dated entry per step, newest last.

- 2026-11-30: row proposed from the X130 survey (`guide/learner-assessment/survey.md`).
- 2026-12-02: Eric approved the split; row claimed and queued.
- 2026-12-03: thread started (X5 PR 2 merged at 475340fe, unblocking Part C's mediation); Part A plan rev 1 started.
- 2026-12-03: Part A plan rev 1 (binned inverse-weight moment test per arm and mechanism, null-centred Wald with cluster cross terms; delta-method intervals on covariate_balance SMDs; storage complete, one K-arm column defect in `_at_realised_treatment` fixed in row; P0 pilot 1 CPU-h, study 2 CPU-h, slope-warning regeneration 4 CPU-h).
- 2026-12-03: plan review 1 (amend then implement; 4 majors, 9 minors, 2 nits); rev 2 adopts all 15.
- 2026-12-03: plan review 2 (amend; 2 majors: balance oracle size 0.067, B2L/C3b could not fail); rev 3 adopts all 8: balance rows tested against the SMD's exact redraw null (null band + p-value), B2L/C3b on non-term functions, default-library reading C5, budget 12 CPU-h.
- 2026-12-03: plan review 3 (amend; 4 majors: exactness only on fixed scores, clustered cell, cost/memory, seeding); rev 4 adopts all 9 (redraw kept: conservative on learned scores at no measured power cost; B2C cell; batched draws with a work cap; random_state via resolve_assessment_seed).
- 2026-12-03: plan review 4 (amend; 1 major: work cap emptied bands on large data); rev 5 adopts all 6 (normal null-form fallback above the cap, gated in P0-h at n=10^5; integer finding rule; BALANCE_TAG).
- 2026-12-03: plan review 5 (amend; 2 majors: fallback centre witness, fallback cell); rev 6 adopts all 9 (bound-0.05 centre witness with centred-at-0 mutation; cell B2N; references normal_clustered/normal_large; budget 15 CPU-h).
- 2026-12-03: plan review 6: implement (0 blocker, 0 major, 4 minors, 2 nits); rev 7 folds them; review loop closed. Implementation proceeds on the recommended answers to Q1 (CTMLE numbers only) and Q8 (null band) while Eric's cards are open.
- 2026-12-03: Part A stage 1 implemented on cleverly-tmle `claude/project-thread-nzzhpp` (commits e08c9b04, 89268c63, d4834d84, 0f566d64, c8aea3e5): `_weight_refusals.py`, `_weight_calibration.py`, realised-arm accessors and the `_at_realised_treatment` fix, the joined Bonferroni family (`NuisanceDiagnostics._family_size`) read by the slope rule, the summary, `learners()` calibration and the slope study's `read()`; `inverse_weight_calibration()`; 50 unit tests in `tests/unit/test_weight_calibration.py` with mutation controls (moment form, cluster cross term, NaN fill, family size, recorded mask, column-0 response read, duplicate finding note) each run against a hashed copy and restored; roadmap X132 section and the docs pages of plan sec. 7 for the inverse-weight test. Decisions where the plan was silent or would break a contract:
  - "pooled over folds" printed as "summed over folds": "pooled" is a forbidden internal term of the summary contract; same meaning.
  - The 2-D per-arm OAT `treatment_observation` gets `IW_SELECTED`: its factor is fitted per arm on the outcome-adaptive design, a selected mechanism with no level guarantee.
  - In-sample and selected members keep their statistics as description (the plan says "numbers only" for CTMLE); a few-clusters member gets NaN statistics, because its chi-square reference is the thing that fails.
  - With clusters, group z and `chi_square_error_null` use the diagonal of the full covariance (diag of sec. 2.3's V including cross terms), which is what sec. 2.6 says; the first draft used the independent-row diagonal.
  - The fourth cannot-show sentence (balance, `functions=`, exact p only for a declared mechanism) is deferred to stage 2 with the balance bands, since it describes them.
  - The refusal text is quoted in the summary's full detail only; the short summary gives the "weights" omission line.
  - `InverseWeightCalibration` carries `family_size`, `alpha`, `backend`; `InverseWeightTest` carries `boundary` (rows at 0 or 1 removed).
  - Unit exact laws are whole unit-weight rows: frequency weights do not reproduce an exact law because the effective counts and the w^2 variance are scale-invariant.
  - The user-guide slope example was re-made on a reproducible doubled-logit cross-fitted fit (make_linear_ate n=2000 seed 7, binary Y); the old example's law is not recorded, so its numbers could not be moved by arithmetic.
  - Found and fixed in the docs pass: the model check printed each inverse-weight finding twice (findings list and the reading's notes), and the reading's title constant shadowed `WEIGHT_TITLE` of the observation-weights summary.
  - Adaptive trial fits: `inverse_weight_calibration()` calls `refuse_augmented_trial` first (api_redirection to the fit's own diagnostics), as every public entry point must (`test_atmle_workflow`); `weight_tools_refusal` keeps the Part C gap for that family on the other surfaces.
  - The cannot-show sentence says "a correctly specified parametric learner fitted by maximum likelihood" instead of "an efficient ...": an outcome-adaptive fit's summary must not contain "efficien" (`test_outcome_adaptive_per_arm`).
  - Validation: the 151-file point battery (14,740 passed after 3 fixes), 36 family files touching the changed surfaces (2,349 passed), `test_documentation_runtime` (2 notebook failures, one fixed by re-executing point-treatment-tmle), `nox -s docs` -W built, prose: no new findings.
  - OPEN, needs a decision: `cross-fitting.ipynb` (team fit, `make_clustered` seed 34, correctly specified logistic propensity, 200 clusters) now gets an inverse-weight finding on propensity[1]: chi-square 24.3 on 10 df, p 0.0069 < 0.0125 (20.4, p 0.026 without the cluster term). Its narration and semantic check say no check needs attention. An oracle-score size check (2,000 draws, 200 clusters of 15, independent rows) gave 0.040 at 0.05 and 0.0065 at 0.0125 for the clustered form, so this looks like a chance false alarm on that draw, not a size defect. Not re-executed: rewriting the tutorial's claim, or changing its seed, is the orchestrator's call.
- 2026-12-03: cross-fitting.ipynb team-fit finding resolved (commits 6ff9dcd5, 08fdbe7a), seed unchanged. On that data (make_clustered seed 34, 200 teams), the clustered test on the true propensity expit(0.3 W1 + 0.6 W2) gives arm 1 chi-square 16.42 on 10 df, p 0.088 (arm 0: 13.89, p 0.178); on the fitted out-of-fold scores, arm 1 gives 24.27, p 0.0069 (arm 0: 18.24, p 0.051). Without the cluster term, fitted arm 1 gives 20.40, p 0.026. The fitted scores are more extreme than the truth at both ends (lowest decile 0.214 against 0.233; top decile 0.760 against 0.750), and the lowest group has more offers than the weights expect (74 against 64.2, z 1.88). Groups in the middle score range (z −2.12 and +2.29) also move the statistic; the true scores show the same pattern there (−2.60 and +1.66), so that part is sampling noise in the data. Verdict: a true reading about the fitted out-of-fold weights, added to noise the data already carry, and not about the model's form. The notebook now prints the finding, its narration says what it means, and the semantic check computes the reading on the true chances and the tail comparison. Docs-runtime (9 passed), slow cell (1 passed), links and prose: clean.
- 2026-12-03: Part A stage 2 implemented on cleverly-tmle `claude/project-thread-nzzhpp` (commits 87c4bcdd, 6a1c473f, ee73b3da): new `sensitivity/_balance_bands.py` (vectorized weighted SMD; redraw reference on the unclipped fixed scores, batched under a 256 MB budget, `_WORK_CAP` 6e10 with defaults max(2000, 800m) reduced to no fewer than 200m, below that `normal_large`; `normal_clustered` with cluster cross terms; both normal forms centred at the plug-in centre; integer finding rule 40m(1+k) < B+1 and band ranks; `BALANCE_TAG` 0x42414C31 stream from `resolve_assessment_seed`'s root, recorded seed). `covariate_balance(functions=, draws=, random_state=)`, four new BalanceRow columns, `findings`/`passed`, band notes (clip, normal_large, API_REDIRECTION refusal, collaborative working mechanism, in sample, off simplex, fewer than 40 clusters, draws=0), summary family/findings/reference/band notes, `plotting.balance` null-band whiskers reusing the table; the fourth inverse-weight cannot-show sentence; 44 tests (22-31 plus notes, refusals, designs) in `tests/unit/test_covariate_balance_bands.py`. Mutation controls run against a hashed copy (sha256 4b5379d2...58f5), restored and verified: no spread term (9 fail), no cluster cross term (clustered test fails), clipped-score draws (5 fail), spread fixed in draws (2 fail). Decisions where the plan was silent:
  - draws > 0 on a clustered fit raises ValueError (redraw is row-level; clustered uses `normal_clustered`); 0 < draws < 40m raises.
  - functions/draws/random_state on a fit over time raise ValueError (no bands there yet).
  - The plot maps the band onto the |SMD| axis by the sign of the SMD; band columns print in the summary only when bands exist; family_size is 0 with no bands.
  - The IF uses the exact derivative of the reliability-weighted variance (divisor S1 - S2/S1), not the large-n form.
  - smd_weighted now comes from the vectorized evaluator (same numbers; every notebook's printed output reproduced).
  - On declared tables the cannot-show note prints only its first sentence (the rest describes out-of-fold learned scores).
  - Declared functions resolve lazily; a missing column raises KeyError naming it.
  - `without_roadmap` also rewrites "Part X of IDnnn" to "later work" (a Part C omission leaked into summaries).
  - Test 24's "centred around 0" is read as the plug-in centre, exactly 0 without a clip; the clipped witness tests the shift.
  - No measured rejection rates are quoted in the docs (study pending).
  - Shared-test edits: summary_fixtures/balance.py reader, test_plotting_weights mutation target, test_assessment_cache_budget seeding-site classification; two stage-1 leftovers fixed (refusal_codes allowlist entry for nuisance.py, 4 names in docs/api/object-index.rst); `tests/docs_map.py` gains the new module.
  - Validation: ruff format/check and mypy clean; 13 changed-module test files 4576 passed after one fix; test_documentation_api 359 passed; test_sweep_coverage + test_plotting_result_matrix 1649 passed; seed and cache-budget tests 249 passed after classifying the site; docs runtime for the 10 balance notebooks 66 passed, slow cells for collaborative-tmle/plots/randomized-pilot 3 passed; `execute_notebook.py --check` reproduced every printed output for 9 notebooks; twins timed out at its refutation cell (900 s, machine under parallel load), its cells 0-31 and the balance cell 45 reproduced in a script (only the version line differs); `python -m tests.prose` clean; `nox -s docs` -W built.
  - OPEN: stored balance figures in the 10 notebooks predate the whiskers (images are not compared; printed text unchanged, so not re-executed). randomized-pilot's table does not print bands, but its exact test flags medication_burden (SMD -0.118 outside [-0.112, 0.113], p 0.0100 < 0.0125, 3,200 redraws, seed 21) where the narration says "unusual but within chance"; showing the bands needs a truthful rewrite of cell 32 and its callback, the orchestrator's call. docs_impact still lists cv-tmle.md, refutation.md (stage-1 items) and sensitivity.md (still accurate).
- 2026-12-03: implementation review 1 (merge after fixes; 3 majors: untested no-finding guard, untested effect-modification refusal, B2N cell unbuildable on a declared fit); plan rev 8 moves B2N and P0-h fallback arms to an oracle-learner cross-fitted fit (budget 19 CPU-h); code fixes next.
- 2026-12-03: stage 2 follow-ups (commits 9b283591, 7c3d8f7e, 6045f0fb, 8a937e92, e4d12737; seeds unchanged). randomized-pilot: the draw check prints the null bands (3,200 redraws, seed 21, 98.8%) and the flag. medication_burden -0.118 lies outside [-0.112, 0.113], p 0.0100 < 0.0125. The draw-check reading and the interpret paragraph now call it a chance imbalance in this randomized sample, already in the adjustment set, and a prompt to check override records. The 200-pilot probe agrees that a gap this size is rare. The callback asserts the bands and the single finding (a mutation of the expected finding fails). Main path is 1,960 of 2,000 words. Re-execution for whiskers: only twins has a point fit with bands. collaborative-tmle (CTMLE) and plots (in sample) draw no band, and discharge-to-readmission is a fit over time. plots was re-executed, its images came out byte-identical, and the re-execution was reverted. twins was re-executed alone (about 55 min). Its balance cell now prints `null bands at 99.9%, reference: normal_large` and flags 2 of 71 columns (mother_birth_region = 0, residence_region = 0, both below 0.1). The new reading explains the whiskers, the large-n normal form and what a flag on a fitted column means, and the callback asserts the printed flags. Docs-runtime: pilot 9 passed and its slow cell 1 passed; twins 10 passed and has no slow cells. Prose is clean (no ledger diff), ruff is clean, and `nox -s docs` -W built.
- 2026-12-03: implementation review 1 remediated (cleverly-tmle 45a5f41b): M1, M2, m1-m5, n1 (docs) and n2 fixed; M3 was already in plan rev 8. Each new witness fails under the reviewer's mutation, run on a hashed copy that was restored and checked. The new `tests/unit/test_assessment_guide_findings.py` (ONCE tier) refits the user-guide findings. Remediation table in `impl-review.md`. Targeted tests 7,307 passed; ruff, mypy, prose and `nox -s docs` clean.
- 2026-12-03: study code for `inverse-weight-calibration` (plan rev 8 sec. 5) on cleverly-tmle `claude/project-thread-nzzhpp` at 81a3446a: `tests/studies/_inverse_weight_laws.py` (laws L0, LC, LW, L1, L2, LH, L0H; oracle, main-terms logistic and known-outcome learners; statistic-alone readers on the shipped `member` and `compute_bands`; M1's mutated, the empirical-variance and the unweighted statistics), `tests/studies/inverse_weight_calibration.py` (9 fit groups, 28 cells, one-sided 99% Clopper-Pearson gates, B1 bootstrap, `DECLARATION_PENDING` set, sanity primary of 1,000 L0 oracle ATE fits), `..._properties.py` (rows, gates.csv, failure-accounting rules), `..._pilot.py` (P0: parts population, alone, fits; chunked checkpoints, resume, shards, merge, `summary` reads every gate by code into `tests/studies/inverse_weight_calibration_p0.json`), `tests/canonical/inverse_weight_calibration/regenerate.py` (ShardedRun, refuses while pending), `tests/unit/test_inverse_weight_calibration_design.py` (ONCE tier; 48 pass, 2 skip until P0: the per-cell pass probabilities at P0's rates and the declared constants). Plan pass probabilities reproduce exactly (S1 .9998/.9875, F1 .987, D1 .964, B2N .9999/.997, B2L .9877). Smoke: every group 2 keys through `key_record`, P0 all three parts at 2 keys plus merge and summary, properties at budget 2 with gates and summary: all ran. Brief `brief-p0.md` (P0 about 2.4 CPU-h measured, about 40 min on 4 vCPU). Choices where the plan was silent or loose:
  - Ladders (L1 interaction, sigma_b) run as precomputed rungs on their own pilot groups; the first passing rung is chosen. P0-d gates `propensity[1]` on L0 and L1 at 0.8 (arm 0 recorded).
  - P0-f: smallest c on a 0.01 grid 0.05..0.60 with computed power >= 0.88 (gate <= 0.95), expected SMD with pi0 in place of the indicators, shipped null-form SE on 10^6 rows scaled to n = 2000, common random numbers; reproduces the prototype's z = 10.7 at c = 0.6 (design test).
  - Pass probabilities: S1 at iw-L0's rate at 0.05 (the plan's "P0-d member rate" is at 0.0125, a different level), S3/S3c at iw-LC's at the chosen sigma_b, S4 at iw-LW's.
  - B2N fits use the known outcome regression, not a main-terms outcome learner (balance does not read it); m = 4 and m = 20 come from the two declared functions.
  - Measured costs above the plan: C5 default library 50 s/fit (plan 30), so C5 about 4.2 CPU-h; LH's m = 20 balance call (16,000 redraws) about 2.1 s/fit. Declared run about 8.4 CPU-h serial estimate, inside the 11 budget.
  - DRTMLE's reading (P0, information) needs OLS for its signed reduced regressions.
  - Not written: the registry test and the registration (after the run), and 5.4's regeneration (read() already moved in Part A).
  - OPEN: `test_method_evidence.py::TestDeclaredRules::test_every_verdict_writer_is_read_by_a_property_module` fails: the unregistered properties module writes `passed` and is in no registered study or `UNCOMMITTED_MODULES`; joining that list also needs `SYNTHETIC_MODULES` of the property differential (`declared_cells` and synthetic rows), which the record-side-column design does not fit yet. Resolved at registration, or by adapting the module to the synthetic differential.
  - Validation: design + tiers 48 passed, 2 skipped; driver/provenance/declared-run/property-loop tests 2,113 passed; test_documentation_api 359 passed; test_method_evidence: the -x run stopped at the one OPEN failure above after 2,591 passed, and a rerun reached 42% (one failure, the same) before the 30-minute background limit stopped it. Not run: the rest of test_method_evidence and the full fast suite.
- 2026-12-03: implementation review 2: merge after fixes (0 blocker/major/minor, 2 nits carried); loop closed. Study code at cleverly-tmle 81a3446a (P0, declared-study cells, design test; DECLARATION_PENDING). P0 brief `rows/X132/brief-p0.md` (one cloud runner, ~2.4 CPU-h). Known red on the branch until registration: test_method_evidence::test_every_verdict_writer_is_read_by_a_property_module (unregistered properties module).

## 2026-12-03 — slope-regen brief, review-2 nits, verdict-writer test (study-code agent)

- **Verdict-writer test: adapted now, not left red.** Adapting now does not change the design.
  - `inverse_weight_calibration_properties` computes verdicts from its rows (`row_verdicts`).
  - It declares `declared_cells`, `differential_cells` and `STUDY`. It is listed in
    `UNCOMMITTED_MODULES` and in the property differential's `SYNTHETIC_MODULES`.
  - Its failure rules are split by family. B1's bootstrap SE ratio is allowlisted in
    `NOT_ACCOUNTABLE_CLAUSES` for `balance`, because a lost fit has no candidate (estimate, SE).
  - Registration then only moves the module from `UNCOMMITTED_MODULES` to the registry when the
    results land.
- **Commits.** Pushed: 37333e24 and 34e3ca96. Neither touches a file P0 reads.
- **Nits.**
  - n1: the pilot notebook now says "is in the adjustment set, as the protocol requires" (37333e24, pushed).
  - n2: `Bands.finding` is dropped, since nothing read it. This is local commit 82af435c, **not
    pushed**: P0 reads `_balance_bands.py`. Push it after P0 reports.
- **Slope regeneration brief:** `rows/X132/brief-slope-regen.md`, at 34e3ca96, branch
  `claude/x132-slope-regen`. Not run.
  - m = 4 on all 7 laws (20 measured fits each), so the critical value goes from 2.2414 to 2.4977.
  - The 7 `__rule` cells move. The 4 `fixed_band` controls keep `rejected` and their verdicts. The
    primary is reused (`--reuse-subject`).
  - Measured 0.025 to 0.03 s per fit: about 0.8 CPU-hours for 70,000 fits, not the plan's 1.6.
- **Validation** (`.venv`):
  - targeted `test_method_evidence` (Declared, Differential, accountable, verdict-writer): pass;
  - the bands tests, the design test (45 passed, 2 skipped pending P0) and the `randomized`
    notebook runtime tests (including `-m slow`): pass;
  - ruff is clean;
  - mypy `_balance_bands`: none new (12 errors already there in other files).

## 2026-12-03 — slope-regen brief rev 2 (study-code agent)

- **Brief.** `brief-slope-regen.md` is rewritten at `12405ff5` to resolve review S2-S4 and M1-M4.
  The remediation table is appended to `study-review-slope-regen.md`.
- **Witness.** The witness script was dry-run on the committed rows. It fails the 5 old
  `warning_rate` cells, as it should.
- **Plan.** Plan 5.4's cost line is updated (N2).
- **`brief-p0.md`.** It has the same defects but was not edited, because a runner may be using it:
  - pgrep self-match;
  - `worktree add -B ...-ckpt origin/claude/x132-p0` resets the checkpoint branch after a restart;
  - the restore step has no explicit fetch or command;
  - the finish step checks out `claude/x132-p0` in a second worktree while the main tree holds it.
- **n2 commit.** `82af435c` (n2) is now on origin under `12405ff5`. P0 is pinned to `81a3446a`,
  so it is unaffected.

## 2026-12-03 — slope-regen brief rev 3, brief-p0 rev 2 (study-code agent)

- **brief-slope-regen.md rev 3** resolves the repeat review's B1, S5, S6, M5, M6 and N5. A
  remediation table is under the repeat review.
- **Finish scripts dry-run on the committed tree:**
  - CHANGESET prints PASS;
  - CONTROLS prints PASS, with 4 controls found;
  - WITNESS prints FAIL on the 5 old `warning_rate` cells, as intended.
- **brief-p0.md rev 2** applies the same fixes, for a partial rerun:
  - liveness from the pid file, and the variables line in every block;
  - `worktree prune` before each `worktree add`;
  - the checkpoint branch is never reset, and checkpoints go up as one tarball;
  - an explicit restore, and the finish step runs in the main tree.
- 2026-12-03: P0 ran (claude/x132-p0 80155e05) and stopped at P0-d (inverse-weight chi-square tail size 0.016 at 0.0125 on L1 oracle; floor does not matter). Plan rev 9 switches the inverse-weight test to the exact redraw reference (floor 10 kept; floor 20 rejected: size 0.015 and arm-0 detection halved); P0-a, b, e, f-h stand; P0-c and P0-d re-run (`rows/X132/p0-reading.md`). Slope-regen brief rev 3 passed repeat review 2 (run).
- 2026-12-03: plan review 9 (amend; 3 majors: redraw cost, seeding vs battery contract, chi-square fallback tail size); rev 10 adopts all 13 (own redraw cap, nuisance_models stays argument-free, S1N gated at member level, clustered rate disclosed). Slope regeneration done (claude/x132-slope-regen f903dcba, all 11 cells pass; fast-forwarded into the row branch).
- 2026-12-03: plan review 10 (amend; 2 majors: learners() bypassed the cached reading; S1N unsized); rev 11 adopts all 14 (learners() reads nuisance_models(); P0-d measures the fallback 10,000 times and sizes S1N or ships it descriptive).
- 2026-12-03: plan review 11 (amend; 1 major: capability row must stay deterministic for cache eviction); rev 12 adopts all; Q1 and Q8 marked decided by Eric.
- 2026-12-03: plan review 12 (implement; 3 minors, 5 nits); rev 13 adopts all (descriptive S1N gate at R=10,000 when P0-d's bound is at most 0.04, else no p-value; skip form records seed None). Plan loop closed; implementation of revs 9-13 next, then the P0-c/P0-d rerun.
- 2026-12-03: revs 9-13 implemented on claude/project-thread-nzzhpp (4a80645aa0, f75857f8bb; cab833f93f re-renders the slope evidence page at K = 4). Deviations in impl-notes-rev13.md. Implementation review 3 running; next: fixes, then the P0-c/P0-d rerun brief.
- 2026-12-03: implementation review 3 (merge after fixes; 1 major: stale K = 2 Result paragraph on the slope evidence page; 4 minors, 4 nits); all fixed in b3fbc97fc4 (L2 c set to 0.18; tests bite under code mutations). Plan rev 13.1 restates 32(k) and the C4 split. Next: P0 rerun brief (whole pilot at the new commit, timed by smoke).
- 2026-12-03: P0 rerun (claude/x132-p0b b429887d, at a391964d): no stops; decisions floor 10, L1 0.8, sigma_b 2, L2 0.18; redraw size within chance (L1 0.0144, z 1.72); large-call fallback 0.0128 so S1N gated at R=40,000 (p0-reading-2.md). Declaration written (tmle 3040602ff9, db6792a080): LC_oracle R 5,600 for family-wise pass 0.957; about 6.7 CPU-h. Plan rev 13.2. Study design review running.
- 2026-12-03: study design review (fix then run; major: sizing at pilot point rates; B1 and B2C fragile). Remediated in tmle 0fbc261c74, 2460157251: sizing averages over pilot uncertainty, L0_oracle 16,000, LC_oracle 40,000, family-wise 0.952, about 9 CPU-h; B1 lost fits imputed; scipy beta.ppf guard (shared helpers reported to coordinator). Repeat review: ready to run. Plan rev 13.3. Declared-run brief brief-declared.md (4 shards at 2460157251, branches claude/x132-run, claude/x132-run-ckpt); runners requested.
- 2026-12-04: declared run rev 1 (2460157251): shards 1-3 complete, shard 4's primary phase raised (study read result.initial_estimates). Fixed in tmle 99051d3816 + 9ae9e6bcd5 (shared helper, one-key test, module list); smoke of all four shards and merge ran (merge reaches the gates). Brief rev 2: all four shards rerun at 9ae9e6bcd5 on claude/x132-run2. Note for main merge: tmle #995 adds cleverly.utils.quantiles.beta_quantile and a test banning direct beta.ppf; switch X132's local guard to it when main comes in.
- 2026-12-04: declared run done (claude/x132-run2 a2bab4fe83 at 9ae9e6bcd5; shard 2 rerun on the locked env after a numpy/pandas version mismatch in the run key). All 19 gated cells pass (S1 0.0499, S3 0.0473, B1 ratio 1.014, B2C m4 0.0504, B3 0.911, S1N 0.0138). Results fast-forwarded into the row branch. Next: merge main (switch to cleverly.utils.quantiles.beta_quantile), register the study, docs, release note, PR.
- 2026-12-04: study registered and docs done on claude/project-thread-nzzhpp; implementation review 4 (`impl-review-4.md`, fix first: property-differential check and a stale refusal row) all fixed. PR cleverly-tmle #998 open; CI fixes after main merges (summary fixtures, quantile allow-list, asymmetric and interval audits, support rows, notebooks, docs-impact waivers in the body). Second main merge (X130 Part D) at tmle d086b4182f: learner calibration check reads the cached facade on point fits and the family reports elsewhere; main's Part D roadmap paragraph moved into X130's section; `_sampling_design` inlined in `_weight_refusals.py` after main removed it.

### Handoff (2026-12-04)

- **State.** Part A code, study (19 gated cells pass) and docs are on PR #998, waiting for green CI on d086b4182f, then admin-merge.
- **Running jobs.** None (declared run done; runner branches `claude/x132-run2`, `claude/x132-run2-ckpt`, `claude/x132-p0b`, `claude/x132-slope-regen` idle, safe to prune after merge).
- **Open decisions.** None.
- **Next step.** Merge #998, tell the coordinator, cancel stale CI. Then the Part B plan (longitudinal: per-node mechanisms and the cumulative-product identity) and the Part C plan (families, after X5's mediation and X130 Part D on main).
- 2026-12-04: Part A merged: cleverly-tmle #998 squash 73047960 (33 checks green on d086b4182f). Handoff: no running jobs; runner branches `claude/x132-run2`, `claude/x132-run2-ckpt`, `claude/x132-p0b`, `claude/x132-slope-regen` and `claude/x132-p0` can be pruned. Parts B and C have no plan; Eric asked on a card whether to plan them now or hold them under the 12-03 pause on new work (recommended: hold).
- 2026-12-04: Eric chose "Plan Parts B and C now" (card). Part B plan `plan-B.md` rev B4 (reviews `plan-review-B1.md` 5 major, `plan-review-B2.md` 4 major, short check `plan-check-B3C3.md`; all adopted; final for implementation). Part C plan `plan-C.md` rev C4 (reviews `plan-review-C1.md` rework, `plan-review-C2.md` 3 major, the same short check; final for implementation). Blip moved from Part C to Part B. Prototype `prototype-B/cum.py`; review probes in `review-B1/`, `review-B2/`, `review-C1/`, `review-C2/`, `review-B3C3/`. Open with Eric: card "Keep the new longitudinal weight checks in their own test family, apart from the history test?" (recommended separate; plans proceed on it).

### Handoff (2026-12-04, plans)

- **State.** Part A merged (#998). Parts B and C planned and reviewed, final for implementation; no code yet.
- **Running jobs.** None.
- **Open decisions.** Eric's family card (above).
- **Next step.** Implement Part B on a fresh cleverly-tmle branch from main (B section 3 and 4), implementation review, then the P0-B brief (about 60 CPU-h, cloud runners) and the X130 `__slope` regeneration brief. Part C's code follows on Part B's branch.
- 2026-12-04: Part B implementation on cleverly-tmle `claude/project-thread-nzzhpp` (from main after #998). Done: per-node, censoring, competing, tilt and cumulative members (`validation/_weight_longitudinal.py`); wiring into `nuisance_models()`, `learners()`'s calibration check (reads the cached reading; `values["family_size"]`) and `inverse_weight_calibration`; refusals moved (R-B3 gap removed, direct Riesz redirect); over-time balance bands (`sensitivity/_balance_time_bands.py`, test 4.10 with the exact 2^18-assignment law and three mutations); summary and figure notes; blip projections (each node fit's members plus pre-node retention members, deduplicated by content where a node fit reads the same model; cumulative only over 2+ steps); docs (validation-methods, scope-and-refusals, roadmap, user-guide assessment). Deviations from plan B: TimeBalanceRow columns are named as Part A's (`smd_weighted_se`, `smd_weighted_p`) plus `finding`, not `p_value`; BalanceOverTime also records `min_expected_count`; per-exposure in-sample omission (a declared node keeps its band). Release notes are written at release (no unreleased file); the PR body records the family-size change.

### Handoff (2026-12-04, Part B code)

- **State.** Part B code, tests and docs pushed on `claude/project-thread-nzzhpp`; targeted tests pass; no PR yet (opens after the Python studies pass, per the row rule).
- **Running jobs.** None.
- **Open decisions.** Eric's family card (work proceeds on separate families).
- **Next step.** Opus-medium implementation review of the branch diff against plan B, fixes, then the P0-B brief (about 60 CPU-h, cloud runners) and the X130 `__slope` regeneration brief; summary contract fixtures for the new readings if the review or CI asks.
- 2026-12-04: Part B implementation review (`impl-review-B.md`, fix first: 3 major, 6 minor, 2 nits); all fixed in tmle 0bad5e7f1a. P0-B harness committed (tmle 341fa3dfeb: `tests/studies/_inverse_weight_longitudinal_laws.py`, `inverse_weight_calibration_longitudinal_pilot.py`); smoke of all three parts, merge and summary runs end to end. Cross-fitted fits need `q_bounds` (laws `Q_BOUNDS = (-25, 25)`, |Y| < 8 in 10^6 draws). Smoke timing on 4 vCPU: oracle ~3 s/key, balance ~27 s/key, fits 3.5/7/16 s at n 1000/2000/4000; total about 62 CPU-h. Smoke note: fit-LB0-flex (boosting) rejected every member in both smoke replicates (information group). P0-B study design review running.

### Handoff (2026-12-04, Part B review fixed)

- **State.** Part B code, review fixes, tests, docs and the P0-B harness on tmle `claude/project-thread-nzzhpp` (0bad5e7f1a). No PR yet (row rule).
- **Running jobs.** The P0-B study design review (agent in the row thread).
- **Open decisions.** Eric's family card (work proceeds on separate families).
- **Next step.** Fix the design review's findings, write `brief-p0b.md` (cloud, about 62 CPU-h, shards by part), request runners; then the X130 `__slope` regeneration brief; then Part C on the same branch.
- 2026-12-04: P0-B study design review (`study-review-p0b.md`, fix first) fixed in tmle c1d08964d1; repeat review (`study-review-p0b-2.md`, fix first: the LB4 spline overfit node 2, per-node rate 0.11) fixed in tmle 89e38f72be: LB4's node-2 learner is main terms `[W, L2, A1]`, LB4 ladder gains -2.5, LB5's retention reads `A_t` at -1.5 (claim through the cumulative member), only orc-LB0 and orc-LB3 are gated, a learned family other than 23 stops the summary. Probes: LB4 c = -2, n = 2000, 40 keys: cumulative 38/40, per-node 0/40, node-2 slope median 0.95; LB5 30 keys: cumulative 30/30, censoring 2/30. Count-2 smoke of all parts, merge and summary run end to end. Plan B rev B6 (5.1 only); brief `brief-p0b.md` rev 2 (4 cloud runners, about 75 CPU-h, 2,190 chunks).

### Handoff (2026-12-04, P0-B ready)

- **State.** Part B code and P0-B harness on tmle `claude/project-thread-nzzhpp` at 89e38f72be. No tmle PR (row rule).
- **Running jobs.** P0-B runners A to D once the coordinator starts them (`brief-p0b.md`; branches `claude/x132-partb-p0`, `claude/x132-partb-p0-ckpt`).
- **Open decisions.** Eric's family card (work proceeds on separate families).
- **Next step.** While P0-B runs: the X130 `__slope` regeneration brief (longitudinal history and slope keys; families L1 history keys) with its design review. After P0-B: read the summary, write the declaration (plan B 5.3) and its brief; then Part C on the same branch.
- 2026-12-04: X130 `__slope` regeneration by targeted rerun (tmle `tests/studies/evidence/family_regen.py`, plan `tests/canonical/family-regen-plan.json`, fd8e13af6a): replaces 5,400 longitudinal history/slope keys and 600 families L1 history keys, about 3.3 CPU-h instead of two full reruns (about 130 CPU-h). Study design review `study-review-family-regen.md` (fix first: B1 moved cells unreplayed; S1-S8) fixed. Brief `brief-slope-regen-B.md`. Open for the row thread after install: regenerate the two method-evidence pages and fix the longitudinal page's K3 prose (review S9).
- 2026-12-04 18:59Z: Eric chose "Separate families" on the family card; plans B and C stand as written (no change).
- 2026-12-05: P0-B done (runners A-D; tmle `claude/x132-partb-p0` fea5083891). All six gates pass; decisions d = -2, c = -2, per-node members (pooled fails size). Reading `p0b-reading.md`. Slope rerun installed on the row branch (tmle 89582b3b2a, pages 116d620749; no verdict changed).

### Handoff (2026-12-05, P0-B read)

- **State.** Part B code, P0-B harness and the X130 slope rerun on tmle `claude/project-thread-nzzhpp`; P0-B results on `claude/x132-partb-p0` (to merge into the row branch with the declaration).
- **Running jobs.** None.
- **Open decisions.** None (Eric chose separate families).
- **Next step.** Declared study `inverse-weight-calibration-longitudinal` (plan B 5.3): module, sizing by Part A's rule on the P0-B rates, design review, brief.
- 2026-12-05: Declared study module, properties, run and design tests on tmle row branch (d331d8cb1b). Bug fixed on the way (b93b192e16): over-time balance bands on clustered fits and above the work cap printed bands from an uncalibrated normal reference; they now print SEs only (`NORMAL_UNCALIBRATED`). Tail cells became one-sided ceilings at 1.5 alpha'. Probes 2, 4, 5, 6 on own streams (`probe-B/`). Sizing product 0.953; about 65-95 CPU-h. Declaration `declared-B.md` rev 1.

### Handoff (2026-12-05, declaration written)

- **State.** Declared study on tmle `claude/project-thread-nzzhpp` at d331d8cb1b, `DECLARATION_PENDING` set. Declaration `declared-B.md`.
- **Running jobs.** The study design review (agent in the row thread), writing `study-review-declared-B.md`.
- **Open decisions.** None.
- **Next step.** Fix the review's findings, clear `DECLARATION_PENDING`, write `brief-declared-B.md` (cloud, four runners), ask the coordinator for runners. After the run: register, docs page, registry entry, grid rows, then Part B's tmle PR; then Part C.
- 2026-12-05: Study review B (`study-review-declared-B.md`, fix first: 4 major) remediated: LBC law has a cluster intercept in the treatment law (marginal oracle), O-LB5c gates the competing members on the true factor (the member is at size there, 0.047-0.055; the learned full-history score had overfitted), F-LB5c's competing learner reads `L_t`, `A_t`, conditioned-posterior sizing, B-F-LB0 added. Probe 7 and the diagnosis in `probe-B/`. Repeat review (`study-review-declared-B-2.md`): run as is; minors applied. Declared at tmle 07893b522a, product 0.9626, about 80-120 CPU-h, six cloud runners (`brief-declared-B.md`).

### Handoff (2026-12-05, declared run ready)

- **State.** Declared study on tmle `claude/project-thread-nzzhpp` at 07893b522a, `DECLARATION_PENDING` cleared. Declaration `declared-B.md` rev 2.1; brief `brief-declared-B.md`.
- **Running jobs.** Six runners once the coordinator starts them (branches `claude/x132-partb-run`, `claude/x132-partb-run-ckpt`).
- **Open decisions.** None.
- **Next step.** After the merge: read `gates.csv`, register the study (registry entry, method-evidence page `inverse-weight-calibration-longitudinal.md`, grid rows), docs notes from the reviews (S-LB5c family 29; D-IPSI detection is the family's, not the tilt member's; cite the clustered normal-band rate only; T cells' rate over alpha'), then Part B's tmle PR; then Part C.
- 2026-12-05: Declared run passed every gated cell (106 of 106; runners merged at tmle 0871a280d5). Study registered on the row branch (tmle d2678f4f72): registry, descriptions, clause bindings, audits, support rows, method-evidence page `inverse-weight-calibration-longitudinal.md`, grid row, evidence.md, validation-methods and user-guide notes (the review notes included), design tests recomputing the committed gates and truths.

### Handoff (2026-12-05, study registered)

- **State.** Part B code, study results and registration on tmle `claude/project-thread-nzzhpp` at d2678f4f72. Runner branches `claude/x132-partb-run(-ckpt)` and `claude/x132-partb-p0(-ckpt)` are idle (merged or read) and can be pruned.
- **Running jobs.** None.
- **Open decisions.** None.
- **Next step.** Part C (`plan-C.md` rev C4) on a fresh row branch from main.
- 2026-12-05: CI fixes on #1003: reviewed-reader and seeding-site allow-list entries, grid row order, `SENSITIVITY_NOT_BOUND_ENDS`, and a real fix: a blip projection's nuisance row read each node fit's weights in the node's own family; now the projection's one family. **Part B merged** (cleverly-tmle #1003, 7fec4e78). Runner branches `claude/x132-partb-run(-ckpt)`, `claude/x132-partb-p0(-ckpt)`, `claude/x132-partb-slope` are idle and can be pruned.
- 2026-12-05: Implementation review (Opus): one major bug fixed (tmle c954e3ab63): competing members and the cumulative member's competing steps were dropped on an eliminating fit with no loss to follow-up; witness added. Also a clustered cross-unit variance witness (helper `cluster_cross_products`), one-node fits no longer test the cumulative member twice, docs range corrected. The declared laws all censor at every node, so the results are unaffected. Part B tmle PR #1003 opened.

### Handoff (2026-12-05, Part C families in progress)

- **State.** Part C families PR in progress on tmle `claude/project-thread-nzzhpp` (from main 7fec4e78). Done and pushed: 2.7 effect-modification routing and the ranking redirect (b60ebb2195); 2.5 augmented-trial members with the `atmle.py` division pin (7013ef9774); 2.1 mediation members, static and incremental, the h-g compatibility member on its chi-square sandwich reference, exact-law witnesses and the R-C3 divisor pin (3c98038af6). Shared assembly: `_weight_calibration.assemble`; family readings cached as `diagnostics.family_weight_calibration` (`_weight_families.py`).
- **Running jobs.** None.
- **Open decisions.** None.
- **Next step.** 2.2 continuous survival (streamed censoring steps in `survival/engine.py`, cumulative member, skip and endpoint redraws), then 2.3 bands, 2.4 continuous longitudinal, docs (plan section 6), implementation review, P0-C.
- 2026-12-05: 2.2 continuous survival pushed (tmle 93fb5e8a71). `survival/_censoring_steps.py` records each row's censoring steps over two chunked passes of the engine's blocks (equal-count `log Omega` bins, per-row sums, entry/exit, each step's Omega under `PAIR_CAP`); `validation/_weight_survival.py` builds `propensity[arm]` and `cumulative[arm]` with the skip redraw (exact, chi-square GOF against the Poisson-binomial law) and the endpoint redraw above the cap. Memory model counts the steps from a pre-fit pair count (`censoring_pairs`), the recorder's chunk, and when each is held; DR17 growth test now takes the capped per-pair storage out of its ratio (shared-test edit, note in PR). Null-size probe (120 cross-fitted fits, n = 600, correct models): rejection at 0.05 of 0.017-0.042 per member (conservative). Next: 2.3 bands, 2.4, docs.
- 2026-12-05: 2.3 bands pushed (tmle 388f8edd17, `sensitivity/_balance_time_ipcw.py`). **Deviation from plan C 2.3, for the implementation review:** the plan's variance `sum K w^2 (1 - S) X^2` is the variance of the floored statistic given its true centre, but the centre is estimated, and its reweighted floor term restores the unfloored weight; the shipped variance is that of SMD minus the estimated centre (joint: `sum r sum_a pi_a S_a h_a^2 - sum (sum_a m0_a c_a)^2`, `h_a = w_a c_a - g/S_a`; censoring: `sum_known (1 - S) c^2 / S^2`). Exact-law probes (300 x 2,000): sd of z 0.92-0.98 with the floor binding on 1.5-14% of known rows; centre-zero mutation rejects 0.14-0.98; heavy censoring law: joint rows calibrated, censoring arm-1 rows not (sd 1.5-3.6, extreme 1/S): a normal-reference limit P0-C's heavy-weight cell must measure (fallback `_IPCW_FORM = "descriptive"`). Record gained `retention_at_time_other`. Next: 2.4 continuous longitudinal.
- 2026-12-05: 2.4 design (in progress, not yet pushed): per regime, `survival/_step_runs.py` records each unit's steps over the node bases after `_node_base` (two passes over nodes x blocks): decision steps at decision visits (`Omega_prev = 1/prefix`, `Omega_new = 1/(prefix pi(d_r))`, label follow; stored per step, always) and censoring steps in each segment (`[entry, stop)` for a visit or death exit, through `stop` with label 0 for censoring; closed at entry so a visit at u precedes censoring at u). Per (unit, bin of log Omega): moment, variance, weight, span = sum(Omega_k - Omega_{k-1}), hazard = sum log ratio, entry, exit, count, floored; censoring Omega per step under PAIR_CAP with segment heads for the skip redraw. Members (`validation/_weight_cl.py`): `treatment[regime, visit k]` (A's member on followers through k-1, label follow, score pi(d_r), CL_MIN_VISIT_ROWS omission) and `cumulative[regime]` (decision steps drawn exactly, censoring runs skip/endpoint). Record field per regime; memory model in `longitudinal_memory`.
- 2026-12-05: 2.4 pushed as work in progress (tmle a0c21e0227): `survival/_step_runs.py` (RunRecorder, StepRuns, `step_runs_bytes`), record field `step_runs` per regime, memory model in `longitudinal_memory`, `validation/_weight_cl.py` (visit and cumulative members, exact decision draws, skip/endpoint redraws), routing (CL no longer refused), `tests/unit/test_weight_calibration_cl.py` (4 tests pass: per-path recorder sums, mean zero and the tie pin on an enumerated law, redraw Poisson-binomial GOF, members on a fit). The wider targeted run was not confirmed before the pause; mypy not yet run on the 2.4 files.

### Handoff (2026-12-05, paused at Eric's usage pause)

- **State.** Part C families code on tmle `claude/project-thread-nzzhpp` at a0c21e0227: 2.1, 2.2, 2.3, 2.5, 2.7 and ranking done; 2.4 done; the targeted run (those 5 modules, 318 tests) passed at a0c21e0227. No tmle PR open (the families PR waits for its Python studies).
- **Running jobs.** None (no Part C study has run).
- **Open decisions.** None. For the implementation review: the 2.3 variance deviation (above) and the shared-test edits (DR17 growth test; FAMILY_REFUSALS/TEXTS entries for continuous_survival and continuous_longitudinal removed).
- **Next step (when the pause lifts).** Run mypy on src (not yet run on the 2.4 files); then docs (plan section 6; the validation-methods.md sentence saying a continuous-time survival fit's balance carries no bands is now stale), implementation review, P0-C, declaration, study review, brief, runners, registration, families PR; then the designs PR (2.6).
- 2026-12-06: row taken over by thread "Finish X132 Part C". mypy on src clean (342 files), ruff clean at a0c21e02. Part A/B runner branches (x132-run*, p0*, partb-*) checked: results already on main through #998 and #1003; the unmerged ones are checkpoints or Part A branches squashed into #998. None matter; all can be pruned. Implementation review of the families PR started.
- 2026-12-06: Part C docs (tmle ht43c5 after a0c21e02): validation-methods "The remaining families" table and the continuous-time survival band paragraph, refusals row, roadmap X132 Part C paragraph, mediation / adaptive-tmle / continuous-time survival and longitudinal reference lines, user guide (assessment, methods-learners). docs_impact passes with waivers in `pr-body-C.md`; prose ledger clean; doc link/prose/capability tests pass. Found owed: plan C omits the X130 `learner-assessment-families` slope regeneration for laws S and CS (family_regen.py says "laws S and CS keep their slopes until X132 Part C"); Part C's members grow those fits' calibration family, so their `__slope` keys need the same targeted rerun as Part B.
- 2026-12-06: implementation review C (`impl-review-C.md`): merge after fixes, 1 major (censoring-row bands miscalibrated on heavy censoring, unseen by P0-C's planned cell; one switch for both row kinds), 5 minor, 1 nit. The 2.3 variance deviation was judged right and stands. Remediated in tmle (next commit on ht43c5): per-kind `_IPCW_FORM`, CL memory bound, required step-record fields, g-omitted mutation asserted, docstrings, label-reading eligibility declared in the docs. Plan C rev C5: 5.2 gains a heavy-censoring band row (per row kind) and a CL endpoint row; section 7 gains the X130 families slope regeneration (laws S, CS). Repeat review next.
