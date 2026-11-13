# Fix-5 progress

One dated entry per step, newest last.

- 2026-11-13: implementation of plan section 8 stages 1 to 4 (rev 3.1 + rev 3.2) on branch
  `claude/project-thread-rjlmr8` of cleverly-tmle (fast-forwarded to `1702164` first). Details
  below; final status of each stage in the last bullet.

  Decisions where the plan was silent, or where the code forced a choice:

  - **Rev 3.2 composition.** `PolicyVariance.interval(center, alpha, reference_df)` returns the
    union of the default Wald interval (with the default's t df when it has one) and the normal
    interval at SE_pw on the same scale; `test()` returns the larger p-value (ties, both
    underflowed far from the null, go to the smaller statistic). On today's identity/normal
    default this is the max-variance Wald interval bit for bit. The record keeps both SEs
    (`influence_curve_std_err`, `policy_weighted_std_err` in `to_dict`/`to_frame`). Fix-3's
    range-logit and t logic are not implemented; a unit test covers the composed half-width
    with a t reference (df 5) and a normal one, on an arbitrary inference scale.
  - **Refusals beyond 4.2**, all INFERENCE_GAP with the default as the alternative: `msm=`
    (rev 3.1), `repeats>1`, censoring, observation weights, mixed nodes, held treatment,
    data-tuned caps, learned regimens, separable effects. None is derived or measured.
    Settings refusals raise at `__init__`; design refusals in `fit` after `_refuse_design`,
    before any learner. `repeats` is checked before `n_folds` so it is reachable.
  - **Natural plan diagonal** = influence-curve variance (`np.var(ddof=1)/n`): a plan that moves
    no dose has ratio 1 and the diagonal form reduces to the curve's variance. Witness 6
    therefore checks `Sigma[d,d]` and `Sigma[d,n]`, not the probe's uncentred `vn_emp`.
  - **Disjoint static plans**: when no history reaches a dose both plans draw (e.g. "always" vs
    "never" at node 1), the carried term is zero and no regression is fitted. Found by the
    categorical static test; before the fix the covariance read nan.
  - **Failed diagonal**: `PolicyCovariance.quadratic` returns nan when a diagonal entry it reads
    is not positive, so a negative (failed) variance cannot enter a contrast through a large
    cross term. Needed for witness 4 with a negative constant regression.
  - **Witness 3** (residual at the observed dose, law B) and **witness 5** (200k law-B draw) are
    not written yet: they need fits on law B under the option at 5,000 / 200,000 rows and a Monte
    Carlo spread; open.
  - **Witness 6**: `tests/diagnostics/fix5_heavy_ratios/probe_variance.csv` holds the probe's
    `vd_base+vd_comdiag` and `cr_base+cr_comdiag` for reps 0 to 23 of
    `b1_pricing_exact_d5.parquet` (the exact-ratio d5 probe, which is what the shipped learner
    reproduces; the plan names `b1_diag_learners.py`, whose draws use learned ratios). Fast tier:
    LTMLE rep 0 and SDR rep 0; `run.py --probe` refits all 48. Verified exactly (rel <= 3e-16)
    on three draws during implementation.
  - **Witness 14**: unreachable as written (`repeats>1` needs `n_folds>1`, both refused); the
    median rule refuses the policy rule, tested.
  - **Warning texts (4.4)**: only `_POLICY_IN_USE_NOTE` ships, as a `policy_variance: bool`
    argument. The `"available"` advice is deferred to stage 6. Prepared texts:
    - available: "For a modified treatment policy, variance='policy_weighted' adds a standard
      error that reads the ratio at each row's policy dose and reports the larger of the two.
      It is validated only on the rows the support label names; on those rows it covers
      <reading>, where the BCa interval covers 0.908 to 0.923. See
      result.diagnostics.influence()."
    - in use (shipped): "The estimate is driven by few rows; the interval uses the larger of the
      influence-curve and policy-weighted variances. See result.diagnostics.influence()."
  - **Quadrature breaks**: `law_b_moments` adds breaks at `0.9 u` (p1 support top), `d_p3(0)`
    (p3 support bottom), and the points where a policy dose crosses a ratio jump (`0.5`, `5.5`
    for p4, `u - 2` for p2). Without them the diagonal form missed the moments by 2e-4 (p1, p4)
    and 3e-6 (p2, p3); with them it meets them to 1e-15. The probe `kappa_b_quad.py` lacked the
    p1 and p3 breaks, so its p1 to p3 kappas move slightly (see `quadrature.csv`); p4 is
    unchanged (3260.86, 2764.97).
  - **OracleRatio** went into `tests/studies/mtp_boundaries_common.py` (a study helper, not a
    test or an allow-list). Column order verified with a spy: node 1 `[A1, W1, W2]`, node 2
    `[A2, W1, W2, L2, A1]`.
  - **Thread limit (found in testing).** The HGB variance regressions ran with an unlimited
    OpenMP pool; beside busy processes a 1,000-row law-B fit took 174 s (0.7 s idle) and a
    5,000-row fit 2,339 s. They now run under `cleverly.learners._threads.thread_limit()`, like
    the nuisance fits; the probe draws still reproduce to 1e-10.
  - **Witness 5** shipped: seed-1 200,000-row law-B draw, `n Sigma[p4,p4]` = 3.205 against the
    quadrature 3.1356, MC SE 0.05 declared from seeds 1 to 3 (3.205, 3.237, 3.142); the curve's
    variance on the same draws read 3.60, 3.50, 2.69. About 25 s in the fast tier.
  - **Witness 3 not shipped: as specified it cannot pass.** On a 5,000-row law-B sample (correct
    outcome, exact ratio), both readings of the mutation (node residual against `Q_t` at the
    policy dose; or the final pseudo-outcome replaced by `Q_T` at the policy dose) move
    `n Sigma` by 1.4 to 1.7% for p1 and 2 to 8% for p4, while the across-sample SD over 8 draws
    is 1.5% (p1) and 7% (p4). Needs a plan decision: a paired criterion, a different mutation,
    or dropping the witness.
  - **Guard constants not added.** `BELOW_TAIL_SIZE` / `WALD_GATED_CELLS` /
    `TAIL_SIZE_NOT_COMPUTED` need the law-P tail sizes, and `law_p_moments` (numpy re-fit of the
    LTMLE/SDR own curves on 10^7 rows, 10^8 draws) and the law-B own curves of the primary and
    calibration learners are not written. Law-B EIF tail sizes are pinned in `quadrature.csv`
    (p1 ate 64, p2 255, p3 223, p4 52,158 / ey 44,224, p5 ate 3,120 / ey 2,357; orders 40 and 80
    agree to every digit). `tests/canonical/` untouched.
  - **Diagnostic.** `run.py` writes `reading.csv` (the 2.1 table, rebuilt exactly from the
    committed parquets), `quadrature.csv`, `diagonal.csv`; `--probe` refits the 48 draws.
    Probes 1, 2, 4, 5 and 6 (BCa numbers, learner screen, held-out preview) are not reproduced:
    their scripts live in this private repo and were not ported.
  - **Tests run.** test_policy_variance (72), test_mtp_tail_size, test_heavy_ratio_reading,
    test_mtp_boundaries_design: pass. Targeted existing files (serialization, sparse influence,
    refusal codes/paths/names, support rows/key/label/surfaces, option support, red-cell ledger,
    pricing and boundaries design, longitudinal summary/check summaries, contrasts, band
    defaults, MTP targeting/compositions/reading, ratio trim, fit configuration, SDR e2e and
    construction, Gateaux MTP, mixed node, documentation API, summary contract): no failure in
    the 90% that ran before the 7,000 s cap; mixed node, documentation API and summary contract
    re-run separately and pass; `nox -s docs` (-W) succeeds. The capability-row sweep is too slow here (first 30 cases pass in
    100 s); left to CI. ruff format/check over the tree and mypy clean.
- 2026-11-13: commits 863944e, e461317, 23abfc5, cfe15bd, c4ce9d0 pushed to
  `claude/project-thread-rjlmr8`. Stage 1 done except witness 3; stage 2 done for law B's EIF,
  open for own curves and law P; stage 3 OracleRatio done, guard constants open; stage 4 done
  except the probe re-runs.
- 2026-11-13: rev 3.3 witness 3 written (48f7258, pushed). 3a: exact-law `policy_residual`
  defect (each node's residual against its regression at the policy dose) moves the p4 diagonal
  form by +2.7% (3.1356 -> 3.2207): asserted > 1%. **p1 moves only +0.33% exactly, below the
  plan's 1% floor; not asserted, not adjusted; needs a plan decision** (the 1.5% the plan quotes
  was the sample move, not the exact one). 3b: on the fixed 5,000-row law-B sample (seed 1) the
  same mutation of the shipped code moves p1 +1.4% and p4 +7.9%, natural unchanged: asserted
  > 0.5% with 3a's sign (positive). Sign agrees for both plans.
  Stopped there: the stage 2-4 leftovers (numpy own-curve refits for law P on 10^7 rows and
  10^8 draws, law-B own curves by population normal equations, guard constants, probe 1/2/4/5/6
  reproductions, the 50-draw route pilot) and stage 5 (study module, design test, learner
  screen, pilots, timings, runner brief) were not started in this session.
