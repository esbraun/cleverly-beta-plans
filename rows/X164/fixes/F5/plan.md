# X164-F5 fix plan: horizon-5 LTMLE/SDR under-coverage under the default cumulative bound

Base: origin/main 828bb2c7. This row blocks release 0.2.11.

## 1. Defect (two lines)

With the default cumulative bound `g_bounds=(0.01, 1.0)` and a misspecified Q, the shipped plug-in IC
omits the first-order term (1 - g/g_b)(Q* - Q0) on clipped rows. Coverage of `ey[never@t=5]`
holds at about 0.92-0.93 (SE ratio about 0.91, |bias|/sd about 0.1) and does not improve with n, because the clipped share is fixed at about 6% while the bound is fixed at 0.01.

Evidence (rows/X164 A1 and q05, law `_law5`, in-sample, n=32k, same draws): default bound gives
coverage 0.926 and SE ratio 0.914. A bound of (1e-6, 1) gives 0.953 and 1.016. 5-fold: 0.915 -> 0.940.
The LTMLE deficit, max(1 - SE ratio, |bias|/sd), is 0.24 / 0.150 / 0.108 / 0.108 at 2k / 8k / 32k / 128k.
Adding (1/g - 1/g_b)(Y - Q) to the IC overshoots (q05c), so a one-line IC patch does not fix it.

## 2. Candidates

**(a) Linearized-variance correction for GLM nuisances.** Add the delta-method term for the bound's
effect through a parametric g. Merit: low. It fixes the variance only for GLM g, while the default stack
is a Super Learner. The bias term (target is psi(g_b), not psi0) stays, so |bias|/sd about 0.1 remains
at 32k. Cost: high (per-node score Jacobians for every learner, SDR as well as LTMLE). Reject.

**(b) n-rate default cumulative bound.** Let the bound shrink so the clipped share tends to 0 and the
omitted term becomes o_p(n^-1/2) wherever positivity holds. Merit: high, and it attacks the cause.
- Rate: the Gruber, Phillips, Lee, van der Laan (2022, Am J Epidemiol) rule 5/(sqrt(n) ln n) is already shipped for point treatment as `g_bounds="auto"` (`resolve_g_bounds`, Kish n for weighted fits).
- Form: **min(0.01, 5/(sqrt(n_eff) ln n_eff))**. The pure rate is 0.0147 at n=2000, tighter than today. The two cross at n ≈ 3,700 (0.0114 at 3k, 0.0095 at 4k). The rule's values:

  | n | bound | A1 never rows clipped at t=5 |
  | --- | --- | --- |
  | 2k | 0.01 (cap; the pure rate would clip about 18%) | 6% |
  | 8k | 0.0062 | 1.6% |
  | 32k | 0.0027 | 0.05% |
  | 128k | 0.0012 | 0% |
- The cap has three effects:
  - Fits at n ≤ ~3,700 stay byte-identical, so the 2k "no worse" line holds by construction.
  - The bound is never narrower than `DEFAULT_STUDIED_CUMULATIVE_G_BOUNDS`, so the `_support` truncation gap (INFERENCE_GAP) never fires on the default.
  - The default never clips more than today's.
- max(0.01, rate) is rejected: it widens clipping at small n, changes every small-n artifact and marks those fits experimental.
- Horizon scaling (e.g. rate^(K/2) or rate/K): no theory backs it. The bound acts on the cumulative product, which is the quantity whose inverse enters the IC, so K is already priced in. Rejected unless the research thread finds a source.
- Cost: low code. The footprint is in section 3.

**(c) Full-refit bootstrap.** This already ships on LTMLE/SDR (`n_bootstrap`, `bootstrap_resampling`, percentile/bca, refused with `repeats>1`) and is validated by full-refit-bootstrap-and-derived-contrasts at n=2000.
- Merit: it captures the SE shortfall at fixed g_b. It still centres on psi(g_b), so the bias part remains.
- Cost as a default: B ≈ 200 refits per fit, about 1000 s at 32k in-sample. Unacceptable as a default.
- Keep it as the documented opt-in. Do not change it.

**(d) Status downgrade when the bound binds.** Merit: honest labelling, but it fixes no numbers on its own. Needed as the guard where (b) cannot help: small n, near-violations, and user-set wide bounds.
- New status `truncated_cumulative_plugin`.
- Trigger: the max clipped share over scored nodes (`LongitudinalResult._max_truncated`) is greater than `_TRUNCATION_WARN_FRACTION` = 0.05. Using the same number keeps the existing PositivityWarning and the status in step.
- Interval: shown with the label (decision for Eric below). The status text names the omitted term and points to `n_bootstrap` and a wider `g_bounds`.
- Applies to user-set bounds too. The defect depends on the bound binding, not on who chose it.
- Precedent: `trimmed_ratio_plugin` (`_trimmed_status`, roadmap F30), which withholds the interval and keeps the plug-in as a diagnostic.

