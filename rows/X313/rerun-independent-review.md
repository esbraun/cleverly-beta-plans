# Verdict — Block registration as written

**4 blockers · 4 major findings · 4 minor findings**

Verified library HEAD `ddf513c6afc11eacf699c256ab80cb0d921b150d` and plans HEAD `f347f1294a12e6180dca20986dcdda63b6de6f5f`.

The four increases are correct under the stated first-registration rule. The committed rerun supports those entries on its own code and measured counts. The evidence does not establish that every entry still passes on the shipped code.

## Blockers

### B1. The coverage shortcut ignores intervals that move off the truth

**`tests/diagnostics/x313_later_code/run.py:146–162,193–199`**  
**`docs/technical-reference/method-evidence/few-cluster-point-estimands.md:148–158`**

**Input.** A refitted interval remains visible but stops covering because its estimate, standard error or degrees of freedom changed.

The shortcut subtracts the upper bound on withholding from the old coverage lower bound. That requires previously covering intervals to remain covering whenever shown. The diagnostic itself disproves this assumption.

| Refitted group | Paired observations | Hits lost | Hits gained |
|---|---:|---:|---:|
| TMLE coefficients | 103,600 | 7 | 739 |
| Learned rules | 3,200 | 0 | 98 |
| DRTMLE | 91,100 | 98 | 143 |

For example, `reading.csv:76`, `drtmle_known-plain-ey1__equal10_arms__j15`, loses one hit and gains none. Its new coverage is 184/200, with a 99% exact lower limit of **0.8575**. It passes because its old lower limit of 0.933359 minus 0.0195 exceeds 0.90.

There are **277 ordinary short-read cells** that pass the coverage calculation solely through this shortcut, including 276 DRTMLE cells.

Sharing the first 1,000 draws with the original 8,000 is not itself fatal. A simultaneous bound on old coverage and actual losses could work without independence. Withholding alone is the wrong loss event. Moreover, the Jeffreys upper endpoint does not provide guaranteed exact frequentist coverage.

**Confidence:** High.

**Smallest fix.** Bound every old-hit-to-new-miss transition, including withholding, on matched draws with a valid joint error allowance. Otherwise require the new draws' own coverage gate, extending the run where necessary.

### B2. The width gate can override the study's decision even at 8,000 draws

**`tests/diagnostics/x313_later_code/run.py:182–200,218`**  
**`rerun-fcpe/coefficients/raise-rule.md:16–22,33`**

**Input.** The new positive SE-ratio upper endpoint exceeds 1.20, while the rescaled historical bound falls below 1.20.

The implementation takes the minimum of the new upper endpoint and an indirect estimate. It also takes the smaller of two estimates of the SE change. At 8,000 draws only `covers` switches to the study's verdict. The width decision still uses the minimum.

For example, a new upper endpoint of 1.23 and a rescaled endpoint of 1.19 produce a passing width of 1.19. The registered control clause fails.

The rescaling also uses the spread of the new estimates over all versus shown draws. It does not measure the change from the old spread to the new spread. This matters when X337 moves estimates. Taking the minimum of several upper limits without accounting for selection further weakens their confidence interpretation.

The committed CSV saves only the selected width. It cannot establish whether the 78 full-read cells passed the original width test.

**Confidence:** High.

**Smallest fix.** At 8,000 draws use the original positive and control verdicts, including failure accounting and licensing. Save both width endpoints separately. For shorter readings, use a predeclared, statistically justified bound.

### B3. The diagnostic can pass with missing cells, stale refits or incorrect draws

**`tests/diagnostics/x313_later_code/run.py:99–111,133–143,165–175,224–243`**  
**`tests/studies/few_cluster_point_estimands.py:972–983,1066–1071`**

**Input.** A correctly named parquet file contains fewer cells than required, reused checkpoints from another revision, or rows from another draw stream.

`read()` checks filenames for the expected fits. `_read_fit()` then iterates over the intersection of the observed cells and the judged cells. It never requires the result to contain every judged cell exactly once.

The requested draw count comes from the filename. The code does not verify the exact replicate set, the generating revision, draw seeds or replacement stream. Matching by replicate number alone cannot establish that the observations came from the same draw.

