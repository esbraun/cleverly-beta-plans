# Fix-8 Part E review: `ratio_trim=` on LTMLE and SDR (implementation and pre-queue design)

Reviewed 2026-11-13. Code: cleverly-tmle `fix8-part-e` at `6d7f515` (base `776e367`). I read it
from a snapshot at `/tmp/claude-0/fix8-E-review/src` and ran it with the main venv and
`PYTHONPATH=<snapshot>/src`.

Inputs:

- plan rev 2.1, sections 2.5, 3.6, 4 (row E), 5.0, 5.6 and 6;
- `plan-review.md`, major 9 (point only, `learners=` pinned, interval withheld);
- the last Part E entry of `progress.md`;
- `guide/studies.md` and `guide/science.md`.

## Verdicts

- **(A) Implementation: pass.**
  - The exact witness holds at 1e-8. Its term is nonzero (the trimmed W-blind limit is above
    0.01), and the untrimmed W-blind fit is exact, so the term belongs to the trim.
  - The interval is withheld (`std_error` raises `CapabilityError`).
  - The support key keeps trimmed fits experimental, and untrimmed fits stay `G01`.
  - Docs are accurate. Compatibility and docstring rules: no finding.
  - One nit on what the exact witness exercises (n1).
- **(B) Study design: queue.** No blocker and no major.
  - Gated cells: 6 bias positives and 2 controls, all at R = 1,600 on one stream.
  - At the pilot biases the 6 positives pass jointly with probability 0.99999999. Even if every
    positive sat at 0.10 SD, the joint probability would be 0.998.
  - Control power is 1.0.
  - Two minor reading points (m1 and m2) belong to the registration, not to the declaration.

## Gated cells

Probabilities come from `repeated_sizing` at R = 1,600. Standardized bias uses the empirical SD
of the estimates, which is what the verdict reads.

| cell | role | rule | pilot bias (SD) | pass probability (pilot / at 0.10 SD) | control power |
| --- | --- | --- | --- | --- | --- |
| `trim_point/ltmle_in_sample` (q = 0.95, correct Q) | positive | bias equivalent at 0.25 | 0.0026 | 1.0000 / 0.9997 | - |
| `trim_point/ltmle_stacked` | positive | same | 0.0051 | 1.0000 / 0.9997 | - |
| `trim_point/sdr_in_sample` | positive | same | 0.0010 | 1.0000 / 0.9997 | - |
| `trim_point/sdr_stacked` | positive | same | 0.0016 | 1.0000 / 0.9997 | - |
| `trim_necessity/ltmle_untrimmed` (W-blind Q, correct g) | positive | same | 0.044 | 0.99999999; **the smallest margin** | - |
| `trim_necessity/sdr_untrimmed` | positive | same | 0.018 | 1.0000 | - |
| `trim_necessity/ltmle_trimmed` (W-blind Q) | control | bias beyond 0.25 | 1.95 (exact 0.0679 in outcome units) | - | 1.0 |
| `trim_necessity/sdr_trimmed` | control | same | 2.50 (exact 0.0832) | - | 1.0 |
| primary (in-sample LTMLE trimmed at 0.95, point only, R 1,600) | gated by the registry | bias | about 0 | about 1.0 | - |

The family-wise false-red chance is below 1e-7 at the pilot readings. The mechanical gate is
`gating_findings` over the 8 gated cells (design test).

## Independent checks (B)

| quantity | declared | independent |
| --- | --- | --- |
| truth, always-treat | 0.5825 | 0.5825. By hand: Q2 = 0.2 + 0.6W + 0.15 L2 and E[L2 \| A1 = 1, W] = 0.4 + 0.3W, so Q1 = 0.26 + 0.645W and E = 0.26 + 0.3225 |
| Q_0.95 of all per-node entries, zeros included | 4.4506 | 4.455 (my Monte Carlo, n = 4e6) |
| Q_0.99 | 10.4896 | 10.51 |
| trimmed share of positive entries at 0.95 | 0.1578 | 0.1578. Units with any trimmed entry: 9.7% |
| control pilot bias against exact (outcome units) | 0.0693 against 0.0679; 0.0845 against 0.0832 | 2.5 and 2.3 MC SE apart. That is consistent with a finite-sample effect of the sample quantile at n = 2,000 and does not change the gate (the controls sit 1.95 and 2.50 SD out, against a margin of 0.25) |