**(e) Something better? Collaborative/adaptive bound selection** (Ju, Schwab, van der Laan 2019, positivity-C-TMLE; Bembom & van der Laan 2008). These choose the bound by a CV bias-variance criterion. They have better finite-sample merit than a fixed rate, but there is no longitudinal implementation and no shipped theory for the resulting interval, and the cost is high (a C-TMLE over K nodes). Roadmap only; extend F33.

**Literature task for the local research thread (must read sources):**
1. Gruber et al. 2022, to confirm the exact rule text and section, its stated scope (point treatment, ATE), and whether it is stated in n or effective n.
2. The ltmle R docs/vignette, to confirm `gbounds` default c(0.01, 1) applies to cumulative g and that no n-rate exists there.
3. Any longitudinal or cumulative n-rate rule (I know of none).

The rule in (b) is then an extrapolation of a point-treatment rule. The docs must say so, with the A1 study as its evidence. Missing theory blocks only that claim, not the method.

**Recommendation: (b) as min(0.01, rate), plus (d) as a shown-with-label guard, with (c) as the documented opt-in.**
This matches the reviewer's (b)+(d) recommendation.

## 3. Footprint

Sweep over 227 manifests: 85 study modules call longitudinal estimators.

**Unmoved by (b): explicit bounds.**
- 1e-8 (G_BOUNDS/NO_TRUNCATION): canonical_ltmle, ltmle_crossfit, longitudinal_sdr, longitudinal_msm, categorical_longitudinal_common, long_horizon_common, weighted_longitudinal*, known_node_mechanisms, survival_node_bounds, _option_trim/markov laws, _isotonic_binding_law, clustered_few_cluster_tmle.
- 1e-3: mtp_* (pricing, tuning, boundaries, longitudinal_mtp), hazard_multinode, eliminated_competing_events and separable_effects (G_BOUNDS passed at lines 248/272 and 183), mtp-policy-variance (pricing/boundaries G_BOUNDS).
- (1e-6, 1): _inverse_weight_longitudinal_laws.
- Explicit (0.01, 1.0): canonical_sequential_baselines (8k), longitudinal_incremental_common (96k / 80k / 8k, IPSI), survival_dr_tmle (4k), _option_trim_hazard_law, categorical_incremental_common (8k), longitudinal_repeated_crossfit (8k). Explicit tuples do not move under (b). Decide per study whether they should switch to "auto" (not required; leave them).

**Unmoved by (b): default bound with n ≤ 3,700** (identical by the cap). continuous-time-longitudinal (1000), deep-ltmle-stack (2000), hazard-msm and hazard-time-varying(-multinode) (2000), learned-regimen-ltmle (2000) and its three-node variants (3200), point-treatment-survival family (2000), refuter-calibration-band (2000), refuter-calibration-longitudinal (1000), replicate-weight-ltmle (2480; Kish n is lower), structural-nested-mean (2000), survival-ctmle (1000), blip-projection-ladder (1000), option-stopping (2000), point-mtp-tuning (2000).

**May move under (b)** (default bound and n > 3,700). Only rows with scored cumulative g < 0.01 change:
1. parametric_gformula_study (n=8000; shared-target LTMLE and IPSI via `common`, which carries no g_bounds). Bound 0.0062.
2. blip_projection (n=4000 and N_LARGE 16000; BlipProjection default; known weights). Bound 0.0094 / 0.0036.

Both the tutorial notebooks and the fast unit tests mostly use n < 3,700. Any unit test that pins a default-bound value at large n, or the literal `(0.01, 1.0)` default repr, moves: grep `DEFAULT_LTMLE_G_BOUNDS`, `DEFAULT_LONGITUDINAL_G_BOUNDS` and "(the default)" in tests. Expect about 5-15 edits.

**Moved by (d):** only labels on fits whose clipped share is above 5%. Numbers are unchanged if the interval is shown.
- Candidates are studies that read `inference_status` on longitudinal fits with binding bounds: canonical_sequential_baselines (explicit 0.01), canonical_parametric_gformula, canonical_structural_nested_mean, few_cluster_*ltmle (check bounds).
- 1e-8 and 1e-6 fits never trigger it.
- Unit tests that assert status values on positivity-stress fixtures may also move.
- Registry: add a `STATUS_RECORDS` row; `tests/unit/test_inference_status_registry.py` checks Literal/table agreement.