There is also a concrete checkpoint problem. `key_rows()` advances by 200 whenever it finds a checkpoint, even if that checkpoint contains a shorter final block. Extending a non-multiple-of-200 run can skip draws. A checkpoint directory reused after a code change can silently supply old draws.

A fresh refit that records a fitting failure does stop at lines 108–109. That guard works. It does not validate independently supplied or resumed files.

The committed reading itself contains all 1,719 expected unique cell names. The vulnerability concerns what the gate accepts.

**Confidence:** High.

**Smallest fix.** Require exact equality with the expected cell and replicate sets, verify configuration and revision metadata, check seed identities against the committed stream, and reject incompatible checkpoints.

### B4. The registration claims that all later-code gates have passed

**`tests/canonical/recorded-before.md:44`**  
**`docs/technical-reference/method-evidence/few-cluster-point-estimands.md:10–12`**  
**`rerun-fcpe/coefficients/raise-rule.md:30,39`**

**Input.** Read these statements against the committed `reading.csv`.

The ledger says that “none falls below the study's gates.” The evidence page says “Every floor stands.” The rule file says that no raise was needed and describes the longer readings as completed.

The committed table contains **1,716 passing verdicts out of 1,719**. Its recorded verdicts do not support those unconditional statements. B1 and B2 also prevent interpreting every passing verdict as successful application of the original study rule.

`docs/roadmap.md:52` closes the corresponding registration work.

**Confidence:** High.

**Smallest fix.** Remove the unconditional completion claims and retain the appropriate pending qualification until the original gates, or a defensible replacement, establish them.

## Major findings

### M1. The pooled DRTMLE comparison does not establish coverage in a floor-setting cell

**`docs/technical-reference/method-evidence/few-cluster-point-estimands.md:156–158`**  
**`rerun-fcpe/coefficients/raise-rule.md:38–40`**  
**`tests/diagnostics/x313_later_code/reading.csv:60`**

**Input.** The untreated arm mean on `unequal_arms` at its entry of 15 clusters.

The recorded coverage is 0.9341. The new reading is 181/200, or 0.905. Its exact 99% interval is **0.8391–0.9507**.

At true coverage 0.95, the Monte Carlo standard error on 200 draws is 1.54 percentage points. At 0.90 it is 2.12 points. A deterioration of several percentage points can escape detection.

Most 200-draw cells have only 100 matched observations. Even zero losses in 100 pairs permits a loss probability of **5.16%** at the upper end of an exact two-sided 99% interval.

The reported 98 losses and 143 gains are correct. Gains on unrelated cells cannot compensate for losses in a cell whose individual verdict sets a floor. Cells also share draws, so 91,100 pairs cannot be treated as independent observations of a common effect.

**Confidence:** High.

**Smallest fix.** State that the pooled comparison is descriptive. Require cell-specific evidence for each binding floor.

### M2. Several changes to the decision rule were made after seeing the readings

**`rerun-fcpe/coefficients/raise-rule.md:14–24,26–40`**  
**`tests/diagnostics/x313_later_code/run.py:188–200`**

**Input.** A cell fails the initially declared screen but passes another calculation or a later look at a different sample size.

The original rule specifies 1,000 draws, followed by 8,000 for unsuccessful fits, replacement of the affected readings, and application of the study's route.

The later amendments disclose shorter DRTMLE runs, intermediate extensions, a different width calculation, learned-rule exceptions, postponed bias checks, and a second coverage route introduced after observing a particular result.

The disclosure is useful. The claim that the changed procedure is necessarily stricter is unsupported. A smaller fixed sample makes an individual exact test harder to pass at a given observed proportion. Repeated opportunities to pass, or accepting either of two tests, have a different error probability.

The implementation also departs from the stated full-run replacement rule in B2. It never reconstructs the complete route from the replacement rows.

**Confidence:** High.

**Smallest fix.** Classify the amended readings as exploratory screening. Apply the original final decision rule to unresolved or binding cells, or specify and validate a sequential procedure before using it for certification.

### M3. The package applies measured entries outside the configurations studied