**Positivity.** The product g1 g2 lies between 0.005 and 0.009 at low W, and retention is at
least 0.92, so the untrimmed ratio is bounded by about 220. Its moments are finite, so the
untrimmed positive's bias interval is well behaved. The pilot SE ratio is 0.976 (LTMLE) and
1.018 (SDR).

## Decisions judged

- **Exact limits at the law's own trim quantile, on a quadrature split at the kinks: accept.**
  - The package uses the type-7 sample quantile, which converges to the population quantile at
    root n. The trimmed share has no atom at the threshold (continuous W), so the estimator's
    limit is the population-quantile limit.
  - Splitting the quadrature at the kinks of min(r, Q) reaches 10 digits, against about 1e-4
    unsplit. 40 and 60 nodes agree at 1e-6. The weighted quantile matches at 1e-10, and my
    Monte Carlo matches.
  - The positives' limits are exactly 0 at any threshold, because Q is correct.
- **Control SD units from the pilot SD: accept.**
  - The verdict reads the empirical SD, so sizing in empirical SD is consistent with it.
  - Plug-in units would make the controls look larger (0.0679 / 0.0271 = 2.5 SD), so the choice
    is conservative.
  - The plug-in SE at 0.57 of the spread enters no gated cell. Every gated cell is a bias cell,
    and the trimmed fits publish no interval. `EXACT_BIAS` is published in outcome units, which
    is right.
- **What `G56` may claim, given the plug-in SE at 0.57 of the spread:** the point only. Major 9
  is honoured: the point is licensed only with the `LinearRegression` outcome and pseudo-outcome
  learners pinned, and the interval is withheld. The row must not suggest the plug-in diagnostic
  or `plugin_interval` is usable: plug-in coverage is 0.72 to 0.74 at q = 0.95. See m1.
- **The rev 2 pilot's 0.09 SD positive bias not reproducing: accept.**
  - Correct Q makes the trimmed fit's limit exactly 0 whatever the mechanism, so a true bias
    there would be a code defect.
  - 0.09 SD at R = 400 is 1.8 MC SE, and that pilot used sklearn's penalized logistic.
  - Now 4,000 draws read 0.001 to 0.005 SD.
- **The trim binds: yes.**
  - It moves 15.8% of positive entries, and 9.7% of units have at least one trimmed entry.
  - It changes the W-blind fit from 0.044 SD untrimmed to 1.95 SD trimmed on the same draws.
- **The untrimmed DR positive: accept.** It is the plan's paired positive. Its exact limit is 0
  (W-blind Q with correct mechanisms; double robustness, untrimmed), and the pilot reads 0.044 and
  0.018 SD. It shows that the control's bias is the trim's.
- **R = 1,600 per gated cell: accept.**
  - It meets plan 5.0: bias positives reach 0.9997 at 0.10 SD, and controls exceed 0.9999.
  - No pilot positive exceeds 0.12 SD, so the R rule does not raise it.
- **One shared stream (`le`) for every cell: accept.**
  - `docs/development/method-benchmarking.md` asks for "fixed shared seeds so methods see
    identical draws and paired controls merge by replication index".
  - The `pair_collapse` binding relies on that pairing.
  - The plans guide's "check and control cases get their own cells with distinct seeds" is met:
    each is its own cell. Sharing draws correlates the verdicts and does not bias them.
- **`G56` deferred to registration: accept** (precedent of Parts A, B and D). The planned limit
  text in the README matches plan 3.6 and major 9 ("consistent when", not "if and only if").

## Findings

### Blockers

None.

### Should-fix (major)

None.

### Minor

**m1. The `G56` limit and the evidence page must state what a pinned `LinearRegression`
licenses.**

- The key enforces the learner class, not its correctness. A user's law whose iterated
  regressions are not linear in the history gets a supported trimmed point, and that point
  carries the first-order bias the control measures (about 2 SD here).
- **Smallest fix, at registration:** the limit text says the point is consistent only when every
  iterated outcome regression is linear in the history. It also says the plug-in diagnostic is
  not a standard error: on the pilot it was 0.57 of the spread, with plug-in coverage 0.73.

