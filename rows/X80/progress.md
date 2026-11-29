# X80 progress

One dated entry per step, newest last.

- 2026-11-29: row opened.
- 2026-11-29: own thread "Plan X80 ratio trimming on hazard path" took the row. Code read in the
  cloud: lmtp 1.5.4 (`.trim` acts only on the iterated-mean density ratios, `utils.R:41-42`,
  `density_ratios.R:21`; no hazard model), survtmle 1.1.3.9000 (`gtol`, a fixed lower bound on
  `g` and on the censoring survival `G_dC`, `censoring_estimate.R:243-246`,
  `treatment_estimate.R:176-182`), concrete 1.1.0 (`MinNuisance`, a lower bound on the
  clever-covariate denominator, `formatArguments.R:49,171-177`). None trims by a quantile. Paper
  read requested from the local research thread.
- 2026-11-29: plan rev 1 (`rows/X80/plan.md`): the `lmtp` per-node trim carried to the hazard
  clever covariate as a capped-factor function of the arm; new study `option-ratio-trim-hazard`;
  separable regimens refused. Plan review starts on rev 1 while the paper read runs; the read is
  folded in rev 2.
- 2026-11-29: local paper read merged (plans #932, `rows/X80/sources.md`): no source defines a
  quantile trim of the hazard weight. Plan review of rev 1 (`plan-review.md`): amend then
  implement, 1 blocker (path-engine slot weight dropped the future policy mass), 3 majors.
  Rev 2 resolves them and folds the read in; a narrow repeat review follows.
- 2026-11-29: repeat review of rev 2 (`plan-review-2.md`): amend then implement, 0 blockers,
  2 majors (path-engine identity stated for the slot instead of the prefix-class sum; D2
  underpowered with no exit for a suspect). Rev 3 resolves all seven findings; a narrow third
  review follows.
- 2026-11-29: third review of rev 3 (`plan-review-3.md`): no blocker or major; two minors and two
  nits fixed in rev 4. The plan review loop is done; implementation starts on cleverly-tmle
  `claude/project-thread-0era73`.
- 2026-11-29: stage A implemented on cleverly-tmle `claude/project-thread-0era73`, pushed:
  d7cb18b (src), 308c40b (hand-construction tests, R-d1 pin, X33 hazard case), 2e462ec (law LH
  quadrature witness), c027d16 (sweep kind `ltmle_hazard_ratio_trim`, plot family
  `hazard_ratio_trim`). Every hazard trim composition reads experimental (support reason names
  `ratio_trim=True`); no G65 rows.
  - Decisions: checks 1-4, 6-9 in a new `tests/unit/test_longitudinal_ratio_trim_hazard.py` with
    laws in `tests/unit/_hazard_ratio_trim_support.py` (not inside
    test_longitudinal_ratio_trim.py, already long); moved = touched & capped product > 0,
    mirroring implied_cumulative; `trimmed_weights` returns None when nothing moves, so the fit
    is bit-identical to untrimmed (check 4); separable refusal raised right after
    `_refuse_separable` at the `resolve_separable` call site, before any learner;
    `ratio_trim.path_densities` exposed for the 1e-15 pin against `PathSlots.q`;
    `_share_trimmed` reads the fit's scored nodes; check 5 fits each gated regimen alone,
    because a joint one-step walk of always+policy+never on the trimmed W-blind law crawls
    (relative score 3.6e-6 after 20000 steps: the untrimmed policy covariate is 0.7 always +
    0.3 never, and the trim breaks that collinearity only on a thin band of W). Stage B's
    study must fit the gated regimens separately or accept a slower one-step fit.
  - Plan corrections: the interval refusal of a trimmed fit on the plots is a ValueError from
    `influence()` naming ratio_trim=, not a CapabilityError (the forest and curve draw points;
    `curve(band="multiplier")` says the fit holds no multiplier band). The backward-pass
    `node_ratio` exists only for an MTP plan (`node_ratios` returns None otherwise), so the
    backward engine fixture fits the static, policy and an MTP regimen together. Covariance
    of a trimmed fit = `np.cov(curves, ddof=1) / n`.
  - Mutations, all in memory (exec of edited source, or monkeypatch); no file mutated on disk,
    so no copy/sha256 was needed. Each fails its check:
    cumulative_trim, not_carried -> held hand check and the LH witness;
    without_censoring, split_caps, full_bound_on_a_policy, policy_flag_of_the_slot -> held
    hand check; threshold from followers only / without zeros -> held hand check;
    observed arm only -> held hand check and LH witness (static and policy);
    future mass dropped -> slot hand check (3b); trimmed_weights None -> LH witness and the
    path/msm engine checks; MTP walk reads untrimmed `_cumulative_with_unbounded` -> mtp engine
    check; backward `clever_weights` untrimmed -> backward engine check.
  - Shared-test edits: `test_hazard_refusals.py` (R-d1 pin -> positive check);
    `test_longitudinal_repeats.py` (X33_OPTIONS `ratio_trim_hazard`);
    `_capability_sweep_support.py` (`fit_hazard_ratio_trim`, KINDS entry with *_READ, *_POINT);
    `test_plotting_result_matrix.py` (family, EXPECTED row, one test). No allow-list edit.
  - Validation: ruff format --check and ruff check over the tree clean; mypy clean (283 files);
    new hazard file 49 passed, witness file 35 passed; capability sweep `-k
    "ltmle_hazard_ratio_trim or fresh"` 16 passed; test_sweep_coverage.py 10 passed; related
    run (plotting matrix, both ratio-trim test pairs, option design, hazard refusals/views/
    cells/msm/mtp/multinode/node bounds/pooled/time-varying (+multinode)/targeting/law/
    mutations, separable, longitudinal msm and policy msm, repeats, support rows, capability
    predicates, documentation capability map, refusals, study provenance) with -n 4: 3555
    passed. Not run: full/fast suite, `nox -s docs`, the sweep's mutation parametrizations
    over every kind.
  - Stale until stage C: `docs/technical-reference/scope-and-refusals.md:213,237` (the R-d1 row),
    `docs/technical-reference/longitudinal-tmle.md:2230`, `docs/roadmap.md:1526`.
- 2026-11-29: implementation review remediated (`impl-review.md` remediation table) and plan rev 5
  written. Pushed to cleverly-tmle `claude/project-thread-0era73`: 63fd51d (under a binding trim
  each regimen is targeted by its own walk on its own initial hazards, both algorithms, shared
  walk and path engine; `msm=` keeps its joint walk), 225b7e1 (H17 and the memory guard count the
  trimmed arrays, 33 bytes per nTU and 8 per nTUJ), 2989a38 (C0 characters in
  `trimmed_level_weights`, plain reason names the hazard models, helper Parameters), 47dd31c
  (path-engine records against the iterated-mean twin with its mutation; no-op on path one-step,
  MTP, backward, `msm=`).
  - `msm=` outcome: not refused. A trimmed one-step three-term working-model fit converges with no
    ConvergenceWarning on the LH quadrature law (W-blind) and at n = 2,000 (correct hazards), and
    on the hand law; pinned in the witness file.
  - Joint always + policy + never one-step trimmed: converges without warning on the law (about
    100 steps per walk) and at n = 2,000 seed 7 with correct hazards and default tol (64 to 81
    steps, 0.6 s). Joint limits equal the alone limits and the declared ones at 1e-8 on one frame.
  - Study helper: one quadrature frame per quantile and cause count, cut at every regimen's
    threshold; one-step `DECLARED_LIMIT` moved by at most 5.1e-8 (frame-dependent at the walk's
    tolerance), per-horizon by under 1e-15; never-treat limits declared; `sample(n, seed)` added.
  - Validation: ruff format and check over the tree clean; mypy clean (283 files). Related run
    with -n 4 (both trim-hazard files, test_sweep_coverage, test_plotting_result_matrix, the
    iterated-mean trim test, witness and design files, every tests/unit/test_hazard_*.py,
    longitudinal msm and policy msm, memory guard, repeats, study provenance, MTP targeting):
    2810 passed, 4 skipped; 1 failure (memory-guard stub `lambda *args` lacked the new
    `trimmed=` keyword, fixed in 225b7e1) and 4 collection errors from running with
    `-p no:warnings` (rerun of test_longitudinal_ratio_trim.py and the guard test: 48 passed).
    Capability sweep `-k ltmle_hazard_ratio_trim`: 15 passed. Not run: full or fast suite,
    `nox -s docs`.
  - Open for stage C: `docs/technical-reference/longitudinal-tmle.md:1678` (H17 row) does not yet
    name the trimmed term; the docs of plan section 7 also state the per-regimen walks.
- 2026-11-29: impl review 2 remediated (table appended to `impl-review-2.md`) and stage B declared
  on cleverly-tmle `claude/project-thread-0era73`, pushed, head c50e270: bbb4ed2 (one-step declared
  limits at 2e-7, `DECLARED_TOLERANCE`; joint always + policy with the policy's threshold `inf`
  equals each alone, and fails under `any` to `all` at `estimator.py:4184`, on disk, restored and
  sha256-verified; never-treat with `inf` would not have pinned it, the two share no arm),
  4fb6b21 (law LH: the 16 study settings, per-node trimmed shares, 0.99 W-blind limits,
  `influence_sd`), c50e270 (record, properties, pilot script, `regenerate.py` with D1 to D3,
  README, descriptions, design test). Plan rev 5 section 5 reworded in place (step size as the
  cause; D1 at 2e-7 in one step), not committed.
  - Declaration decisions: families renamed `hazard_trim_point`, `hazard_trim_necessity`,
    `hazard_trim_reported`, because `descriptions.PROPERTIES` and `CELLS` are keyed by family
    across studies and the sibling's texts name outcome regressions. Reported: never-treat
    everywhere, the policy's W-blind trimmed fits, 0.99 and untrimmed-correct fits in sample, and
    per-node shares of each regimen in the per-horizon correct fits at 0.95 (in sample and
    cross-fitted) and 0.99 (75 cells in all). Not in `registered()`, not in
    `UNCOMMITTED_MODULES` (verdicts written through the shared `reported_verdicts`, so the
    verdict-writer check needs no listing).
  - Pilot raised from the plan's 200 to 1,000 draws: with the cautious correlation one between
    a family's cells, `property_bias_replicates` at 200 pilot draws gives 2,200 even at zero bias
    and 4,600 at 0.05 SD; at 1,000 draws it keeps R = 1,000 at 0.05 SD. Design review to confirm.
  - Design numbers: always-treat W-blind control at 0.95 is 5.55 SD of its trimmed curve and 1.80
    SD of the untrimmed efficient curve (both above 1.5); at 0.99, 0.96 SD. Family of 12 at
    R = 1,000: 0.9989 at 0.05 SD, 0.970 at 0.08 SD. D2: smallest red 0.1685, power 0.94 at 2,400
    draws, false reading 1.2e-27 at that value (plan's 5.5e-28 was at 0.17).
  - Smoke (2 replicates, 4-vCPU cloud, threads 1): primary phase through `regenerate.py
    --replicates 2` 4.6 s wall; property fits 6.78 CPU-s per replicate for the 16 fits
    (per horizon 0.11 to 0.14 s, one step 0.53 to 0.92 s; cross-fitting adds little with the
    Newton logistic learners).
  - Budget: property phase 1.9 CPU-h at R = 1,000, primary under 0.1, about 2 CPU-h (under 1 h
    on 4 cores with the harness), below the plan's 5 to 12. Pilot (1,000 draws of 16 fits)
    about 1.9 CPU-h. D2 for one red cell, from n = 2,000 timings scaled by 4: about 0.3 CPU-h per
    horizon, about 2 CPU-h one step.
  - Validation: ruff format and check over the tree clean; mypy clean (283 files); design,
    witness, trim-hazard, study provenance, seed roots, sibling design, docs map: 472 passed,
    19 skipped (the pilot readings); method evidence `-k "DeclaredRules or PropertyDifferential"`
    10 passed; evidence property helpers, both limit-coverage registries, runner parity: 423
    passed. Not run: full or fast suite, `nox -s docs`.
- 2026-11-29: design review remediated (table appended to `design-review.md`); cleverly-tmle
  `claude/project-thread-0era73` pushed, head 8f1c709: c591c04 (`node_one_only` mutation control
  of the held hand check), 8f1c709 (declaration: no finite-sample owner-row end, every red gated
  row a defect suspect; D2 *no bias at 4n* reading; primary truth row gated and named, 17 gated
  rows; control-limit check at 5 SE with sign, post-run and pre-read in the design test; node-2/3
  share cells dropped, 57 property cells; per-horizon limit "fixed by the walk"; plug-in
  diagnostics and the 3.2 SD probe gap stated). Plan rev 5 section 5 rewritten in place, not
  committed.
  - Numbers: 13 gated positives 0.9988 at 0.05 SD, 0.967 at 0.08; family false red (13 positives
    + 4 controls with limit checks) 0.0012 and 0.033; limit check 1 - 5.7e-7 on its limit, 0.90 to
    0.118 SD offset; D2 shrinking 0.935, no bias at 4n 0.935 for a chance red, false 1.2e-27.
  - Validation: ruff format and check over the tree clean; mypy clean (283 files); design,
    witness, trim-hazard, study provenance, seed roots, registry: 581 passed, 24 skipped (pilot
    and post-run readings); method evidence `-k "DeclaredRules or PropertyDifferential"` 10
    passed; S3 and pre-read exercised on temporary fake tables (on-limit passes, wrong sign and
    far offset fail; files removed); 2-replicate primary smoke into scratch wrote 6 artefacts and
    a manifest (truth row red at 2 replicates, as the README says). Not run: full or fast suite,
    `nox -s docs`, pilot, declared run.
  - Open: the sibling `option-ratio-trim` `regenerate.py` carries the same finite-sample
    owner-row text (out of scope; ask for the coordinator).
- 2026-11-29: design review 2 remediated (table appended to `design-review-2.md`). cleverly-tmle
  `claude/project-thread-0era73` was pushed; the head is 9e604b0.
  - The control-limit check is now the positives' equivalence about each control's exact limit
    (0.25 SD margin, 99%). It is a conjunct of the control's `passed` and the `limit equivalent`
    clause of `PROPERTY_RULES`. A fake-table test shows that a control off its limit is red in
    `passed` and in `gating_findings`.
  - Rule (i) sizes 17 checks: the 12 positives, the primary and the 4 controls as their own
    group. Rule (iv) puts a joint 0.95 floor over the controls. At 0.05 SD the rule gives
    R = 1,200, up from 1,000, for every cell and the primary.
  - Family false red: 1.1e-4 at 0.05 SD and 0.0078 at 0.08 SD (0.0015 and 0.043 at
    R = 1,000).
  - Pre-read: a 0.12 SD ceiling on each control's offset. Below it the rule only raises R, and it
    is met by 4,600.
  - D2 reads a red control's offset; its numbers are restated at R = 1,200.
  - `node_one_only` now runs on both algorithms, and the node-1 scope is in plan sections 1 and
    3.
  - Plan rev 6 rewritten in place, not committed.
  - Validation: ruff and mypy clean. 603 passed, 21 skipped across the design, witness,
    trim-hazard, provenance, seed-roots, registry and docs-map tests. Method evidence
    DeclaredRules/PropertyDifferential: 10 passed. 2-replicate primary smoke OK. Not run: the
    fast or full suite, `nox -s docs`, the pilot and the run.
  - Open: a clause-binding row for `limit equivalent` at registration.
- 2026-11-29: design review 3 remediated (table appended to `design-review-3.md`). cleverly-tmle
  `claude/project-thread-0era73` was pushed; the head is f657097.
  - S1: the pre-read caps the pilot rule at `R_MAX` = 4,600, declared in `regenerate.py`. A
    count above it, or no count, is a finding before the run with the ceiling's end. "Always
    met" is reworded in the declaration, the README and plan 5. The design test asserts the cap
    and pins synthetic, uncommitted pilot tables: ±0.04 SD gives 3,000, ±0.05 SD 18,400 (a
    finding) and ±0.06 SD no count. R = 1,200 and the gated figures are unchanged.
  - N1: plan section 8 registers the `clause-bindings.csv` rows for every clause used,
    `limit equivalent` included, at registration.
  - Plan Rev 6 rewritten in place, not committed.
  - Validation: ruff and mypy clean. 452 passed and 21 skipped across the design, provenance and
    registry tests. The 2-replicate primary smoke was OK. Not run: the fast or full suite,
    `nox -s docs`, the pilot and the run.
  - Open: the clause-binding rows at registration (plan 8).
- 2026-11-29: design review 4 (`design-review-4.md`, narrow: the pilot cap) found nothing: queue
  as is. Plan Rev 6 is final for the run.
  - Placement: cloud (about 4.3 CPU-h, about 2 to 2.5 h to a pushed result on 4 cores; the local
    queue holds items 62 to 66). Brief `runner-brief.md`: stage 1 pilot in 40 blocks of 25 draws,
    summary committed, design test pre-read (stop on any failure); stage 2 the declared run at
    f657097 plus the pilot commit.
- 2026-11-29: cloud runner ran the pilot (dc1e5cda, 1,000 draws, design pre-read passed, R stays
  1,200) and the declared run (7a70fa58, exit 0, 37 min on 4 cores). All 57 cells and the primary
  pass. The runner needed `PYTHONPATH` at the repo root for the pilot command (brief gap; nothing
  else changed). Scratch: /root/.cache/cleverly/runs/option-ratio-trim-hazard/cb6cfaf73061.
  - Registration and docs 194d132: record registered, G65 rows (no learner pin: the study's
    learner is a test-only class; limit text states the scope, as G63), evidence page, grid row,
    matrix link, clause bindings (4), stage C docs, X80 delivered.
  - Implementation review 3 (`impl-review-3.md`): 2 blockers (evidence-test family sets; share
    truth keys missing the quantile), 3 minors; fixed in be1e29a; review 4 (`impl-review-4.md`):
    merge, 0 findings. Main merged (075e3e5). PR cleverly-tmle #892 opened, assigned to Eric.