**`src/cleverly/_inference_status.py:856–902,1019–1025`**  
**`src/cleverly/_support.py:2697–2706,2814–2823`**  
**`tests/studies/few_cluster_floor_tmle.py:303–311,549–578`**  
**`tests/studies/few_cluster_point_estimands.py:554–603`**

**Input.** A declared-mechanism, cross-fitted, foldwise DRTMLE fit with a different nonempty guard, different reduced-regression learners, different fold count or different propensity bounds.

The study uses fixed reduced learners, a specific fold rule, `(0.01, 0.99)` bounds and a replacement stream excluding propensities outside those bounds.

The family selector requires a declared mechanism and foldwise splitting. It does not enforce those other conditions. The truncation check in this selector concerns estimated-mechanism stacked TMLE. Both the fit and support-key routes therefore reach DRTMLE entries outside the measured configuration.

Other extrapolations include binary to other outcomes, sampling weights, and working models that meet the structural screen but differ from the simulated design. The method page acknowledges several of these limitations. It does not make them conditions of the floor lookup.

There is also count extrapolation. The ladders omit 11–14, 16–19, 21–29 and 31–38. The lookup accepts intervening integers. For example, DRTMLE `rr` at 11 reads the floor of 10 without a simulated 11-cluster cell.

**Confidence:** High for the lookup and evidence gap. Other independent support conditions can still downgrade a particular fit.

**Smallest fix.** Distinguish measured from extrapolated configurations in the status and documentation. Enforce the material DRTMLE restrictions where the label is intended to certify measured coverage.

### M4. The surviving tests do not establish the identity of every audit or diagnostic row

**`tests/unit/test_few_cluster_point_estimands_record.py:289–330`**  
**`tests/unit/test_recorded_before.py:52–85`**  
**`tests/diagnostics/x313_later_code/run.py:224–258`**

**Input.** Replace a nonsampled audit observation, or replace a diagnostic row while preserving the expected dimensions.

The audit reconstruction checks every 400th estimate cell. The other cells receive aggregate checks on counts and sums of replicate numbers and their squares. Those checks do not identify the observations uniquely. For example, `{0,4,5}` and `{1,2,6}` both have sum 9 and squared sum 41.

The deleted replay test checked the total audit-row count and every declared draw key. The new tests do not provide equivalent replay coverage. Manifest hashes protect the committed artifact against an unaccompanied edit, but cannot detect a replacement followed by regeneration of the manifest.

The later-code CSV has no corresponding complete, independent test of cell identity and recomputed decisions.

**Confidence:** High.

**Smallest fix.** Check every audit `(cell, replicate)` identity against the expected set less recorded failures. Add a test that independently reconstructs the diagnostic cell set and decisions from the saved evidence.

## Minor findings

### m1. The historical stacked ATE range excludes two configurations

**`docs/technical-reference/method-evidence/few-cluster-point-estimands.md:98–99`**  
**`docs/roadmap.md:2625`**

At six clusters on `unequal_share`, the first run at `fda49c30` records:

| Stacked configuration | Coverage | Positive verdict |
|---|---:|---|
| Five covariates, estimated | 0.897000 | Fail |
| Five covariates, known | 0.908875 | Pass |
| Ordinary, estimated | 0.912000 | Pass |
| Ordinary, known | 0.907125 | Fail |

The stated range of 0.897–0.907 is the range among failing positives. The full range is **0.897–0.912**.

**Confidence:** High.  
**Smallest fix.** Qualify the range as failing positives or print the full range.

### m2. The page overcounts terminal licensing keys

**`docs/technical-reference/method-evidence/few-cluster-point-estimands.md:359–364`**

The page says 13 terminal keys. `pilot-sizing.csv` contains **12 terminal keys**, five step-1 keys and one step-2 key. The page's own enumeration also adds to 12.

**Confidence:** High.  
**Smallest fix.** Change 13 to 12.

### m3. The fitted-failure explanation omits nonconvergence

**`docs/technical-reference/method-evidence/few-cluster-point-estimands.md:380–386`**