**Confirming the footprint (PR 1, about 1 core-h):** a dry-run script refits replicate 0 (plus 4 more seeds) of each cell of the 85 studies under the new code and diffs the estimate, SE and status against the artifact.
- Any change in the "may move" list means regenerating that study. Expect 0-2 studies.
- parametric_gformula has 10 draws, so it is cheap. Blip-projection at 4k/16k with 10-fold SL is moderate: about 2-6 core-h if it moves.

**Docs moved:** longitudinal-tmle.md (bounds section), validation-grid.md (new row plus the F5 note), evidence.md if it lists the default, roadmap.md F33 (line ~2671, table ~215), `_support.TRUNCATION_LONGITUDINAL_ALTERNATIVE` text, summary "(the default)", and the docstrings of LTMLE/SDR/IPSI/SequentialIPW/SurvivalDRTMLE/SurvivalCTMLE/BlipProjection, data.py:2560 and data/weighting.py:104.

## 4. Declared check study: `cumulative-bound-rate` (new; tier per tests/tiers.py)

Law: `_law5` (A1), promoted from rows/X164/probes into `tests/studies/evidence/`. A near-violation variant, `_law5_nv`, has cumulative weights > 1e3 at t=5 (g floor 0.06 instead of 0.1). Estimators: LTMLE and SDR, in-sample and 5-fold, the default stack as shipped.

| cell | n | arm(s) | bounds | R | core-h |
| --- | --- | --- | --- | --- | --- |
| C1 | 32k | sparse | new default | 2000 | 2000 x (5+25) s = 16.7 |
| C2 | 128k | sparse | new default | 2000 | 2000 x (20+100) s = 66.7 |
| C3 | 32k | dense control | new default | 1000 | 8.3 |
| C4 | 8k | sparse | old vs new, paired | 3000 | 3000 x 2 x 7.5 s = 12.5 |
| C5 | 2k | sparse | identity check only | 0 fits | 0 (unit witness proves byte-identity) |
| C6 | 8k | near-violation | old vs new, paired | 1000 | 4.2 |
| C7 | 32k | near-violation | old vs new, paired | 1000 | 16.7 |

- Total about 125 core-h, about 4 h on 32 cores. Run a pilot first (R=200 in C1/C2, about 8 core-h) and stop early if the 32k SE ratio is below 0.97.
- Pass line, from X164 findings-review-3:
  - C1/C2: `ey[never@t=5]` and the contrast cover ≥ 0.935 (MCSE 0.005 at R=2000), the SE ratio's 99% bootstrap CI lies inside [0.93, 1.07], and |bias|/sd ≤ 0.1. The 99% half-width at R=2000 is about 0.04, so the point ratio must land in about [0.97, 1.03]; q05 at (1e-6, 1) gave 1.016.
  - C3: unchanged within 2 MCSE versus the A1 dense cells.
  - C4/C6/C7: coverage and RMSE of new are no worse than old by more than 2 paired MCSE.
  - C5: byte-identity.
- Risk: at C7 the new bound (0.0027) admits weights up to about 370 and RMSE may rise. If C7 fails, (d) labels those fits, and the claim in the docs is limited to laws that pass.
- Seeds: new block 300000+ (disjoint from the A1 blocks 200k-291k, 1000-1199 and 99k).

## 5. Implementation (PR 1: rule + status + witness + docs)

1. `utils/bounds.py`:
   - `resolve_cumulative_g_bounds(spec, n, *, weights=None)`. "auto" resolves to (min(0.01, 5/(sqrt(n_eff) ln n_eff)), 1.0) with Kish n_eff, sharing the helper with `resolve_g_bounds`.
   - Tuples pass through unchanged.
   - Remove `DEFAULT_LTMLE_G_BOUNDS`.
   - Remove the IMPLEMENTATION_GAP refusal of str (F33 partially closes).
   - Other strings stay refused with a message.
2. `longitudinal/estimator.py`:
   - Change the constructor default to `g_bounds="auto"` (base 6115, LTMLE 11303, SDR 11643, IPSI 11969, `_Baseline` 12256).
   - Pass n at line 8072 and in `preflight_known_mechanisms` (8038).
   - The truncation curve grid (~14188) keeps tuples.
   - Record the resolved pair on the result (`resolved_g_bounds`) and in the summary. The summary prints "auto -> (0.0027, 1.0)", replacing "(the default)" in `_summary.py:1076`.
   - Cross-fitted fits use the full n, as point-treatment auto does.
