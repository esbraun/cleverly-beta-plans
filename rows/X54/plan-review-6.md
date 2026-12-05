# X54 plan rev 6 (part (l)): review 6

**Verdict: amend then implement.** Rev 6 changes only two things: 5.7, which moves storage and
verdicts to cell moments, and the S-l1 budget. The delta-method variances are correct. The
change from the bootstrap to the delta method is sound on merit: on registered data the two
intervals' upper ends agree to 0.002 in every cell with well-behaved standard errors. Basing the
SE-ratio spread on errors is also correct. The budget arithmetic holds.

Four parts of 5.7 do not yet hold:

- The moment set cannot reproduce the registered failure accounting of a cell that lost fits
  within its bound (B1).
- Test 14's agreement check fails on the registered data as written, and its coverage check and
  mutation witnesses cannot fail for some of the defects they exist to catch (M1, M2).
- The design test of 4 (test 13) reads per-draw pilot values that rev 6 no longer keeps (M3).
- 5.7 does not say how a study with no complete per-draw rows enters the shared driver and the
  fast-suite checks (M4).

Each fix is local to 5.7, test 14 and the lines named below. After the amendment, one short
re-review of 5.7 alone is enough.

Read: plans `rows/X54/plan.md` rev 6 (working tree on `claude/project-thread-9k5z58`; 5.0, 5.1,
5.6, 5.7, section 4 tests 13 to 16, 3.2) and `progress.md` (entries through 2026-12-02 01:5x).
Code at cleverly-tmle `claude/project-thread-9wjk78` @ `723cadf76`. The untracked
`tests/studies/few_cluster_moments.py` in that tree was not reviewed. Files read:

- `tests/studies/evidence/property_verdicts.py`: `few_cluster_reference_verdicts` (2453-2560)
  and `few_cluster_rule` (3243-3280);
- `tests/studies/evidence/properties.py`: `summarize_cells` (978-1067), `spread_values`,
  `ratio_draws_each` (1154-1233), `se_ratio_interval` and `paired_se_ratio_interval` (1375-1450);
- `tests/studies/evidence/inference.py`: `standardized_bias_verdict` and `student_interval`;
- `tests/studies/evidence/property_failures.py`: `bias_clause`, `se_ratio_sets`,
  `paired_se_ratio_clause`, `paired_positive_se_clause` and `shown_mask`;
- `tests/studies/few_cluster_floor.py`: `reference_readings`, `arm_row` and `_family_readings`;
- `tests/studies/few_cluster_floor_tmle.py`: `arms`;
- `tests/studies/few_cluster_point_estimands.py` (whole);
- `tests/studies/evidence/interval_audit.py`: `screen_row`;
- `tests/studies/evidence/verification.py` (header);
- `tests/ci-budget.json`.

Counts: **1 blocker, 4 majors, 7 minors, 2 nits.**

Scratch: `S=/tmp/claude-0/-home-user/ff80ed1a-6606-5cd0-b9a1-e151fe0cb277/scratchpad`. It holds
`fct.parquet` (the `few_cluster_reference` rows of the committed
`few_cluster_floor_tmle/property-replicates.parquet`) and, under `$S/rev`, the scripts
`delta.py`, `tail.py`, `plasmode.py` and `plasboot.py` with the table `delta_vs_boot.csv`. The
commands and their outputs are listed at the end (E1 to E5).

## Answers to the questions asked

- **Sufficiency of the moment sets.** They are sufficient for G1, G2 (up to rounding),
  clause 1, clause 2, the two-shown-draws condition, the zero-SE withholding and the lost-bound
  test. Three gaps remain:
  - They are **not** sufficient for the worst-case legs of the failure accounting, which run on
    every cell with $0 < k \le$ the bound (B1).
  - They are not sufficient for several published columns (m1).
  - They are not sufficient for the pilot readings of test 13 (M3).
  - The draw sets match the current code with two exceptions: the bias set (m2) and the
    attribution of lost fits to estimate cells (m3).
- **Delta-method formulas.** Both are correct.
  - For $\log r = \log\bar s_c - \tfrac12\log\hat v$, the delta method gives
    $\mathrm{Var}(\log\bar s_c) = \sigma_s^2/(n\bar s_c^2)$ and
    $\mathrm{Var}(\tfrac12\log\hat v) = (m_4/v^2 - 1)/(4n)$, with the cross term
    $-2\cdot\tfrac12\,\mathrm{cov}(s_c, (e-\mu)^2)/(n\bar s_c v)$. That is 5.7's expression.
  - The cross moment is computable from the listed sums:
    $\sum s_c(e-\bar e)^2 = \sum s_c e^2 - 2\bar e\sum s_c e + \bar e^2\sum s_c$.
  - The paired expression is the standard log ratio of two correlated means.
  - Empirically, across the 155 of 192 registered positive cells whose cluster SE has sample
    kurtosis below 20, the delta upper ends match the committed percentile-bootstrap ends to
    within 0.0020 (SE ratio) and 0.0010 (paired ratio). The mean signed difference is
    $-0.0004$ and $-0.00003$ (E2). That match is only possible if every term is right on data
    where each term is nonzero.
- **Adequacy at 400 and 8,000 draws.** The errors are not heavy-tailed: their sample kurtosis
  is 2.50 to 3.39 in all 192 cells, down to 4 clusters (E1). The heavy tails are in the
  **standard errors**. Near-singular fits produce rare SEs hundreds to thousands of times the
  cell mean: SE kurtosis reaches 5,998 and max/mean reaches 5,711, at counts inside S-l1's
  ladders (`drtmle_known` at 6 and 8, stacked estimated at 8, `d5` at 7 to 10).
  - In the light cells, a plasmode run (resampling a committed cell as the population) gives
    one-sided upper misses of 0.001 to 0.006 at both 400 and 8,000 draws, close to the nominal
    0.005 (E3).
  - In the heavy cells, the delta upper end misses with probability 0.17 to 0.28 at 8,000
    draws, and so does the registered percentile bootstrap: 0.13 to 0.25 on the same cells
    (E4).
  - So the delta method is adequate wherever the bootstrap was. The heavy-SE weakness belongs
    to the registered rule and is not made by rev 6. But the claim that the two "differ by the
    bootstrap's own Monte Carlo error" is false in those cells (up to 0.026 and 0.114, M1).
  - Alternatives computable from sums were considered. A Fieller interval for the paired ratio
    and a Bonett-type kurtosis-adjusted variance for $\log\hat v$ change nothing material in
    the light cells. A skewness correction (Johnson or Hall, which needs third-order sums) is
    not reliable at a kurtosis in the thousands. None is worth the change. What is worth it is
    a declared heavy-tail flag (M1).