The total of 4,829 is correct. The 2,739 singular/separated GLMs and 1,966 missing estimates are also correct. But the residual failures include **15 binomial and six multinomial GLMs that did not converge**, in addition to the listed fold and outcome failures.

**Confidence:** High.  
**Smallest fix.** Include the 21 nonconvergences in the breakdown.

### m4. A withheld primary interval can still count as a hit

**`tests/studies/few_cluster_point_estimands.py:1562–1593`**

When the primary interval is withheld, the stored coverage flag is `int(psi == reference)`. A withheld estimate exactly equal to its truth would therefore count as covered.

The property-arm implementation correctly requires a shown interval. The actual withheld primary draw, replicate 1241, has unequal estimate and truth and correctly counts as a miss.

**Confidence:** High.  
**Smallest fix.** Set the withheld primary's `covered` field unconditionally to zero and retain an explicit withholding indicator.

---

## What I checked and found sound

### 1. Independent floor reconstruction — no finding under the stated rule

I reconstructed the verdicts from the declared cells, positive coverage and bias, shown-draw availability, control ceilings, pilot licensing, joining step laws and failure accounting. For each key I selected the smallest eligible ladder count above its last gated failure, with 40 as fallback.

| Check | Result |
|---|---:|
| Declared estimate cells | 22,680 |
| Floor keys, including four ATE keys | 121 |
| Reconstructed floors disagreeing with `point-floors.csv` | 0 |
| Package entries disagreeing with first registration plus rerun and family floor | 0 |
| Keys reading higher than first registration | 4 |
| Keys reading lower than first registration | 44 |
| Entries below the immediate predecessor's reading | 62 |
| Positives at or above shipped entries | 9,294 |
| Failing positives among them | 0 |
| Red controls among them | 1,348 |
| Gated failures among them | 0 |

All 1,348 red controls are excluded by the declared licensing rule. No missing verdict or missing declared ladder count was found at or above an entry.

The four changes are supported by the following width failures at the former entries.

| DRTMLE kind | First registration | Immediate predecessor | Rerun | Shipped | Largest relevant upper endpoint |
|---|---:|---:|---:|---:|---:|
| `par` | 9 | 30 | 10 | 10 | 1.242940 |
| `rr` | 9 | 30 | 10 | 10 | 1.241223 |
| `arms3_mean` | 10 | 30 | 15 | 15 | 1.229890 |
| `stratum_arm_mean` | 15 | 40 | 20 | 20 | 1.222715 |

**Important distinction.** The previous `point-floors.csv` at `15be3f699…` is the intermediate X151 regeneration. Taking the maximum with that file would produce 62 entries higher than shipped. The implementation instead uses `point-floors-registered.csv`, which I verified byte-for-byte against the first run at `fda49c30`. The change explicitly describes that choice. No previously shipped entry decreases.

### 2. Larger-of-two rule — no finding for its intended conservative use

Taking the maximum requires both selected runs to permit a count. It is conservative against accepting a count that either rejects.

At 8,000 replications the 99% exact coverage gate requires at least **7,269 hits**. The probability of passing is approximately:

| True coverage | Probability of passing the coverage gate |
|---|---:|
| 0.900 | 0.00492 |
| 0.910 | 0.67491 |
| 0.920 | 0.99989 |

The maximum can retain a high entry because of Monte Carlo variability. It cannot be interpreted as two independent confirmations because the runs reuse seeds and evaluate different interval implementations.

I found no claim that a gated failure in either of the two selected records establishes coverage at that count. The historical over-width record is separately identified.

The main study retains the same seeds, 3,000 primary replications, 8,000 property replications, 100 audit replications, 10,000 bootstrap replications, 99% confidence level, 0.90 coverage floor, 0.25 bias margin, 0.80 and 1.20 control limits, and 1% fitting-failure allowance. The later-code diagnostic changes are addressed separately above.

### 3. Later-code reading

The diagnostic's selected identities match the declared study cells for the stated selection rule.

| Group | Fits | Cells | Recorded passes |
|---|---:|---:|---:|
| TMLE coefficients | 364 | 1,036 | 1,036 |
| Learned rules | 26 | 32 | 32 |
| DRTMLE | 97 | 651 | 648 |
| **Total** | **487** | **1,719** | **1,716** |