**Declaration unchanged.**

**m2. Read and narrate the untrimmed default fit's under-coverage on `LE`.**

- On 4,000 draws the reported untrimmed correct fits cover only 0.894 (LTMLE) and 0.903 (SDR),
  with SE ratios 0.936 and 0.949. That is the shipped `G01` path on a weak-support law with
  `g_bounds=(1e-8, 1)`, and it clears the guide's 3,000-draw rule.
- It belongs to the default path, not to the option, and it turns no cell red.
- **Smallest fix, at registration:** the evidence page narrates it as a finite-sample effect of
  the weights. Only call it that after the full-history diagnosis, as Part F did: read a
  larger-n pilot or confirm it with the existing `canonical-ltmle` evidence.

**Declaration unchanged.**

### Nits

**n1. The exact witnesses replace the shipped `trim_ratios`.**

- `fixed_threshold` (`_option_trim_law.py:407-430`) swaps in a test-side re-implementation for
  the limit fits. The exact witnesses therefore exercise `implied_cumulative` and everything
  downstream, but not the shipped per-node trim and running product.
- My mutation E1 trims the cumulative ratio instead of the per-node ratios. My mutation E2 skips
  the trim at node 1. Each fails only `test_the_threshold_reads_every_entry`.
- My mutation E3 keeps the flags right and leaves `cumulative` untrimmed. It passes all 19
  witness tests, but the existing `tests/unit/test_longitudinal_ratio_trim.py` catches it (5
  failures), so the code is covered.
- **Smallest fix:** in `check_sample_threshold`, also assert
  `trim.cumulative == np.cumprod(np.minimum(entries, trim.threshold), axis=1)`. Say on the page
  that the hand-construction test owns the trim itself. **Declaration unchanged.**

**n2. Check the point-only primary against the gate once.** Before the queue run, run
`gating_findings` once against the smoke run's tables. It should return nothing for the
point-only primary truth rows (`point_only_scenarios={"LE"}`), so that registration cannot meet
a surprise red truth row.

## Checks with no finding

- **(A) Witness.**
  - Correct-Q trimmed LTMLE and SDR return the truth at 1e-8.
  - The trimmed W-blind LTMLE error equals sum_t P0[(R~_t − R_t)(Q*_{t+1} − Q*_t)] at 1e-8 and
    exceeds 0.01. SDR misses too.
  - The untrimmed W-blind fits are exact.
  - The shipped mutations fail: a clever covariate without the trim, an earlier trim forgotten,
    and the quantile of the positive entries.
  - Baseline run: design and witness tests, 76 passed in 24 s.
- **(A) Docs.**
  - The remainder sentence and "consistent when" match plan 2.5.
  - The page says the plug-in at 0.57 of the spread "is not a standard error".
  - The 0.99 controls (0.41 and 0.52 SD) are reported because they sit near the floor.
- **(B) Law.**
  - Every iterated regression is linear, so `LinearRegression` is correct.
  - The mechanisms are logistic and are fitted by an exact Newton MLE.
  - `g_bounds=(1e-8, 1)` follows `canonical-ltmle`.
- **(B) Pre-read.** 4,000 draws, numbered 0 to 3,999. The trimmed positives read at most
  0.005 SD.
- **(B) Budget.** About 0.2 CPU-h of fits (14 per replicate).

## Runner commands

```bash
cd <cleverly-tmle checkout at the pushed commit>
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python tests/canonical/option_ratio_trim/regenerate.py --output /path/outside/repo/ort-run-1 --jobs 16
```

- **Before the run:** the run guard needs a clean tree with HEAD equal to its upstream.
- **Outputs:** the artifacts, `manifest.json` and `run.log` are written to `--output` and then
  copied into `tests/canonical/option_ratio_trim/`. Commit all of them.
- **Resume:** run again with a **new** empty `--output`. `--fresh` discards the checkpoints.
  Before a relaunch, move untracked files out of the study directory and check that
  `git status -s` is empty.
- **Cost:** no comparator, under an hour with the harness.
- **Order:** rebase onto the other Fix-8 parts first. The one-line `UNCOMMITTED_MODULES` and
  `SYNTHETIC_MODULES` edits conflict.