- **Numerical stability.** Raw sums in float64 are adequate here. Accumulating in blocks of 50
  and joining with `fsum` gives a relative error, against two-pass moments, of at most
  $4\times10^{-16}$ (variance and $m_4$ of the errors) and $4\times10^{-14}$ (variance of
  $s_c$) on the registered cells. It reaches $8.6\times10^{-12}$ for $m_4$ of $s_c$, a moment
  M1 adds (E5).
  - The errors carry no offset, because $e$ is centred near 0 by construction. $s_c$ carries
    its mean, so its central moments lose digits by about $(\bar s/\mathrm{sd}(s))^k$. This is
    harmless for the interval but matters for the `1e-12` comparisons (m4).
  - The claim that the totals "do not depend on the shard count beyond the last bit" is not
    right for naive per-shard sums (m4).
- **The SE-ratio spread on errors.** This is correct. Coverage is judged against the per-draw
  target $\psi_n$, and the cluster SE estimates the spread of $\hat\psi - \psi_n$ (the
  fold-average curve, 2). The spread of $\hat\psi$ adds $\mathrm{Var}(\psi_n)$ and
  $-2\,\mathrm{Cov}(\hat\psi,\psi_n)$, which belong to the target, not the estimator. At a fixed
  truth the two readings are equal. The current code is internally inconsistent:
  `summarize_cells` reads errors when `truth_varies_by_replicate`, but
  `few_cluster_reference_verdicts` and `paired_positive_se_clause` hard-code
  `truth_varies=False`, and `_family_readings` reads estimates for `shown_se_ratio`. Rev 6 must
  move all three, not only the verdict's interval (m1). Mutation 3 must witness the change
  (M2).
- **Test 14.** See M1 (check 1), M2 (checks 2 and 3) and m6 (scope and CI). Check 4 can fail as
  intended. Add exact integer counts to it (m3).
- **Audit block.** It is realistic. Part (k) packs 93 MB of Parquet into 6.3 million rows of 23
  columns. Fewer than 3.3 million rows of about 8 columns gives roughly 40 to 70 MB, within the
  75 MB part rule. The block is adequate for provenance once it carries the columns of m1 and
  m3 and a name distinct from `property-replicates.parquet` (M4).
- **Budget.** The decision is consistent with the plan's own rule: a projection above 800
  returns to the row thread, and keeping measured kinds is the plan's stated priority. The
  arithmetic holds:
  - $380 \times 8000 / 3600 = 844$ CPU-h;
  - the pilot is $380 \times 400 / 3600 = 42$;
  - $900/160 = 5.6$ CPU-h per shard;
  - 32 concurrent shards on 8 four-core runners run in 5 waves of about 5.6 h, about 28 to
    30 h;
  - the pilot's 16 shards on 8 slots run in 2 waves of 2.6 h.

  Two items are missing from the record: who approved the increase, and the coordinator's
  agreement to eight runners (m7).
- **Contradictions elsewhere in rev 6.** Several lines still assume per-draw rows (m5):
  - 5.0, "Pilot per-draw CSVs are kept in `diag/`";
  - 3.2, "pilots writing `pilot-*.csv`";
  - test 13's pilot readings (M3);
  - test 15, "recomputed from the committed rows";
  - the number "test 14", which section 4 already uses for "Reference composition";
  - the header, "nothing else changes".

  The interval-audit screen and the CI budget are not addressed (M4, m6).

## Findings

### B1. The failure accounting of cells with lost fits within the bound is not computable from the moments

*Location:* 5.7, "What a run writes" and "Verdicts from moments". The text reads "Every rule of
5.0 reads a cell through sums over its draws, except the two bootstrap intervals."

*Problem:* `few_cluster_rule(shown_only=True)` is the rule S-l1's `PROPERTY_RULES` declares, as
every part (k) module does. Its legs are judged by the failure accounting: a cell that lost
$0 < k \le$ `allowed(bound, requested)` fits passes only if every worst-case fill of the lost
draws passes (`property_failures.py`).

- `bias_clause`: the Student interval with the lost errors at each split $j$ between the
  survivors' **minimum and maximum** error.
- `paired_positive_se_clause` through `se_ratio_sets`: the SEs at the shown **maximum** with the
  spread values at their mean, then the SEs at the shown **minimum** with the spread values at
  each vertex split of their minimum and maximum.
- `paired_se_ratio_clause`: lost control SEs at the shown control **maximum** and lost positive
  SEs at the shown positive **minimum**.

None of these extremes is in 5.7's moment set, so `few_cluster_moment_verdicts` could only judge
the complete case. That is a weaker rule than the registered one, and G2 or a clause could pass
for the wrong reason. Lost fits are not hypothetical: 81 of the 938 cells of the committed
`few-cluster-floor-tmle` lost draws (E1), and S-l1 runs the same families on harder options
(`DRTMLE` projections, dose classifiers).

*Fix:*

- Add these extrema to each cell's moments, as `min` and `max`, which are mergeable like sums:
  - $\min e$ and $\max e$ on the bias set and on the positive shown set;
  - $\min s_c$ and $\max s_c$ on the positive shown set;
  - $\max s_i$ on the control shown set.
- Declare that `few_cluster_moment_verdicts` evaluates each worst-case candidate of the three
  clauses in closed form. A fill of $k$ copies of a constant $c$ adds $k c^p$ to $\sum x^p$ and
  $k c\,d$ to a cross sum. The proportion clause takes the lost draws as misses.