3. Same default in drift.py:1684, collaborative.py:1744 and blip.py:901. methods.py:134/1956 maps longitudinal "auto" to "auto", and `DEFAULT_LONGITUDINAL_G_BOUNDS` is deleted.
4. `_support.py`: compare the resolved pair with `DEFAULT_STUDIED_CUMULATIVE_G_BOUNDS`. Because of the cap the resolved pair is never narrower, but the comparison must use the resolved value, not the "auto" string. Rewrite `TRUNCATION_LONGITUDINAL_ALTERNATIVE` to say "keep g_bounds='auto'".
5. `_inference_status.py`: add the `truncated_cumulative_plugin` record (interval "shown", or "withheld" per Eric). `estimator.py` gets a `_cumulative_truncation_status` beside `_trimmed_status`. It fires when `_max_truncated` > 0.05 and holds for any bound source. `_warn_on_truncation` text points to the status.
6. Witness and mutation tests (`tests/unit/test_longitudinal_bounds.py`, fast tier):
   - W1 (fails on 828bb2c7): `resolve_cumulative_g_bounds("auto", 32000)[0] == pytest.approx(5/(sqrt(32000)*log(32000)))`, and the LTMLE default at n=32000 resolves below 0.01. On main, "auto" raises and the default is 0.01.
   - W2: n ∈ {500, 2000, 3600} resolves to exactly 0.01, and a seeded n=2000 fit is byte-identical to `g_bounds=(0.01, 1.0)`.
   - W3 (nonzero witness): on a small exact law with g_cum ∈ {0.004, 0.5} at n=20000 (bound 0.0036 < 0.004), "auto" clips none and (0.01, 1) clips the 0.004 cell. Assert that the estimate equals the unbounded fit and differs from the (0.01, 1) fit by more than 1e-3.
   - Mutation control: monkeypatch the helper to return 0.01 and assert W1 and W3 fail (kept as an xfail-strict pair or a parametrised "mutant" case).
   - W4 status witness: a fixture with a 10% clip share gives `truncated_cumulative_plugin` for both "auto" and a user tuple. At a 1% share the status stays efficient. A mutant threshold of 1.0 must fail it.
   - Weighted: Kish n_eff with uneven weights resolves above the unweighted value.
7. Docs:
   - longitudinal-tmle.md: the bounds section, the rule, its provenance (an extrapolation of Gruber et al. 2022; evidence `cumulative-bound-rate`) and the opt-in bootstrap.
   - validation-grid.md: the new row, plus closing the F5 entry.
   - roadmap.md F33: narrow it to adaptive/collaborative selection, (e).
   - Docstrings per `.claude/rules/docstrings.md`.
   - Run `python -m tests.docs_impact --worktree --body-file <body>` and `nox -s docs`.
   - Add the new evidence module to `tests/docs_map.py` and to a tier list in `tests/tiers.py`, within `tests/ci-budget.json`.
8. Run the dry-run footprint script (section 3). Fix any unit tests whose pinned default reprs or statuses move.

**PR order (0.2.11):**
- PR 1: steps 1-8, with the fast suite green. It ships the rule and the guard. The grid row stays "pending" until PR 2.
- PR 2: the `cumulative-bound-rate` study (law, driver, manifest, artifacts, grid verdict recomputed by the fast suite).
- PR 3, only if the dry run showed movement: regenerate parametric_gformula_study and/or blip_projection, and update their grid rows.
- 0.2.11 ships after PR 2, plus PR 3 if needed.
- If the PR 2 pilot fails, fall back to Option B below for 0.2.11.

## 6. Decision for Eric

- **A. Rate default plus a shown label (recommended).** Fixes the large-n coverage, leaves n ≤ 3.7k byte-identical, labels the residual clip-driven risk, and puts about 125 core-h of study plus 0-2 regenerations on 0.2.11.
- **B. Status downgrade only (withhold the interval when more than 5% is clipped, the trimmed-ratio precedent).** Cheapest, with no study regeneration, but the default still under-covers silently below 5% clipping, and most A1-like fits at every n lose their interval. That is a usability regression and leaves F5 open as a known gap.
- **C. Rate default plus withholding the interval above the threshold.** The strictest. It matches the F30 precedent but hides intervals at small n on laws like A1 (about 6% clipped at 2k), where today's coverage is about 0.92, not broken.

Recommendation: **A**. Withholding (C) is the better choice only if Eric treats 0.92 at a binding bound as unsupported rather than approximate. Either way, the shown/withheld choice is one field in the status record.