Recomputing the passing paths gives:

| Passing path | Cells |
|---|---:|
| Full 8,000-draw reading | 78 |
| Short reading satisfying both coverage calculations | 1,326 |
| Short reading satisfying only `B - U` | 277 |
| Short reading satisfying only the new coverage lower limit | 3 |
| Learned-rule exception | 32 |
| **Total** | **1,716** |

The CSV reproduces the stated paired totals, largest withheld share of 0.0471, and lowest 8,000-draw coverage of 0.9214. Recomputing withholding endpoints from integer counts produced no rounding-induced change to the shortcut verdicts.

**Change scope.** The coefficient leverage code restricts itself to the working-model and effect-modification groups. X333's observed TMLE estimate movements are confined to log-ratio projections at 9 and 10. X339 affects classification and the recorded package kind. The outcome-bound change reaches logistic targeting more generally, including TMLE fits for which the diagnostic uses pre-X337 readings. Across the audited DRTMLE options, 45,241 paired estimates move.

**Learned-rule widening.** `src/cleverly/inference/fold_covariance.py:101–108` adds zero or a nonnegative covariance to the influence variance. Holding the estimate, underlying variance, reference and availability fixed, X332 cannot shorten the interval. No finding for that isolated mathematical claim.

The page's general coverage formula does omit the learned-rule exception. For example, `reading.csv:669` passes with 375/400 hits, whose exact lower limit is 0.89955, and `B-U` approximately 0.8924. Its actual justification is the separate widening argument.

### 4. Documentation and below-floor results

**No finding** on the published floor matrix, all 121 generated key rows, or their red-cell counts.

The 9,294 above-entry positives have coverage 0.910250–0.986125, median 0.947750. The ATE range through ten clusters is 0.923125–0.965875. The four raised kinds' positives at their former entries cover 0.930875–0.980375.

The in-sample ATE on `unequal_share` at 6–8 clusters really does pass in the rerun, with coverage 0.922500–0.936250. Its earlier undercoverage is correctly attributed to the first run. The lower arm-mean readings are also real. I found no claim that those counts now receive supported status.

`inference.md` and `cv-tmle.md` retain the registered floors. The roadmap identifies its historical readings, subject to m1. The blanket description of the interval as \(t_{J-2}\) should be read with care because fold-evaluated and coefficient-specific references differ.

Other reproduced quantities include:

- 38,979 passing gated cells of 45,360.
- 6,381 red cells, including 1,323 positives.
- 726 positivity replacements.
- 509 accounting failures, including 134 over the failure bound.
- 1,505 heavy-tailed cells.
- 146 positive and one paired delta-method discrepancies above 0.005.
- Approximately 1,228 CPU-hours.
- Primary coverage 0.959333, SE ratio 1.018250 and standardized bias 0.089619.

### 5. Records and tests

**No finding** on removing the historical width owner from `red_cells.py` and the red-cell ledger. All 98 remaining keys with red cells have matching ledger counts. The old primary width failure is gone. No current measured floor exceeds its package entry.

The pending entries for the old sparse-arm variance change have earned removal for that particular rerun. The separate claim that the later-code evidence closes the whole question is addressed in B4.

The surviving floor and ledger tests are stronger than the former strict expected failure in several respects:

- A package entry set too low fails the exact dictionary comparison.
- A missing declared positive or control fails the route reconstruction.
- A missing red key or incorrect red count conflicts with reconstructed routes or ledger ownership.
- The moment checks independently recover the committed positive coverage and bias decisions.

They do not fully guard against row substitution, as described in M4.

## What I could not check

- The plans remote no longer advertised `claude/project-thread-751ciw`. The requested detached plans commit was nevertheless available and verified.
- The individual later-code refit parquets and their `before/` counterparts are absent from the committed diagnostic directory. I could not independently verify their generating revision, draw identities, individual width alternatives or full-run bias verdicts.
- I could not establish the stated magnitude of the post-X337 TMLE movements from the committed reading, which explicitly predates that change for TMLE.
- The 30-draw merge-commit projection check mentioned in `plan.md:418` was not independently reproducible from the permitted material.
- No test suite, study or refit was run. The review was confined to the requested committed evidence and short calculations.