- Have it write the same `property-failure-accounting.csv` legs.
- Add to test 14: on every committed part (k) cell with $k > 0$ (the 81 of
  `few-cluster-floor-tmle`, plus those of `few-cluster-arm-means`), the moment accounting's
  `gate_passed` equals the committed one, and each leg's worst case is within the check-1
  tolerance of the committed value (M1's flag applies).
- Add a mutation: computing the candidates with the fills at the survivors' mean must change
  `gate_passed` on at least one constructed cell.

### M1. The heavy-tailed SEs make check 1 fail as written, and the cells where the two intervals part are not flagged

*Location:* 5.7, "Verdicts from moments" ("Both are first-order correct; at 8,000 draws the
delta-method ends differ from the bootstrap's by the bootstrap's own Monte Carlo error") and test
14 check 1 ("lie within 0.01 of the committed bootstrap ends in every cell").

*Problem:* On the committed `few-cluster-floor-tmle` rows (E2), the delta upper end differs from
the committed bootstrap upper end by more than 0.01 in 15 positive cells (SE ratio) and 17
control cells (paired ratio). In the plausible region the differences reach 0.026 and 0.114:

| cell (positive) | clusters | SE ratio upper, delta / bootstrap | paired upper, delta / bootstrap |
| --- | --- | --- | --- |
| `drtmle_known__unequal_informative` | 6 | 1.121 / 1.136 | 1.620 / 1.595 |
| `tmle_stacked_d5_estimated__unequal_informative` | 10 | 1.363 / 1.390 | 0.734 / 0.734 |
| `drtmle_known__equal10` | 6 | 1.566 / 1.595 | 0.923 / 0.933 |
| `tmle_stacked_d5_estimated__unequal_informative` | 6 | 136,545 / 45,094 | 0.877 / 0.991 |

Every such cell has a cluster-SE sample kurtosis between 713 and 5,998 and a max/mean SE of 60
to 5,711. In the 155 cells with an SE kurtosis below 20, the largest differences are 0.0020 and
0.0010.

In the heavy cells the delta upper end of the SE ratio is below the bootstrap's in all 8 cells
whose bootstrap end lies in $[0.9, 1.5]$. That is the anti-conservative side for clause 2, and
for clause 1 in 4 of 5. Neither interval holds its level there (E3, E4). The weakness is
inherited, but rev 6 should neither hide it nor fail on it:

- Check 1 fails on correct code.
- Check 1's "the test lists the others" has no bound, so that part can never fail.
- The rationale sentence is wrong in exactly the cells that decide clause 2 at 6 to 10
  clusters.

*Fix:*

1. Add $\sum s_c^3$ and $\sum s_c^4$ on the positive shown set, and $\sum s_i^3$, $\sum s_i^4$,
   $\sum s_c^3$ and $\sum s_c^4$ on the paired set, plus the maxima of B1. Publish per cell the
   SE kurtosis and $\max s/\bar s$ of each arm.
2. Declare a **heavy-SE flag** before the pilot: SE sample kurtosis above 20 in either arm.
   That threshold separates the registered cells cleanly (E2); the row thread may pick another
   value, provided it is declared from these data.
3. Check 1: within 0.005 of the committed ends in every unflagged cell. It should be 0.005
   rather than 0.01, since 0.002 is the observed largest difference. In flagged cells, compare
   verdicts only. Any flagged cell whose verdict differs must have its committed deciding end
   within the observed delta-to-bootstrap difference of the threshold, and the test asserts
   the count of such cells (0 in `few-cluster-floor-tmle`, E2).
4. Replace the rationale sentence with the measured statement: the two methods agree to 0.002
   where the SEs are well behaved, and both under-cover where they are not.
5. On the evidence page and in the red reading, mark flagged cells as "clause readings
   unreliable (heavy-tailed SE)". Their verdict is still the rule's, and the mark is a
   statement, not a change of rule.
6. Optionally, report a third-order (Johnson) corrected upper end for flagged cells as a
   sensitivity reading.

### M2. Check 2 and the mutation witnesses cannot fail for some defects they exist to catch, and one fails on correct code

*Location:* test 14 checks 2 and 3.

*Problem:*

- **Check 2.**
  - It tests two-sided coverage, at least 0.985, over 2,000 sets. The rules read only upper
    ends, and with a Monte Carlo SE of 0.0022 the check detects only coverage below about
    0.98.
  - It cannot see the kurtosis term. Under lognormal SEs with near-normal errors,
    $m_4/v^2 - 1 = 2$, so replacing the term with its normal-theory value changes nothing.
  - The covariance term can be zero by construction unless the DGP correlates $s_c$ with
    $e^2$, as opposed to $e$. For a binary outcome $s_c$ correlates with $|e|$ through the
    mean-variance link. With an $s$ correlated with $e$ and symmetric errors,
    $\mathrm{cov}(s,(e-\mu)^2) = 0$.
  - It omits the SE blow-ups that dominate the real failures (M1).
  - So this is a gate that can pass with a wrong term, which the project instructions on
    exact-law checks rule out.
- **Mutation "scale $s_c$ by 1.3 makes clause 2 fail on every cell".** This is false for correct
  code. 17 of the 192 registered positive cells have a bootstrap upper end at most
  $1.2/1.3 = 0.923$, including in-sample cells at 6 clusters (0.873, E2), so their clause 2
  still passes after scaling.
- **Mutation 3 is ill-defined.** If "the law mean" is the mean of the per-draw truths, then
  $\sum e$ does not change and the bias does not move. The mutation also does not witness the
  spread change from estimates to errors.

*Fix:*

1. Check 2: one-sided. Count the share of sets whose 99% upper end lies below the true ratio,
   at most $0.005 + 3 \times$ its Monte Carlo SE, with 20,000 sets at 400 and 2,000 at 8,000.
   Use three DGPs:
   - (a) near-normal;
   - (b) errors with kurtosis about 6 and $s_c$ increasing in $|e|$, so that the kurtosis and
     covariance terms are both nonzero;
   - (c) plasmodes resampled from three committed light cells.

   Add a heavy-SE plasmode as a **reported** reading (E3, E4), not a gate.
2. Add a deliberate-mutation control for each variance term. Under DGP (b), each of the three
   variants must give one-sided misses above 0.01, or differ from the correct end by more than
   a declared amount:
   - dropping the covariance term;
   - setting $m_4/v^2 - 1$ to 2;
   - dropping $\sigma_{ic}$ in the paired ratio.

   Check 1's 0.002 agreement on registered cells then pins the terms on real data.
3. Replace the 1.3 mutation with **equivariance**. Multiplying every $s_c$ by $a$ multiplies the
   delta interval of $r$ by exactly $a$ and divides that of the paired ratio by $a$, to `1e-12`.
   Separately, a cell constructed with upper end 1.0 fails clause 2 after $a = 1.3$.
4. Mutation 3: on the audit rows of each learned-rule cell, assert $\mathrm{Var}(\psi_n) > 0$.
   Then recompute the moments with $\psi$ replaced by its cell mean and assert that
   $\sum e^2$ and the SE-ratio end change by more than `1e-6` relative in at least one cell per
   learned-rule kind. A second variant replaces $\psi$ by the population value of the
   in-sample rule's limit, for the bias.

### M3. Test 13 reads per-draw pilot values that rev 6 no longer keeps

*Location:* 5.7, "Pilot"; 4, test 13; 5.0, "Pilot per-draw CSVs are kept in `diag/`".

*Problem:* The design test computes several readings from the pilot's per-draw rows:

- `follow_share_bound(pilot_rows, ladder)`, the largest over the ladder of a per-(regime, law)
  **5th percentile** of the follow share;
- noise reading (i), the share of each regimen's pilot draws below $f_{min}$;
- the learned-rule witness: the treated share in $(0.05, 0.95)$ on at least 0.90 of draws, the
  **median** in $[0.25, 0.75]$, constant on at most 0.05 of draws, sized for 400 draws (review 4
  F5);
- the share of SE-0 draws.

Percentiles and medians are not moments. The pilot's block 0 (50 draws) is too small for the
witness's declared error rates and for a 5th percentile. As written, test 13 cannot be computed.

*Fix:* choose one of the following before the pilot, and update test 13 and 5.0 to match.

- (a) Add declared fixed-grid **histograms** to the moments of the regime, stochastic and
  learned-rule cells: follow share and realized treated share on $[0, 1]$ in 1,000 bins, plus
  the count of constant-rule draws. Histograms are additive. They give any share below a
  threshold exactly up to the bin width, and the 5th percentile and median to 0.001. Declare
  that the percentile is read as the lower bin edge, which errs low and so toward the label.
- (b) Keep a compact per-draw pilot file for those cells only, with the cell code, replicate,
  follow share, treated share, constant flag and trigger. State its size; it is a small share
  of the 52 million rows.

### M4. 5.7 does not say how a study without complete per-draw rows enters the driver and the fast-suite checks

*Location:* 5.7 as a whole; 3.2 (the study modules' registration).

*Problem:* The shared machinery assumes `property-replicates.parquet` holds every draw:

- the regeneration driver and `declared_run`, which write and hash it;
- the fast-suite recomputation of `properties.csv` from the committed rows, which is how a
  shipped method's grid rows are verified;
- the failure accounting files;
- `verification.py`'s subsets;
- `interval_audit.screen_row`, which reads `property-replicates.parquet` for every registered
  study and gives it one screen row;
- `red_cells` and the band and asymmetric tools that read the file.

If the audit block were committed under that name, every one of them would recompute a 100-draw
summary that contradicts `properties.csv`. If nothing were committed, the fast suite would have
no recomputation of S-l1's verdicts. Test 14 checks the method on part (k) data, not S-l1's own
record.

*Fix:*

- Declare the artifact names: `property-moments.parquet` for the summed moments, by block, and
  `property-audit-rows.parquet` for block 0.
- Declare the driver path that writes and hashes them. The manifest lists both, and nothing
  writes `property-replicates.parquet` for these studies.
- Add a test-14 item: the fast suite recomputes S-l1's `properties.csv` and
  `property-failure-accounting.csv` from `property-moments.parquet` and requires them equal.
  This is the moment analogue of the standard check.
- Give S-l1 to S-l3 a declared interval-audit disposition: their rows are written under the
  shipped interval, and the screen reads the audit block with a stated reason.
- Name each shared entry point that must branch on a moment study, or refuse it explicitly. A
  silent fallback to reading 100 draws as the cell is not acceptable.
- Put the new test in the artifact tier of `tests/tiers.py`, with its measured time.

### m1. Published columns that the moment set cannot reproduce

*Location:* 5.7, "What a run writes" (the "one row, not one per arm" sentence and the bullet
list).

*Problem:* The summary publishes, per arm, columns the set lacks:

- `rejection_rate` and its interval, which need the rejected count per arm;
- `mean_std_error` and the canonical `se_ratio`. These read
  $\overline{\text{std\_error}}$ over **every kept row**, withheld rows with a kept SE
  included, and are NaN if any SE is NaN (`EstimandSummary.mean_std_error`). They need $\sum s$
  over kept rows and a non-finite count, per arm;
- `truth` and `mean_estimate` for per-draw-truth cells, which need $\sum\psi$;
- the constant-errors branch of `standardized_bias_verdict`, which needs
  $\operatorname{ptp}(e) = 0$, that is $\min e$ and $\max e$ on the bias set;
- `_family_readings`' `shown_draws`, `shown_coverage` and `shown_above_099`, which count
  `withheld == 0`. For the control arm that differs from `shown_mask` when the IID SE is not
  finite and the arm is still "shown";
- the control's own IID SE-ratio interval, which needs $\sum s_i e$ and $\sum s_i e^2$ on the
  control shown set ("keeps its own IID SE-ratio interval").

The module also writes arms that 5.0 and 5.7 do not list. In-sample and stacked fits write five
arms (with `wang_inflated`, which has its own SE and trigger), and fold-evaluated fits write
`t_j_minus_2_reference` (`few_cluster_floor_tmle.arms`). The rows also carry `kind`,
`package_kind`, `follow_share` and `fallbacks`.

*Fix:* add per arm the rejected count, $\sum s$ over kept rows, the non-finite-SE count and the
`withheld == 0` count. Add per cell $\sum\psi$, the extrema of B1, the IID-arm cross sums (or
declare that column dropped), and per arm the half-width sum, not only for diagnostics. Add
counts of `package_kind != kind` and of `fallbacks > 0`, and the follow-share minimum and
maximum. List the five arms in 5.0. Move `_family_readings`' `shown_se_ratio` to errors along
with the verdict.

### m2. The bias set is defined differently from the current code

*Location:* 5.7, "*bias set* (draws with a finite estimate, the set the shared summary reads
now)".

*Problem:* `summarize_cells` reads **every kept row**. A NaN estimate is not dropped: it makes
the bias, its interval and the spread NaN, and G2 fails. Dropping non-finite estimates could
pass a cell that fails today.

*Fix:* define the bias set as every kept row. Record the count of non-finite estimates, and a
cell with any non-finite estimate fails G2 as now. Alternatively, show that `psi` is always
finite for the S-l1 fits and assert it in the shard writer.

### m3. Lost-fit attribution and shard integrity

*Location:* 5.7, "*counts*: draws requested, lost, withheld"; `run_shard`.

*Problem:* `run_shard` writes one `lost` row per **fit** (`f"{fit}-{option}__{name}__j{clusters}"`),
not per estimate. A fit's estimand names are known only from a successful fit. The moment
writer therefore cannot add the lost draw to the right estimate cells unless the estimand list
of each (configuration, option, law) is declared independently. Separately, $n$ per cell does
not detect one shard counted twice while another is missing.

*Fix:*

- Declare the estimand list per (configuration, option, law) in the module, checked against
  the step-3 probe, and add each lost fit's draw to every one of its cells.
- Add a per-cell replicate checksum: $\sum$ id, $\sum$ id², or a 64-bit hash sum of
  (cell, id). The record must match the checksum expected for $\{0, \dots, R-1\}$ minus the
  lost ids, which are listed.
- Make check 4 compare integer counts exactly.

### m4. Tolerances and the exactness claims

*Location:* 5.7, "every test compares them with a relative tolerance of `1e-12`", "do not
depend on the shard count beyond the last bit", and the audit block's "checks them exactly".

*Problem:*

- A relative tolerance on fields that can be near zero (bias, standardized bias, the interval's
  ends) fails on rounding. The project instructions say near-zero comparisons never use
  `atol=0`.
- Naive per-shard float64 sums differ across shard counts by about $n\varepsilon$, not one ulp.
- Block 0's recomputation from rows will not equal the shards' sums bit for bit.
- The $s_c$ moments that M1 adds carry an offset: $m_4$ from raw sums is off by up to
  $8.6\times10^{-12}$ relative (E5).

*Fix:* compare with `rtol=1e-12` plus `atol = 1e-12 × empirical_se`, or the field's scale.
Compare derived higher moments at `1e-10`. Drop the "last bit" sentence. Either declare block
0's check at the same tolerance, or (nit) accumulate exactly: each float is $m \cdot 2^k$, so
summing integer mantissas at a fixed exponent, about $2^{-1100}$, into Python integers gives
exact, order-independent totals at negligible cost. Shift $s_c$ by a declared per-cell reference
before raising it to powers.

### m5. Lines of rev 6 that still assume per-draw rows

*Location:* header ("nothing else changes"); 3.2 ("pilots writing `pilot-*.csv` as the
arm-mean studies do"); 5.0 ("Pilot per-draw CSVs are kept in `diag/`"); section 4 (test 14 is
already "Reference composition"); test 15 ("recomputed from the committed rows").

*Fix:* renumber 5.7's checks as a new test (17), or fold them into test 15, and update the
cross-references. Make test 15 read the moment record. Make 5.0 and 3.2 state what the pilot
writes under M3. Make the header list every section touched.

### m6. Scope and CI cost of check 1

*Location:* test 14 check 1.

*Problem:* Check 1 reads the committed rows of `few-cluster-arm-means` (29 million rows). That
study already needs a 1,700 s allowance in `tests/ci-budget.json`, and this row owns the
follow-up to drop it. Check 1 also omits the other registered users of the same rule:
`few-cluster-floor-stacked`, `few-cluster-floor-ltmle` and `few-cluster-arm-means-ltmle`. The
`LTMLE` ones are the nearest data to S-l2 and S-l3.

*Fix:* put check 1 in the artifact tier, which runs once on 3.13, with columns read through
`read_row_columns`. Measure its time and add it to the budget, or compute the part (k) moments
once into a committed fixture that a separate slow-tier test regenerates. Include the four
other studies.

### m7. Record the budget approval and the runner count

*Location:* 5.1, "Rev 6 re-declaration"; 5.6, S-l1.

*Problem:* The re-declaration follows the plan's own rule. But `progress.md` (11-30 22:4x) left
the choice as "cut the `DRTMLE` options or ask Eric", and in this project large study budgets
are sized by Eric (`TRACKER.md` items 43 and 108). Part (l) now totals about 5,985 CPU-h.
`guide/studies.md` allows four cloud runners by default and more only when the coordinator
agrees, and 5.6 plans eight for S-l1, as it did for S-l2 and S-l3.

Two smaller gaps: the per-process cost of the one-time truth integrals over 160 processes is
not stated (it is small, but it belongs in the 900), and nothing says how a 5.6 h shard
checkpoints. The moments make checkpointing trivial: write partial sums and the last draw index.

*Fix:*

- Record in 5.1 and in `progress.md` who approved 945 CPU-h, and cite the rule behind "keeps
  every cell".
- State in 5.6 that eight runners need the coordinator's agreement.
- State each shard's one-time truth cost.
- Declare that shards checkpoint their moments every 1,000 draws and resume from the
  checkpoint.

### n1. The cell count assumes four arms

*Location:* 5.7, "Why".

*Problem:* The 3,262 rows include five-arm fits, so about 32,600 estimate cells is an upper
bound: about 27,000 to 28,000 at a mean of about 4.7 arms. The per-arm row total (1.04 billion)
and the conclusion stand.

*Fix:* say "arm rows" for 1.04 billion, and give the cell count from `grid()` and the
estimand lists of m3.

### n2. Name the alternative intervals considered

*Location:* 5.7, "Verdicts from moments".

*Fix:* add one sentence. A Fieller interval (paired ratio) and a Bonett-adjusted log-variance
(SE ratio) are computable from the same sums. They were not adopted because they change the
light cells by less than check 1's tolerance and do not repair the heavy-SE cells (M1).

## Verification

- **E1. Data and kurtosis.** `$S/rev/delta.py` reads the committed rows through
  `read_row_columns` into `$S/fct.parquet` and the committed `properties.csv`. It finds 192
  positive `few_cluster_reference` cells with a shown set of at least two. Error kurtosis
  ranges from 2.50 to 3.39 (median 2.92). 81 of 938 cells have fewer rows than requested.
  Margins: `bootstrap_replicates` 10,000, `confidence_level` 0.99, `se_ratio_sanity`
  (0.8, 1.2).
- **E2. Delta method against the committed bootstrap ends** (`delta.py`, `tail.py`, table
  `$S/rev/delta_vs_boot.csv`):
  - All cells: more than 0.01 apart in 15 (SE-ratio upper) and 17 (paired upper). No clause-1
    or clause-2 verdict flips.
  - SE kurtosis below 20, 155 cells: the largest differences are 0.0020 and 0.00098. The mean
    signed differences are $-0.00037$ and $-0.00003$.
  - Bootstrap upper end in $[0.9, 1.5]$, 168 cells: the largest difference is 0.026. All eight
    cells more than 0.005 apart have SE kurtosis between 713 and 5,221, and the delta end is
    lower in all eight.
  - Paired bootstrap upper end in $[0.5, 1.0]$, 179 cells: the largest difference is 0.114
    (`d5` at 6 clusters).
  - 17 of 192 cells have a bootstrap upper end at most 0.923.
- **E3. Plasmode coverage of the delta interval** (`plasmode.py`). The population is a
  committed cell's shown and paired draws; 2,000 resamples at $n = 400$ and 1,000 at $n = 8000$.
  Light cells (in-sample known `equal10` at 10, stacked estimated `equal10` at 10): one-sided
  upper misses of 0.001 to 0.006 for both ratios at both $n$. Heavy cells at 8,000:
  - `drtmle_known__unequal_informative__j6`: SE ratio 0.167, paired 0.247;
  - `d5__unequal_informative__j10`: 0.260 and 0.260;
  - `drtmle_known__equal10__j6`: 0.276 and 0.167.
- **E4. Plasmode coverage of the percentile bootstrap** (`plasboot.py`; 150 outer resamples,
  400 bootstrap draws, $n = 8000$): `drtmle_known__equal10__j6` 0.247 and 0.233;
  `drtmle_known__unequal_informative__j6` 0.133 and 0.280. The registered bootstrap fails in the
  same cells as the delta method.
- **E5. Raw-sum stability.** Inline script: per-shard sums of 50 draws in float64 joined with
  `math.fsum`, against two-pass central moments, on every positive cell. The largest relative
  errors are:
  - variance: $s_c$ $4.2\times10^{-14}$, $e$ $3.3\times10^{-16}$, estimates
    $6.7\times10^{-16}$;
  - $m_4$: $s_c$ $8.6\times10^{-12}$, $e$ $4.4\times10^{-16}$, estimates $2.4\times10^{-15}$.
- **Arithmetic.**
  - $380 \times 8000/3600 = 844.4$; $380 \times 400/3600 = 42.2$; $900/160 = 5.63$.
  - $8 \times 4 = 32$ slots, so $\lceil 160/32\rceil = 5$ waves of about 5.6 h.
  - $42/16 = 2.6$ CPU-h, 8 slots, 2 waves.
  - Part (k) density: $139/6.3 \approx 22$ MB per million rows, so 1.04 billion rows come to
    about 23 GB; the Parquet file alone is 93 MB for 6.28 million rows.

## Remediation (rev 6.1, 2026-12-02)

Rev 6.1 changes the approach of 5.7 rather than patching it: shards take whole draw keys, so each
shard holds every draw of its cells and runs the registered summary, failure accounting and
verdict code unchanged; the moments become cross-checks and the audit block the per-draw record.

| finding | disposition |
| --- | --- |
| B1 | Resolved by design: the failure accounting (worst-case fills included) runs in the shard on the complete rows by the registered code. The moments still carry the extrema it reads. |
| M1 | Adopted: SE powers to 4 (shifted), per-arm SE kurtosis and max/mean published, heavy-SE flag at kurtosis 20, check 2 at 0.005 on unflagged cells, flagged cells compared on verdict only far from threshold, the rationale replaced by the measured statement, the page marks flagged cells. The Johnson sensitivity reading is not added (not reliable at kurtosis in the thousands, as the review notes). |
| M2 | Mostly moot: no verdict reads the delta method any more. The delta method's role is a consistency check (check 2), pinned by its 0.002 agreement on registered light cells; equivariance and the s_i -> s_c mutation adopted; mutation 3 redefined as the review proposes. Check 2's simulation is dropped (it no longer gates a verdict). |
| M3 | Adopted, option (b): compact per-draw pilot file for the regime, stochastic and learned-rule cells; every other pilot figure from the pilot's shard summaries, which run on complete rows. |
| M4 | Adopted: artifact names, `record_kind="moments"`, every entry point branches or refuses, interval-audit disposition on the audit block, artifact tier with measured time. |
| m1 | Moot for the summary (registered code); the moments carry every listed count, sum and extremum anyway. `shown_se_ratio` and the verdict move to errors through one keyword for per-draw-truth cells. |
| m2 | Moot (registered code); the moments count non-finite estimates. |
| m3 | Adopted: declared estimand lists per (configuration, option, law), integer replicate checksums. |
| m4 | Adopted: exact integer-mantissa accumulation; derived quantities at rtol 1e-10 with an absolute floor; "last bit" wording removed. |
| m5 | Adopted: the new checks are test 17; test 15, 5.0, 3.2 and the header updated. |
| m6 | Adopted in reduced form: test 17's unit witnesses read a 20,000-row sample of `few-cluster-floor-tmle` through `read_row_columns`, not the full part (k) studies; the four other studies are not read (check 2 is no longer a method gate). |
| m7 | Adopted: the rule cited; Eric asked to confirm the 945 CPU-h raise on a card; eight runners need the coordinator's agreement (fallback stated); truth cost and checkpoints stated. |
| n1 | Adopted (cell counts restated). |
| n2 | Noted in this table: Fieller and Bonett change the light cells by less than check 2's tolerance and do not repair heavy-SE cells. |

## Re-review (rev 6.1)

**Verdict: implement.** Read: plans commit `860d20b`. Scope: 5.7, test 17, the "Rev 6
re-declaration" bullet of 5.1, and 5.6's S-l1 entry. Code read at cleverly-tmle `723cadf76`.

Rev 6.1 resolves B1, M1 and M2 by construction. The registered summary, failure accounting and
verdict code run unchanged, on complete rows inside the shard. The moments only cross-check that
summary, and the remediation table's dispositions match the text. The findings below are minors
and nits that the S-l1 PR and the runner brief can absorb. None of them needs another plan
review.

Counts: **0 blockers, 0 majors, 6 minors, 3 nits.**

### What was checked

- **`stream_seed` depends only on the record, the family and the cell. Verified, with one
  caveat (m3).** In `tests/studies/evidence/seeds.py:58-80`, the seed is the `SeedSequence` of
  `record.resampling_seed` (or `record.seed`) with a spawn key from `blake2b` over the joined
  labels. `few_cluster_reference_verdicts` passes `stream_seed(record, FEW_CLUSTER_FAMILY, cell)`
  to both bootstraps, and `few_cluster_rule`'s accounting clauses use `_cell_seed(family)`, which
  is `stream_seed(ctx.record, family, row["cell"])` (`property_verdicts.py:3160-3161`). The size
  of the index blocks depends only on the cell's row count (`bootstrap_index_blocks`).
- **The control's pair stays inside one key.** `few_cluster_pair` reads the declared group
  (estimand, fit, law, count), and the accounting's `reads` read the same group. A key
  (law, option, count) holds every configuration's fits, so no verdict reads across keys.
- **The `truth_varies` keyword leaves part (k) unchanged.** With the default `False`, every
  registered call computes what it computes now. The keyword must also reach `few_cluster_rule`,
  whose `paired_positive_se_clause` is constructed with `truth_varies=lambda ctx: False` (n1).
  For a fixed-truth cell under `True`, the errors are the estimates shifted by a constant, so
  the spread is equal up to rounding.
- **Key packing is feasible.**
  - The grid has 693 keys: 63 for each of nine options, 54 for `learned_rule` (as the plan
    says), and 18 for each of `shift`, `three_arm`, `stratum_row` and `stratum_cluster`. At
    about 380 CPU s per replicate, the mean key costs about 0.55 s per replicate, about
    1.2 CPU-h at R = 8,000.
  - Single-threaded CPU per replicate of the heaviest candidates (pilot stream, 3 replicates
    each, first replicate including one-time truth work):

    | key | CPU s per replicate | CPU-h at R = 8,000 |
    | --- | --- | --- |
    | `stratum_cluster` on `unequal_strata` at 39 (78 clusters) | 2.3, 2.5, 4.6 | 5.2 to 10.2 |
    | `projection_difference` on `unequal_share` at 39 | 1.0, 1.9 | 2.2 to 4.1 |
    | `learned_rule` on `unequal_rule` at 39 | about 1.25 | about 2.8 |
    | `plain` on `equal10` at 39 | 0.55 | 1.2 |
    | `regime` on `unequal_share` at 39 | 0.15 | 0.3 |

  - So the largest keys are near or above the 5.6 CPU-h target, and a few
    `stratum_cluster` keys may cross the 8 CPU-h split line. Greedy largest-first packing of
    693 items averaging 1.2 CPU-h into about 160 bins of 5.6 is easy. The pilot's 400 draws per
    key give the per-key cost to a few percent.
  - Arm rows per draw of the largest keys are 312 to 464, so 2.5 to 3.7 million rows per key at
    R = 8,000. That is about 1 to 1.5 GB in pandas per process, so four processes fit a 16 GB
    runner (n3).
- **Shared machinery.** 5.7 now names the artifacts, the `record_kind` branch, the refusal rule
  and the interval-audit disposition. The remaining gaps are operational (m1, m4, m5).

### m1. The merge of a split key cannot read another runner's local disk, and halves may not be enough

*Location:* 5.7, "A key whose projected cost exceeds 8 CPU-h splits into replicate halves on two
shards, each writing its per-draw rows to the runner's local disk, and a merge step on one runner
summarizes the key".

*Problem:* The two halves are two shards, which the packing can place on different runners. A
runner cannot read another runner's disk. A `stratum_cluster` key measured up to 4.6 s per
replicate, 10 CPU-h, so a noisier key could need more than two parts to stay under 8 CPU-h each.

*Fix:*

- Split a key into $\lceil \text{cost}/5.6 \rceil$ replicate ranges.
- Pack every part of a split key onto the same runner, and run the merge there after its last
  part. Otherwise, push the parts' per-draw rows (tens of MB in Parquet) to the `-ckpt` branch
  and have the merge read them from there.
- Before summarizing, the merge sorts by replicate (m3) and checks with `require_accounted`
  that the parts' replicate ranges tile $\{0, \dots, R-1\}$.

### m2. The budget does not price the summary that now runs inside the shards

*Location:* 5.1, "Rev 6 re-declaration": 900 for the property run against 845 projected.

*Problem:* The projection counts fits only. `few_cluster_reference_verdicts` bootstraps an
SE-ratio interval for **every** arm cell, about 130,000 of them, and a paired interval for every
control, about 28,000. At $n = 8000$ with 10,000 bootstrap replicates, these measured 0.57 s and
1.48 s each, about 20 + 11.5 CPU-h. The failure-accounting candidates of cells that lost fits and
the exact integer accumulation of the moments come on top, about 1 to 3 CPU-h. That is about
35 CPU-h of the 55 CPU-h margin, leaving the projection at about 880 against 900.

*Fix:* add the summary's cost to the re-declaration. The smoke re-projection must time it per
cell at the declared R, and the 1,125 line then applies to fits plus summary.

### m3. A cell's bootstrap depends on its row order; declare the order

*Location:* 5.7, "a cell's summary is the same whichever shard computes it".

*Problem:* `paired_se_ratio_interval` sorts by replicate. `se_ratio_interval` and
`ratio_draws_each` resample the cell's rows **in frame order**, and so does the shown subset in
`few_cluster_reference_verdicts`. Two runs that are the same draw for draw, such as a merged split
key and an unsplit regeneration, can therefore publish different SE-ratio ends unless the row
order is fixed.

*Fix:* declare that a shard or merge sorts its rows by (cell, replicate) before
`summarize_cells` and the verdicts. A check in test 17, on a smoke run, compares one key run whole
with the same key run in two parts, `properties.csv` row for row.

### m4. Test 17's unit witness must read whole cells, and check 2's scope must be stated

*Location:* test 17, "on 20,000 rows of part (k)'s `few-cluster-floor-tmle` ... check 2's 0.005
agreement on that sample's light cells".

*Problem:*

- The committed bootstrap ends belong to complete cells of about 2,000 to 8,000 rows. Any row
  sample of a cell will not reproduce them.
- The 0.005 tolerance holds at about 6,000 to 8,000 draws. At 400 draws, light cells differ by
  up to 0.010 (mean $-0.004$ to $-0.005$, measured on 20 resamples of 400 from three light
  part (k) cells against `se_ratio_interval` at 10,000 replicates).

*Fix:*

- Make the witness read the complete rows of three or four named light cells, and one heavy cell
  for the verdict-only branch. The cells should be from 6,000-draw ladders, together within the
  20,000 rows.
- State that check 2 applies only to records at R = 8,000. The pilot's summaries in `diag/` are
  not checked against the delta method, or use a declared 0.02 for them.

### m5. The final assembly step and the per-draw scratch need to be declared

*Location:* 5.7, "Shared machinery" and "The full per-draw rows stay on the runner and are
deleted"; `guide/studies.md`, "Commit every file a declared run writes".

*Problem:*

- Concatenating the 160 shards' summary rows, summing their moments and writing the manifest is
  a step that 5.7 assigns to no one. A runner may run only what the brief says.
- Writing per-draw rows and then deleting them departs from the guide's design rule unless the
  rows are scratch outside `--output`.
- A per-draw checkpoint of an in-progress key kept "to local disk" is lost when a cloud runner
  restarts. That loses up to one key's work, about 8 CPU-h.

*Fix:*

- Declare an `assemble` subcommand of the module that runs on the brief's branch after the last
  shard. It concatenates, checks that every cell appears exactly once, adds the moments exactly,
  writes `properties.csv`, the accounting files and the manifest, and runs test 17.
- State that the per-draw rows are scratch, written outside `--output`, and name the guide
  deviation in the brief.
- Either push in-progress per-draw checkpoints to the `-ckpt` branch, or state the bounded loss.

### m6. The audit block as arm rows is about four times larger than it needs to be

*Location:* 5.7, "the arm rows of replicates 0 to 99 of every cell ... about 13 million arm rows,
about 300 MB".

*Problem:* Every arm is a deterministic function of the estimate row: the point, the cluster SE,
the IID SE, the degrees of freedom and the trigger, with `wang_inflated` taking
$s_c\sqrt{J/(J-p)}$. One row per estimate, about 2.8 million rows, carries the same information
in about 60 to 80 MB. S-l2 and S-l3 take "the same layout" with no size stated, against a 2.4 GB
repository whose largest study is 577 MB.

*Fix:* commit one row per estimate, with the `arm_row` construction applied in test 17 check 3,
and state the projected audit size of S-l2 and S-l3. The alternative is to keep arm rows and
justify 300 MB per study.

### n1. Name `few_cluster_rule` among the keyword's targets

*Location:* 5.7, "Spread of errors".

*Fix:* write `few_cluster_rule(shown_only=True, truth_varies=...)`, which passes it to
`paired_positive_se_clause` in place of `lambda ctx: False`.

### n2. Say where the at-cap pooled reading gets its first run

*Location:* 5.0, "At the cap", with 5.7.

*Problem:* The pooled G1 and G2 on 16,000 draws need the first run, whose per-draw rows 5.7
deletes.

*Fix:* declare that the pooled reading reads the two runs' moments, which are exact for G1 and G2.

### n3. Check memory in the smoke

*Location:* 5.6, S-l1.

*Problem:* A process holds up to about 3.7 million arm rows of one key while the summary
bootstraps them. Four processes per runner should fit 16 GB, but this is unmeasured.

*Fix:* record peak RSS per process in the smoke, and put the per-runner process count in the
brief.

### Re-review verification

- `grid()`: 3,217 combinations and 693 draw keys, with the per-option counts above.
- `$S/rev/keytime.py` gives the per-key CPU above, run with `PYTHONPATH` set to the code tree and
  BLAS threads set to 1.
- Arm rows per draw at J = 39 or 8:
  - `regime` on `unequal_share`: 380;
  - `plain` on `equal10_crd`: 312;
  - `plain` on `unequal_share` at 8: 332;
  - `stratum_cluster` on `unequal_strata`: 464.
- Bootstrap cost at $n = 8000$ with 10,000 replicates: `se_ratio_interval` 0.57 s and
  `paired_se_ratio_interval` 1.48 s of process time.
- Delta method against bootstrap at $n = 400$: largest $|d|$ 0.0081, 0.0085 and 0.0104 on
  in-sample known `equal10` at 10, stacked estimated `equal10` at 10, and in-sample known
  `unequal_informative` at 6.

### Remediation of the re-review (rev 6.1, 2026-12-02)

| finding | disposition |
| --- | --- |
| m1 | Adopted: ceil(cost/5.6) parts, all on one runner, summarized there. |
| m2 | Adopted: +35 CPU-h; property run 935, total 980 CPU-h. |
| m3 | Adopted: sort by (property, cell, replicate) before summarizing; whole-versus-parts test. |
| m4 | Adopted: check 2 at R = 8,000 only; witness on whole part (k) cells. |
| m5 | Adopted: `--combine` step owned by the row thread; scratch rows outside `--output` as a stated deviation; restart risk stated. |
| m6 | Adopted: audit block as one row per estimate and draw. |
| n1 | Adopted. |
| n2 | Adopted. |
| n3 | Adopted. |

Plan approved for implementation (review 6 re-review verdict: implement).
