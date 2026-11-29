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