The library working tree was clean at completion. Nothing was pushed.

## Commands and tools used

One persistent Bash shell, opened with `exec_command` and maintained with `write_stdin`. No app, connector or `gh` was used.

**Checkout and verification**

```bash
bash --noprofile --norc -i
unset HISTFILE
export GIT_PAGER=cat PYTHONDONTWRITEBYTECODE=1
stty -echo

git clone --filter=blob:none --no-checkout https://github.com/esbraun/cleverly-tmle.git /dev/shm/tmle
cd /dev/shm/tmle
git sparse-checkout set --no-cone '/*' '!/tests/canonical/*/' '/tests/canonical/few_cluster_point_estimands/'
git checkout --detach ddf513c6afc11eacf699c256ab80cb0d921b150d

git clone --filter=blob:none https://github.com/esbraun/cleverly-beta-plans.git /dev/shm/plans
cd /dev/shm/plans
git fetch origin claude/project-thread-751ciw
git -C /dev/shm/plans fetch -q origin claude/project-thread-751ciw
git -C /dev/shm/plans checkout -q --detach f347f1294a12e6180dca20986dcdda63b6de6f5f
git -C /dev/shm/plans rev-parse HEAD
cd /dev/shm/tmle
git rev-parse HEAD
git status --short
```

**Git inspection**, with repeated path-filtered invocations grouped:

```bash
git diff --stat 15be3f69926f266fc10ccc891739fb1c2d70752c HEAD
git diff --name-only 15be3f69926f266fc10ccc891739fb1c2d70752c HEAD
git diff 15be3f69926f266fc10ccc891739fb1c2d70752c HEAD -- <reviewed paths>
git diff -U0 15be3f69926f266fc10ccc891739fb1c2d70752c HEAD -- <reviewed paths>
git diff --stat 9029c60ed ffde0a0dd2e9 -- <study paths>
git diff -U0 9029c60ed ffde0a0dd2e9 -- <study paths>
git diff --stat fda49c30 ffde0a0dd2e9 -- <study paths>
git diff -U0 fda49c30 9029c60ed -- <study paths>
git diff --name-only ffde0a0dd2e9 HEAD -- src
git diff --stat ffde0a0dd2e9 HEAD -- <reviewed paths>
git diff -U0 ffde0a0dd2e9 HEAD -- <reviewed paths>
git show 15be3f69926f266fc10ccc891739fb1c2d70752c:<record paths>
git show fda49c30:tests/canonical/few_cluster_point_estimands/point-floors.csv
git show fda49c30:tests/canonical/few_cluster_point_estimands/properties.csv
```

**Shell inspection and calculation commands**, grouping repeated searches and ranges:

```text
ls, ls -a, ls -lh, wc -l, which rg, cat, nl -ba, sed -n, sed,
rg, grep, head, tail, cut, sort, uniq -c, zcat, awk, cmp,
sha256sum, df -h, history, fc -ln, mkdir -p, export,
python -c, python -iq, python - <<'PY', rm -rf, exit
```

The Python calculations used `ast`, `re`, `subprocess`, `importlib.util`, `hashlib`, `json`, `pandas`, `numpy`, `scipy.stats` and `duckdb`. They covered the floor reconstruction, old-record comparisons, diagnostic joins, binomial and beta calculations, document-table checks, artifact hashes, Parquet moments, kurtosis, delta-method endpoints and primary-row inspection.

The Parquet reader was installed temporarily inside the library clone and removed afterward.

```bash
mkdir -p .git/review
TMPDIR="$PWD/.git/review" HOME="$PWD/.git/review" \
  python -m pip install --no-cache-dir --disable-pip-version-check \
  --no-deps --target .git/review duckdb -q
export PYTHONPATH=$PWD/.git/review
rm -rf -- .git/review
git status --short
git rev-parse HEAD
exit
```

The only plans files read were `rows/X313/rerun-fcpe/coefficients/raise-rule.md`, `rows/X313/scope.md` and `rows/X313/plan.md`.