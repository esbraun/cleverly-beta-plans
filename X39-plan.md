# X39 plan: longitudinal evidence over three to five decisions (rev 4.4)

Row: roadmap B1, X39 in `docs/roadmap.md` (`docs/roadmap.md:652-670` at cleverly-tmle `bb7a0ce`).
Owner: cloud session qy2g99, branch `claude/project-thread-qy2g99` in both repos. Rev 1 to rev 3.1
written 2026-10-14 (history in `_x39/X39-plan-rev3.1.md`); rev 4 written 2026-10-14 against
`X39-plan-review-rev3.md`, under the user's decision of the same day to accept X39 on Python
property evidence and defer the R comparators to X59. Rev 4.1 written 2026-10-14 against
`X39-plan-review-rev4.md` (four majors, eight minors, one nit), under the session's Q14 decision
(raise $N_{\max}$ for the S2 `LTMLE` third-arm control only). Every code anchor is at `bb7a0ce`
unless a line says otherwise; rev-4.1 anchors into `tests/studies/evidence/replication.py` and
`tests/canonical/regenerate.py` are at `origin/main` `ca535ac9` (#302, the comparator-pending
state; `replication.py` is unchanged from `65464964`). Rev 4 is kept byte for byte at
`_x39/X39-plan-rev4.md` (sha256 `52ce1fda...`), rev 3.1 at `_x39/X39-plan-rev3.1.md` (sha256
`bbbf69cc...`), rev 3 at `_x39/X39-plan-rev3.md`, rev 2 at `_x39/X39-plan-rev2.md`, rev 1 at
`_x39/X39-plan-rev1.md`.

Rev 4.2 written 2026-10-15 against `X39-impl-review.md` (three majors, six minors, three nits);
it changes no law, margin, floor or test. Rev 4.1 is kept at `_x39/X39-plan-rev4.1.md`.

Rev 4.3 written 2026-10-16 against `X39-se-design.md` (rev 2.1) and `X39-se-design-review.md`,
under the coordinator's decisions Q-E3 (C1), Q-E5, Q-E6 and the interval, band, cross-fit and
support-row decisions below. It changes one family-wide rule (the Wald n rule of section 5.1) and
amends the sentence of section 5.3 that forbade it. It moves no law, margin or floor. Rev 4.2 is
kept byte for byte at `_x39/X39-plan-rev4.2.md`.

Rev 4.4 written 2026-10-16 under the owner's two decisions of that day (04:28Z and 04:31Z), quoted
in "Change log (rev 4.4)" below. It fixes B at 199, restricts the gated BCa interval to the rows
where the Wald interval is not gated, gives S1 its Rademacher band again, gates the S2 bootstrap
band, raises the MSM scenario to n = 96,000, and ships the code PR with every X39 support row
experimental. Rev 4.3 is kept byte for byte at `_x39/X39-plan-rev4.3.md`.

The row is evidence. It registers three studies over 3, 4 and 5 decision nodes, for `LTMLE` and
`SDR`, with censoring and support loss that grows over time. The evidence is property evidence:
exact-law witnesses, property cells and primary truth rows, with no comparator. It changes `src/`
only where a study or a witness exposes a defect (section 3.1 found none by probe). A defect found
later is fixed in this row, and the affected study is regenerated in the same PR. It changes one
piece of shared harness: a per-scenario n in the primary driver (Q10(a), section 5.4).

## Change log (rev 4.4)

Code: cleverly-tmle `claude/project-thread-qy2g99`, commits `1d73e5c6`, `e8583b92`, `a83b143a`.

**Decisions quoted.**
- Owner, 2026-10-16 04:28Z: "validate the bootstrap where the wald fails and use b=199."
- Owner, 2026-10-16 04:31Z: "ship it as experimental and then wait for the study for a transition."

**Ship experimental, transition by follow-up PR after the studies.** The X39 code PR merges
before any study runs. It adds no X39 `SupportRow` to `_support_rows.py`. The 17 prepared rows
stay in `tests/studies/long_horizon_support.py`, so every X39 cell and every bootstrap kind
stays `experimental` in the package. The three studies stay unregistered and commit no summaries.
The post-run gate tests skip with the reason "the declared run is pending". The registration
test (`test_the_rows_move_into_the_package_once_the_studies_register`) fails the day the three
studies register while the prepared module still exists, so it guards the follow-up PR. The
follow-up PR runs the declared studies, moves the rows and cases, and deletes the prepared module.

| decision | change | section |
| --- | --- | --- |
| **B = 199** | `B_GATE = 199` for the truth rows, the primary phase, the `truth_boot` and `band_boot` pilots, the cost model and the claims. The claims name B = 199. B = 399 appears below only in the rev 4.3 text that this log supersedes. | 5.4, 5.6 |
| **BCa where the Wald fails** | A single-fold row gates BCa only where its scenario n is below $2 n_\kappa$ of the row (`interval_of`). Where $n \ge 2 n_\kappa$ the Wald row gates and the `__bca` row reports. Every bootstrapped scenario holds at least one row below $2 n_\kappa$, so all 23 keep fitting with the bootstrap. Gated rows: 114 (Wald 74, BCa 40) against 176. | 5.4, 5.6 |
| **S1 band** | S1 gates the Wald-curve Rademacher multiplier band of the influence curves. Its rev 4.2 pilot passed at joint coverage 0.9425, R = 4,000. S1 has no bootstrap band: no `band_boot` stream and no bootstrap fit set. | 5.2, 5.6 |
| **S2 band** | S2 gates the studentized bootstrap sup-t band at B = 199 (`k5__simultaneous_band`). Its Rademacher band stays the reporting row `k5__ic_band`. | 5.2, 5.6 |
| **MSM** (open item 1 of rev 4.3) | `binary_k5_msm` runs at n = 96,000 = `round_n(2 n_\kappa)` (intercept 94,226, duration 50,908), so both Wald coefficients gate. The primary seed layout does not move: `replicate_seed` depends on the scenario name and index, not on n. The pinned `truth` stream of the scenario keeps n = 48,000 and a `truth_msm` stream at 96,000 is appended. `read_truth` skips a stream whose n differs from the scenario's declared n. | 5.4 |
| **Schema** (open item 2) | The shared replicate schema does not allow optional columns: `validate_replicates` requires `tuple(rows.columns) == REPLICATE_COLUMNS` for every registered study. `sparse_warning` and `n_failed` stay in the pilot rows and the in-memory rows of the primary phase. They do not enter `results.csv`. Widening the check moves the validation of every committed study, so it needs a shared-harness change of its own. | 5.4 |
| support rows | The S1 `binary_k5` row licenses `band`. The S2 `categorical_k5` row licenses `bootstrap_band`. `bootstrap_bca` is licensed only on the rows with a gated BCa cell. Elsewhere BCa stays experimental. The MSM row licenses `wald` on both coefficients. | 6 |
| pilots | Parts 3,449 onward change: `truth_boot` (92 parts) keeps S3 first and the stop rule; `band_boot` falls to 32 parts (S2 only); `f2_c1` is unchanged; `truth_msm` adds 4 parts. The first 3,449 idents, order and seeds are unchanged (digest test). | 5.3 |

**Pilots and gates.** `truth_boot` runs the BCa fit on every bootstrapped scenario. Its reading
counts only the gated rows, so a Wald-gated row sets R through its Wald coverage and a
BCa-gated row through its BCa coverage. The S3 stop rule is unchanged.

**Budget (rev 4.4).** Cloud CPU-h, from `python -m tests.long_horizon_pilots list` and the cost
model (`CLOUD_FACTOR` 2.9, resample rates of rev 4.3).

| item | rev 4.3 | rev 4.4 |
| --- | ---: | ---: |
| pilots, rev 4.1 and 4.2 (3,449 parts) | 185.6 | 185.6 |
| `truth_boot` (92 parts) | 170.6 | 92.3 |
| `band_boot` | 361.2 (64 parts) | 138.7 (32 parts, S2) |
| `f2_c1` (1,376 parts) | 133.6 | 133.6 |
| `truth_msm` (4 parts) | none | 0.5 |
| factor-2 scans (4 parts) | 0.0 | 0.0 |
| **pilots, total** | **851.0 (4,985 parts)** | **550.7 (4,957 parts)** |
| primary, R = 1,200 | 531.8 | 296.9 |
| calibration property cells, R = 6,000 | 255.2 | 255.2 |
| band property cells, R = 4,000 (S1 Wald-curve, S2 bootstrap) | 452.0 (S1 and S2 bootstrap) | 179.3 (5.9 and 173.4) |
| other property cells, provisional R | 113.7 | 113.7 |
| **properties, total** | **820.9** | **548.2** |
| **total, primary R = 1,200** | **about 2,204** | **about 1,396** |
| primary at R = 3,000 | 1,329.5 | 742.3 |
| **total, primary R = 3,000** | **about 3,001** | **about 1,841** |

The rev 4.3 column is recomputed with the same cost model. The rev 4.3 text quoted about 2,100
and left out the 113.7 CPU-h of the other property cells. The `band_boot` row of rev 4.3 is the
S1 and S2 pair at B = 399. The new-pilot total of rev 4.4 is 365.2 CPU-h (the four factor-2 scans
are 0.1). The MSM change costs 0.73 CPU-h in the primary phase at R = 1,200 and 0.49 in the pilot. On four
cores the total at R = 1,200 reads about 350 h.

**Disclosure.**
1. The bootstrap is validated only where the Wald interval is not gated ($n < 2 n_\kappa$). Where
   $n \ge 2 n_\kappa$ the BCa row reports and carries no claim.
2. B = 199 gives the BCa limits at the 5th and 195th order statistics of the resamples. The
   Monte Carlo error of a limit is larger than at B = 399. The gate reads coverage, not the
   limits, and the claim names B = 199.
3. S1 gates a band chosen after a sampled reading: the rev 4.2 band pilot (joint coverage 0.9425,
   R = 4,000). S1 carries no bootstrap-band evidence, and its `bootstrap_band` kind is not
   licensed.
4. The SDR bootstrap interval has its first evidence in the `truth_boot` S3 pilot. The SDR bootstrap
   band is experimental.
5. The cross-fitted bootstrap and the Wald rows below $2 n_\kappa$ are experimental (X20).
6. `sparse_warning` and `n_failed` are not in `results.csv`.
7. Every X39 cell stays `experimental` in the shipped package until the follow-up PR.

**Run commands** (from the repository root, `OMP_NUM_THREADS=1`, `PYTHONPATH=.`). Order matters.
Part ranges: `lawscan` 3449 to 3453, `truth_boot` 3453 to 3545 (S3 first, S1 from 3497),
`band_boot` 3545 to 3577, `f2_c1` 3577 to 4953, `truth_msm` 4953 to 4957.

    python -m tests.long_horizon_pilots list
    python -m tests.long_horizon_pilots run --family lawscan --from 3449
    python -m tests.long_horizon_pilots run --family truth_boot --to 3497   # S3 first
    python -m tests.long_horizon_pilots merge        # prints the S3 reading; stops on "-> stop"
    python -m tests.long_horizon_pilots run --family truth_boot
    python -m tests.long_horizon_pilots run --family band_boot
    python -m tests.long_horizon_pilots run --family f2_c1
    python -m tests.long_horizon_pilots run --family truth_msm
    python -m tests.long_horizon_pilots merge

## Review remediation (rev 4.3)

The rev 4.4 change log above supersedes this section where they differ (B = 199, BCa scope, the
S1 band, the MSM n, the budget and the run list).

Code: cleverly-tmle `claude/project-thread-qy2g99` (S7 study modules, S8 pilot streams). Every
CPU-h below is the cloud model (`CLOUD_FACTOR` 2.9 over the scratch machine), with the package
fast path measured at $\varphi = 1.66$ (`X39-se-design.md` section 6).

| decision | change | section |
| --- | --- | --- |
| **Q-E3 (C1)** | the Wald SE-ratio calibration cells move to $n \ge 2 n_\kappa$. This is a family-wide change of the section 5.1 n rule ($C_\kappa$ 0.25 to 0.177 for every Wald-gated cell and row). 43 of 65 cells move (S1 8, S2 14, S3 21). Four quantities whose $2 n_\kappa$ exceeds $N_{\max}$ take a new fallback law from the section 5.1 scan at 0.177 (below) | 5.1, 5.3 |
| **Q-E6** | a Wald row is gated only where its scenario n is at least $2 n_\kappa$ of the row. Below that it is a reporting row. Gated rows: 176 (Wald 72, BCa 104), against 120 in rev 4.2 | 5.3, 5.6 |
| BCa | (rev 4.4: B = 199, gated only where the Wald row is not) every single-fold, non-MSM truth row gated the BCa interval at B = 399 (estimand `<name>__bca`, SE = bootstrap SD) | 5.4, 5.6 |
| band | (rev 4.4: S1 gates the Rademacher band; S2 gates the sup-t band at B = 199) S1 and S2 gated the studentized bootstrap sup-t band at B = 399 (`k5__simultaneous_band`). The Rademacher band of the influence curves becomes the reporting row `k5__ic_band`. A band pilot stop means diagnose, not switch construction. The SDR bootstrap band stays experimental, with no gated row | 5.2, 5.6 |
| **Q-E5** | the `truth_boot` pilot is the first SDR BCa evidence. The S3 parts run first, and a failing reading stops the run (`run` refuses S1 and S2 parts until the S3 reading passes). Each replicate records `n_failed` (refits dropped by the bootstrap, the separation record) and a replicate failure | 5.3 |
| cross-fitted fits | experimental, with the X20 limits. The six cross-fitted Wald rows below $2 n_\kappa$ lose their gate. A per-row `sparse_warning` column records whether `SparseInfluenceWarning` fires | 5.3, 5.6 |
| support rows | 17 `SupportRow`s and their cases are prepared in `tests/studies/long_horizon_support.py`, one per estimator, K, arm count, splitting and working model the studies cover. They license `point`, `wald`, `bootstrap_bca` and, for S1 and S2 at K = 5, `bootstrap_band`. They cannot enter `_support_rows.py` until the studies register (the slugs must be registered), so a post-run test fails the day all three register | 6 |

**Amendment of section 5.3.** The sentence "It never raises n, changes a law or moves a margin to
reach a floor" gains: "except the rev 4.3 family-wide n rule $n \ge 2 n_\kappa$ for the Wald
interval, fixed once, before the final run".

**Theory link (review R-e).** Under a studentization model the $\kappa$-driven coverage error is
about $\phi(z)\,z\,(1+z^2)\,v/4 \approx 0.14\,v$ with $v = (\kappa-1)/n$. That is 0.0087 at
$n_\kappa$ and 0.0043 at $2 n_\kappa$. BD measured the total loss at about three times the linear
term. So $2 n_\kappa$ is the first power-of-two multiple whose predicted total fits inside the
gate's 0.0135 tolerance. The factor 3 is itself a disclosed reading.

**Lock.** The factor 2 is fixed. A later failure of a Wald-gated cell, including after the
`truth_boot` pilot or the `f2_c1` pilot, is a red cell under the section 5.6 reading. It is not a
reason to re-tune the factor.

**Design steps taken after a sampled reading (rows 13 to 18 of the section 5.3 table).** These
are the first plan steps that read a sampled estimate: the truth pilots (`truthse.csv`) and the F2
pilot (`merged-report.txt:86, 88, 124`: S2 K = 5 `policy_vs_ref` SE ratio 0.958, coverage 0.934;
`static_contrast` 0.964, 0.933; "k 17 F2 R none").

**New pilot families** (`tests/long_horizon_pilots.py`; parts 3,449 onward, the first 3,449 idents,
order and seeds unchanged and pinned in `tests/unit/test_long_horizon_pilots.py`).

| family | parts | content | CPU-h |
| --- | ---: | --- | ---: |
| `lawscan` (factor 2) | 4 | the section 5.1 scan at $2 n_\kappa \le N_{\max}$ for the four moved quantities | 0.0 |
| `truth_boot` | 92 | 23 bootstrapped scenarios (S3, then S1, S2) x 400 replicates, B = 199, BCa and Wald rows, `n_failed`, `sparse_warning` | 92.3 |
| `band_boot` | 32 | S2 band x 3,200 replicates (32 blocks of 100), sup-t at B = 199, IC and pointwise controls | 138.7 |
| `f2_c1` | 1,376 | the 43 moved calibration cells x 3,200 replicates, with the `sparse_warning` column | 133.6 |
| `truth_msm` (rev 4.4) | 4 | `binary_k5_msm` x 400 replicates at n = 96,000 | 0.5 |
| total | 1,508 | 4,957 parts | 365.2 |

Resample cost is the measured slope of the package fast path between B = 10 and B = 30 on one
draw per scenario (`_x39/sefix/`; 0.011 to 0.253 s per resample on the scratch machine, 4 to 75
fits' worth at B = 399; B = 199 halves them). One draw per scenario is noisy, and the step-6 smoke replaces every rate.

**Budget (rev 4.3, superseded by the rev 4.4 table above).** Cloud CPU-h at primary R = 1,200 and provisional property R: the pilots
add 665 to the rev 4.2 pilots; the primary phase reads 531 (62 in rev 4.2) because every
single-fold truth row refits 399 times; the calibration property cells at R = 6,000 read 255 (202),
and the bootstrap band at R = 4,000 reads 452 against about 17 for the Rademacher band. The total
is about 2,100 CPU-h, about 530 h on four cores. Primary at R = 3,000 reads 1,328. The bootstrap
cost is the largest single item. The plan keeps B = 399 (a lower B would move the BCa order
statistics), so the budget stands unless the declared run is split further.

**Licensing matrix** (what each row kind licenses; the kinds are `cleverly._support.Kind`).

| row set | `point` | `wald` | `bootstrap_bca` | `bootstrap_band` | evidence |
| --- | :-: | :-: | :-: | :-: | --- |
| LTMLE binary K = 3, 4 | yes | yes | yes | no | S1 gated Wald and BCa rows, calibration cells |
| LTMLE binary K = 5 | yes | yes | yes | `band` kind | plus the S1 Rademacher band (rev 4.4); not `bootstrap_band` |
| LTMLE binary K = 5 MSM | yes | yes | no | no | both coefficients gate at n = 96,000 (rev 4.4); the MSM fit runs no bootstrap |
| LTMLE categorical K = 3, 4, 5 | yes | yes | yes | K = 5 only | S2 sup-t band at B = 199 |
| LTMLE categorical K = 5 cross-fitted | yes | yes | no | no | X20 limits |
| SDR binary K = 3, 4, 5 and categorical K = 5 | yes | yes | yes | no | S3; the SDR band is experimental |
| SDR categorical K = 3, 4 and K = 5 cross-fitted | yes | yes | no | no | property cells only, or X20 limits |
| learned third-arm fits | yes | no | no | no | necessity bias cells state no interval |

The IC `band` kind is listed by the S1 K = 5 row only (rev 4.4); S2 reports its IC band. `tests/unit/test_long_horizon_support.py` derives each
row's kinds from `GATED_ROWS` and the calibration cells and requires equality.

**Run commands** (from the repository root, `OMP_NUM_THREADS=1`, `PYTHONPATH=.`).

    python -m tests.long_horizon_pilots list
    python -m tests.long_horizon_pilots run --family lawscan --from 3449
    python -m tests.long_horizon_pilots run --family truth_boot --to <first S1 index>   # S3 first
    python -m tests.long_horizon_pilots merge        # prints the S3 reading; stops on "-> stop"
    python -m tests.long_horizon_pilots run --family truth_boot
    python -m tests.long_horizon_pilots run --family band_boot
    python -m tests.long_horizon_pilots run --family f2_c1
    python -m tests.long_horizon_pilots merge

The first S1 `truth_boot` index is printed by `list --family truth_boot`.

**Open items.** (1) `binary_k5_msm` holds no gated row: its n is 48,000 and $2 n_\kappa$ is 94,226
(intercept) and 50,908 (duration). The design note that it "holds none below $2 n_\kappa$" was
wrong about the n. Raising it to 96,000 costs about 0.7 CPU-h and needs an appended stream.
(2) The shared replicate schema has no interval column, so the BCa rows ride on the `__bca`
suffix and `sparse_warning` exists in the pilot parts only. (3) The support rows wait for the
studies to register. (4) The resample rates come from one draw per scenario.

## Review remediation (rev 4.2)

Reviewed code: cleverly-tmle `claude/project-thread-qy2g99` at `ef4d7a52`. Fixed in `eaff6f49`,
`f6d1e27e` and `1aa9c4a5` (after the merge of `origin/main` `1dd77126`, X41). Details and tests are
in `X39-progress.md`, "Review remediation". The first 3,288 pilot parts keep their idents, order
and seeds (`tests/unit/test_long_horizon_pilots.py`); rev 4.2 appends 161 parts and 15.1 CPU-h.

| finding | change | section |
| --- | --- | --- |
| **M1** pilot parts of several code states cannot be merged | `check --rtol` (default 1e-9; floating point at `isclose(rtol, atol=0)`, integers, booleans and text exactly) writes an equivalence record per part under `<root>/equivalence/`; `kinds` picks the cheapest part of each configuration kind in an index range; `merge --source ROOT --accept-key KEY` reads a foreign root only when its records cover every kind it contributes, and refuses otherwise | 5.6 |
| **M2** gated rows and cells not carried into the pilot or any gate | `GATED_ROWS` and `GATED_CELLS` in the design module; `read_truth` reads `GATED_ROWS` only; the design test fails on a red member once the summaries are committed and skips with a reason until then; the complete red-cell table is in the six study docstrings | 5.6 |
| **M3** the band is sized against the wrong rule and has no pilot | the band rule is the two-sided one; the 0.9293 sentence is replaced; a `band` pilot of 3,200 replicates per band sets R from (2,000 to 16,000) at pass probability 0.99, and stops when no rung reaches it | 5.3 |
| minor 1 the root-n control rung | kept at R = 1,000, claims nothing; the page does not list it as a control; `rung` pilots of 1,000 replicates per rung and study give the positive rungs' and slope rows' pass probability | 5.2, 5.3 |
| minor 2 F2 ignores the measured coverage | `D.calibration_pass` and `D.f2_family_pass` take each arm's measured coverage and its binomial error | 5.3 |
| minor 3 provisional R and budget | unchanged: updated when the local share lands | 5.6 |
| minor 4 S3 cross-fit comparison label | `comparison_overrides={"sdr_categorical_k5_crossfit:*": "different estimator"}` | 5.4 |
| minor 5 binding share | the `support_loss` and `learned_mechanism` rows record `binding_share_1` to `binding_share_5` (`diagnostics.support()`, `share_truncated`); the summary publishes the cell mean | 5.2, 5.6 |
| minor 6 per-node witness on the fallback laws | one exact `witness` part per distinct fallback law (7 parts); all 7 read valid at every node, 3 laws have one node at one tenth of the record | 4.2 |
| nit 1 | the outcome term reads `(1 + 0.1 (t-1))` | 5.1 |
| nit 2 | `sdr_policy_k5` reads 44,000 | 5.4 |
| nit 3 | open: the pages quote per-scenario n (step 10) | 6 |

## Review remediation (rev 4.1)

Every rev-4.1 number comes from a script in `_x39/rev41/` or `_x39/review4/`, run with
`/home/claude/cleverly-tmle/.venv/bin/python`, `OMP_NUM_THREADS=1`, at most two processes, every
log ending `exit 0` (section 9). The best-option rule of rev 4 stands: no law is weakened, no
margin moves, no floor is lowered, and no replicate count is bought.

| finding | change | section |
| --- | --- | --- |
| **M1** the necessity positives ran at their control's n | every necessity positive runs at its own stage-A $n'$ (the least favourable n of section 5.1), on the law its family's stage picks, in its own replicate stream; only the control moves to the stage-B, C or D n, as `double_robustness` already did. Positive n against control n, where they differ: `targeting_necessity` `respond` m = 2 at K = 3, 4, 5 (positive 4,000; control 12,000, 16,000, 16,000), `respond` m = 3 at K = 3 (4,000; 80,000) and K = 4 (16,000; 56,000); `censoring_necessity` S1 (8,000; 36,000), S2 (60,000; 128,000), S3 m = 2 (4,000; 16,000), S3 m = 3 (96,000; 116,000); `policy_necessity` m = 2 in S1 and S3 (4,000; 16,000); `rule_necessity` S1 (4,000; 116,000) and S2 (4,000; 112,000); the S2 third arm (Q14). Every positive and every control is its own stream, also where the two n agree. The design test prints both n for every family. The bias pilots read the positives only | 5.2, 5.3, 5.6 |
| **M2** the "rules changed after a reading" disclosure was incomplete | "No other rule changed after a reading" is replaced by a table of every design step taken after an exact-law reading (eleven steps), each with the original rule's outcome and the claim the moved cell supports. None reads a sampled estimate. Section 6 gains a "claims each page narrows" table: S2 rule necessity at K = 3 only; the S3 sample control breaks every odd node at once; the S1 and S2 censoring controls run with $\gamma_C = 2$, a law that is not a study law; the material targeting move is the node-K update of a weak outcome learner (O3 in 11 cells, O4 in one), and the declared GLM's move is 0.02 to 1.79 sampling SDs; the S2 third-arm control runs at the raised cap. The section 6 evidence-label row names the rung and "node K" | 5.3, 6, 8 |
| **M3** Q14 not written as a computable rule | Q14 decided (session, 2026-10-14): raise the cap for this one control. $N'_{\max}$ is the smallest n at which any (law, candidate) of a full eight-candidate scan over the 36 grid laws reaches $d \ge 3$; stage C then runs at $N'_{\max}$ for this control's law scan only. Section 5.1, every law assignment and every other cell keep $N_{\max} = 128{,}000$. The full scan ran in this session (`rev41/third_full_*.log`, review4's scoring script unchanged): see section 5.3 for $N'_{\max}$ and the pick. The design test scores all eight candidates on every law it scans. The cell leaves the refused table; budget, sections 5.2 and 5.6 and Q14 updated | 5.3, 5.2, 5.6, 8 |
| **M4** the step-3 pilots had no merged resume path | the pilots run through RM39b1's merged `replication.fit_replicates` with a checkpoint root (`tests/studies/evidence/replication.py:178-187` `checkpoints`, `:427-511` `fit_replicates`, its `checkpoint=` argument at `:440` and `:468-469`, the per-replicate checkpoint write in `_work` at `:348-363`, at `origin/main` `65464964`), in a new driver `tests/long_horizon_pilots.py`. A re-run reuses each finished replicate; a killed worker's replicate re-runs alone. Step 3 no longer waits for RM39b2. RM39b2 stays a hard dependency at step 4b, and so at steps 5 to 8; section 7 lists the dependencies in step order | 3.3, 5.6, 7 |
| minor 1 the Monte Carlo check fitted the engine | the sentence now says the rev-4 check fitted the exact-frame engine. The design test adds a Monte Carlo through `cleverly` (and `untargeted_plugin`) for one control per family, `SDR` included, plus a large-n O3 and O4 cell and the Q14 control: 11 cells, 400 draws each, pass when the sampling SD and the bias each lie within 3 MC errors of the exact values | 5.3, 5.6 |
| minor 2 the budget is low by about a third | re-costed by plan kind (static 0.6, rule 1.25, policy 8.6 µs at m = 3 and 2.1 at m = 2, on a 2.7 µs base, `review4/plancost_32000*.log`), with the M1 positive streams, the Q14 cell and the Monte Carlo check: about 554 cloud CPU-h at primary R = 1,200 (160 pilots, 331 property including 14.6 for Q14, 63 primary), about 648 at R = 3,000; about 138 h wall on 4 cores, about 69 two-hour resumes (`rev41/budget41.log`). The policy density in `tests/longitudinal_horizon_plans.py` is vectorized (no per-row `np.roll`) | 5.6, 3.3 |
| minor 3 the per-node ladder is degenerate at node 1 | rung D3, `FixedOffsetLearner` (the declared GLM with the fixed offset $0.8\,z^2$, outside the design's span), runs before the one-tenth fallback at node 1 | 4.2, 3.3 |
| minor 4 the pseudo-outcome mutation with O3 sees one link | per-node runs with `NodePattern` (D1 at node $t+1$, the declared GLM elsewhere), recorded, asserted at one tenth where short | 4.2 |
| minor 5 primary resume wiring | `draw_and_fit` runs through `replication.fit_primary`; step 4a0 adds the per-scenario n to `run_key` (`regenerate.py:355-363` holds the single `record.n` today) | 5.6, 5.4 |
| minor 6 the third-arm candidate order is not unique | one order: node K with O1 to O4, then every node with O1 to O4, as `necessity.py` and `s3.py`. `thirdscan_full.py` scores every node first; on the scanned laws no tie at a picked n exists, so no pick moves | 5.3 |
| coordinator, 2026-10-14: #302 (`ca535ac9`) adds a comparator-pending state | the three records declare `pending_reference` (`ltmle`; `lmtp`; `lmtp`) and `pending_reason` (X59), keep `reference=None` as #302 requires, and pass a declared `Reference` to `regenerate.main` with a stub runner per study; the R phase does not run; tests that read reference rows branch on `comparator_state == "pending"`; pages and grid carry `PENDING_LABEL`; X59 starts from the pending state | 1.1, 3.4, 3.5, 5.4, 6, 7, 8, X59 |
| minor 7 stale logs | `rev4/nec_censoring_5_2.log` and `rev4/wit_third_3_LR.log` are replaced by the review's regenerations from the same scripts (`review4/nec_censoring_5_2.log`, `review4/wit_third_3_LR.log`); the design test regenerates every number from its own code | 5.3, 9 |
| minor 8 stage C "none needed" | `targeting_necessity` and `double_robustness` declare the stage-C law step, then a stop, if the design test's recomputation finds no stage-A or stage-B pick | 5.3 |
| nit 1 "stage D" undefined | stage D is defined: a family's declared structural step (the rule K step; the S3 node-set step) | 5.3 |

## Review remediation (rev 4)

Every rev-4 number comes from a script in `_x39/rev4/` run in this session with
`/home/claude/cleverly-tmle/.venv/bin/python`, `OMP_NUM_THREADS=1`, at most two processes
(section 9). The exact-frame engine reproduces `cleverly`'s `LTMLE` and `SDR` to about
$10^{-13}$. The rule for every choice: the best option on statistical merits. No law is weakened,
no margin moves, no floor is lowered, and no replicate count is bought.

| finding | change | section |
| --- | --- | --- |
| **B (blocker)** the necessity controls cannot fail, and the targeting claim has no working evidence | every control family has an ordered candidate list and a declared rule (stage A at the cell n; stage B at the smallest n up to 128,000; stage C a law step; a stop). Displacement uses the control's **true sampling SD** from stacked estimating equations, checked by Monte Carlo within one MC error. The 3 SD floor is unchanged. Picks: `targeting_necessity` all 12 cells at 3.05 to 12.25 SD (intercept rung in 11, L-blind GLM in one); the material targeting move equals the control bias, 0.018 to 0.055. Censoring 3.02 to 3.19 SD, policy 3.28 and 4.60 SD, rule 3.01 and 3.02 SD, S3 third arm 3.06 SD. Two controls have no candidate at $n \le 128{,}000$ and are refused with their reason: the S2 `LTMLE` third-arm control (best 296,000) and the S2 rule control at K = 4 and 5 (S2 uses K = 3). Two steps were added after an earlier stage stopped, and the plan says so: the rule K step and the S3 node-set step | 5.3, 5.2 |
| B, both-wrong on the sampling SD (minor 1) | rescored: m = 2 C2 reads 2.94 and m = 3 C4 2.21 on the sampling SD, so both rev-3.1 picks fail. New picks by the same list and rule: C1 at 40,000 (3.30 SD), C5 at 52,000 (3.09 SD) | 5.3 |
| M2(a) targeting witness inert at node 1 | per-node learner ladder through `NodePattern` (W-blind, then intercept, at the witness node only). Every (plan, node) pair meets 5 times all three floors on $L_R$ and every fallback law, except the reference `low`/`never` at node 1, where $g_1(0 \mid W)$ is nearly flat; those assert at one tenth of their exact record | 3.3, 4.2 |
| M2(b) third arm cannot pass the column route | new `KnownHorizonMechanism` and `HorizonComplementMechanism` on the learner route. Per node: curve departure 31.6 to $3.4\times10^5$; every node with the W-blind GLM: estimate moves $5.6\times10^{-3}$ to $1.1\times10^{-2}$ | 3.2, 3.3, 4.2 |
| M2(c) policy input and lagged rule are law-free | each mutation is stated per node or every node. Every node: policy input $6.7\times10^{-3}$ to $1.3\times10^{-2}$, lagged rule $8.7\times10^{-3}$ to $1.1\times10^{-2}$. Per node: recorded and asserted at one tenth. The lagged rule at node 2 reads $W \ge 2$ | 4.2 |
| M3 blind `OracleOffsetGLM` pseudo-outcome mutation | removed from the `OracleOffsetGLM` row; a new row runs it where $\varepsilon \ne 0$ (known mechanism, declared ladder): the intercept rung moves every plan by $5.0\times10^{-3}$ to $5.8\times10^{-2}$ | 4.2 |
| M4 S3 patterns not computable | patterns declared node by node, one mechanism list (M1 to M3), one pair list with an order, controls with one computation each. Stage C replaces the one-node control by `odd_nodes_both_wrong_control`. Pick (intercept, constant mechanism): positives at 56,000, controls at 56,000 (5.56 SD) and 72,000 (3.0 SD) | 4.2, 5.3 |
| minor 2 root-n paraphrase | the shipped rule is quoted from `property_verdicts.py:318-321` | 5.3 |
| minors 3, 4, 7 | "only that law" corrected to "the most depleted of eleven"; $n_\kappa$ from $\max(\kappa_{D^*}, \kappa_{D_\infty})$; $\mathcal Q$ derived from the scenario rows | 5.1, 5.2 |
| minor 5 stale cloud numbers | replaced by the rev-4 budget | 5.6, 7 |
| minor 6 gating scenario | a row is gated in the scenario of its configuration and law with the smallest n at least its $n_\kappa$; cross-fitted scenarios gate their own rows | 5.4 |
| nit 1 | R quoted on the 400 ladder (6,000 and 5,600) | 5.3 |
| **Python-only acceptance** | the three records keep `reference=None` (rev 4.1: the comparator-pending state of #302, section 1.1); per-scenario n stays; no sample hand-off; G-P, G1, margins, comparator pins and the R runners go to X59; `binary_policy_k5` folds into S1 `binary_k5`; primary R by truth rows on {1,200, 2,000, 3,000}; pages labelled property evidence with the replacement table; the X59 roadmap text; a "Deferred to X59" section with review notes A to C | 1.1, 1.3, 3.4, 5.3 to 5.6, 6, 7, X59 |
| budget | bottom-up from measured rates: about 424 cloud CPU-h (130 pilots, 234 property, 60 primary at R = 1,200); 514 at primary R = 3,000. Primary resumes through the merged RM39b1 checkpoints, the property phase through RM39b2 | 5.6 |

The rev-3 and rev-2 remediation tables are in `_x39/X39-plan-rev3.1.md` (sections "Review
remediation (rev 3)" and "Review remediation (rev 2), kept for the record").

## 0. Sources read

| source | locator | what it gives | read how |
| --- | --- | --- | --- |
| `docs/roadmap.md` | 652-670 (X39), 212-216 (milestones), 276-288 ("first beta is ready"), 328-461 (Eligibility, routes, statuses), 461-475 (Definition of done) | the row text, its acceptance, the B1 role, and the bullets this row closes | first-hand |
| `docs/development/method-benchmarking.md` | 165-178 (cross-fitting survey; 173 is the `lmtp` row), 205-208 (one `reference` per study record) | the comparator boundary, and the reason the row needs three studies | first-hand |
| `X39-sources.md` (plans) | items 1-6 | first-hand locators for Díaz et al. (arXiv v4), van der Laan & Gruber (2012), Rotnitzky et al. (2017), Luedtke et al. (2017), Petersen et al. (2014) and `ltmle` 1.3-0 source | read on the user's machine by a local research session and relayed by the coordinator, 2026-10-14. Section 2 cites these locators |
| `docs/references.md` | 661-727 (Díaz, Williams, Hoffman & Schenck 2023: 672 Theorem 3, 715 "same rates" remark), 728-741 (Luedtke et al. 2017; Rotnitzky, Robins & Babino 2017, Lemma 2 at 737), 781-782 (van der Laan & Gruber 2012; Petersen et al. 2014) | the theory locators the shipped pages already rest on | first-hand for the repository entries. This container could not reach the papers (proxy 403 on arXiv, bepress, Europe PMC, PMC, Wayback). Where `X39-sources.md` covers a claim, section 2 cites its locator; elsewhere it cites `docs/references.md`; every derivation is marked as one |
| `docs/technical-reference/longitudinal-tmle.md` | 36-146, 212-348, 730-832, 909-1031 (SDR contract 979-991; rate row 983), 1296-1312 | the shipped constructions and the pages that change | first-hand |
| `docs/technical-reference/evidence.md` | 362-383 | the instrument rows that gain a K-node oracle | first-hand |
| `.../method-evidence/sequentially-doubly-robust-estimation.md`, `.../ordinary-longitudinal-msm-projection.md:7-8` | Limits; the projection label | the two-node limit, and the MSM pairing precedent | first-hand |
| `tests/canonical/ltmle_msm/run_study.R` | whole file | the shipped fixed projection of per-plan R `ltmle` fits (B1) | first-hand |
| `tests/canonical/lmtp_crossfit_adapter.R`, `lmtp_policy_adapter.R`, `lmtp_sdr_adapter.R` | 105-114, 188-255; 150-175; 93-122 | where the adapters read `fits` (M3) | first-hand |
| `tests/canonical/regenerate.py`, `tests/studies/evidence/registry.py:25-62`, `property_verdicts.py:290-320, 1280-1287` | the one-`n`-per-record primary phase; `Margins`; the root-n and overfitting verdicts | first-hand |
| `RM39b2-plan.md` (plans) | 1-30, 150-200, 395-404 | the `fit_properties` API and property checkpoints (M6) | first-hand |
| `TRACKER.md` (plans) | row 0, row 12b, row 20, log 2026-10-14 (X19 R container killed at n = 96,000) | dependency states; the X19 kill came from the `ipsi` bootstrap matrix (row 9a), so it bounds no `lmtp` memory (minor 3) | first-hand |
| `LINEAR-REMAINDER-AUDIT.md`, `PLAN-SCREEN-LINEAR-REMAINDER.md` (plans) | pattern section and LTMLE row; X4 row (19, 138-158) | the remainder test and existing verdicts | first-hand |
| R `lmtp` at `f04a2b4` and `9996b04` | `R/tmle.R`, `R/sdr.R`, `R/estimators.R`, `R/theta.R`, `R/utils.R`, `R/make_folds.R`, `R/sl.R` (raw.githubusercontent.com) | the audit of section 5.5 | first-hand. Copies: `_x39/lmtp/`, `_x39/review/lmtp/` |
| rev-2 exact-law scripts (planner scratch) | `_x39/exactcrit.py`, `lawscan.py`, `oraclecurve.py`, `emptycells.py`, `sizing2.py`, `sizing3.py`, `timing.py`, `mem.py` and their `.log` files | every rev-2 number | run in this session; none fits the estimator on a declared law |
| rev-1 pilot | `_x39/pilot.py`, `law.py`, `pilot_*.jsonl`, `analyze.py`, `sizing.py` | non-declared-law readings at n = 4,000 and 8,000 | run in the rev-1 session |
| `X39-plan-review-rev2.md` (plans) | whole file; scripts and logs in `_x39/review2/` | the rev-3 findings (B1, M2-M7, minors 1-10, nit) and the answers to Q10, Q11 and $N_{\max}$ | first-hand |
| `RM39b2-plan-rev3.md` (plans) | 27-52 (decisions D3', OQ-3'), 168-240 (family rules, rows with no verdict), 241-268 (`FAILURE_BOUND`) | the clause trees and the confirmed bound (minor 6) | first-hand |
| `tests/canonical/regenerate.py` | 855-921 (`_python_phase` writes one `samples.csv.gz`) | the sample hand-off that M6 replaces | first-hand |
| `src/cleverly/longitudinal/sequential.py`, `data.py` | 1639-1720 (`_fit_node_regression`, `outcome_design`); `data.py:1502-1517` (`covariate_history` is $[W, L_1, \dots, L_t]$) | what an outcome learner sees, for `OracleOffsetGLM` (M7) | first-hand |
| rev-3 scripts (planner scratch) | `_x39/rev3/ctl*.py`, `mut.py`, `mutg.py`, `sizing4.py`, `store2.py`, `perplan.py` and their logs; `_x39/rev3/ec_5_2_R_dur.log` | every rev-3 number | run in this session |
| `X39-plan-review-rev3.md` (plans); RM39b1 at cleverly-tmle `origin/main` (#285, `240274c1`); `tests/studies/evidence/inference.py:168`; `property_verdicts.py:318-321` | whole review; `regenerate.py:106-107, 858-861, 1106`, `replication.py:91-107, 178-192` | the rev-4 findings, the primary-phase checkpoints, the bias verdict's SD, the root-n rule, the `samples=None` contract | first-hand |
| rev-4 scripts (planner scratch) | `_x39/rev4/*.py` and their logs | every rev-4 number | run in this session |
| `X39-plan-review-rev4.md` (plans); scripts and logs in `_x39/review4/` | whole review | the rev-4.1 findings (M1 to M4, minors 1 to 8, nit), the plan-kind rates, the Q14 feasibility (`mem296_*.log`) and the regenerated logs of minor 7 | first-hand |
| `tests/studies/evidence/replication.py` and `tests/canonical/regenerate.py` at cleverly-tmle `origin/main` `ca535ac9` (`replication.py` unchanged since `65464964`) | `replication.py:178-190` (`checkpoints`, `checkpoint_root`), `:348-363` (`_work`), `:389-424` (`_run`, kill handling), `:427-511` (`fit_replicates`; checkpoint identity `:462`), `:514-548` (`fit_primary`); `regenerate.py:355-363` (`run_key`), `:839-861` (`_claim_scratch`), `:1181` (`replication.checkpoints`) |
| #302 at cleverly-tmle `ca535ac9` (comparator-pending state) | `tests/studies/evidence/registry.py:164-176` (`pending_reference`, `pending_reason`), `:256-277` (validation), `:320-324` (`comparator_state`); `tests/canonical/regenerate.py:795-803` (`--reuse-subject`), `:1145-1159` (pending run), `:1336-1340` (declared sources); `tests/studies/evidence/manifest.py:43-58`, `:143`, `:187-194`, `:198` (`comparator_findings`); `tests/studies/evidence/document.py:590` (`PENDING_LABEL`); `tests/unit/test_method_evidence.py:252-262`, `:2004-2013`, `:2279-2288`; `docs/development/method-benchmarking.md:309-330` | the registration, driver, manifest and document contract of a study whose comparator runs are pending (sections 1.1, 3.4, 5.4, 6) | first-hand | the merged checkpoint route of the step-3 pilots (M4) and the primary resume key (minor 5). `git grep fit_properties origin/main -- tests` finds no definition: RM39b2 is not merged | first-hand |
| rev-4.1 scripts (planner scratch) | `_x39/rev41/runQ14.sh` (runs `review4/thirdscan_full.py` unchanged), `q14pos.py`, `budget41.py` and their logs | the full third-arm scan, the Q14 positive $n'$, the rev-4.1 budget | run in this session |

## 1. Scope

### 1.1 What ships

| item | content |
| --- | --- |
| oracle | `tests/discrete_law_longitudinal_horizon.py`: one finite law family indexed by K in {3, 4, 5}, the arm count m in {2, 3}, and the law parameters $(B, s, c_0, \gamma_C)$ of section 5.1. It enumerates the g-formula, writes the efficient influence function longhand, and computes the section 5.1 diagnostics. It imports nothing from `cleverly` (`tests/unit/test_oracle_independence.py`) |
| estimator side | `tests/longitudinal_horizon_plans.py`: the plans as `DynamicRegimen` and `Stochastic` nodes |
| exact-law witnesses | section 4 |
| study `long-horizon-ltmle` | ordinary `LTMLE`, binary nodes, K = 3, 4, 5, with an MSM scenario. Comparator pending: `pending_reference="ltmle"`, `pending_reason` naming X59 (rev 4.1, #302) |
| study `long-horizon-categorical-ltmle` | `LTMLE`, three-level nodes and a binary known-stochastic scenario, ordinary and five-fold cross-fitted. Comparator pending: `pending_reference="lmtp"`, `pending_reason` naming X59 |
| study `long-horizon-sdr` | `SDR`, binary and three-level nodes at K = 3, 4, 5, ordinary and five-fold cross-fitted. Comparator pending: `pending_reference="lmtp"`, `pending_reason` naming X59 |
| shared harness | a per-scenario n in the primary driver (section 5.4, step 4a0). No sample hand-off: `draw_and_fit` returns `PhaseResult(samples=None, truths=None)`; for a pending record the driver runs no reference process, so it reads no samples (`regenerate.py:1145-1159` at `ca535ac9`). The contract for a study with no reference run (`tests/studies/evidence/replication.py:91-107`) |
| docs | section 6. The evidence is labelled property evidence. The row leaves `docs/roadmap.md`, and the new row X59 carries comparator parity |

**Rev 4: Python property evidence only (the user's decision, 2026-10-14).** X39 is accepted on its
Python evidence. The R comparator phases move to X59 ("X59 (after beta: X39 long-horizon
comparator parity, R ltmle and lmtp)", TRACKER log 2026-10-14; X58 is the per-arm
outcome-adaptive C-TMLE row, roadmap #299). The section
"Deferred to X59" at the end of this plan records the R design. The three study records stay
apart. **Rev 4.1 (coordinator, 2026-10-14, after #302 merged at `ca535ac9`):** each record
declares the comparator-pending state of `tests/studies/evidence/registry.py:164-176` instead of a
plain `reference=None`:

| study | `pending_reference` | `pending_reason` | `Reference` passed to `regenerate.main` |
| --- | --- | --- | --- |
| S1 `long-horizon-ltmle` | `"ltmle"` | `"X59: R ltmle 1.3-0 comparator runs deferred by the owner on 2026-10-14; X39 accepted on Python property evidence"` | image `cleverly-ltmle-reference:1.3-0`, `build_context` `tests/canonical/ltmle`, `runner` `long_horizon_ltmle/run_study.R`, `runner_root` `tests/canonical`, `extra_files` `("study_harness.R",)` |
| S2 `long-horizon-categorical-ltmle` | `"lmtp"` | the same text, naming R `lmtp` | image `cleverly-lmtp-crossfit:1.5.4`, `build_context` `tests/canonical/lmtp_crossfit`, `runner` `long_horizon_categorical_ltmle/run_study.R`, `runner_root` `tests/canonical`, `extra_files` `("study_harness.R",)` |
| S3 `long-horizon-sdr` | `"lmtp"` | the same text, naming R `lmtp` | as S2, with `runner` `long_horizon_sdr/run_study.R` |

The field `reference` stays `None`: #302 requires it, and the record validator refuses both set
(`registry.py:256-277`); `comparator_state` then reads `"pending"` (`registry.py:320-324`). The
driver still needs the `Reference`: `regenerate.main` refuses a pending record that passes none,
because the manifest records the declared reference sources (`regenerate.py:1145-1151`). It sets
the reference to `None` for the run and keeps the declared one for the manifest
(`:1152-1159`, `:1336-1340`). So no reference process runs, `equivalence.csv` has no rows, and the
manifest has `generated_with.reference = null`, an empty `reference_sha256`, and a `comparator`
block with `status: pending`, the name, the reason and `declared_sources_sha256`
(`tests/studies/evidence/manifest.py:143`, `:187-194`). No test gates those digests
(`docs/development/method-benchmarking.md:309-330`).

**The declared runner is a stub.** `reference_hashes` reads each declared file's bytes
(`manifest.py:43-58`), and `comparator_findings` fails a pending manifest with no declared source
(`manifest.py:198`), so each runner path must exist. X39 writes no comparator. Each
`run_study.R` is a declared stub of a few lines: a header that names X59 and the rev-3.1 design
(`_x39/X39-plan-rev3.1.md` section 3.4), and a `stop()` with that text, so it fails on any call.
The Dockerfiles are the shipped ones, unchanged. X59 replaces the stubs, moves each name from
`pending_reference` to `reference`, clears `pending_reason` and regenerates the study
(`method-benchmarking.md:309-330`, row "add the comparator"). The split still lets X59 attach one
reference per record without a new registration (`method-benchmarking.md:205-208`).

**Tests that read reference rows branch on the state.** `tests/unit/test_method_evidence.py`
asserts the pending state through `comparator_findings` (`:252-262`) and branches on
`record.comparator_state == "pending"` for the grid cell (`:2004-2013`) and the study section
(`:2279-2288`). X39's own tests do the same: `test_long_horizon_design.py` and every X39 test
that would read a comparator row, a paired row or `reference` branch on
`STUDY.comparator_state == "pending"` and assert the pending facts (no reference row, no paired
row, the pending name and reason), never skip.

### 1.2 What is refused, and with which text

The probes of section 3.1 show that `LTMLE` and `SDR` accept every composition the row names. The
row adds no new refusal. Three existing refusals stay, and two gain a pre-fit test at K = 4 or 5:

| request | refusal | anchor | X39 test |
| --- | --- | --- | --- |
| an odds tilt node on `SDR` | `SDR_TILT_REFUSAL` (`CapabilityError`) | `src/cleverly/longitudinal/estimator.py:4271-4293` | `test_long_horizon_refusals.py::test_sdr_tilt_at_node_five_refuses_before_any_learner` |
| `alpha`, `max_iter`, `tol` on `SDR` | `SDR_NO_FLUCTUATION` (`TypeError`) | `estimator.py:213-214`, `4241-4243` | not new |
| a callable rule without `rule_kind="known"` | `refuse_regimen_rules` (`CapabilityError`) | `src/cleverly/longitudinal/regimen.py:1186` | `test_long_horizon_refusals.py::test_an_undeclared_rule_at_node_four_refuses` |

No interval is withheld by this row. Section 2.5 states where an interval is supported and where it
is a reporting reading.

### 1.3 Out of scope

| item | reason | where it lives |
| --- | --- | --- |
| survival and competing-risk curves over 3 to 5 nodes | the row names end-of-study laws (`roadmap.md:654`) | X14, X32. Q4 |
| repeated fold draws | X46 (`roadmap.md:792-806`) reuses the X39 laws | X46 |
| a long-panel input | X38 (`roadmap.md:625-650`) | X38 |
| continuous nodes and MTPs over K nodes | X40 (`roadmap.md:672-704`) | X40 |
| learned (data-adaptive) policies | X11, F27 | future grid |
| re-pointing the shipped two-node `lmtp` studies to `9996b04` | no result-determining change touches them | Q3 |
| comparator parity with R `ltmle` 1.3-0 and R `lmtp` (G0, G-P, G1, margins rows, the `9996b04` adapters and image, the R budget) | deferred by the user on 2026-10-14; a missing comparator blocks nothing (`architecture-invariants.md`, Theory and comparators) | X59; section "Deferred to X59" |

## 2. Theory

### 2.1 Estimand and identification

Write the observed trajectory as
$O = (L_1, A_1, C_1, L_2, A_2, C_2, \dots, L_K, A_K, C_K, Y)$, with $L_1 = W$ the baseline and
$H_t = (\bar L_t, \bar A_{t-1})$ the history before $A_t$. $C_t = 1$ means the unit is still
observed after node $t$. A plan is a sequence of node interventions $q_t(a \mid H_t)$: an
indicator for a static label or a known rule $d_t(H_t)$, or a known density for a stochastic node.
Each plan also sets $C_t = 1$. The estimand is $\psi(q) = E[Y^{q}]$ for $K \in \{3, 4, 5\}$, and
contrasts $\psi(q) - \psi(q')$ between plans.

Identification needs sequential exchangeability of $(A_t, C_t)$ given $H_t$, consistency, and
positivity: $q_t(a \mid H_t) > 0$ implies $g_t(a \mid H_t)\,c_t(H_t, a) > 0$. Then

$$\bar Q_{K+1} = Y, \qquad
\bar Q_t(H_t) = \sum_a q_t(a \mid H_t)\, E[\bar Q_{t+1} \mid A_t = a, C_t = 1, H_t], \qquad
\psi = E[\bar Q_1(W)].$$

This is the sequential regression of Bang and Robins (2005) and of van der Laan and Gruber (2012).
In Díaz et al. (2023), arXiv 2006.01366v4 numbering (`X39-sources.md` item 1; the JASA numbering is inferred from the supplement's matching headings and not verified), identification is Section 3 (page 11): positivity
"if $(a_t, h_t) \in \mathrm{supp}\{A_t, H_t\}$ then $(d(a_t, h_t), h_t) \in \mathrm{supp}\{A_t,
H_t\}$", and sequential randomization as Assumptions 2 and 3. Censoring is part of $A_t$ there
(page 11; page 12 writes $A_t = (A_{1,t}, A_{2,t})$ and the intervention $(d\{\cdot\}, 1)$), so the
$C_t$ conditions above are that paper's conditions with the censoring component written apart.
The published Section 2, page 849, admits the known randomizer of a stochastic node (per
`docs/references.md:688-694`). A fixed K is a fixed finite composition, so 3, 4 and 5 nodes need
no new argument. Known stochastic categorical nodes are the "finite categorical sum" standard step
inside each node, with the chain rule over nodes (`roadmap.md:378`), as the shipped two-node path
states (`longitudinal-tmle.md:212-348`).

### 2.2 Influence curve

With $r_s = q_s(A_s \mid H_s)\,1\{C_s = 1\} / \{g_s(A_s \mid H_s)\, c_s(H_s, A_s)\}$ and
$R_t = \prod_{s \le t} r_s$,

$$D^*(O) = \sum_{t=1}^{K} R_t \bigl\{\bar Q_{t+1} - \bar Q^A_t(A_t, H_t)\bigr\} + \bar Q_1(W) - \psi,$$

where $\bar Q^A_t(a, H_t) = E[\bar Q_{t+1} \mid A_t = a, C_t = 1, H_t]$. A contrast has the
difference of the two curves (linearity), and a pair of plans has the stacked covariance (the
fixed-dimension stack, `roadmap.md:374`). An MSM over declared plans is the fixed full-rank
projection (`roadmap.md:379`). The SDR curve is $w(\varphi_1 - \hat\psi)$ of the transform
(`src/cleverly/longitudinal/sdr.py:1-30`), which equals $D^*$ at the truth.

### 2.3 Remainder, and the linear-remainder test

For LTMLE, write $\hat R_t$ for the estimated cumulative ratio and
$\tilde Q^A_t = E_0[\hat{\bar Q}_{t+1} \mid A_t, H_t, C_t = 1]$ for the true regression of the
*estimated* next-node value. Conditioning each node term on $(A_t, H_t, C_t = 1)$ and telescoping
$P_0[R_{0,t}(\tilde Q^A_t - \hat{\bar Q}{}^A_t)]$ over $t$ gives the exact identity

$$\Psi(\hat P) - \psi_0 = -P_0 D^*(\hat P) + \sum_{t=1}^{K} P_0\bigl[(\hat R_t - R_{0,t})\,(\tilde Q^A_t - \hat{\bar Q}{}^A_t)\bigr].$$

This display is a derivation. van der Laan and Gruber (2012) do not write the remainder as a sum of
terms (`docs/references.md:781`). Because
$\tilde Q^A_t - \hat{\bar Q}{}^A_t = (\tilde Q^A_t - \bar Q^A_{0,t}) + (\bar Q^A_{0,t} - \hat{\bar Q}{}^A_t)$
and the first bracket is the conditional mean of the next-node error, each term is a product of a
cumulative-ratio error and outcome-regression errors at nodes $t$ and $t+1$. So
$\sum_t \lVert \hat r_t - r_t\rVert\,\lVert \hat m_t - m_t\rVert = o_P(n^{-1/2})$ suffices. This is
the hypothesis of Theorem 3 of Díaz et al. (2023), arXiv 2006.01366v4 numbering (`X39-sources.md` item 1; the JASA numbering is inferred from the supplement's matching headings and not verified), page 22: "Assume that
$\sum_{t=1}^\tau \lVert \hat r_t - r_t\rVert\,\lVert \tilde m_t - m_t\rVert = o_P(n^{-1/2})$ and that
$P\{r_t < c\} = P\{\hat r_t < c\} = 1$ for some $c < \infty$", with limit variance
$\mathrm{Var}\,\varphi_1$. For SDR, Theorem 4 (page 25) has the same form against
$\check m^\dagger_t = E[\varphi_{t+1}(Z; \check\eta_t) \mid A_t, H_t]$ (page 24), the true regression of
the estimated next-node pseudo-outcome, and Lemma 3, Equation (8), page 25, bounds the remainder by
$\sum_t \lVert \hat r_t - r_t\rVert\,\lVert \check m_t - \check m^\dagger_t\rVert$. The shipped SDR
contract states the same product (`longitudinal-tmle.md:983`).

**Linear-remainder verdict: not exposed.** The test of `LINEAR-REMAINDER-AUDIT.md` asks whether a
regression or mechanism is fitted on an estimated index. Every node regression fits a generated
outcome on $(H_t, A_t)$, never on $\hat g$ or on a fitted $\bar Q$ index
(`src/cleverly/longitudinal/sequential.py:1639` `_fit_node_regression`). A known stochastic node
integrates the fitted per-arm regression against the declared $q_t$, a fixed function. A dynamic
node stratifies on followers of a declared rule. The pooled cross-fitted fluctuation is a
one-dimensional parameter per node: Section 5.2, Step 3 (v4 pages 20-21) fits "a generalized linear
model of the pseudo-outcome ... with only an intercept term, an offset ... and weights
$\omega_{t,i}$, using all the data points in the sample" (`X39-sources.md` item 1b). K changes the number of product terms, not their form. The SDR
screen reached the same verdict (`PLAN-SCREEN-LINEAR-REMAINDER.md:19`). Two cases get a sentence
each on the pages:

- **A bound that binds.** `g_bounds` replaces a cumulative product below the bound, and the
  bounded ratio acts as a misspecified ratio on those paths (`sdr.py:26-31`). The remainder keeps
  the product form. The term does not vanish when both factors are wrong; it is not linear.
  `support_loss` measures it (section 5.2).
- **A known mechanism.** With $\hat R_t = R_{0,t}$ every term is zero for any outcome learner (the
  H2 case of the audit). The studies still carry estimated-mechanism cells (`learned_mechanism`)
  because the product term then is not zero.

### 2.4 Positivity that weakens over time

The variance bound contains $E[R_t^2 \,\mathrm{Var}(\bar Q_{t+1} \mid \cdot)]$, which grows like the
inverse of the cumulative follow probability. At K = 5 that probability is a product of five
treatment factors and five retention factors. The finite-sample consequence is set by the tail of
$D^*$, not by its variance alone: the plug-in variance has relative SD $\sqrt{(\kappa-1)/n}$ with
$\kappa = E D^{*4}/\sigma^4$. On the rev-1 pilot law ($L_R$ of section 5.1) the three-level static plan `high` at K = 5 has
$\kappa = 263{,}901$ (`ec_5_3_pilot.log`). An ideal linear estimator with the exact curve then
reads an SE ratio of 0.428 at n = 4,000 (`oc_R3.log`), and the rev-1 pilot's fitted estimator read
0.468. The shortfall is a property of the law. Section 5.1 turns this into the criterion that fixes
n and the law.

### 2.5 Consistency conditions and interval conditions

Each evidence page carries this table, in its own estimator's rows. It is the "states the
conditions for consistency apart from the conditions for valid intervals" clause of the row.

| estimator, configuration | consistency | valid Wald interval |
| --- | --- | --- |
| `LTMLE`, any K, in sample | published form: for some switch point $k$, the ratios are consistent at nodes $t \le k$ and the outcome regressions at nodes $t > k$ (Díaz et al., Lemma 2, v4 page 22, "$\tau+1$ multiply robust"). The section 2.3 identity gives the node-term form that contains it: at every node $t$, the cumulative ratio through $t$ is consistent, or the node-$t$ regression is consistent for $\tilde Q^A_t$ (a derivation). The same sum-of-node-terms structure is Rotnitzky, Robins & Babino (2017, arXiv v1, no published version), Section 4.7.1, Lemma 2(i), Equation (34), pages 33-35: "a sum of K terms. Each term is equal to 0 if either" nuisance at its node is right. Global double robustness only: van der Laan & Gruber (2012), Theorem 2, page 13 | both nuisances consistent with $\sum_t \lVert \hat r_t - r_t\rVert\lVert \hat m_t - m_t\rVert = o_P(n^{-1/2})$ (section 2.3), a Donsker-type class for the in-sample nuisances, and positivity bounded away from zero over the K nodes |
| `LTMLE`, known mechanism | always, for any outcome learner that converges to a fixed limit | the remainder is 0. The interval holds with the curve at the outcome limit (van der Laan & Gruber 2012, Section 4, page 19, per `docs/references.md:781`) |
| `LTMLE`, estimated parametric mechanism, correctly specified | as above | the curve omits the mechanism score projection; the interval is conservative (Petersen et al. 2014, Section 3.7, page 162, per `docs/references.md:782`) |
| `LTMLE`, cross-fitted, pooled update | as in sample | the product rate with bounded ratios, without the Donsker class (Díaz et al., Theorem 3, v4 page 22; published page 853 per `docs/references.md:672`) |
| `SDR`, in sample or training-fold cross-fit | at every node $t$, $\lVert \hat r_t - r_t\rVert = o_P(1)$ or $\lVert \check m_t - \check m^\dagger_t\rVert = o_P(1)$ (Díaz et al., Lemma 4, v4 page 25, "$2^\tau$-multiply robust consistency"); the sequential double robustness of Luedtke et al. (2017, arXiv v2), Section 2, Definition 2, and Section 4, Theorem 2. Lemma 4 gives no interval | the Theorem 4 rate product (v4 page 25), as the shipped contract states (`longitudinal-tmle.md:979-991`). Luedtke et al. state the interval rate condition in Remark 8 (pages 18-19), not as a theorem; in sample it adds their Donsker condition DC (`docs/references.md:730-734`) |
| either, `g_bounds` binds | consistent when the outcome regressions are consistent on the truncated paths | no interval claim on the bounded paths unless the outcome regressions are consistent at the product rate. `support_loss` is a reporting reading |

No configuration claims a multiply robust interval (`sequentially-doubly-robust-estimation.md`
Limits).

## 3. Code

### 3.1 Estimator gap check (probes)

The probes ran on the default law of `_x39/law.py`, $(s, c_0) = (0.35, 3.0)$, at n = 4,000
(`_x39/fitprobe.py:46` calls `law.draw(K, m, 4000, 7)` with the defaults; log `_x39/fitprobe.log`).
That law is neither $L_R$ nor a fallback law of section 5.1.

| composition | `LTMLE` n_folds 1 / 5 | `SDR` n_folds 1 / 5 | evidence |
| --- | --- | --- | --- |
| K = 3 and 5, binary, censoring, static, dynamic rule at every node, known stochastic at every node | fits | fits | `fitprobe.log`: one replicate per setting; every estimate is within 3 reported SEs of the enumerated truth |
| K = 3 and 5, three levels, the same plans | fits | fits | same |
| `ate_regimen[mix vs low]`, a policy against a label | reported with the joint curve | reported | same |
| MSM over six duration plans at K = 5 | fits, simultaneous band on | fits | `msmprobe.py` |
| known probabilities through `treatment_probabilities=` and `censoring_probabilities=` | accepted | accepted | `data.py:343-356` |
| per-node support diagnostics | `diagnostics.support()`: followers, largest weight, effective n, truncated share, epsilon per node | the binding share per node (`sdr.py:26-31`) | `msmprobe.py` |

**No estimator gap.** The engine is K-generic: `node_factors` and `partial_weights` loop over
`data.n_times` (`sdr.py:133-209`); the recursion runs `for time in range(horizon, 0, -1)`
(`sdr.py:236`); `from_frame` reads K from the length of `treatment=` (`data.py:384`). A fit set
(four plans, K = 5, n = 8,000) costs 0.29 to 1.21 CPU seconds (`timing.log`) and raises peak RSS by
82 MB (`mem.log`).

### 3.2 Why the shipped study helpers do not extend as they stand

| helper | limit | what X39 does |
| --- | --- | --- |
| `KnownLongitudinalMechanism` (`tests/studies/canonical_ltmle.py:175-222`) | decodes by design width, two-node panel only | X39 passes probability columns through `treatment_probabilities=` and `censoring_probabilities=` (`data.py:343-356`) in every cell except the third-arm pair |
| `KnownCategoricalMechanism` and `BinaryComplementMechanism` (`tests/studies/categorical_longitudinal_common.py:121-200`) | the same, two-node three-level law. The column route refuses columns that do not sum to one (`DataError: each row of treatment_probabilities at node 'A1' must sum to one`, review rev 3 finding 2b), so a complement cannot pass as columns | a new K-node learner `KnownHorizonMechanism` and its mutation `HorizonComplementMechanism(nodes)` (section 3.3). Both arms of the third-arm pair use the learner route, so the pair differs only in the complement |
| `untargeted` (`canonical_ltmle.py:260-292`) | hard-codes two nodes | a K-node `untargeted_plugin(frame, plan, K)`: the full unfluctuated sequential regression |
| `regimen_initials` (`canonical_ltmle.py:304-320`) | `steps[0].initial` regresses the already targeted later node (rev-1 pilot: its bias matches the targeted fit's to two decimals on three of four plans) | not used for `targeting_necessity` |
| the shipped R adapters and runners | two nodes, or pinned to `f04a2b4` | not used by X39. Section "Deferred to X59" records the K-node R design |

### 3.3 New Python modules

| file | content |
| --- | --- |
| `tests/discrete_law_longitudinal_horizon.py` | `conditionals(K, m, law)`, `support(K, m)`, `masses(K, m, law, outcome=None)`, `truth(K, m, plan)`, `eif(K, m, plan, law)` (longhand), `curve(K, m, plan, law, regressions)` (the longhand curve at given node regressions, for section 4.2), `diagnostics(K, m, plan, law)` ($\sigma$, $\kappa$, $n_\kappa$, minimum cumulative follow probability, node-K effective sample fraction, binding share under a bound), `oracle_regression(K, m, plan, law, t)` ($\bar Q^A_{0,t}$ as a function of the node design row), `draw(K, m, n, seed, law)` with columns `g{t}_{a}` and `pc{t}`, `weighted_frame(K, m, law)`. A law is $(B, s, c_0, \gamma_C)$; $\gamma_C$ scales the censoring covariate terms, is 1 for every study law and 4 for the censoring-witness law of section 4.2. Plans are tables over cell indices, as `tests/discrete_law_longitudinal.py:85-122` does. The scripts `_x39/exactcrit.py`, `_x39/review2/wframe.py` and `_x39/rev3/ctl*.py` are its prototypes |
| `tests/longitudinal_horizon_plans.py` | the estimator side of the plans. The policy density is vectorized over rows (one table lookup per node; no per-row `np.roll`, which made the probe's policy plan cost 8.6 µs per row and node at m = 3, review rev 4 minor 2) |
| `tests/studies/long_horizon_common.py` | shared fits, `untargeted_plugin`, `independent_se`, rows (reusing `regimen_rows`, `canonical_ltmle.py:323-368`), the overfitting learners, `OracleOffsetGLM`, `KnownHorizonMechanism`, `HorizonComplementMechanism`, `NodePattern`, `FixedOffsetLearner` (rung D3 of the per-node witness ladder, section 4.2), the outcome-learner ladder of section 5.3 (`ColumnSubsetGLM` as the W-blind and L-blind GLMs, and the intercept-only learner), the declared wrong mechanisms of section 5.3 (constant, W-blind, W-blind with retention 1, confounder-blind), and `property_cells(study)` |
| `tests/studies/canonical_long_horizon_{ltmle,categorical_ltmle,sdr}.py` and `long_horizon_*_properties.py` | the three studies |
| `tests/unit/test_long_horizon_design.py` | the pre-declaration design test (sections 5.1 and 5.3): the law assignment, every cell n, the control picks by the declared candidate rules, the true sampling SD of each control, the witness readings, the sizing floors |
| `tests/long_horizon_sampling_sd.py` | the exact sampling SD of an estimator on the weighted exact frame (section 5.3): the stacked estimating equations of every node regression, every fluctuation and the estimate, a numerical Jacobian $M$, and the influence function $-M^{-1}\phi_i$ per support point. Prototype `_x39/rev4/engine.py` and `engine2.py` (`influence()`) |
| `tests/unit/test_long_horizon_exact.py`, `test_long_horizon_mutations.py`, `test_long_horizon_refusals.py` | section 4 |
| `tests/long_horizon_pilots.py` (rev 4.1, review rev 4 major 4) | the step-3 pilot driver: the F2, bias, truth-row and overfitting pilots and the Monte Carlo check of section 5.3. Every pilot loop calls RM39b1's merged `replication.fit_replicates` (`tests/studies/evidence/replication.py:427-511` at `origin/main` `65464964`) with `checkpoint=<root>`, `label` the pilot family and `cell_of` a string that names the study, cell, law, $\gamma_C$, K, m, n, learner rung and stream (positive or control). The checkpoint identity is a digest of implementation, label, cell and replicate (`:462`), so a changed n, law or rung never reuses a stale replicate. The root is `<scratch>/x39-pilots/<key>`, with `<key>` a digest of the git head and the design test's declared inputs; the driver refuses a root stamped with another key, as `_claim_scratch` does for the primary phase (`regenerate.py:839-861` at `ca535ac9`). A re-run of the same command reuses every finished replicate (`_work`, `:348-363`), and a killed worker's replicates run again alone (`_run`, `:389-424`). It needs nothing from RM39b2 |

`OracleOffsetGLM(plan, K, m, law)` is a scikit-style learner. `fit(X, y, sample_weight)` reads the
node $t$ from the design width and the plan (a label or rule plan's design is $[W, L_2, \dots,
L_t]$, `data.py:1502-1517`; a policy plan appends one arm-indicator block per policy node,
`sequential.py:1606-1626`). It computes the offset $o = \mathrm{logit}\,\bar Q^A_{0,t}(a, H_t)$ per
row from the oracle and fits $\mathrm{logit}\,E[y] = o + \beta_0 + X\beta$ by the quasibinomial IRLS
of `QuasiBinomialGLM`. `predict` returns $\mathrm{expit}(o + \beta_0 + X\beta)$. On the SDR
transform before the horizon it fits $y - \bar Q^A_{0,t}$ on $X$ by weighted least squares and
predicts $\bar Q^A_{0,t} + \beta_0 + X\beta$, as `lmtp` fits the transform. The offset is a
function of the plan, and `LTMLE` and `SDR` take one learner for every regimen of a call
(`estimator.py:3016-3024`). Each correct-outcome arm therefore fits one plan per call, and a
contrast is the difference of the two calls' estimates and curves (linearity). `perplan.log`
(K = 5, m = 3, n = 4,000, GLM, known mechanism) shows that a one-plan call returns the joint
call's estimate and curve for each of `low`, `high`, `respond` and `mix` with difference 0.0. The
design test repeats that check on every arm that fits per plan.

`KnownHorizonMechanism(K, m, law)` is a scikit-style treatment learner for the learner route
(the route `BinaryComplementMechanism` uses at two nodes). `LongitudinalData.history_design`
gives node $t$ the design $[W, L_2, \dots, L_t]$ followed by one drop-first indicator block per
earlier arm, so the width $1 + (t-1) + (m-1)(t-1)$ fixes $t$. A width it does not recognise
raises. `predict_proba` decodes the earlier arm from the block and returns the law's arm
probabilities in the estimator's sorted label order. `HorizonComplementMechanism(K, m, law,
nodes)` wraps it and, at each node in `nodes`, overwrites the middle arm's column with one minus
the top arm's. The unit test checks the learner against the oracle's `conditionals()` at every
node and both widths, and requires a two-column swap to move the largest probability by more
than $10^{-2}$. Step 2 first probes that a treatment learner and `censoring_probabilities=` columns
compose in one fit. If they do not, a `KnownHorizonRetention` learner of the same form carries
retention, in both arms of the pair.

`NodePattern(learners)` takes one outcome learner per node and routes each node's fit to its
learner by the node read from the design width. A mechanism pattern is the matching per-node
choice of probability columns, one column set per node. Section 4.2 and section 5.3 declare every
pattern node by node.

Each study module follows the shipped contracts: `draw_and_fit` runs its replicate loop through
`replication.fit_primary` (`replication.py:514-548` at `origin/main`), so the RM39b1 checkpoints
apply to the primary phase, and returns `replication.PhaseResult`
(`tests/unit/test_study_drivers.py`) with `samples=None` and `truths=None` (rev 4.1, review rev 4
minor 5). **The property modules are written against RM39b2's `fit_properties` and
`run_cells` (`RM39b2-plan.md` sections 4.1-4.2) and its ambient checkpoint root, so a killed
property phase resumes (`RM39b2-plan.md:403-404`).** Under RM39b2 rev 3 (`RM39b2-plan-rev3.md`)
each module declares `FAILURE_BOUND = 0.01` (rev 3 section 6, confirmed by the owner on
2026-10-14, lines 246 and 394). Each module also declares, beside its verdict code, the clause
tree of every verdict family it uses: the shared rules of rev 3 section 5.1 for
`interval_calibration` and its controls, `double_robustness`, `root_n_and_efficiency`,
`root_n_rate`, `type_i_error`, `power`, `simultaneous_coverage`, `crossfit_overfitting` and the
displacement families, and a 5.2-form module rule for `sequential_double_robustness`. The
reporting rows (`support_loss`, the realistic cells, `learned_mechanism`) have no verdict and no
accounting row (rev 3 section 5.3). Each module declares `DERIVED_CELLS` for its controls. These
modules are step 4b and wait for the RM39b2 merge (section 7). The step-3 pilots do not: they
run through `tests/long_horizon_pilots.py` on the merged `fit_replicates` (rev 4.1, review rev 4
major 4).

### 3.4 R runners and containers (deferred to X59)

X39 writes no working R runner, adapter or Dockerfile. No file enters a manifest's
`reference_sha256`, which a pending record leaves empty. Rev 4.1 (#302): each study's
`regenerate.py` passes a declared `Reference` (section 1.1 table) whose runner is a stub that names
X59 and stops; the manifest's `comparator.declared_sources_sha256` records the stub, the shipped
Dockerfile and `study_harness.R`, ungated. The stub paths are
`tests/canonical/long_horizon_{ltmle,categorical_ltmle,sdr}/run_study.R`, written LF.
The rev-3.1 design (the K-node `ltmle` runner, the two `9996b04` adapters, the `cleverly-lmtp:9996b04`
image, the inner-fold note) is recorded in the section "Deferred to X59" and kept byte for byte in
`_x39/X39-plan-rev3.1.md` section 3.4.

### 3.5 Registration points

Per study: the import and tuple entry in `tests/studies/evidence/registry.py:330-440`; the
`pending_reference` and `pending_reason` fields of section 1.1; the `regenerate.py` that passes the
declared `Reference` with the stub runner (section 3.4); a
description in `tests/studies/evidence/descriptions.py`; owner rows in
`tests/studies/evidence/red_cells.py` only if a declared route needs one; the evidence page; the
validation-grid row (`tests/unit/test_method_evidence.py`); the module list in the manifest
(`tests/unit/test_study_provenance.py`).

## 4. Tests: exact-law witnesses and mutation controls

### 4.1 The weighted exact realization, and the learners

X39 lays one row per support point with the observation weight equal to its mass. A weighted fit
estimates $\Psi(P_w)$ with $dP_w = w\,dP/E[w]$, and on this frame $P_w$ is the law. Support sizes
(four baseline levels, binary $L_t$, $m$ arms, binary $C_t$ and $Y$; formula
$\sum_t 4m(2m)^{t-1} + 2 \cdot 4m(2m)^{K-1}$, verified by the reviewer):

| K | rows, m = 2 | rows, m = 3 | terms of one stochastic plan's g-formula, m = 3 |
| ---: | ---: | ---: | ---: |
| 3 | 424 | 1,380 | 432 |
| 4 | 1,704 | 8,292 | 2,592 |
| 5 | 6,824 | 49,764 | 15,552 |

A bridge witness comes first: on the shipped two-node law, the weighted support realization and
the $N$-row realization give the same estimate and the same per-unit curve to `rtol=1e-12` (the
weighted curve per row divided by $n w_i / \sum w$). If they differ, the row stops to diagnose.

**Every fit on the weighted exact frame declares `n_folds=1`.** `LTMLE` defaults to
`n_folds=10` (`estimator.py:4031`); with the default the frame is cross-fitted over support points
and the known-mechanism fit misses the truth by 0.016 to 0.032 at K = 3
(`_x39/review2/wf_3_3_known_default_folds10.log`). With `n_folds=1` it returns every truth to
1e-6 at K = 5, m = 3 (`wf_5_3_known.log`), and to 1e-12 in every `_x39/rev3/mut*.log` run.

Learners. Four kinds, each declared per cell:

| learner | use | why |
| --- | --- | --- |
| misspecified main-terms quasibinomial GLM (the declared GLM) | every gated, primary and mutation cell, and the "outcome wrong" arms | $W$ enters through $z^2$ and a step, so the fit is wrong at every node and the update is nonzero |
| saturated cell means (honour `sample_weight`) | exact witnesses on the weighted frame only | exact on the finite law, because every support point is a row |
| `OracleOffsetGLM` (section 3.3) | every "outcome correct" arm, at every K: `double_robustness` `both_correct` and `outcome_correct`, and the correct nodes of the SDR patterns | a fitted, correctly specified regression on the node's own pseudo-outcome rows. Its coefficients converge to zero, it has no empty cells, and it goes through `_fit_node_regression`. A wrong follower mask, wrong pseudo-outcome rows or a targeted-versus-initial mix-up biases it (witnesses in section 4.2). Rev 2's `OracleRegression` ignored its training rows and is gone |
| declared wrong nuisances (section 5.3) | the both-wrong controls | each is a named misspecification picked by the declared rule, never a convenience |
| the outcome-learner ladder O1 to O4 and `NodePattern` (sections 3.3, 5.3) | the necessity controls, the per-node targeting witness, the third-arm and pseudo-outcome mutations, the S3 patterns | the declared GLM is almost efficient on these laws, so products of its outcome error with a mechanism error are small (review rev 3). Each use steps down a declared ladder; the rung is picked by exact readings, never by a sample |

### 4.2 Witness and mutation table

Every component that can vanish at the truth has a nonzero witness or a mutation that fails.
"Fails" means the stated quantity moves by more than a named floor above the CI noise of `1e-12`.
Every witness here runs on the weighted exact frame with `n_folds=1`.

**Mechanism-side mutations run on the censoring-witness law** $L_C$: $L_R = (1, 0.1, 3.5)$ with the
censoring covariate terms scaled by $\gamma_C = 4$, so that
$\mathrm{logit}\,c_t = 3.5 - 0.35(t-1) + 4\{0.3z - 0.5L_t - 0.4e(A_t)\}$ (node-1 retention 0.927).
They use the declared GLM, the known mechanism and `g_bounds=(1e-12, 1)`. The bound is lowered on
this exact frame because two followed `mix` paths have cumulative probability 8.6e-9 there, and
the known-mechanism preflight refuses a bound that truncates them (`sequential.py:1109`). The
unmutated estimate equals the truth to 1e-12. A mutation that breaks the mechanism therefore shows
in the estimate. The shift is a product of a mechanism error and an outcome error, so it needs
retention that varies with the history. On the study laws, with retention 0.93 to 0.97, the exact
$c_t \equiv 1$ shift was 1.6e-6 to 1.3e-3 with the GLM (`review2/mutc_5_3.log`) and at most 1.9e-4
at node 1 with an intercept outcome even at $c_0 = 1.5$ (`rev3/mut_5_3_1.5_intercept.log`). On
$L_C$ the witness plan, the static top plan, gives these shifts:

| K, m | node 1 | node 2 | node 3 | node 4 | node 5 | log |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 5, 3 (`high`) | -8.98e-3 | -1.51e-2 | -1.73e-2 | -1.82e-2 | -2.00e-2 | `mutg_5_3_g4_glm.log` |
| 5, 2 (`always`) | -8.44e-3 | -1.41e-2 | -1.60e-2 | -1.68e-2 | -1.85e-2 | `mutg_5_2_g4_glm.log` |
| 3, 3 (`high`) | -9.98e-3 | -1.61e-2 | -1.82e-2 | | | `mutg_3_3_g4_glm.log` |

The floors stay at $10^{-3}$ for an estimate move unless a row names another. The design test
records every exact reading of every witness and mutation and requires it to be at least 5 times
its floor before the floor is used. **Each mutation declares whether it acts at one node or at
every node, and it declares its own ladder (rev 4, review rev 3 finding 2).** A censoring-side
mutation that falls short steps up $\gamma_C \in \{4, 6, 8\}$ for that witness only. A
treatment-side or rule-side shift is a truth difference or a product with the outcome error, which
$\gamma_C$ does not scale. Such a mutation steps down its declared outcome-learner ladder, or it
acts at every node. Where no rung reaches 5 times the floor at one node, the design test records
the exact value and asserts at one tenth of the record, never below $10^{-8}$ (the exact-frame
noise is $10^{-12}$). The row names each such case. A floor never moves to make a mutation pass.

**The per-node learner ladder.** `NodePattern` fits the declared GLM at every node except the
witness node $t$, where it fits D1, the W-blind GLM, then D2, the intercept-only learner, then D3,
`FixedOffsetLearner` (rev 4.1, review rev 4 minor 3). The first rung that meets every floor at node
$t$ is used. At node 1 the outcome design of a label or rule plan is $[W]$, so D1 and D2 coincide
there. D3 fits the declared quasibinomial GLM on the node design with the fixed offset
$0.8\,z^2$, which is not in the design's span, so its fluctuation does not vanish by construction.
The design test records D3 at node 1 before any pair falls back to one tenth of its record. D3 is
not yet computed. The estimate equals the truth with every
rung, because the mechanism is known (the H2 case of section 2.3). Rev 3.1 used the declared GLM
at every node. Its node-1 fluctuation is near zero by construction, because the GLM's $W$ column
absorbs almost all of the $W$-dependent clever covariate (review rev 3, `wit.py`: $8.7\times10^{-7}$
for `low` at node 1, K = 5, m = 3).

| component | why it can hide | witness or mutation | assertion |
| --- | --- | --- | --- |
| the K-node g-formula | a node dropped from the recursion still returns a number | saturated learners, K = 3, 4, 5, m = 2, 3, every plan | estimate equals `truth()` and the curve equals `eif()` row by row, `rtol=1e-10` |
| the longhand EIF | the oracle could share an error with the estimator | complex-step derivative of `truth()` over the weighted masses at K = 3, m = 3 (1,380 cells) | `eif()` equals the derivative to `1e-10` |
| targeting with a wrong outcome model, every node | a saturated first block makes targeting vacuous, and a GLM that absorbs the clever covariate leaves $\varepsilon_t$ near zero | per node $t$: `NodePattern` with the per-node ladder (D1, D2, D3) at node $t$ and the declared GLM elsewhere, known mechanism, plans `low`/`never`, `high`/`always`, `respond`, `mix`/`coin`, K = 3, 4, 5, both arm counts, on $L_R$ and on every fallback law of section 5.1 | the estimate equals `truth()` to `1e-8`; at node $t$, $\lvert\varepsilon_t\rvert > 10^{-3}$, skipping node $t$'s update moves the estimate by more than $10^{-4}$, and the node-$t$ score equation then breaks by more than $10^{-6}$. Recorded (`_x39/rev4/wit2_*.log`, 13 law and (K, m) settings): every (plan, node) pair meets 5 times all three floors (smallest over the picks: $\lvert\varepsilon_t\rvert$ $5.5\times10^{-3}$, move $1.1\times10^{-3}$, score $1.1\times10^{-3}$), except the reference `low`/`never` at node 1 in 11 of the 13 settings. There $g_1(0 \mid W)$ is nearly flat in $W$, so $H_1$ is nearly constant, and D2 records $\lvert\varepsilon_1\rvert$ $1.8\times10^{-4}$ to $2.8\times10^{-3}$ and a move of $4.5\times10^{-5}$ to $6.9\times10^{-4}$. Those pairs try D3 first (rev 4.1) and assert at one tenth of their record only where D3 also falls short; one D2 move, $4.5\times10^{-5}$ (`wit2_4_2_LR.log`), lies below the $10^{-4}$ floor itself, so the one-tenth assertion there is the only sample-free check of that node. The static node-1 path is covered with margin by `high`/`always` (node-1 $\lvert\varepsilon_1\rvert$ $3.6\times10^{-2}$ to $0.25$ with D1) |
| targeting, with the declared GLM | the per-node rows change the learner | the declared GLM at every node, known mechanism, the same plans, K and laws | the estimate equals `truth()` to `1e-8`; the curve equals the oracle's `curve()` at the fit's own node regressions to `1e-10` and differs from `eif()` by more than $10^{-3}$ in sup norm. No $\varepsilon$ floor: the per-node rows carry it |
| the censoring factor at node $t$ | ignorable censoring at one node hides a dropped factor there | $L_C$, GLM, known mechanism, static top plan | for each $t$, setting $c_t \equiv 1$ in the cumulative product moves the estimate by more than $10^{-3}$ (recorded 8.4e-3 to 2.0e-2, table above), and the curve departs from `curve()` at the fit's regressions by more than $10^{-3}$ in sup norm |
| the censoring mask | a unit censored at node $t$ must not enter node $t+1$ | keep censored units as followers; $L_C$, GLM | estimate moves by more than $10^{-3}$; `at_risk` equals the oracle path set |
| the follower mask at a rule node | a rule equal to a static plan on most rows hides a wrong mask | the `respond` rule reads $L_t$ at nodes $t \ge 2$ and $W \ge 2$ at node 1. The lagged rule reads $L_{t-1}$ at nodes $t \ge 3$ and, at node 2, the node-1 input $W \ge 2$ ($L_1$ does not exist). GLM, known mechanism | saturated: exact. **Every node** (nodes 2 to K lagged at once): the estimate moves by more than $10^{-3}$. The shift is the truth difference $\psi(\text{lagged}) - \psi(\text{respond})$, law-free and equal for both arm counts: $+1.02\times10^{-2}$, $+8.66\times10^{-3}$, $+1.14\times10^{-2}$ at K = 3, 4, 5 (`_x39/rev4/polwit.log`). **Per node:** recorded $\lvert$shift$\rvert$ $1.10\times10^{-3}$ to $1.00\times10^{-2}$, asserted at one tenth of the record |
| the third arm | a binary complement is right at m = 2 | `HorizonComplementMechanism(nodes)` (section 3.3), both arms on the learner route, known mechanism, plan `mix`, on $L_C$ and $L_R$, K = 3, 4, 5. Outcome ladder for the estimate move: GLM, W-blind GLM, intercept, L-blind GLM; the first rung that meets 5 times the floor at every K is used | **per node**: the curve departs from the oracle's `curve()` at the fit's own regressions by more than $10^{-3}$ in sup norm (recorded 31.6 to $3.4\times10^5$ over every node and rung on $L_C$, K = 3 and 5, `wit_third_{3,5}_LC.log`). **Every node**: the estimate moves by more than $10^{-3}$. Pick: the W-blind GLM, the first rung at 5 times the floor (declared GLM $5.4\times10^{-4}$ to $2.4\times10^{-3}$; W-blind $-5.58\times10^{-3}$ and $-8.52\times10^{-3}$ on $L_R$, $-6.98\times10^{-3}$ and $-1.10\times10^{-2}$ on $L_C$, K = 3 and 5). K = 4, recorded by the review: $-7.16\times10^{-3}$ on $L_R$ and $-9.07\times10^{-3}$ on $L_C$ (`review4/wit_third_4_g{1.0,4.0}.log`). Per-node estimate shifts (largest $3.1\times10^{-3}$) assert at one tenth of the record. The rev-4 rule asked for a $5\times10^{-3}$ shift from each one-node mutation and picked nothing (`review4/wit_third_3_LR.log`); the every-node form answers review rev 3 finding 2(c) and is listed in the section 5.3 table of post-reading steps |
| a stochastic node's earlier-arm input | a policy frame without $A_{t-1}$ reads a different policy | the m = 3 `mix` policy rotates its row by $L_t + A_{t-1}$ (the binary `coin` does not read $A_{t-1}$), GLM, known mechanism | **per node**: the node-$t$ policy density departs from the declared one by 0.25 in sup norm, and the estimate shift is recorded ($1.60\times10^{-3}$ to $4.65\times10^{-3}$) and asserted at one tenth. **Every node** (nodes 2 to K at once): the estimate moves by more than $10^{-3}$. The shift is a law-free truth difference: $-6.67\times10^{-3}$, $-1.00\times10^{-2}$, $-1.34\times10^{-2}$ at K = 3, 4, 5 (`polwit.log`) |
| the regression path under a correct outcome (M7) | an oracle that ignores its rows passes any row defect | `OracleOffsetGLM` on $L_R$, with the known mechanism and with the constant mechanism | unmutated: every coefficient and every $\varepsilon_t$ is 0 to `1e-8`, and the estimate equals `truth()` to `1e-10`. Two mutations, each moving the estimate by more than $10^{-3}$: the node-$t$ fit on the at-risk rows instead of the followers; a follower mask that drops node $t$'s rule check. The rev-3.1 third mutation (untargeted pseudo-outcome) is blind here, because $\varepsilon = 0$ (review rev 3 finding 3), and it moves to the next row |
| the targeted pseudo-outcome (rev 4) | with $\varepsilon_{t+1} = 0$ the targeted and untargeted next-node values agree, so the mix-up hides | node $t$ regresses the untargeted instead of the targeted node-$(t+1)$ value at every node. Known mechanism, every plan, K = 3, 4, 5, both arm counts, $L_R$. Ladder: GLM, W-blind GLM, intercept, L-blind GLM; the first rung that meets 5 times the floor for every plan at every (K, m) | the estimate moves by more than $10^{-3}$. Pick: the intercept learner, $\lvert$shift$\rvert$ $5.03\times10^{-3}$ to $5.76\times10^{-2}$ over 24 (plan, K, m) cases (`_x39/rev4/wit_pseudo_*.log`). The declared GLM falls short for `respond` and `mix` ($7.5\times10^{-4}$ to $4.7\times10^{-3}$). With the intercept learner $\varepsilon_t = 0$ for $t < K$, so the mutation reads node K's update through node K-1's pseudo-outcome; its shift equals the `targeting_necessity` control bias (`wit_pseudo_5_2.log` `mix` $-4.48\times10^{-2}$, `tg_5_2_mix.log` $-0.0448$). **Per node (rev 4.1, review rev 4 minor 4):** for each $t < K$, `NodePattern` fits D1 (the W-blind GLM) at node $t+1$ and the declared GLM elsewhere, and node $t$ alone regresses the untargeted node-$(t+1)$ value. The design test records each shift and asserts at 5 times the floor where it reaches it, at one tenth of the record elsewhere (never below $10^{-8}$). Not yet computed |
| paired-contrast covariance | disjoint followers make curves nearly uncorrelated, so a wrong covariance is invisible. The exact law shows the rev-1 pair `switch`/`always` is such a pair: corr 0.005 to 0.011, inflation 1.003 (`ec_*_decl.log`) | the pair `policy` and `policylast` (the policy through node K-1, then the reference label), which share every follower path | on $L_R$, where section 5.1 places every `policy_vs_policylast` cell, inflation $\sqrt{(v_a+v_b)/\mathrm{Var}(D_a-D_b)}$ at least 1.3 at every K and arm count. Measured: 1.361 to 1.400, with corr 0.480 to 0.537 (`ec_*_pilot.log`). The reported contrast variance equals $\mathrm{Var}(D_a - D_b)$ on the exact frame. **Why inflation, not corr (rev 3.1, Q13 decided).** The `inflated_se_control` replaces the paired variance by $v_a + v_b$, so its SE ratio is the inflation, and inflation fixes whether that control can fail. Corr is a proxy: inflation equals $(1-\rho\,\cdot 2\sigma_a\sigma_b/(\sigma_a^2+\sigma_b^2))^{-1/2}$, so the same corr gives a different inflation when the two SDs differ. Rev 2 required corr at least 0.5 as a design proxy for inflation near 1.4 with equal SDs. Both pairs at m = 3, K = 4 and 5 read corr below 0.5 (0.497, 0.480) with inflation 1.374 and 1.361. The requirement is fixed now, before any run, and the design test prints corr beside inflation |
| the pooled cross-fitted update | a per-fold update gives the same estimate when every fold's fit agrees | the four mutations of `tests/unit/test_pooled_longitudinal_targeting.py`, rerun at K = 5 with the GLM | each moves the estimate by more than `1e-4` |
| trajectory-level folds (leakage) | a per-node split leaks a unit's later pseudo-outcome into its held-out prediction | the rigged law of `tests/unit/test_crossfit_leakage.py`, extended to K = 5 | array equality under the shipped split at every node; inequality under per-node folds |
| SDR partial weights | a weight that starts at node 1 instead of node $t$ is right at $t = 1$ | longhand recursion of `tests/unit/test_sdr_construction.py` at K = 5, three levels, censoring | `1e-12` agreement; M7a and M7b each move the estimate by more than `1e-4` |
| SDR multiply robust patterns | a pattern right at every node hides a node-specific error | declared node by node (section 5.3): `P_odd` has the true mechanism with outcome learner R at nodes 1, 3, 5 and `OracleOffsetGLM` with mechanism M at nodes 2, 4; `P_even` swaps the two. (R, M) is the pair section 5.3 picks. `respond_vs_low`, K = 5, m = 3, $L_R$ | the exact-law estimate equals the truth to `1e-10` in both patterns (recorded $\le 2.2\times10^{-16}$ for all 12 candidate pairs, `s3_patterns.log`). For the picked pair (O3, M1) the one-node break `node3_both_wrong` moves the estimate by $+0.0339$, `odd_nodes_both_wrong` by $+0.220$, and `LTMLE` in `P_odd` by $+0.0616$, each above $10^{-3}$ |

## 5. Studies

### 5.1 The law family, the exact-law criterion, and the law of each quantity

**Law family** (`tests/discrete_law_longitudinal_horizon.py`; prototype `_x39/exactcrit.py`).

| node | conditional |
| --- | --- |
| $W$ | uniform on {0, 1, 2, 3}; $z = (W - 1.5)/1.5$ |
| $L_t$, $t \ge 2$ | binary, logit $-0.4 + 0.5 z + 0.9\, e(A_{t-1}) + 0.7 L_{t-1} - 0.2(t-2)$ |
| $A_t$ | m arms, softmax; arm $k \ge 1$ has logit $B\,\{1 + s(t-1)\}\,\{-0.3k + 0.7 z\,\gamma_k + 0.9(L_t - 0.5)\,\delta_k + 1\{A_{t-1} = k\}\}$ with $\gamma_{m-1} = \delta_{m-1} = 1$ and $\gamma_k = -0.5$, $\delta_k = 0.5$ otherwise. $B$ scales confounding; $s$ sharpens it over time |
| $C_t$ | logit $c_0 - 0.35(t-1) + \gamma_C\{0.3 z - 0.5 L_t - 0.4\, e(A_t)\}$, with $\gamma_C = 1$ on every study law and $\gamma_C = 4$ on the censoring-witness law of section 4.2 |
| $Y$ | logit $-0.6 + 0.4 z + 0.9 z^2 - 0.6\,1\{z > 0.5\} + \sum_t 0.22\, e(A_t)(1 + 0.1 (t-1)) + 0.8 L_K + 0.4 L_{K-1} - 0.3 L_K e(A_K)$ |

$e(a) = a/(m-1)$. The truths depend on $L$ and $Y$ only, so every law of the family has the same
truths ($\psi(\text{always}) = 0.8242$, $\psi(\text{never}) = 0.5388$ at K = 5).

**Plans.** m = 2: `never`, `always`, `respond` (top arm when $L_t = 1$, at node 1 when $W \ge 2$),
`switch` (`always` through node K-1, then `never`), `coin` (known stochastic: 1/2 at node 1, 3/4 when
$L_t = 1$ and 1/2 otherwise), `coinlast` (`coin` through node K-1, then `never`), and `dur0` to
`dur5` in the MSM scenario. m = 3: `low`, `high`, `respond`, `switch`, `mix` (known stochastic,
rotated by $L_t + A_{t-1}$), `mixlast`, and `taper` (`high` at node 1, then `mix`) in
`sdr_policy_k5`. "Policy" below means `coin` or `mix`, "policylast" `coinlast` or `mixlast`, "ref"
`never` or `low`, and "static top" `always` or `high`.

**The laws (declared now, before any pilot; rev 3.1).** Every quantity has one law, chosen by an
ordered rule that reads no estimator output.

1. $L_R = (B, s, c_0) = (1, 0.1, 3.5)$ for both arm counts, the realistic law: the rev-1 pilot law,
   full confounding that sharpens by 10 percent per node. Arm probabilities over every node and
   history lie in [0.020, 0.850] for m = 3 (`review2/grange.py`). A quantity runs on $L_R$ when it
   meets the criterion there at $n \le N_{\max} = 128{,}000$.
2. Otherwise it runs on its own fallback law: among the grid laws ($B \in \{0.25, 0.5, 0.75, 1\}$,
   $s \in \{0, 0.05, 0.1\}$, $c_0 \in \{3.5, 4.5, 5.5\}$) that meet the criterion for that
   quantity at $n \le N_{\max}$, the one with the smallest node-K effective sample fraction
   $1/E[R_K^2]$ of the static top plan at the quantity's K, the most support loss the criterion
   admits for it. $B \ge 0.25$ stays because a $B = 0$ law is a randomized trial on which a
   constant mechanism is correct, so a mechanism-side witness or control on it is vacuous. The
   rev-2 reason ("the double robustness controls need it") is withdrawn (review finding 3).

Rev 3 used one milder law per arm count for every failing quantity. Rev 3.1 replaces it by the
per-quantity fallback, as the review recommended (finding 2), because a common law must be mild
enough for the hardest quantity and so understates the support loss the others can carry.

**The criterion (declared now, before any pilot).** Let $\mathcal Q$ be every quantity that any
gated cell or primary truth row reads. The design test derives $\mathcal Q$ from the declared
scenario rows and cells, not from the scan's name list, so a contrast that no row publishes (for
example `switch_vs_high`) is outside $\mathcal Q$ (rev 4, minor 7). It contains each plan mean and each published contrast of every primary scenario,
over every plan the scenario fits (minor 1), the gated calibration quantities, every bias-family
quantity, and the MSM coefficients. The MSM scenario publishes the two coefficients only; its six
per-plan means are inputs of the projection and publish no row. For each $q \in \mathcal Q$ and
each law, compute from the oracle, with no fit:

| diagnostic | definition | requirement |
| --- | --- | --- |
| tail | $\kappa_q = E D_q^4/\sigma_q^4$ for both $D^*_q$ and the declared GLM's limit curve $D_{\infty,q}$ (from the weighted exact realization, divided per row as in the bridge witness) | $\sqrt{(\kappa_q - 1)/n} \le C_\kappa = 0.25$, so $n \ge n_\kappa = \lceil(\kappa_q - 1)/C_\kappa^2\rceil$ |
| support | the minimum over every followed support point of the cumulative probability $\prod_{s \le t} g_s c_s$ | at least $100 \times$ the cell's `g_bounds` lower limit, so the bound binds on no path (binding share exactly zero) |
| truths | every regimen mean | in [0.15, 0.85] |

$C_\kappa = 0.25$ makes the relative SD of the plug-in variance at most 0.25. What that buys, for an
ideal linear estimator with the exact curve (`oraclecurve.py`, 10,000 to 20,000 draws of n
support points each; normal-theory MC SD 0.005 to 0.007; the bootstrap MC SD of the SE ratio is
0.0092 at n = 4,000 and 0.0111 at n = 64,000, `review2/ocboot.log`):

| law, plan, K = 5 | n | $\sqrt{(\kappa-1)/n}$ | oracle SE ratio | oracle coverage |
| --- | ---: | ---: | ---: | ---: |
| (1, 0.05, 3.5) binary, `always` | 4,000 / 60,000 | 0.961 / 0.248 | 0.904 / 0.989 | 0.911 / 0.943 |
| (1, 0.05, 3.5) binary, `always_vs_never` | 4,000 / 60,000 | 0.608 / 0.157 | 0.955 / 0.990 | 0.956 / 0.948 |
| (0.25, 0, 3.5) three-level, `high` | 4,000 / 64,000 | 0.997 / 0.249 | 0.898 / 0.989 (bootstrap rerun 1.018 +- 0.011) | 0.863 / 0.941 (rerun 0.943) |
| $L_R$ binary, `never` | 4,000 / 16,000 / 64,000 | 0.995 / 0.498 / 0.249 | 0.932 / 0.976 / 0.985 | 0.946 / 0.944 / 0.945 |
| $L_R$ three-level, `high` | 4,000 / 16,000 / 64,000 | 8.12 / 4.06 / 2.03 | 0.428 / 0.585 / 0.764 (bootstrap rerun at 4,000: 0.435 +- 0.009) | 0.947 / 0.937 / 0.930 (rerun 0.946) |

**Cell n (rev 3.1).** Each gated cell runs at its own quantity's $n_\kappa$ on its law, rounded up
to a multiple of 4,000, at least 4,000: the least favourable n the criterion admits for that cell.
Rev 3 ran every cell of a (law, K) group at the group maximum. Under the 128,000 ceiling that would
put, for example, the m = 3 K = 5 `policy_vs_ref` cell ($n_\kappa$ 14,646) at 116,000, far inside
its regime, which weakens its test. A primary scenario is one fit set, so it runs at the largest
$n_\kappa$ over the rows it gates (section 5.4). The design test computes each $n_\kappa$ from
$\max(\kappa_{D^*}, \kappa_{D_\infty})$ and applies the law rule above to that value (rev 4,
review rev 3 minor 4). $D_\infty$ is lighter-tailed than $D^*$ for all 14 quantities the review
checked at K = 5, so no assignment moves today.

**Quantities that fail on $L_R$ at 128,000, and their fallback laws** (`_x39/rev3/perq_law.log`
from `lawscan*.jsonl`; `taper` from `rev3/ec_taper_*.log`, scanned in depletion order). Every other
quantity of $\mathcal Q$, at both arm counts and every K, runs on $L_R$.

| m, K | quantity | $n_\kappa$ on $L_R$ | fallback law $(B, s, c_0)$ | $n_\kappa$ there | cell n | smallest cumulative follow probability |
| --- | --- | ---: | --- | ---: | ---: | ---: |
| 3, 4 | `high` mean | 336,944 | (0.75, 0.1, 3.5) | 106,415 | 108,000 | 8.3e-4 |
| 3, 4 | `high_vs_low` (static contrast) | 273,587 | (1, 0, 4.5) | 121,829 | 124,000 | 6.3e-4 |
| 3, 5 | `high` mean | 4,222,406 | (0.25, 0, 3.5) | 63,602 | 64,000 | 1.0e-3 |
| 3, 5 | `high_vs_low` (static contrast) | 3,754,107 | (0.5, 0.05, 3.5) | 123,271 | 124,000 | 4.1e-4 |
| 3, 5 | `switch` mean | 1,646,022 | (0.5, 0.05, 3.5) | 119,056 | 120,000 | 4.8e-4 |
| 3, 5 | `switch_vs_low` | 1,362,592 | (0.5, 0.1, 3.5) | 68,013 | 72,000 | 4.4e-4 |
| 3, 5 | `mix` mean (`policy`) | 173,126 | (1, 0.05, 3.5) | 92,984 | 96,000 | 8.0e-6 |
| 3, 5 | `taper` mean | 246,603 | (1, 0, 3.5) | 74,816 | 76,000 | 1.5e-5 |
| 3, 5 | `taper_vs_mix` | 173,469 | (1, 0.05, 3.5) | 93,227 | 96,000 | 8.0e-6 |

The K = 5 `simultaneous_coverage` band needs every plan mean on one law. For m = 2 that is $L_R$
(largest $n_\kappa$ 75,504). For m = 3 the most depleted grid law admitting all six means is
(0.25, 0, 3.5) at 64,000. Eleven grid laws admit the `high` mean at 128,000 (review rev 3,
`perq_check.log`). (0.25, 0, 3.5) is the most support-depleted of the eleven, so the rule picks it
(rev 4, minor 3).

**Gated calibration cells, law and n** ($n_\kappa$ on $D^*$; `ec_*_pilot.log` for $L_R$):

| m | K | `respond_vs_ref` | `policy` | `policy_vs_ref` | `policy_vs_policylast` | `static_contrast` |
| --- | --- | --- | --- | --- | --- | --- |
| 2 | 3 | $L_R$ 528: 4,000 | $L_R$ 173: 4,000 | $L_R$ 806: 4,000 | $L_R$ 289: 4,000 | $L_R$ 920: 4,000 |
| 2 | 4 | $L_R$ 4,241: 8,000 | $L_R$ 449: 4,000 | $L_R$ 7,132: 8,000 | $L_R$ 849: 4,000 | $L_R$ 5,320: 8,000 |
| 2 | 5 | $L_R$ 38,219: 40,000 | $L_R$ 1,481: 4,000 | $L_R$ 57,839: 60,000 | $L_R$ 2,071: 4,000 | $L_R$ 34,500: 36,000 |
| 3 | 3 | $L_R$ 777: 4,000 | $L_R$ 3,280: 4,000 | $L_R$ 563: 4,000 | $L_R$ 1,739: 4,000 | $L_R$ 20,270: 24,000 |
| 3 | 4 | $L_R$ 5,183: 8,000 | $L_R$ 22,032: 24,000 | $L_R$ 2,652: 4,000 | $L_R$ 10,927: 12,000 | (1, 0, 4.5) 121,829: 124,000 |
| 3 | 5 | $L_R$ 44,025: 48,000 | (1, 0.05, 3.5) 92,984: 96,000 | $L_R$ 14,646: 16,000 | $L_R$ 83,950: 84,000 | (0.5, 0.05, 3.5) 123,271: 124,000 |
| 3 | 5, five folds | | | $L_R$ 14,646: 16,000 | $L_R$ 83,950: 84,000 | |

S1 adds `msm_duration__k5` on $L_R$ ($n_\kappa$ 25,454): 28,000. So all 16 binary and 13 of 15
three-level gated quantities run on $L_R$ (rev 3: 11 of 15), and the other two on their own
fallback laws, none of them near-randomized. The near-randomized (0.25, 0, 3.5) remains only for
the K = 5 three-level `high` mean and the band that contains it. Every cell meets the support
check: the smallest cumulative follow probability is $4.1 \times 10^{-6}$ (`mix` on $L_R$),
against the $10^{-6}$ requirement.

**$N_{\max} = 128{,}000$ (rev 3.1, Q12 decided).** $N_{\max}$ is a cost and memory bound, not a
statistical one (minor 3: the X19 container kill at n = 96,000 came from the pinned `ipsi`
bootstrap matrix, about 19 GB, TRACKER row 9a, and says nothing about `lmtp`). Raising it from
64,000 moves to $L_R$ the binary `always` mean (75,504), the K = 4 `switch` mean (126,713) and
`switch_vs_low` (96,085), and at K = 5 the `respond` (115,291) and `mixlast` (85,128) means and
`mix_vs_mixlast` (83,950). Feasibility at 128,000:

| resource | at n = 64,000 | at n = 128,000 | where it fits |
| --- | --- | --- | --- |
| Python draw frame, one replicate (146 columns, `store2.log`) | 74.8 MB | about 150 MB | per worker |
| Python fit set (about 10 KB per row, `mem.log`) | about 0.7 GB | about 1.3 GB | four workers about 6 GB, inside the 16 GB cloud host |
| Python fit time, K = 5 four-plan fit set (linear in n, `_x39/rev4/timing4.log`) | see section 5.6 | see section 5.6 | |

**One exception, for one control only (rev 4.1, Q14).** The stage-C law scan of the S2 `LTMLE`
third-arm control runs at the raised cap $N'_{\max}$ of section 5.3. Every law assignment of this
section, and every other cell, keeps $N_{\max} = 128{,}000$.

No cell is infeasible by these measurements. The largest scenarios are the S2 and S3
`*_k5_crossfit` scenarios at 116,000 (five folds) and the scenarios at 120,000 to 128,000. Step 6
measures the Python peak of one replicate per scenario and sets the worker count so that workers
times peak stays below 14 GB on the 16 GB cloud host. If one replicate alone exceeds 14 GB, the row
stops and reports to the user before declaration. It does not lower n or change the law.

**Rev-1 pilot readings ($L_R$, read as non-declared readings).** The rev-1 pilot ran $L_R$ at
n = 4,000 and 8,000 with `g_bounds=(1e-8, 1)`, 400 replicates, quasibinomial GLMs and known
mechanisms. It is not a declared pilot, and it describes no declared cell. What it still
shows:

| reading | value | consequence |
| --- | --- | --- |
| bootstrap SD of one arm's SE ratio at 400 replicates, K = 3 | 0.033 to 0.037 | the per-replicate scale $s = 0.0354$ that budgets R (section 5.3) |
| K = 5 SE ratios at n = 4,000 / 8,000, binary `mix`, `respond`, `low`, `high` | 0.905 / 1.019; 0.948 / 1.052; 0.867 / 0.928; 0.850 / 0.871 | below the criterion n every plan reads short, and the static plans most; the oracle-curve table predicts the static shortfall |
| three-level `high`, K = 5, n = 4,000 | 0.468 in sample | the exact law predicts 0.428 for an ideal linear estimator |
| bias of `steps[0].initial` against the targeted fit, static plans | equal to two decimals | `steps[0].initial` is not an untargeted estimate (section 3.2) |
| LTMLE n_folds 1 and 5, SDR n_folds 1, K = 3 | SE ratios agree to 0.01 | not used to pool unlike cells (section 5.3) |

### 5.2 Property families

A family is listed once, with the study columns that declare it. "Positive" cells are gated;
controls must fail; "reporting" cells publish values under a declared reading and no verdict.
Notation: S1 `long-horizon-ltmle`, S2 `long-horizon-categorical-ltmle`, S3 `long-horizon-sdr`.
"Known mechanism" means the law's probabilities passed as columns; "GLM" means the declared
misspecified main-terms quasibinomial outcome regressions. The positive calibration arm is named
`known_mechanism` (`property_verdicts.py:834-837`). Unless a row says otherwise a cell runs on the
law section 5.1 assigns to its quantity, at its cell n (section 5.1), with `g_bounds=(1e-8, 1)`. The "law"
column names the assignment for the cells whose law is not obvious from the section 5.1 table.

| family | cells | role | configuration | law and n | failure it targets | S1 | S2 | S3 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `interval_calibration` | per K in {3, 4, 5}: `respond_vs_ref__k{K}`, `policy__k{K}`, `policy_vs_ref__k{K}`, `policy_vs_policylast__k{K}`, `static_contrast__k{K}` | positive, gated | known mechanism, GLM | section 5.1 table | the curve, the covariance of paired plans, and the stochastic-node term over K nodes | m = 2 | m = 3 | m = 2 and m = 3 |
| same | S1: `msm_duration__k5`. S2, S3: `policy_vs_ref__k5_crossfit`, `policy_vs_policylast__k5_crossfit` (m = 3) | positive, gated | five folds for the cross-fitted cells | `msm_duration` $L_R$ 28,000; cross-fitted `policy_vs_ref` $L_R$ 16,000 and `policy_vs_policylast` $L_R$ 84,000 | the projection curve; the pooled update (S2) and the training-fold recursion (S3) | yes | yes | yes |
| same | every positive: `shrunken_se_control` (SE times 0.8) and `noise_control` (one efficiency-bound unit of added noise), from `calibration_controls` (`property_verdicts.py:809-878`) | controls | no new fit | the positive's | a curve right on average and wrong per replicate | yes | yes | yes |
| same | `policy_vs_policylast__k{K}__inflated_se_control` (and the cross-fitted one): the contrast SE from the two variances alone (pattern of `mar_attributable_properties.py:171-179`) | control, must rise above the band | no new fit | the positive's | a contrast variance that ignores the paired covariance | yes | yes | yes |
| `support_loss` | `static__k5__n4000__{default_bounds,no_bounds}` and `policy__k5__n4000__{default_bounds,no_bounds}`; for m = 3 also `static__k5__n{16000,64000}__no_bounds` | reporting | known mechanism, GLM | $L_R$ at the named n, below the regime for every static top plan | the shortfall below the regime, and what the bound trades for it; publishes the binding share per node beside the exact-law prediction | m = 2 | m = 3 | m = 2 and m = 3 |
| `root_n_and_efficiency`, `root_n_rate` | m = 2: `static_contrast__k4__n_{4000, 12000, 48000}`; m = 3: `respond_vs_ref__k4__n_{4000, 12000, 48000}` | gated as shipped: 12,000 and 48,000 are positive rungs (coverage floor, SE sanity band (0.80, 1.20), bias); 4,000 is the control rung, which carries no claim at R = 1,000 (section 5.3) | known mechanism, GLM | $L_R$ ($n_\kappa$ 5,320 and 5,183, so 4,000 lies below the regime and 12,000 above it). The three-level K = 4 `static_contrast` needs (1, 0, 4.5) at 124,000, where every rung lies below the regime, so the ladder reads `respond_vs_ref` there | that the spread scales as $n^{-1/2}$ and the interval holds inside the regime | m = 2 | m = 3 | m = 3 |
| `double_robustness` | `respond_vs_ref__k5__{both_correct, outcome_correct, mechanism_correct, both_wrong}` | three positives, one control | \"outcome correct\" is `OracleOffsetGLM` (one plan per call); \"outcome wrong\" the GLM; \"mechanism wrong\" in the positive `outcome_correct` is the constant mechanism. The `both_wrong` control is the section 5.3 pick on the sampling SD: S1 C1 (constant mechanism, GLM), S2 C5 (confounder-blind treatment, retention 1, intercept) | $L_R$; positives at 40,000 (m = 2) and 48,000 (m = 3); the control at 40,000 (m = 2) and 52,000 (m = 3) | the sequential-regression and mechanism paths over five nodes, through a fitted regression | yes | yes | no |
| `sequential_double_robustness` | `P_odd`, `P_even` (gated bias) and the same at 4,000 (reporting), `odd_nodes_both_wrong_control`, `ltmle_P_odd_control` | positives report bias with a verdict and coverage without one; two controls | declared node by node in section 5.3: one right nuisance at each node, the (R, M) pair picked by the section 5.3 rule | `respond_vs_low` on $L_R$: positives at 56,000 and 4,000, `odd_nodes_both_wrong_control` at 56,000, `ltmle_P_odd_control` at 72,000 | the multiply robust property over five nodes | no | no | m = 3 |
| `targeting_necessity` | `{policy,respond}__k{K}__{targeted,untargeted}` | positive and control | known mechanism; the outcome rung of the section 5.3 pick (O3 intercept in 11 cells, O4 L-blind GLM for `respond`, K = 3, m = 3); the untargeted arm is `untargeted_plugin` with the same rung | per cell, section 5.3 table, each arm in its own stream (rev 4.1): the positive at its own $n'$ (m = 2: 4,000; m = 3: 4,000 to 116,000), the control at its pick's n (m = 2: 4,000 to 16,000; m = 3: 4,000 to 116,000); $L_R$ except `policy` K = 5, m = 3 on (1, 0.05, 3.5) | an update that does nothing at some node; the material targeting move | yes | yes | no (S3 publishes `untargeted` beside `transform` as a reporting pair) |
| `censoring_necessity` | `policy__k5__{declared, ignored}` | positive and control | the ignored arm sets retention to 1 in the cumulative ratio and keeps the regressions on uncensored rows; outcome rung O3 (S2: O4) (section 5.3) | section 5.3 picks, positive n / control n, each in its own stream: S1 $L_R$ with $\gamma_C = 2$, 8,000 / 36,000; S2 (0.75, 0.05, 3.5) with $\gamma_C = 2$, 60,000 / 128,000 (rung O4); S3 $L_R$, 4,000 / 16,000 (m = 2), and (1, 0.05, 3.5), 96,000 / 116,000 (m = 3). The S1 and S2 laws with $\gamma_C = 2$ are not study laws (section 6 states it) | a dropped censoring factor | yes | yes | yes |
| `categorical_probability_necessity` | `third_arm__k5__{assigned_probability, binary_complement}` on `policy` | positive and control | both arms on `KnownHorizonMechanism`; the control is `HorizonComplementMechanism` at the nodes of the section 5.3 pick | S2 (rev 4.1, Q14): the section 5.3 pick at the raised cap $N'_{\max}$, every node, O3, on (0.25, 0.05, 5.5): positive 4,000, control 296,000 ($N'_{\max}$); S3 every node, O3, on (1, 0.05, 3.5), positive and control at 96,000 | a two-arm shortcut | no | yes, at the raised cap (Q14) | yes |
| `rule_necessity` | `respond__k5__{declared_rule, reversed_rule}` (S2: `respond__k3__...`) | positive and control | the section 5.3 pick: `reversed` (top arm when $L_t = 0$) | positive n / control n: S1 (0.5, 0, 3.5), 4,000 / 116,000; S2 at K = 3 on (0.75, 0.1, 3.5), 4,000 / 112,000 | a rule that reads the wrong history value | yes | yes (K = 3) | no |
| `policy_necessity` | `policy__k5__{declared_policy, <pick>_control}` | positive and control | the section 5.3 pick: `mix_reversed` (m = 2), `mix_node1` (m = 3) | positive n / control n: m = 2 $L_R$, 4,000 / 16,000; m = 3 (1, 0.05, 3.5), 96,000 / 96,000 | a policy table that is ignored or read on the wrong input | m = 2 | m = 3 | m = 2 and m = 3 |
| `crossfit_overfitting` | `policy_vs_ref__k5__{cross_fitted, in_sample_control}` | positive (SE ratio low limit at least `OVERFIT_SE_FLOOR = 0.85` and high limit at most 1.20, `property_verdicts.py:1287`) and control | fully grown trees for the outcome regressions, known mechanism | $L_R$ at 16,000 | own-row reuse over five nodes, on the paired policy contrast the roadmap names | no | yes | yes |
| `type_i_error`, `power` | `policy_vs_policylast__k5__{sharp_null, alternative}` | gated | the sharp-null law replaces only the $Y$ table so that no arm moves $Y$; the alternative uses the law | $L_R$ at 48,000, the n the power rule of section 5.3 sets | size and power of the paired contrast | yes | no | no |
| `simultaneous_coverage` | `k5__simultaneous_band`, `k5__pointwise_joint_control` | positive and control | the band over every K = 5 plan mean | one law for every mean: m = 2 $L_R$ at 76,000; m = 3 (0.25, 0, 3.5) at 64,000, the most depleted of the eleven grid laws that admit the `high` mean (section 5.1) | a band built from the pointwise critical value | yes | yes | no |
| `learned_mechanism` | `respond_vs_ref__k5__learned` | reporting | main-terms (multinomial) logistic treatment and logistic censoring learners, correctly specified on this law, so the interval should be conservative (Petersen et al. 2014, Section 3.7) | $L_R$ at the `respond_vs_ref` cell n: 40,000 (m = 2), 48,000 (m = 3) | a non-H2 cell where the product term is not zero | yes | yes | yes |

**Reporting reading for the support-loss cells (declared; minor 7).** The design test computes,
from the exact law, the oracle-curve SE ratio and coverage of $D_\infty$ at each support-loss n,
with bootstrap MC SDs. On $D^*$ for the three-level static top plan they are SE ratio 0.428,
0.585 and 0.764 and coverage 0.947, 0.937 and 0.930 at 4,000, 16,000 and 64,000 (`oc_R3.log`;
the bootstrap rerun at 4,000 reads 0.435 with MC SD 0.009 and coverage 0.946, `ocboot.log`). The
page prints the measured SE ratio and coverage beside both predictions. The tripwire is two-sided
and reads both statistics. A cell is a defect suspect, diagnosed before publication, when its
measured 99 percent SE-ratio interval lies wholly outside [prediction - 0.10, prediction + 0.10],
or its measured 99 percent coverage interval lies wholly outside [prediction - 0.02, prediction +
0.02]. The exact law predicts short standard errors with near-nominal coverage on these cells, so
the pages word weak support from measured coverage and measured SE ratio, never from a claim that
weak support makes intervals undercover.

### 5.3 Sizing

Every pass probability below is a closed form in the cell's true value and R
(`_x39/sizing2.py`, `sizing2.log`, `_x39/rev3/sizing4.py`). Every pilot runs on the cell's own law
and cell n, before the declaration. **If no R on a declared ladder reaches a floor, the row stops
and diagnoses before the declaration.** It never raises n, changes a law or moves a margin to
reach a floor, except the rev 4.3 family-wide n rule $n \ge 2 n_\kappa$ for the Wald interval, fixed once, before the final run (section "Review remediation (rev 4.3)"). Otherwise n and the laws are fixed by section 5.1.

**Calibration cells (M5).** A positive passes when the 99 percent bootstrap interval of its SE
ratio lies inside [0.93, 1.07] and the 99 percent interval of its coverage inside [0.92, 0.98]
(`registry.py:55-59`; `property_verdicts.py:944-957`). Given the true ratio $\rho$ and R, the
estimated ratio is normal with SD $s\sqrt{400/R}$, and the coverage is binomial at
$2\Phi(1.96\rho) - 1$. R is the smallest multiple of 400 that meets both floors, up to 16,000.

| floor | statement | inputs |
| --- | --- | --- |
| F1, always applies (AGENT-BRIEF "Calibration cells need R sized for pass probability") | with every true ratio equal to 1, each gated calibration cell passes with probability at least 0.90, and the product over the study's k cells is at least 0.95 | none; closed form in $s$. F1 alone needs R = 3,200 for k = 16 and 17 (family 0.960, 0.958) and 3,600 for k = 32 (0.975) |
| F2, predictive | the posterior predictive probability that every gated calibration cell of the study passes is at least 0.95 | the pilot below |

The F2 pilot draws one independent stream of $P = 3{,}200$ replicates per gated calibration arm, at
the arm's law and cell n. Arm $j$ reads its SE ratio $\hat r_j$ and its bootstrap variance
$v_j$. The model is the study-level random-effects model $\hat r_j \sim N(\rho_j, v_j)$,
$\rho_j \sim N(\mu, \tau^2)$ over the study's k arms. It assumes nothing about which arms are
alike: $\tau^2$ measures how unlike they are. $\tau^2$ is the REML estimate. The posterior of
$\rho_j$ given $\mu$ is normal with mean $(\tau^2 \hat r_j + v_j \mu)/(\tau^2 + v_j)$ and variance
$\tau^2 v_j/(\tau^2 + v_j)$; $\mu$ is normal at its REML estimate with variance
$1/\sum_j (v_j + \tau^2)^{-1}$. F2 integrates the product of the k cell pass probabilities over
that joint posterior by Monte Carlo (4,000 draws). This replaces rev 2's two branches. Rev 2 used
$s^2 + \tau_{80}^2$, the predictive variance of a new arm, which fired in 80 percent of
homogeneous regimes and capped one cell at 0.879.

Operating characteristics (`sizing4.py`, 200 simulated pilots per row, $s = 0.0354$):

| pilot P | k | arms | P(stop) | chosen R: median / 90 % / 99 % | true family pass at the chosen R: min / mean |
| ---: | ---: | --- | ---: | --- | --- |
| 3,200 | 16 | all $\rho = 1$ | 0.000 | 3,600 / 4,800 / 6,000 | 0.987 / 0.991 |
| 3,200 | 17 | all $\rho = 1$ | 0.000 | 3,600 / 4,800 / 5,600 | 0.987 / 0.991 |
| 3,200 | 32 | all $\rho = 1$ | 0.000 | 3,600 / 4,400 / 5,600 | 0.975 / 0.983 |
| 3,200 | 16 | one arm at 0.96 | 0.075 | 4,800 / 8,800 / 14,400 | 0.478 / 0.657 |
| 3,200 | 32 | one arm at 0.96 | 0.000 | 4,400 / 6,000 / 10,000 | 0.472 / 0.601 |
| 1,600 | 16 / 17 / 32 | all $\rho = 1$ | 0.015 / 0.005 / 0.000 | 99 %: 9,648 / 12,416 / 11,204 | min 0.987 / 0.987 / 0.975 |
| 400 (20 pilots) | 16 / 17 / 32 | all $\rho = 1$ | 0.00 / 0.25 / 0.20 | | |

So with $P = 3{,}200$ the rule never stops a calibrated study, and the family pass probability at
the chosen R is at least 0.975 because F1 holds there. The 400-replicate pilot stops a fifth of
calibrated studies through upward REML noise in $\tau$, so it is not used. One arm at true ratio
0.96 is not perfectly calibrated. The posterior shrinks it toward the other arms, so R does not
rise far enough to make it pass. That is the intended behaviour: raising R to pass a miscalibrated
arm would buy a pass. Such an arm reads red, and the declared reading of section 5.6 diagnoses it.

Provisional R for the budget is the 99th percentile under homogeneity, rounded up: **6,000 for
each study** (S1 k = 16, S2 k = 17, S3 k = 32). The fresh pilot sets the declared R.

**Calibration controls.** At R = 6,000 the SE-ratio interval half-width is
$h = 2.576 \times 0.0354 \times \sqrt{400/6000} = 0.0235$.

| control | expected ratio | requirement checked by the design test |
| --- | --- | --- |
| `shrunken_se_control` (0.8) | 0.80 times the positive's ratio | upper limit below 0.93 with probability above 0.999 |
| `noise_control` | $(1 + \sigma^2_{\mathrm{eff}}/\sigma^2_\infty)^{-1/2}$, from $1/\sqrt2 = 0.71$ (efficient fit) up toward 1 as the GLM fit becomes inefficient; both $\sigma$ exact from the weighted realization | predicted ratio plus $h$ below 0.93. That needs $\sigma_\infty < 2.15\,\sigma_{\mathrm{eff}}$ at R = 6,000, and $\sigma_\infty < 2.22\,\sigma_{\mathrm{eff}}$ at R = 10,000 (nit: rev 2 wrote 2.1). Measured: `high` on (0.25, 0, 3.5), $\sigma_\infty/\sigma_{\mathrm{eff}} = 8.239/8.152 = 1.01$ |
| `inflated_se_control` | $\sqrt{(v_a+v_b)/\mathrm{Var}(D_a - D_b)}$: 1.361 to 1.400 on $L_R$ (section 4.2) | lower limit above 1.07 with probability above 0.999 |

**Bias families** (`double_robustness`, `sequential_double_robustness`, `targeting_necessity`,
`censoring_necessity`, `categorical_probability_necessity`, `rule_necessity`, `policy_necessity`).
A positive passes when the 99 percent interval of its standardized bias lies inside $\pm 0.25$.

| R | largest true bias with pass probability 0.99 | pass probability at bias 0.15 SD |
| ---: | ---: | ---: |
| 1,000 | 0.095 SD | 0.72 |
| 1,200 | 0.108 SD | 0.81 |
| 2,000 | 0.140 SD | 0.96 |
| 3,000 | 0.160 SD | 0.997 |

The design test pilots each positive with 1,000 replicates (bias SD 0.032), predicts its true
bias, and takes R from {1,000, 1,200, 2,000, 3,000, 4,000} as the smallest value whose family pass
probability is at least 0.95. Provisional R: 2,000. Every positive below has exact bias 0 on the
frame (H2 for the necessity positives, Díaz et al. Lemma 4 for the S3 patterns, recorded at most
$2.2\times10^{-16}$).

**The control floor and the sampling SD (rev 4: review rev 3 blocker and minor 1).** Each control's
exact displacement at its n must be at least 3:

$$d = \frac{\lvert b_c\rvert}{\sigma_c/\sqrt n} \ge 3,$$

with $b_c$ the control's exact bias on the weighted frame and $\sigma_c$ the **true sampling SD**
of the control estimator per unit. The shipped bias verdict divides each cell's errors by the
cell's own empirical SD (`tests/studies/evidence/inference.py:168`, `standardized_bias_verdict`,
`np.std(errors, ddof=1)`), so $\sigma_c$ is the SD that verdict reads. The reported curve omits the
outcome-fit terms when the mechanism is wrong or the fit is untargeted, so it is not used.
`tests/long_horizon_sampling_sd.py` computes $\sigma_c$ from the stacked estimating equations of
every node regression, every fluctuation and the estimate: a numerical Jacobian $M$ and the
per-point influence function $-M^{-1}\phi_i$ on the weighted frame. Monte Carlo check
(`_x39/rev4/mc_*.log`, 400 draws each). Each draw was fitted with the rev-4 exact-frame engine
(`mc.py:1-6`, `:51`), not with `cleverly` (corrected in rev 4.1, review rev 4 minor 1). So the check
confirms the delta-method SD of the engine. The engine matches `cleverly` on the frame to about
$10^{-13}$ (`validate.py`, `validate2.py`) and, for `LTMLE` and `SDR` under the retention-one
mechanism, to $10^{-14}$ (`review4/sdrcheck_3_3.log`):

| control | n | exact bias | MC bias | MC SD (MC error) | exact $\sigma_c/\sqrt n$ | reported curve |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| C1 both wrong, `respond_vs_never`, K = 5, m = 2 | 10,000 | +0.0517 | +0.0517 | 0.0308 (0.0011) | 0.0314 | 0.0887 |
| untargeted intercept, `coin`, K = 5, m = 2 | 4,000 | -0.0448 | -0.0454 | 0.0100 (0.0004) | 0.0096 | 0.0146 |
| untargeted W-blind GLM, `respond`, K = 3, m = 2 | 8,000 | -0.0184 | -0.0182 | 0.0113 (0.0004) | 0.0109 | 0.0133 |

Each exact SD lies within one MC error of the measured SD. The reported curve is off by a factor
of 1.2 to 2.8. These three configurations cover no `SDR`, policy, rule or censoring control and no
large-n O3 or O4 cell. **The design test's Monte Carlo (rev 4.1).** `tests/long_horizon_pilots.py`
draws 400 samples from the law for each of 11 controls and fits each with `cleverly` (and
`untargeted_plugin` for the untargeted arm): `targeting_necessity` `respond` K = 3, m = 3, O4 at
80,000; both-wrong C5 at 52,000; censoring S1 at 36,000 and S3 `SDR` m = 2 at 16,000; policy S1
and S3 `SDR` m = 2 at 16,000; rule S2 K = 3 at 112,000; third arm S3 `SDR` at 96,000 and S2
`LTMLE` at its Q14 n; `odd_nodes_both_wrong_control` (`SDR`) at 56,000 and `ltmle_P_odd_control`
at 72,000. A control passes the check when its MC SD and its MC bias each lie within 3 MC errors
of the exact $\sigma_c/\sqrt n$ and $b_c$. With 11 cells, one MC error would fail a correct engine
in most runs. A cell outside 3 MC errors stops the row for diagnosis before the declaration.

With $d \ge 3$ the standardized bias of the control is at least 3, so its 99 percent
interval leaves $\pm 0.25$ with probability above 0.999 at any R on the ladder. The floor is the
rev-3.1 floor; only its SD changes.

**The declared candidate rule (rev 4; stage D, minor 8 and the positive's n added in rev 4.1).** Every control family has an ordered candidate list,
computed on the exact frame before any pilot. The pick reads no estimator output.

1. **Stage A.** Each candidate at $n' = \max(n_{\mathrm{cell}}, n_{\kappa,+})$, where
   $n_{\kappa,+}$ is the positive's $n_\kappa$ from $\max(\kappa_{D^*}, \kappa_{\mathrm{curve}})$
   of the positive's own learner. The first candidate in list order with $d \ge 3$ wins.
2. **Stage B.** Otherwise each candidate at the smallest multiple of 4,000 that is at least $n'$
   and gives $d \ge 3$, at most $N_{\max} = 128{,}000$. The smallest n wins, the least favourable n
   that the rule admits, as in section 5.1. A tie goes to list order.
3. **Stage C.** Otherwise the family's declared law step: the section 5.1 grid laws with
   $B \ge 0.25$ in the fallback order (most support-depleted first). For censoring each law is
   crossed with $\gamma_C \in (1, 2, 4)$, smaller first. A law qualifies only when the positive's
   $D^*$ meets the tail criterion at $n \le N_{\max}$ and every followed path keeps cumulative
   probability at least $10^{-6}$. On the first law where a candidate reaches $d \ge 3$ at
   $n \le N_{\max}$, stages A and B pick on that law. On a stage-C law, $n'$ is the positive's
   $n_\kappa$ on that law, from $\max(\kappa_{D^*}, \kappa_{\mathrm{curve}})$, rounded up to a
   multiple of 4,000 and at least 4,000.
4. **Stage D (rev 4.1, review rev 4 nit 1).** Otherwise the family's declared structural step,
   where the family table names one: the `rule_necessity` K step (K = 4, then K = 3, each over the
   stage-C law scan) and the S3 node-set step. No other family has a stage D.
5. **Stop.** If no stage picks, the control is not declared. The plan names the cell, the claim it
   would carry, and the exact witness that carries that claim on the frame (table below).

**The positive keeps its own n (rev 4.1, review rev 4 major 1).** Every stage moves the control
only. The family's gated positive runs at its stage-A $n'$ on the law of the stage that picks: the
cell law for stages A and B, the picked law for stages C and D. That is the least favourable n
section 5.1 admits for it; running it at the control's n would put it far inside its regime and
weaken its test. The positive and the control are two independent replicate streams, with their
own seeds, also where their n agree. The budget of section 5.6 counts both streams, and the design
test prints both n for every family. `double_robustness` already ran this way (positives at
48,000, control at 52,000), and the S3 patterns did too (positives at 56,000, controls at 56,000
and 72,000).

The outcome-learner ladder, shared by every family that varies the learner: O1 the declared GLM,
O2 the W-blind GLM (the declared GLM without the $W$ column), O3 intercept only, O4 the L-blind GLM
(baseline $W$ only). With the known mechanism the targeted positive is unbiased for every rung
(H2). The steps that were added after an exact-law reading are listed in the table "Design steps
taken after an exact-law reading" below (rev 4.1, review rev 4 major 2).

| family | quantity, cell law | candidates in order | stages C and D |
| --- | --- | --- | --- |
| `targeting_necessity` | `policy` and `respond` mean, K = 3, 4, 5, each on its section 5.1 law | control: `untargeted_plugin` with O1, O2, O3, O4; positive: the targeted fit with the same rung | law, if the design test's recomputation finds no stage-A or stage-B pick (rev 4, every cell picks at A or B); no stage D |
| `double_robustness` `both_wrong` | `respond_vs_ref`, K = 5, $L_R$ | C1 to C5 (table below) | law, if the recomputation finds no stage-A or stage-B pick (rev 4: both pick at A or B); no stage D |
| `censoring_necessity` | `policy` mean, K = 5 | retention set to 1 in the cumulative ratio, with O1 to O4 | law $\times \gamma_C$; no stage D |
| `categorical_probability_necessity` | `mix` mean, K = 5, m = 3 | `HorizonComplementMechanism` at node K with O1 to O4, then at every node with O1 to O4. This one order binds every script and the design test (rev 4.1, review rev 4 minor 6); ties at equal n go to it | law; for the S2 `LTMLE` control the law step runs at $N'_{\max}$ (Q14, below); no stage D |
| `policy_necessity` | `policy` mean, K = 5 | `uniform`; `mix_node1` (the node-1 density at every node); `mix_norot` (the base row without its rotation); `mix_reversed` (arm order reversed) | law; no stage D |
| `rule_necessity` | `respond` mean, K = 5 | `lagged` (section 4.2); `reversed` (top arm when $L_t = 0$, and when $W < 2$ at node 1) | law; stage D: K = 4, then K = 3, each over the same law scan |
| S3 pattern controls | `respond_vs_low`, K = 5, m = 3, $L_R$ | pairs (R, M), R in O1, O2, O3, O4 (outer), M in M1 constant, M2 W-blind, M3 W-blind with retention 1 (inner) | no law step (the patterns are declared on $L_R$); stage D: node set, `node3_both_wrong` then `odd_both_wrong` (section below) |

The m = 2 `policy_necessity` candidates `uniform`, `mix_node1` and `mix_norot` coincide, because
the binary `coin` row does not rotate on $A_{t-1}$.

**`targeting_necessity` picks** (`_x39/rev4/tg_{K}_{m}_{plan}.log`). The positive's exact bias is
0. The **targeting move** is the targeted estimate minus the untargeted one; on the frame it equals
$-b_c$. Every cell's move is at least 3 sampling SDs at the control's n. **What that shows, and
what it does not (rev 4.1, review rev 4 major 2).** The move is material only with a weak outcome
learner: O3, the intercept, in 11 cells, and O4, the L-blind GLM, in one. With O3 the fit is
constant from node K, so the move is the node-K update alone. The declared GLM (O1) reads 0.02 to
0.33 SD in 10 cells, and 0.97 and 1.79 SD for `mix` at m = 3, K = 4 and 5. No O1 cell reaches 3
SD, as the review found. So the sample evidence shows a material node-K targeting update with a
weak outcome learner. The update at nodes 1 to K-1 is shown exactly, on the frame, by the per-node
witness of section 4.2, not by a sample cell.

| m | quantity | K | law | rung | stage | positive $n'$ | control n | $b_c$ (= minus the move) | $\sigma_c$ per unit | $d$ |
| ---: | --- | ---: | --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| 2 | `coin` | 3 | $L_R$ | O3 | A | 4,000 | 4,000 | -0.0316 | 0.534 | 3.74 |
| 2 | `coin` | 4 | $L_R$ | O3 | A | 4,000 | 4,000 | -0.0382 | 0.561 | 4.30 |
| 2 | `coin` | 5 | $L_R$ | O3 | A | 4,000 | 4,000 | -0.0448 | 0.605 | 4.68 |
| 2 | `respond` | 3 | $L_R$ | O3 | B | 4,000 | 12,000 | -0.0295 | 1.007 | 3.21 |
| 2 | `respond` | 4 | $L_R$ | O3 | B | 4,000 | 16,000 | -0.0324 | 1.255 | 3.27 |
| 2 | `respond` | 5 | $L_R$ | O3 | B | 4,000 | 16,000 | -0.0399 | 1.600 | 3.16 |
| 3 | `mix` | 3 | $L_R$ | O3 | A | 4,000 | 4,000 | -0.0286 | 0.533 | 3.39 |
| 3 | `mix` | 4 | $L_R$ | O3 | A | 24,000 | 24,000 | -0.0239 | 0.559 | 6.63 |
| 3 | `mix` | 5 | (1, 0.05, 3.5) | O3 | A | 96,000 | 96,000 | -0.0238 | 0.602 | 12.25 |
| 3 | `respond` | 3 | $L_R$ | O4 | B | 4,000 | 80,000 | -0.0182 | 1.690 | 3.05 |
| 3 | `respond` | 4 | $L_R$ | O3 | B | 16,000 | 56,000 | +0.0302 | 2.309 | 3.09 |
| 3 | `respond` | 5 | $L_R$ | O3 | A | 116,000 | 116,000 | +0.0550 | 3.159 | 5.93 |

The positive's $n'$ is $\max(n_{\mathrm{cell}}, n_{\kappa,+})$ from the picked rung's line of each
`tg_{K}_{m}_{plan}.log` (for example `tg_3_3_respond.log`: L-blind positive $n_\kappa$ 1,318, so
$n'$ = 4,000).

With O3 the fit is constant from node K, so $\varepsilon_t = 0$ for $t < K$ and the move is the
node-K update. The per-node witness of section 4.2 carries a nonzero update at every node.

**The both-wrong controls (M3), scored on the sampling SD.** The list is unchanged:

| candidate | mechanism (probability columns) | outcome learner |
| --- | --- | --- |
| C1 | constant: per-node marginal arm and retention probabilities | the declared GLM |
| C2 | W-blind: treatment given $(L_t, A_{t-1})$, retention given $(L_t, A_{t-1}, A_t)$, the true projections with $W$ marginalized | the declared GLM |
| C3 | W-blind, as C2 | W-blind GLM |
| C4 | W-blind treatment as C2, retention set to 1 | W-blind GLM |
| C5 | confounder-blind: treatment given $A_{t-1}$ only, retention set to 1 | intercept only |

`respond_vs_ref__k5__both_wrong` on $L_R$ (`bw_5_2.log`, `bw_5_3.log`): $d$ on the reported curve
(rev 3.1) and on the sampling SD (rev 4).

| m, n | | C1 | C2 | C3 | C4 | C5 | pick |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| 2, 40,000 | reported curve | 1.17 | 3.46 | 2.38 | 3.80 | 1.84 | rev 3.1: C2 |
| | sampling SD | **3.30** | 2.94 | 2.65 | 2.60 | 2.88 | stage A: **C1** at 40,000 |
| 3, 48,000 | reported curve | 0.10 | 0.63 | 2.04 | 3.20 | 1.88 | rev 3.1: C4 |
| | sampling SD | 0.82 | 0.64 | 2.21 | 2.21 | 2.97 | stage B: **C5** at 52,000 ($d$ 3.09) |

The rev-3.1 picks fail the floor on the sampling SD (C2 2.94, C4 2.21), as the review measured
(2.93 and 2.27). The bias is $+0.0517$ (C1, m = 2) and $+0.0894$ (C5, m = 3). The m = 3 control
cell runs at 52,000; its positives stay at 48,000.

**The other necessity picks.** Positive exact bias 0 in every row. The positive runs at its own
$n'$ on the picked law, in its own stream; the control runs at its n (rev 4.1, M1).

| family, study | m | law, $\gamma_C$ | candidate | positive $n'$ | control n | $b_c$ | $\sigma_c$ per unit | $d$ | log |
| --- | ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| `censoring_necessity`, S1 (`LTMLE`) | 2 | $L_R$, $\gamma_C = 2$ (stage C) | retention 1, O3 | 8,000 | 36,000 | -0.0173 | 1.048 | 3.14 | `censcan_2.log`; `review4/nec_censoring_5_2.log` |
| `censoring_necessity`, S2 (`LTMLE`) | 3 | (0.75, 0.05, 3.5), $\gamma_C = 2$ (stage C) | retention 1, O4 | 60,000 | 128,000 | -0.0116 | 1.369 | 3.04 | `censcan_3.log`, `censcan_3_part2.log` |
| `censoring_necessity`, S3 (`SDR`) | 2 | $L_R$, $\gamma_C = 1$ (stage B) | retention 1, O3 | 4,000 | 16,000 | -0.0188 | 0.746 | 3.19 | `censcan_2_sdr.log` |
| `censoring_necessity`, S3 (`SDR`) | 3 | (1, 0.05, 3.5), $\gamma_C = 1$ (stage B) | retention 1, O3 | 96,000 | 116,000 | -0.0105 | 1.188 | 3.02 | `censcan_3_sdr.log` |
| `categorical_probability_necessity`, S2 (`LTMLE`) | 3 | (0.25, 0.05, 5.5) (stage C at $N'_{\max}$ = 296,000, Q14) | every-node complement, O3 | 4,000 | 296,000 | -0.00503 | 0.912 | 3.00 | `rev41/third_full_*.log`, `review4/third296_law34.log`, `rev41/q14pos.log` |
| `categorical_probability_necessity`, S3 (`SDR`) | 3 | (1, 0.05, 3.5) (stage A) | every-node complement, O3 | 96,000 | 96,000 | -0.0140 | 1.415 | 3.06 | `s3_third_5_3.log` |
| `policy_necessity`, S1 (`LTMLE`) | 2 | $L_R$ | `mix_reversed` (stage B) | 4,000 | 16,000 | -0.0511 | 1.970 | 3.28 | `nec_policy_5_2.log` |
| `policy_necessity`, S2 (`LTMLE`) | 3 | (1, 0.05, 3.5) | `mix_node1` (stage A) | 96,000 | 96,000 | +0.0334 | 2.250 | 4.60 | `nec_policy_5_3.log` |
| `policy_necessity`, S3 (`SDR`) | 2 | $L_R$ | `mix_reversed` (stage B) | 4,000 | 16,000 | -0.0511 | 1.973 | 3.28 | `s3_policy_5_2.log` |
| `policy_necessity`, S3 (`SDR`) | 3 | (1, 0.05, 3.5) | `mix_node1` (stage A) | 96,000 | 96,000 | +0.0334 | 2.251 | 4.60 | `s3_policy_5_3.log` |
| `rule_necessity`, S1 (`LTMLE`) | 2 | (0.5, 0, 3.5) (stage C) | `reversed` | 4,000 | 116,000 | +0.0437 | 4.950 | 3.01 | `rulescan_2.log` |
| `rule_necessity`, S2 (`LTMLE`) | 3 | (0.75, 0.1, 3.5), **K = 3** (stage D) | `reversed` | 4,000 | 112,000 | +0.0418 | 4.637 | 3.02 | `rulescan_3_k3.log` |

The S1 censoring positive's $n'$ is 8,000: `censcan_2.log` rounds $\max(\kappa_{D^*},
\kappa_{\mathrm{curve}})$ on the $\gamma_C = 2$ law to 8,000, while the rev-4 `necessity.py`
printed 3,795 from the positive's curve alone (`review4/nec_censoring_5_2.log`). The rule of
stage C takes the maximum, so 8,000. The rev-4 logs `nec_censoring_5_2.log` (it reads "none ->
stop") and `wit_third_3_LR.log` (it lacks the curve departures) are stale; the review regenerated
both from the cited scripts, and this plan cites those copies (review rev 4 minor 7).

**Design steps taken after an exact-law reading (rev 4.1, review rev 4 major 2).** Rev 4 said "No
other rule changed after a reading". That was incomplete. Every step below came after an
exact-law reading that showed the earlier rule could not pick, or picked a control that could not
fail. None of them reads a sampled estimate, an SE ratio or a coverage. Each one adds a candidate,
a law, a K, a node set or a cap, under the unchanged 3 SD floor, and its target is a control that
fails. That is design, not a bought pass. A step weakens the evidence only through the n of the
positive (fixed by M1: the positive keeps its own $n'$) and through what the page claims. So each
row names the claim the moved cell supports, and section 6 puts that wording on the page.

| # | step | evidence of order | the original rule's outcome | the step's outcome | claim the moved cell supports |
| ---: | --- | --- | --- | --- | --- |
| 1 | `targeting_necessity`: rung O4 added, and stage B picks the smallest n instead of list order (disclosed in rev 4) | `targeting.py` docstring; `tg_3_3_respond.log` | O1 to O3 in list order: `respond` K = 3, m = 3 has no pick at $n \le 128{,}000$ (O2 264,000, O3 1,008,000), so it would be refused; `respond` m = 2 at K = 3, 4, 5 picks O2 at 28,000, 60,000 and 128,000 | O4 at 80,000 for `respond` K = 3, m = 3; O3 at 12,000, 16,000 and 16,000 for `respond` m = 2. Lower n, and $d \ge 3$ either way | a material node-K targeting update with a weak outcome learner (O3 or O4), not a material update by the declared GLM (row 11 and section 6) |
| 2 | `targeting_necessity` and the per-node targeting witness: per-node ladder D1, D2 at the witness node (rev 4, review rev 3 M2(a)); D3 added in rev 4.1 | review rev 3 `wit.py`: declared GLM at node 1, $\lvert\varepsilon_1\rvert = 8.7\times10^{-7}$ | the declared GLM at every node: node-1 fluctuation near zero, the witness inert at node 1 | every (plan, node) pair at 5 times all three floors except `low`/`never` at node 1, which tries D3 and then asserts at one tenth of its record | a nonzero update at every node except the reference plan's node 1, exactly on the frame |
| 3 | `rule_necessity`: the stage-C law step (not disclosed in rev 4) | `rulescan.py:1` "(declared after stages A and B stopped on L_R)" | stages A and B on $L_R$, then stop: S1 refused (best `reversed` 668,000 on $L_R$); S2 refused | S1 picks (0.5, 0, 3.5) at 116,000 | rule necessity at K = 5 for binary nodes on (0.5, 0, 3.5), half the confounding of $L_R$ |
| 4 | `rule_necessity`: stage D, the K step (disclosed in rev 4) | `rulescan_3.log` and `rulescan_3_k4.log`: no law qualifies; `rulescan_3_k3.log` picks | law step at K = 5 only: S2 refused (best `reversed` 348,000 on (0.25, 0, 5.5); K = 4 best 140,000) | S2 picks K = 3 on (0.75, 0.1, 3.5) at 112,000 | three-level rule reading over 3 decisions, not 5. The K = 5 claim rests on the S1 binary sample control and the exact every-node lagged-rule witness |
| 5 | `categorical_probability_necessity`: the stage-C law step (not disclosed in rev 4) | `thirdscan.py:1` "(declared after stages A and B stopped)" | stages A and B on (1, 0.05, 3.5): S2 refused (every-node O2 880,000); S3 picks at stage A, unaffected | no law at $n \le 128{,}000$ for S2 (rev 4 refused it); S3 unchanged | S3: a two-arm shortcut at every node fails `SDR` on the cell law |
| 6 | `categorical_probability_necessity` S2: the `THIRD_FAST` shortcut (disclosed in rev 4) | `thirdscan_fast.log` | all eight candidates on each law | rev 4 scored two of eight candidates on 31 laws; rev 4.1 scores all eight on all 36 (`rev41/third_full_*.log`) | none by itself; it fed row 9 |
| 7 | `censoring_necessity`: the law $\times \gamma_C$ crossing (not disclosed in rev 4) | `necessity.py:5-12` declares stage C as $\gamma_C \in \{2, 4\}$ on the cell law; `nec_censoring_5_3.log` reads "none -> stop"; `censcan.py` then scanned 36 laws $\times \gamma_C$ | S1 picks $\gamma_C = 2$ on $L_R$ at 36,000 (the same pick); S2 refused; S3 picks at stage B with $\gamma_C = 1$, unaffected | S2 picks (0.75, 0.05, 3.5) with $\gamma_C = 2$ and O4 at 128,000 | the S1 and S2 controls show the censoring factor is needed on laws with $\gamma_C = 2$, which doubles the history dependence of retention. Neither law is a study law. S3 shows it on its study laws with $\gamma_C = 1$ |
| 8 | S3 patterns: stage D, the node-set step (disclosed in rev 4) | `s3_patterns.log`: `node3_both_wrong` best 428,000 | stages A and B with the one-node break: no pair; refused | (O3, M1): `odd_nodes_both_wrong` at 56,000 ($d$ 5.56) | the sample control breaks every odd node at once. The one-node break is exact only (+0.0339 on the frame) |
| 9 | `categorical_probability_necessity` S2: the raised cap $N'_{\max}$ (Q14, rev 4.1, session decision) | rows 5 and 6 | $N_{\max} = 128{,}000$: refused | $N'_{\max}$ = 296,000 from the full scan; pick (0.25, 0.05, 5.5), every-node complement with O3, control at 296,000 ($d$ 3.00), positive at 4,000 | a two-arm shortcut at every node fails `LTMLE` on (0.25, 0.05, 5.5), a quarter of $L_R$'s confounding, at a sample size above the study cap. On the cell law (1, 0.05, 3.5) the claim stays exact-only (every-node O2 needs 880,000) |
| 10 | third arm, policy input and lagged rule witnesses: per node to every node (not disclosed as post-reading in rev 4) | `witnesses.py:8-9` asked for a $5\times10^{-3}$ shift from each one-node mutation; `review4/wit_third_3_LR.log` "pick: None" | no rung picked; the witnesses would fall back to one tenth at every node | the every-node mutation moves the estimate by 5 times the floor (third arm $5.6\times10^{-3}$ to $1.1\times10^{-2}$; policy input $6.7\times10^{-3}$ to $1.3\times10^{-2}$; lagged rule $8.7\times10^{-3}$ to $1.1\times10^{-2}$); per-node shifts are recorded and asserted at one tenth. This answers review rev 3 finding 2(c) | a wrong probability, policy input or rule input at every node at once moves the estimate materially; a one-node error is caught at one tenth of its exact record (third arm: plus the per-node curve departure of 31.6 or more) |
| 11 | both-wrong controls rescored on the sampling SD (rev 4, review rev 3 minor 1) | `bw_5_2.log`, `bw_5_3.log` | the reported curve: rev-3.1 picks C2 (m = 2) and C4 (m = 3) | C2 reads 2.94 and C4 2.21 on the sampling SD, so both fail the floor; C1 at 40,000 and C5 at 52,000 (stage B) | `double_robustness`'s control fails with a constant mechanism and the declared GLM (m = 2), and with a confounder-blind mechanism, retention 1 and an intercept outcome (m = 3) |
| 12 | the pseudo-outcome mutation moved off `OracleOffsetGLM` to the known mechanism with a ladder (rev 4, review rev 3 M3) | review rev 3 finding 3: blind, $\varepsilon = 0$ | blind | intercept rung moves every plan by $5.0\times10^{-3}$ to $5.8\times10^{-2}$; per-node runs added in rev 4.1 | the every-node mix-up, read through node K-1 with O3 (section 4.2); per-node runs record the other links |
| 13 | the Wald calibration cells move to $n \ge 2 n_\kappa$ (rev 4.3, Q-E3, C1) | `truthse.csv`; `merged-report.txt:86, 88, 124` (sampled readings) | cells at $n_\kappa$ ($C_\kappa$ 0.25): S2 stopped, "k 17 F2 R none" | `round_n(2 n_\kappa)` for 43 of 65 cells (S1 8, S2 14, S3 21); MSM cell 52,000 | the Wald IC SE where the truth pilots show it calibrated. A stricter regime, not a weaker test |
| 14 | the section 5.1 fallback scan at $C_\kappa = 0.177$ | row 13 | four quantities fit $N_{\max}$ at $n_\kappa$ but not at $2 n_\kappa$ | `high`/`low` m = 3 K = 4 to (0.75, 0.05, 3.5); `high`/`low` K = 5 to (0.25, 0, 3.5); `mix` K = 5 to (1, 0, 3.5); `mix`/`mixlast` K = 5 to (1, 0.05, 3.5) | the same Wald claim on a law with less confounding, as for the other fallback laws |
| 15 | Wald gated only where $n \ge 2 n_\kappa$ (Q-E6); rev 4.4: BCa at B = 199 gated only where Wald is not | row 13 | 120 Wald rows gated | 72 Wald rows gated (74 with the MSM coefficients); 48 report under Wald; BCa gates 40 rows | the bootstrap is validated where the Wald interval fails; a reporting row carries no verdict |
| 16 | six cross-fitted Wald rows lose their gate | row 15 | gated at $n_\kappa$ | report, with the X20 limits | cross-fitted bootstrap and Wald below $2 n_\kappa$ are experimental |
| 17 | `SparseInfluenceWarning` threshold 0.125 and the per-row column | package `inference/sparse.py` | no flag | the flag is reported per row; it is not a gate. 0.125 is $4 n_\kappa$ on the $C_\kappa$ scale | the page states how often the warning fires inside the gated regime |
| 18 | the MSM rows lose their gate | row 15 | both coefficients gated at n = 48,000 | report: n is below $2 n_\kappa$ for both | the MSM fit claims the point estimate and the duration calibration cell only |

Rows 3, 4, 7, 8 and 9 move a control to another law, K, node set or cap. Each one moves only the
control's n with it. The positive stays at its own $n'$ on the picked law (M1).

**Refused controls (stop).** A control that cannot reach 3 sampling SDs at $n \le N_{\max}$ on any
declared candidate is not declared. Declaring it would publish a control that passes, which
section 5.6 calls a design defect. Each claim keeps its exact evidence:

| refused cell | best reading | what carries the claim |
| --- | --- | --- |
| S2 `rule_necessity` at K = 4 and K = 5 | K = 5: best `reversed` 348,000 on (0.25, 0, 5.5); K = 4: best `reversed` 140,000 on (0.25, 0, 5.5); both above $N_{\max}$ | the S2 K = 3 sample control above, the S1 K = 5 sample control, and the every-node lagged-rule witness at K = 3, 4, 5 for both arm counts (section 4.2) |

Rev 4 also refused the S2 `LTMLE` third-arm control. Rev 4.1 declares it under the Q14 rule below.

**The S2 `LTMLE` third-arm control under Q14 (rev 4.1, review rev 4 major 3).** Q14 is decided:
the cap rises for this one control instead of refusing it. Raising the cap is not a one-number
edit, because the cap also decides which laws qualify and which candidate n counts. The rule:

1. **Scope.** The raised cap applies only to the stage-C law scan of the S2 `LTMLE`
   `third_arm__k5__binary_complement` control. Section 5.1 keeps $N_{\max} = 128{,}000$ for every
   law assignment and every cell n, including the `mix` mean's assignment to (1, 0.05, 3.5). Every
   other family keeps $N_{\max} = 128{,}000$ in stages A to D.
2. **The full scan.** On each of the 36 grid laws with $B \ge 0.25$, in the fallback order, the
   design test scores all eight candidates in the declared order (node K with O1 to O4, then every
   node with O1 to O4). For each (law, candidate) it computes $n_{\min}$, the smallest multiple of
   4,000 that is at least the positive's $n'$ on that law and gives $d \ge 3$, with no cap. A law
   enters only if every followed path keeps cumulative probability at least $10^{-6}$.
3. **The raised cap.** $N'_{\max}$ is the smallest $n_{\min}$ over every (law, candidate) of the
   full scan. Because $n_{\min} \ge n'$, the positive meets the tail criterion at $N'_{\max}$ on
   the law that attains it.
4. **The pick.** Stage C runs at $N'_{\max}$: the first law in the fallback order on which the
   positive's $D^*$ meets the tail criterion at $n \le N'_{\max}$ and some candidate reaches
   $d \ge 3$ at $n \le N'_{\max}$; on it, stages A and B pick (smallest n, ties in the declared
   order). The positive runs at its own $n'$ on that law, in its own stream (M1).
5. **Feasibility gate.** Step 6 measures one replicate of the control at its n. If it exceeds the
   section 5.1 memory bound (14 GB for workers times peak), the worker count drops; the row stops
   and reports to the user only if one replicate alone exceeds 14 GB. The review measured 0.93 to
   1.27 GB peak and 18 s CPU per fit at n = 296,000 (`review4/mem296_*.log`). The fit needs a
   vectorized `KnownHorizonMechanism.predict_proba`; a per-row lookup would dominate the CPU at this
   n.

**The full scan, run in this session (rev 4.1).** All eight candidates on all 36 laws: laws 1 to
5 from `rev4/thirdscan_full_first3.log`, law 0 ($L_R$) from `review4/third296_law0_LR.log`, laws 6 to
35 from `rev41/third_full_6_21.log` and `rev41/third_full_21_36.log` (review4's
`thirdscan_full.py`, unchanged, `NMAX=296000`). The smallest $n_{\min}$ values:

| law | candidate | $n_{\min}$ |
| --- | --- | ---: |
| (0.25, 0.05, 5.5) | every node, O3 | 296,000 |
| (0.25, 0.1, 5.5) | every node, O3 | 296,000 |
| (0.25, 0, 5.5) | every node, O3 | 300,000 |
| (0.75, 0, 5.5) | every node, O2 | 320,000 |
| (0.5, 0, 5.5) | every node, O3 | 324,000 |

No node-K candidate and no O1 or O4 candidate comes near: the smallest $n_{\min}$ of the six on
any law is 6,168,000 (every node, O4). So $N'_{\max}$ = 296,000. Stage C at $N'_{\max}$ walks the laws in the
fallback order; $L_R$ now qualifies for the positive (`mix` $D^*$ $n_\kappa$ 173,126) but every
candidate there needs 1,160,000 or more, and the first law with a candidate at $n \le 296{,}000$
is (0.25, 0.05, 5.5) (law 34), where only every-node O3 qualifies: $b_c = -0.00503$,
$\sigma_c = 0.912$ per unit (the reported curve reads 0.398), $d$ = 3.00 at 296,000. The positive's
$n'$ there is 4,000 ($D^*$ $n_\kappa$ 398, the intercept curve's 320; `rev41/q14pos.log`). The
review's rev-4 reading of (0.25, 0.1, 5.5) at the same n does not move the pick, because law 34 comes
first in the fallback order. Declared cells: `third_arm__k5__assigned_probability` at 4,000 and
`third_arm__k5__binary_complement` at 296,000, both on (0.25, 0.05, 5.5) with the intercept outcome
learner, each in its own stream.

**The S3 multiply robust patterns (rev 4, review rev 3 major 4).** Quantity `respond_vs_low`,
K = 5, m = 3, $L_R$, `SDR` with `n_folds=1`. The patterns are declared node by node for a pair
(R, M), with R an outcome rung and M a wrong mechanism:

| cell | nodes 1, 3, 5 | nodes 2, 4 | role |
| --- | --- | --- | --- |
| `P_odd` | true mechanism, outcome learner R | `OracleOffsetGLM`, mechanism M | positive (`SDR`) |
| `P_even` | `OracleOffsetGLM`, mechanism M | true mechanism, outcome learner R | positive (`SDR`) |
| `node3_both_wrong_control` | as `P_odd`, except node 3: mechanism M with R | as `P_odd` | control, stage A and B candidate |
| `odd_nodes_both_wrong_control` | mechanism M with R at every odd node | as `P_odd` | control, stage D candidate |
| `ltmle_P_odd_control` | as `P_odd` | as `P_odd` | control: `LTMLE` with the `P_odd` nuisances |

Each positive has one right nuisance at each node, so `SDR` equals the truth on the frame (Díaz et
al., Lemma 4); all 12 pairs read at most $2.2\times10^{-16}$. `LTMLE` is multiply robust only with
one switch point (Lemma 2), so the alternating pattern biases it. The mechanism list is M1
constant, M2 W-blind, M3 W-blind with retention 1, the S1 and S2 both-wrong mechanisms. Each
candidate's mechanism is fixed for the pattern first, so the positive and its controls share it.
The pair list is R in (O1, O2, O3, O4), outer, M in (M1, M2, M3), inner. A pair qualifies when both
controls reach $d \ge 3$ at $n \le N_{\max}$, each at its own smallest n at least $n'$. The pair
with the smallest largest n wins.

Stages A and B with `node3_both_wrong_control` found no pair: its best reading needs 428,000
(R = O3, M = M1, `s3_patterns.log`). One wrong node is a single product term, too small against a
K = 5 sampling SD of 5.5 to 7.6 per unit. **Stage D (node set, declared after stages A and B
stopped; called stage C in rev 4)** replaces it by `odd_nodes_both_wrong_control`, which breaks the pattern at every node
where `P_odd` relies on its mechanism (`s3b.log`):

| pair | positives' $n_\kappa$ | `odd_nodes_both_wrong` $b_c$, $\sigma_c$, n for $d \ge 3$ | `ltmle_P_odd` $b_c$, $\sigma_c$, n for $d \ge 3$ |
| --- | ---: | --- | --- |
| O3, M1 (**pick**) | 56,000 | +0.2203, 9.380, 20,000 | +0.0616, 5.511, 72,000 |
| next best: O3, M3 | 48,000 | +0.0543, 5.454, 92,000 | +0.0018, 6.478, 121,224,000 |

Declared cells: `P_odd` and `P_even` at 56,000 (gated bias) and at 4,000 (reporting);
`odd_nodes_both_wrong_control` at 56,000 ($d = 5.56$); `ltmle_P_odd_control` at 72,000
($d \ge 3$ from the unrounded bias; 2.999 from the rounded values shown). The page states that the necessity side is shown for breaking the pattern at every
odd node at once, not at one node. The exact witness of section 4.2 shows the one-node break on the
frame: `node3_both_wrong` moves the estimate by $+0.0339$ for the picked pair.

**Root-n ladder.** R = 1,000 per rung. Positive rungs need true coverage at least 0.9394 for a 0.99
pass at R = 1,000 (`sizing2.log`). The control rung at 4,000 passes under the shipped rule
(`tests/studies/evidence/property_verdicts.py:318-321` at `bb7a0ce` and at `origin/main`
`300df99b`):

```python
summary.loc[small, "passed"] = (
    summary.loc[small, "coverage_ci_upper"] < 1.0 - margins.alpha
) | (summary.loc[small, "coverage_ci_lower"] >= margins.coverage_floor)
```

with `alpha = 0.05` and `coverage_floor = 0.90` (`registry.py:36`, `:41`). So the control rung
passes when its coverage interval lies wholly below 0.95, or when its lower limit is at least 0.90.
It fails only when its interval reaches 0.95 and its lower limit falls below 0.90 (rev 3.1
paraphrased this as "clear of 0.95 on one side", review rev 3 minor 2).

**The 4,000 rung carries no claim at R = 1,000 (rev 4.2, review minor 1).** At R = 1,000 the 99
percent Clopper-Pearson interval is at most 0.042 wide, which is narrower than the 0.05 gap
between `coverage_floor` 0.90 and nominal 0.95. The rule above then passes the rung at every true
coverage, so it cannot fail and states nothing about the interval. The rung stays at R = 1,000
because it is the smallest size of the `root_n_rate` rows, which are the family's failure-detecting
evidence (slope within 0.125 of -0.5, excluding -0.25). Lowering R to make the rung able to fail
would weaken the slope rows and add no evidence. The page says that the rung carries no claim and
does not list it as a control; the clause-binding reason says the same. The positive rungs (12,000
and 48,000) have pilots (rev 4.2): 1,000 replicates of each rung of the ladder (4,000, 12,000 and
48,000, because the slope fits all three) in each study, the `rung` family of the pilot driver. The
driver reads each positive rung's coverage clause, and the pass probability of the two slope rows
by resampling the pilots through the shipped `rate` and its percentile interval. It diagnoses
before declaration a positive rung or a slope row whose pass probability is below 0.99.

**Type I error and power.** R = 2,000 per cell. Size: the rejection interval's upper limit must be
at most 0.10; at true size 0.05 the half-width is 0.0126, so it passes above 0.999. Power: the
exact power $\Phi(\lvert\Delta\rvert\sqrt n/\sigma_\infty - 1.96)$ of `coin_vs_coinlast` on $L_R$
must be at least 0.90 (floor 0.80). At the cell's criterion n of 4,000 it is 0.15, so n rises for
this cell only, which moves it further into the regime. On $D^*$, $\Delta = 0.0176$ and
$\sigma_{\mathrm{eff}} = 1.181$ need $n \ge (1.96 + 1.2816)^2 (1.181/0.0176)^2 = 47{,}326$, so
n = 48,000 with power 0.904 (`ec_5_2_pilot.log`). The design test recomputes with $\sigma_\infty$
and raises n again if it reads below 0.90. The sharp-null cell runs at the same n.

**Band, overfitting, learned mechanism, support loss.** R = 2,000 per cell, except the band. The
band's verdict is two-sided (`simultaneous_coverage_verdicts`, `property_verdicts.py:806-824`):
its 99 percent exact joint-coverage interval must lie inside `calibration_coverage` = (0.92,
0.98). Rev 4.1 quoted 0.9293, the one-sided `coverage_floor` threshold, which is not the band's
rule. Under the shipped rule the band passes with probability 0.99 at R = 2,000 only for a true
joint coverage in [0.947, 0.962]; at 0.945 the probability is 0.97, at 0.940 it is 0.82 and at
0.935 it is 0.49 (`D.band_pass`). A joint coverage near 0.94 is plausible: the cloud F2 pilots
read per-cell SE ratios of 0.966 to 1.02. So the band has a pilot (rev 4.2): 3,200 replicates of
each band (S1 and S2) at its declared law and n, the `band` family of `tests/long_horizon_pilots.py`.
The band R is the first rung of (2,000, 3,000, 4,000, 6,000, 8,000, 12,000, 16,000) at which the
pass probability at the measured joint coverage reaches 0.99. The true coverage that reaches 0.99
is [0.947, 0.962] at 2,000, [0.940, 0.968] at 4,000, [0.934, 0.972] at 8,000 and [0.930, 0.974]
at 16,000. If no rung reaches 0.99, the driver prints `none -> stop` and exits with status 1, and
the band is diagnosed before the declaration. The
overfitting positive's pass probability comes from a 3,200-replicate pilot of its SE ratio, as F2
reads it. The in-sample control must fall below 0.85 with probability above 0.999. Reporting cells
carry no verdict; 2,000 replicates put the coverage half-width near 0.013.

**Primary truth rows (rev 4).** A truth row passes when the 99 percent bias interval lies inside
0.25 SD and the coverage interval's lower limit is at least 0.90 (`performance.py:194`). At
R = 1,200 a row passes with probability 0.99 when its true coverage is at least 0.9365 and its true
bias at most 0.108 SD (`sizing2.log`). The design test predicts every truth row from a 400-replicate
Python pilot of its gating scenario (same law, same n). Each study's product over its truth rows
must be at least 0.95. R is the smallest value on {1,200, 2,000, 3,000} that reaches it. Otherwise
the row stops and diagnoses. Rev 3.1 also sized margins rows here; they leave with the comparator.

### 5.4 Primary scenarios

**Per-scenario n (Q10(a), adopted; kept in rev 4).** Today a study record carries one n
(`tests/canonical/regenerate.py:1087`). X39 changes the primary driver so that each scenario
carries its own n: `StudyRecord` gains a per-scenario n, the schema validation and the manifest
record it, and `draw_and_fit` receives it per scenario. The change is shared harness code, so it
lands as its own commit with its own tests (step 4a0) and is reviewed with the plan (step 5). A
record whose scenarios share one n behaves as today, so no committed study moves. Each scenario
runs at the largest $n_\kappa$ over the rows it gates, on its law, rounded up to 4,000. A scenario
whose plans include one that fails on $L_R$ splits by law (rev 3.1). The $L_R$ scenario fits the
plans whose rows meet the criterion there. Each fallback law of section 5.1 that some row of the
scenario needs gets one companion scenario. The companion fits the reference and the plans of the
rows it gates, at the n of those rows.

**The gating scenario of a row (rev 4, review rev 3 minor 6).** One estimator configuration is an
(estimator, fold count) pair. Among the scenarios of one study that fit a row with the row's
configuration on the row's law, the row is gated in the scenario with the smallest n that is at
least the row's $n_\kappa$. A tie goes to the scenario listed first in the table below. Every
other fit of that row is a reporting row. The design test prints the gating scenario of every row.
For example, the `low` mean at K = 5, m = 3 on $L_R$ is gated in `sdr_policy_k5` (44,000), not in
`sdr_categorical_k5` (116,000). A cross-fitted scenario is a different configuration. So
`categorical_k5_crossfit` and `sdr_categorical_k5_crossfit` gate their own rows as rows of the
cross-fitted estimator, with the same truth-row rule as every other scenario.

Each scenario fits with its law's mechanism, passed as probability columns, and quasibinomial GLM
outcome regressions (least squares on the transform for `SDR` before the horizon).
`g_bounds=(1e-8, 1)`. No comparator runs: each record's comparator is pending (section 1.1), so
`regenerate.main` runs no reference process (`regenerate.py:1145-1159` at `ca535ac9`). `draw_and_fit`
returns `PhaseResult(samples=None, truths=None)`, so no sample is written, archived or handed off.

| study | scenario | law, n | K, m | folds | plans (reference first) | gated rows that set n ($n_\kappa$) |
| --- | --- | --- | --- | --- | --- | --- |
| S1 | `binary_k3` | $L_R$, 4,000 | 3; 2 | 1 | `never`, `always`, `respond`, `switch` | every row (largest: `always`, 2,030) |
| S1 | `binary_k4` | $L_R$, 16,000 | 4; 2 | 1 | as above | `always` (12,053) |
| S1 | `binary_k5` | $L_R$, 76,000 | 5; 2 | 1 | `never`, `always`, `respond`, `switch`, `coin`, `coinlast` | `always` (75,504); every row is gated on $L_R$ |
| S1 | `binary_k5_msm` | $L_R$, 48,000 | 5; 2 | 1 | `dur0` to `dur5` (treat through node $j$, then stop); working model intercept + duration, identity link, unit weights; rows: the two coefficients only | intercept (47,113, `ec_msm.log`) |
| S2 | `categorical_k3` | $L_R$, 28,000 | 3; 3 | 1 | `low`, `high`, `respond`, `switch`, `mix`, `mixlast` | `high` (27,896) |
| S2 | `categorical_k4` | $L_R$, 128,000 | 4; 3 | 1 | `low`, `respond`, `switch`, `mix`, `mixlast` | `switch` (126,713), `switch_vs_low` (96,085) |
| S2 | `categorical_k4_high` | (0.75, 0.1, 3.5), 108,000 | 4; 3 | 1 | `low`, `high` | `high` (106,415) |
| S2 | `categorical_k4_static` | (1, 0, 4.5), 124,000 | 4; 3 | 1 | `low`, `high` | `high_vs_low` (121,829) |
| S2 | `categorical_k5` | $L_R$, 116,000 | 5; 3 | 1 | `low`, `respond`, `mix`, `mixlast` | `respond` (115,291), `mixlast` (85,128), `mix_vs_mixlast` (83,950); the `mix` mean reports |
| S2 | `categorical_k5_static` | (0.5, 0.05, 3.5), 124,000 | 5; 3 | 1 | `low`, `high`, `switch` | `high_vs_low` (123,271), `switch` (119,056) |
| S2 | `categorical_k5_switch` | (0.5, 0.1, 3.5), 72,000 | 5; 3 | 1 | `low`, `switch` | `switch_vs_low` (68,013) |
| S2 | `categorical_k5_high` | (0.25, 0, 3.5), 64,000 | 5; 3 | 1 | `low`, `high` | `high` (63,602) |
| S2 | `categorical_k5_mix` | (1, 0.05, 3.5), 96,000 | 5; 3 | 1 | `low`, `mix` | `mix` (92,984) |
| S2 | `categorical_k5_crossfit` | $L_R$, 116,000 | 5; 3 | 5, identical realized assignment | `low`, `respond`, `mix`, `mixlast` | as `categorical_k5`, gated as rows of the cross-fitted estimator |
| S3 | `sdr_binary_k3`, `_k4`, `_k5` | $L_R$, 4,000 / 16,000 / 76,000 | 3, 4, 5; 2 | 1 | `never`, `always`, `respond`, `switch`, `coin` | as `binary_k*` |
| S3 | `sdr_categorical_k5`, `sdr_categorical_k5_crossfit` | $L_R$, 116,000 | 5; 3 | 1 and 5 | as `categorical_k5` | as `categorical_k5`; the five-fold scenario gates its rows as rows of the training-fold recursion |
| S3 | `sdr_categorical_k5_static`, `_switch`, `_high`, `_mix` | as the S2 companions | 5; 3 | 1 | as the S2 companions | as the S2 companions |
| S3 | `sdr_policy_k5` | $L_R$, 44,000 | 5; 3 | 1 | `low`, `mix`, `taper` | `taper_vs_low` (42,420); the `mix` and `taper` means and `taper_vs_mix` report |
| S3 | `sdr_policy_k5_mix` | (1, 0.05, 3.5), 96,000 | 5; 3 | 1 | `low`, `mix`, `taper` | `mix` (92,984), `taper_vs_mix` (93,227) |
| S3 | `sdr_policy_k5_taper` | (1, 0, 3.5), 76,000 | 5; 3 | 1 | `low`, `taper` | `taper` (74,816) |

The $n_\kappa$ values come from `ec_*_pilot.log` for $L_R$ and from `_x39/rev3/perq_law.log` and
`rev3/ec_taper_*.log` for the fallback laws. Each fallback companion carries the reference so that
its contrast rows exist. A companion adds one fit set per replicate, never a plan the scenario's
gated rows do not read.

**`binary_policy_k5` (rev 4 decision).** Rev 3.1 kept a binary scenario in S2 only for the `lmtp`
policy adapter and gate G1. Without a comparator it would repeat S1's estimator and law. Its
`coin` and `coinlast` truth rows move into S1 `binary_k5`, which already runs at 76,000 on $L_R$,
and S2 loses the scenario. The two rows are rows of ordinary binary `LTMLE`, so S1 is their study.
S1's `coin` and `coinlast` property cells keep their place (section 5.2). X59 attaches the `lmtp`
policy pairing to S1 or adds a scenario there.

**Replicates.** The primary R is set by the truth-row rule of section 5.3 alone, on
{1,200, 2,000, 3,000}. Provisional R: 1,200 per scenario. Rev 3.1 also argued for 1,200 from the
reach of the per-replicate G-P and G1 gates over rare paths. That argument leaves with the gates.

**No sample hand-off.** Rev 3.1 wrote the R input per chunk, archived one summary per replicate
and kept a raw subsample (its section 5.4, M6). With no R phase none of that is needed, and none is
built. `PhaseResult(samples=None)` is the contract for a study with no reference run
(`replication.py:91-107`). The primary phase writes `results.csv`, an empty `equivalence.csv` and
the pending manifest of section 1.1. To rerun the property families against the committed Python
rows, the driver offers `--reuse-subject` for a pending record (`regenerate.py:795-803`); X39 uses it
only under the red-cell route with a fresh declaration. The design for X59 is recorded in the section "Deferred to X59".

### 5.5 The `lmtp` 9996b04 audit (deferred to X59)

The audit reading of rev 3.1 section 5.5 (verdicts 1 and 2) needed no run, and it stays true. The
pin decision, the adapters and gate G0 need R and move to X59. The section "Deferred to X59" holds
the audit table and the decision text. `docs/development/method-benchmarking.md` and
`docs/references.md` gain no `9996b04` pin in X39.

### 5.6 Declared red-cell reading, gates, bounds and budgets

**Publication policy.** Each study registers under `reporting` with its gated cells listed in its
design test as merge-blocking, as `longitudinal-sdr` does (`canonical_longitudinal_sdr.py:56-61`).
`test_long_horizon_design.py` fails if any listed gated cell is red.

**Declared red-cell reading** (in each study module's docstring before the declaration commit;
AGENT-BRIEF "Reading a red calibration row").

| red cell | reading |
| --- | --- |
| a primary truth row | blocks the merge; diagnosis. A defect is fixed and the run repeats under a fresh declaration |
| a BCa truth row (`__bca`, gated where the Wald row is not), the S2 sup-t band | blocks the merge; diagnosis, as for a truth row. A band pilot stop means diagnose the band, not switch its construction. A Wald-gated cell that fails at $2 n_\kappa$ is red; the factor is not re-tuned (rev 4.3 lock) |
| the S1 Rademacher band (`k5__simultaneous_band`) | gated; blocks the merge as a truth row does |
| the S2 Rademacher band (`k5__ic_band`) | reporting; no verdict |
| a calibration positive | finite-sample only when its 99 percent SE-ratio interval contains 1, its coverage interval contains 0.95, and the diagnosis finds no defect. Then it goes to an owner row. Any other red calibration row is a defect suspect: diagnose, fix, re-run. An unfixed defect never ends as an owner row |
| a control that passes | a design defect: its exact displacement was at least 3 sampling SDs. Diagnose the estimator and the design test first. Fix the control or the law under a fresh declaration, never by buying replications or lowering its floor |
| a `support_loss` or `learned_mechanism` cell | reporting; no verdict. The page states the measured values beside the exact-law prediction (section 5.2). The two-sided tripwire of section 5.2 makes a cell a defect suspect |
| a recorded fitting failure | accounted by RM39b2's `require_accounted` under `FAILURE_BOUND = 0.01` (`RM39b2-plan-rev3.md` section 6) and the module's declared clause tree. A cell over the bound is red and diagnosed |

No budget, margin, law, learner, fold count or seed moves after a verdict is seen, except under the
red-cell rule's diagnosed-defect route with a fresh declaration commit.

**Bounds per cell.**

| cells | `g_bounds` | check |
| --- | --- | --- |
| gated calibration, primary scenarios, bias families, root-n, power, band, overfitting, `learned_mechanism` | `(1e-8, 1)` | the design test asserts that the exact minimum cumulative follow probability over every followed support point of every plan of the cell's law is at least $10^{-6}$ (smallest: $4.1 \times 10^{-6}$, `mix` paths on $L_R$ at K = 5, m = 3; on the fallback laws $8.0 \times 10^{-6}$, `mix` on (1, 0.05, 3.5)), so the binding share is exactly zero. `learned_mechanism` records the binding share of its estimated mechanism |
| `support_loss` `__default_bounds` cells | `(0.01, 1)` (the `LTMLE` default, `utils/bounds.py:36`) | the page states the exact binding share per node beside the measured one (K = 5 on $L_R$: 1.5 % of `always` paths and 13 % of `coin` paths at m = 2; 4.3 % of `high` paths and 62 % of `mix` paths at m = 3, `ec_5_*_pilot.log`) |
| `support_loss` `__no_bounds` cells | `(1e-8, 1)` | as the gated cells |
| exact witnesses on the censoring-witness law $L_C$ | `(1e-12, 1)` | the exact frame needs it (section 4.2); no sample is drawn |
| `censoring_necessity` S1 on $L_R$ with $\gamma_C = 2$ | `(1e-8, 1)` | support minimum $1.2\times10^{-4}$ (`censcan_2.log`), so the bound binds on no path |

**Budgets (rev 4.1, Python only, by plan kind; review rev 4 minor 2).** Each cell, each necessity
positive, each necessity control and each scenario is one independent replicate stream. Its cost
is $1.5 \times R \times n \times K \times (\text{fits} \times (b + \sum_j u_j) \times f + d/5)$, in
µs: $b$ = 2.7 µs per row and node for one fit's data, mechanism columns and reference plan; $u_j$
per extra plan in the fit: static 0.6, rule 1.25, policy 8.6 (m = 3) or 2.1 (m = 2), policy-last
0.8 times policy (`review4/plancost_32000*.log`, n = 32,000, K = 5); $f$ the fold factor (five-fold
`LTMLE` 5.0/3.4, five-fold `SDR` 5.9/3.3, trees 6.0/3.4, from `rev4/timing4.log`); $d$ = 2 µs per
row of a K = 5 draw. A learned mechanism costs 1.5 times. The factor 1.5 is a declared allowance
for rows, influence curves, checkpoints and fixed per-fit cost; it is not measured. Rev 4 used one
average rate per row, node and plan, which the review found low by about a third, because the
probe's policy density rolls per row. Step 2 vectorizes it (section 3.3), so these rates are an
upper bound for the policy plans. Script: `_x39/rev41/budget41.py` (log `budget41.log`). Step 6
replaces every rate with the cloud smoke's measured time per replicate.

| phase | S1 | S2 | S3 | total, CPU-h |
| --- | ---: | ---: | ---: | ---: |
| F2 calibration pilots, 3,200 replicates per arm | 6.8 | 47.3 | 56.6 | 110.6 |
| bias pilots (1,000 per gated positive; rev 4 also piloted the controls) | 1.4 | 9.3 | 8.1 | 18.8 |
| truth-row pilots (400 per scenario), overfitting pilot (3,200), Monte Carlo check (11 controls x 400) | 1.1 | 14.8 | 14.6 | 30.5 |
| property: calibration at provisional R = 6,000 | 12.8 | 88.6 | 106.0 | 207.5 |
| property: necessity families, positives and controls in separate streams (M1), without Q14 | 4.8 | 37.5 | 30.0 | 72.3 |
| property: the S2 third-arm cell under Q14 (control at 296,000, positive at 4,000) | | 14.6 | | 14.6 |
| property: every other family | 10.5 | 15.4 | 11.0 | 36.9 |
| primary Python phase, R = 1,200 | 2.7 | 27.4 | 32.6 | 62.7 |
| **cloud total** | | | | **about 554** |

The Q14 cell costs about 17.5 CPU-h with its Monte Carlo (2.9) and its positive's pilot; the review
estimated 46 with the positive in the control's stream at 296,000 and a control pilot. Ranges. With
primary R = 3,000 the primary phase is 157 CPU-h and the total about 648. If every study's
calibration R reaches the 16,000 ceiling, calibration adds about 346 CPU-h. Rev 4 budgeted about 424
CPU-h with one average rate; the review's plan-kind re-cost of the same cells read about 570 plus 46
for Q14 (`review4/budget_review.log`). Rev 4.1 is lower than the review's figure because the
controls are no longer piloted and the necessity positives run at their own, mostly smaller, n.

**Where the phases run, and how they resume.** Every phase runs in the cloud on four cores. A
background command there stops at two hours.

| phase | CPU-h | wall time on 4 cores | resumes | resume mechanism |
| --- | ---: | ---: | ---: | --- |
| design-test pilots and Monte Carlo (step 3) | about 160 | about 40 h | about 20 | RM39b1's merged `replication.fit_replicates` with an explicit checkpoint root, in `tests/long_horizon_pilots.py` (section 3.3); no RM39b2 |
| property phase (step 8) | about 331 | about 83 h | about 41 | RM39b2's per-replicate checkpoints and its ambient checkpoint root (`RM39b2-plan.md:403-404`) |
| primary Python phase (step 9) | about 63 (157 at R = 3,000) | about 16 h (39 h) | about 8 (20) | RM39b1, merged: `fit_primary` under `regenerate`'s checkpoints (below) |

The step-3 pilot driver passes an explicit checkpoint root, so it needs no driver context and no
property-loop code. Its replicate loop is the merged `fit_replicates`: with a root set, every fit
runs in a worker process, writes `<root>/<implementation>/<label>/<ident>.pkl.gz` when it finishes
(`replication.py:348-363`), and a re-run returns the stored outcome (`_load`, `:298-305`). The
first 20 replicates of each cell run first, and a cell whose 20 all fail stops the run
(`SYSTEMATIC_PREFIX`, `:56`; `SystematicFailure`, `:487-497`). A pilot cell's recorded fitting failures count against
the same bound as the property phase, $10^{-2}$; a pilot cell above it stops the row for diagnosis.

The primary phase runs with `--skip-properties` on the declared, pushed head, after the property
artifacts exist (step 9). Each study's `draw_and_fit` runs its loop through
`replication.fit_primary` (`replication.py:514-548`), which `regenerate` places under
`replication.checkpoints(scratch / CHECKPOINTS)` (`regenerate.py:1181` at `ca535ac9`). Step 4a0 adds the
per-scenario n map to `run_key` (`regenerate.py:355-363` holds `"n": record.n` today), so a scratch
written under another scenario n is refused (`_claim_scratch`, `:839-861` at `ca535ac9`) and never reused (review
rev 4 minor 5). Each resume repeats the same command; the run key fixes the seeds, so a resumed run
writes the same bytes as an uninterrupted one. The step-6 smoke checks this on one scenario: it
stops a run after half its replicates, resumes it, and compares `results.csv` byte for byte with an
uninterrupted run. It runs the same check on one pilot cell of `tests/long_horizon_pilots.py`. Under
the best-option rule none of these numbers lowers a replicate count, a sample size or a law.

## 6. Docs

Every reader-facing edit follows the STE rules of `CLAUDE.md` and the documentation procedure of
`docs/development/contributing.md`. After the edits: `python -m tests.prose`, judge every finding,
`python -m tests.prose --update`, record `accepted: <reason>` rows in `tests/prose-report.md`, and
`nox -s docs`.

**Evidence label (rev 4; rev 4.1 uses the #302 label).** Every X39 page labels its evidence with
`PENDING_LABEL`, "Python property evidence, with comparator runs pending"
(`tests/studies/evidence/document.py:590` at `ca535ac9`): exact-law witnesses, registered property
cells and primary truth rows. No claim is labelled comparator-backed. The grid's
canonical-implementation cell names the pending comparator (`ltmle` for S1, `lmtp` for S2 and S3)
and carries the label; the paired cell reads 0/0 with the label; the study section carries the
label (`method-benchmarking.md:309-330`; asserted by `test_method_evidence.py:2004-2013` and
`:2279-2288`). Each page states that no comparator ran, links X59, and has this table, which
says what replaces each comparator reading (review rev 3, "Changes needed for Python-only
acceptance"):

| claim the comparator would read | what X39 has instead | what stays open until X59 |
| --- | --- | --- |
| per-replicate agreement of `LTMLE` with R `ltmle` 1.3-0 (G-P) | the exact witnesses of section 4.2: the curve equals `eif()` and the estimate equals `truth()` for every plan at K = 3, 4, 5, against an oracle that imports nothing from `cleverly` | sample-only paths, such as a Q clip at `1e-4` or a weight near the bound, have truth rows but no independent per-replicate check |
| equality of all-policy plans with R `lmtp` (G1) | the saturated-learner witness covers every plan at every K exactly | the same |
| stratified against pooled, MSM projection and per-fold `9996b04` pairings (margins rows) | nothing; each was a label, not a gate | the margins readings |
| a nonzero targeting move | `targeting_necessity`: a move of at least 3 sampling SDs in every cell, with a weak outcome learner: the node-K update of the intercept learner (O3) in 11 cells and the L-blind GLM (O4) in `respond`, K = 3, m = 3 (section 5.3). With the declared GLM the move is 0.02 to 1.79 sampling SDs. The update at nodes 1 to K-1 is shown by the exact per-node $\varepsilon_t$ witness (section 4.2), except the reference plan's node 1, which asserts at one tenth of its record | a material targeting move of the declared GLM, and a sample check of the update before node K |

**Claims each page narrows (rev 4.1, review rev 4 major 2).** Each moved control of the section
5.3 table "Design steps taken after an exact-law reading" supports a narrower claim than its
family name. The page states the narrower claim and its reason, in these words or closer ones:

| page | family | the page states |
| --- | --- | --- |
| S1, S2 | `targeting_necessity` | the material move is the node-K update of a weak outcome learner (O3; O4 in one S2 cell); with the declared GLM it is 0.02 to 1.79 sampling SDs; the earlier nodes' update is exact-frame evidence only |
| S1, S2 | `censoring_necessity` | the control runs on a law with $\gamma_C = 2$ (S1 $L_R$, S2 (0.75, 0.05, 3.5)), which is not a study law; S2 uses the L-blind GLM (O4) |
| S1 | `rule_necessity` | the control runs on (0.5, 0, 3.5), half the confounding of $L_R$ |
| S2 | `rule_necessity` | the sample control covers three-level rule reading over 3 decisions (K = 3, on (0.75, 0.1, 3.5)); K = 4 and K = 5 need 140,000 and 348,000 rows and are refused; the K = 5 claim rests on the S1 binary control and the exact lagged-rule witness |
| S2 | `categorical_probability_necessity` | the control runs on (0.25, 0.05, 5.5), a quarter of $L_R$'s confounding, with the intercept outcome learner, at n = 296,000, above the 128,000 cap of every other cell (Q14); on the cell law the claim is exact-frame evidence only |
| S3 | `sequential_double_robustness` | the sample control breaks every odd node at once (`odd_nodes_both_wrong_control`); the one-node break is exact-frame evidence only (+0.0339) |
| S1, S2, S3 | every necessity family | the positive runs at its own least favourable n, apart from the control (section 5.3) |

| page | change |
| --- | --- |
| new `docs/technical-reference/method-evidence/long-horizon-longitudinal-tmle.md` | the S1 page: what was tested, accuracy, properties, measured values, limits, the section 2.5 table, the section 5.1 criterion, the fallback rule and the law of each cell with its arm-probability range and exact diagnostics, the property-evidence label and the table above |
| new `.../long-horizon-categorical-longitudinal-tmle.md` | the same for S2, with the per-cell law (which three-level cells rest on a fallback law; only the K = 5 `high` mean and the band rest on (0.25, 0, 3.5)), the `support_loss` reading with its two-sided tripwire, the S2 rule cells that section 5.3 refuses (K = 4 and 5) with their reason, and the narrowed claims of the table above |
| new `.../long-horizon-sequentially-doubly-robust-estimation.md` | the same for S3, including the node-by-node multiply robust patterns of section 5.3, the `OracleOffsetGLM` arms (a fitted regression with an oracle offset, one plan per call), and the declared controls |
| `.../method-evidence/index.md`, `.../validation-grid.md` | three entries; grid counts derive from committed results. Each grid row names the pending comparator with the pending label, and its paired cell reads 0/0 (rev 4.1, #302) |
| `.../method-evidence/red-cells.md` | only if a declared route produces an owner row |
| `docs/technical-reference/longitudinal-tmle.md` | evidence table (1296-1312): three rows and the new count (1310). A "Several decisions" subsection under "Validation issues special to this method" (1245): the weighted exact realization, the tail criterion and why it fixes n, the default bound at K = 5 with three levels, the consistency-versus-interval table, and the property-evidence label. The SDR contract (979-991): one row to the K-node evidence. Known stochastic policies (212-348): the K-node link |
| `docs/technical-reference/evidence.md` | the longitudinal table (362-383): a K-node row naming the oracle, the section 4 witnesses and the three studies, labelled property evidence; the end-of-study row at 378 and the SDR row at 380 point to the K-node evidence |
| `.../sequentially-doubly-robust-estimation.md`, `.../ordinary-categorical-longitudinal-tmle.md`, `.../cross-fitted-categorical-longitudinal-tmle.md`, `.../stochastic-categorical-longitudinal-tmle.md`, `.../ordinary-end-of-study-longitudinal-tmle.md` | each Limits row that says "two nodes" links the K-node page |
| `tests/e2e/test_ltmle.py:236` | the docstring sentence "every oracle law in this repository has two nodes" becomes false; rewrite it to name the K-node oracle |
| `docs/technical-reference/index.md` | the longitudinal row gains the three studies, as property evidence |
| `docs/development/method-benchmarking.md` | the per-scenario n of the primary driver, in the section on study records. No `9996b04` pin and no `lmtp` row change |
| `docs/references.md` | the v4 locators of section 2 and their numbering caveat (Q1). No `9996b04` lines |
| `docs/user-guide/longitudinal.md` | near line 52 and line 286: the evidence covers 3 to 5 decisions with censoring, as property evidence; below the regime the evidence pages name, weak support at later nodes gives standard errors that the measured SE ratio shows as short, and the page quotes the measured coverage beside it (section 5.2; the exact law predicts near-nominal coverage there); the default `g_bounds` binds at K = 5 with three levels; read `diagnostics.support()` |
| `docs/roadmap.md` | delete X39 and its milestone row; rewrite the "first beta is ready" bullet to link the three pages; fix every `x39-longitudinal-evidence` and `X39` reference; add the X59 row and section below. X39's acceptance line ("a registered study for each estimator, with the controls above and a pre-queue design review") needs no change before deletion |

**The X59 roadmap text (rev 4).** The milestone table gains this row, beside the other "after
beta" rows:

```
| after beta | Long-horizon comparator parity for `LTMLE` and `SDR` | no new theory; comparator setup | the X39 studies | [X59](#x59-long-horizon-comparator-parity-for-ltmle-and-sdr) |
```

The details section gains this text, after X58:

```
### X59. Long-horizon comparator parity for `LTMLE` and `SDR`

The X39 studies over three to five decisions carry property evidence only. No comparator ran. This
row adds the comparator readings that X39 deferred.

Use R `ltmle` 1.3-0 for the ordinary regimen and MSM scenarios of `long-horizon-ltmle`. Use R
`lmtp` for `long-horizon-categorical-ltmle` and `long-horizon-sdr`. The shipped cross-fit studies
pin `lmtp` at `f04a2b4`, which fits the fluctuation on training rows. Upstream `9996b04` fits it on
validation rows. Neither runs the pooled update, so label the cross-fitted `LTMLE` comparison as a
different estimator of a shared target. Complete the `9996b04` audit and choose the pin.

The X39 plan records the design: a K-node `ltmle` runner, two `9996b04` adapters and an image, the
gates G0, G-P and G1, a chunked sample hand-off, and an R budget. It also records three open
points: the source of the parity tolerance, the memory gate, and the order of the two phases.

Acceptance: each X39 study record moves its `pending_reference` to `reference` and clears
`pending_reason`, the stub runners give way to the real runners, and each study is regenerated
with its reference. The parity gates and the margins rows are declared before the run, after a
pre-queue design review.
```

## 7. Order of work and dependencies

| step | work | where | depends on |
| --- | --- | --- | --- |
| 1 | oracle module (with $\gamma_C$), estimator-side plans, the bridge witness | cloud | nothing |
| 2 | section 4 witnesses and mutations, every one with `n_folds=1`, including `KnownHorizonMechanism`, `HorizonComplementMechanism` and `NodePattern` with their unit tests and the learner-plus-columns probe of section 3.3; the K = 5 refusal tests | cloud | 1 |
| 3 | design test: the section 5.1 law assignment on $\max(\kappa_{D^*}, \kappa_{D_\infty})$, every cell and scenario n, every gating scenario, the section 5.3 candidate rules with the exact sampling SD (`tests/long_horizon_sampling_sd.py`), the positive's and the control's n for every necessity family, the full eight-candidate third-arm scan and $N'_{\max}$ (Q14), the witness readings of section 4.2, then, through `tests/long_horizon_pilots.py`, the Monte Carlo check, the F2, bias, truth-row and overfitting pilots and the sizing floors. A pilot above n = 8,000 runs only when no study runs on the same machine, after a one-fit memory check | cloud, background, checkpointed through RM39b1's merged `replication.fit_replicates` with an explicit checkpoint root (section 5.6) | 2 (the curve-equals-`eif()` witness passes before any pilot is read). Not RM39b2 |
| 4a0 | per-scenario n in the primary driver (`StudyRecord`, schema validation, manifest, `draw_and_fit`); tests that a single-n record behaves as today | cloud | nothing; reviewed in step 5 |
| 4a | study modules (primary) with the comparator-pending fields of section 1.1, the stub runners and declared `Reference` of section 3.4, registration | cloud | 3, 4a0, #302 (merged, `ca535ac9`) |
| 4b | property modules on RM39b2's `fit_properties`, with the rev-3 clause trees | cloud | 3 and **the RM39b2 merge** (the first step that needs it) |
| 5 | Opus high pre-queue design review, including the 4a0 harness change | plans repo | 4a0, 4a, 4b |
| 6 | cloud Python smoke: eight replicates of every primary scenario and one replicate of every property cell; CPU time per replicate, the peak memory per replicate (which sets the worker count of section 5.1), and determinism (the same seed gives the same bytes twice) | cloud | 4a, 4b, 5 |
| 7 | declaration commit: laws per quantity, n per cell and scenario, gating scenarios, R, control picks with their sampling SDs, seeds, red-cell route, bounds, budget | branch | 6, RM39b2 merged, `origin/main` merged |
| 8 | property phases | cloud, RM39b2 checkpoints | 7, X32a merged |
| 9 | primary Python phase with `--skip-properties` | cloud, RM39b1 checkpoints (section 5.6) | 8 |
| 10 | post-run review, docs, prose ledger, `nox -s docs`, PR | cloud | 9 |

**Dependencies on other rows, in step order** (TRACKER.md at plans `bf5be99`; RM39b1 and RM39b2
state from cleverly-tmle `origin/main` `65464964`; rev 4.1, review rev 4 major 4):

| step | needs | state | if it is not there |
| --- | --- | --- | --- |
| 1, 2 | nothing from another row | | |
| 3 | RM39b1 `replication.fit_replicates` and its checkpoint root | merged (#285, `240274c1`); `replication.py:178-187`, `:427-511` at `65464964` | not applicable |
| 4a0, 4a | RM39b1 `fit_primary` and the RM39a1 resume key | merged | not applicable |
| 4b | RM39b2 `fit_properties`, `run_cells`, the property checkpoints, the clause trees, `FAILURE_BOUND` | not merged: no `fit_properties` on `origin/main`; implementing on `claude/rm39b-2cuzj7` (head `8ed5e1f2`), no open pull request | steps 4b to 8 wait; steps 1 to 4a run |
| 5, 6 | 4b, so RM39b2 | as above | wait |
| 7 | RM39b2 merged, `origin/main` merged, the X32a smoke rule | as above; X32a implementing | wait |
| 8 | 7, X32a merged | X32a implementing | wait |
| 9 | 8; RM39b1 checkpoints | merged | not applicable |

The table below gives each row's effect.

| row | state | effect on X39 | X39 waits? |
| --- | --- | --- | --- |
| RM39b1 (primary-phase checkpoints) | merged (#285, `240274c1`) | per-replicate checkpoints of the primary Python phase under `<scratch>/checkpoints` (`tests/canonical/regenerate.py:106-107`, `:858-861`, `:1106`; `tests/studies/evidence/replication.py:178-192`). A re-run with the same run key fits only the unfinished replicates; `--fresh` deletes them | no |
| RM39b2 (property-loop resilience) | IN PROGRESS (row 0; rev 2 merged #49, rev 3 delta `RM39b2-plan-rev3.md`; implementing on `claude/rm39b-2cuzj7`) | brings `fit_properties`, failure accounting, the property checkpoints (`RM39b2-plan.md:403-404`), the per-family clause trees and `FAILURE_BOUND = 0.01` (rev 3 sections 5 and 6) | **yes, hard**: step 4b, and so steps 5 to 8. The property phase (section 5.6) does not start without resumable checkpoints. Step 3 does not wait: its pilots run on the merged `fit_replicates` (rev 4.1) |
| X32a | implementing, fourth declaration (row 12b) | changes `sequential.py`; promises end-of-study fits bit-identical (`X32-plan.md:131`) | steps 1 to 7 do not wait; 8 and 9 do. If X32a merges after step 6, re-run the eight-replicate Python smoke at the merged head and compare its estimates, standard errors and curves byte for byte with the step-6 bytes |
| X22, X33 | X22 waits for X32; X33 not merged | defaults bit-identical (`roadmap.md:217`) | no; the X39 smoke artifacts become their determinism witness |
| X19 | implementing | shared engine through `ipsi.py` | no; merge `origin/main` before step 7 |
| X38, X46 | not started | X46 reuses the X39 laws and the covariance controls | no |
| X4 (SDR) | merged | the SDR engine | no |
| X59 (comparator parity) | reserved (TRACKER log 2026-10-14) | carries the deferred R design | no; X59 waits for X39 |

## 8. Open questions

| # | question | answer |
| --- | --- | --- |
| Q1 | Are the theory locators settled? | Yes, except one caveat. Section 2 cites the first-hand checks of `X39-sources.md`. Díaz et al. is cited at arXiv v4 numbering, because the JASA text is paywalled; the supplement's matching Lemma 1, Lemma 3 and Theorem 3 headings suggest the journal numbering is unchanged, and the pages say so. Published page numbers (849, 853, 854) come from `docs/references.md`. Rotnitzky et al. and Luedtke et al. have no published version, so the pages cite the arXiv versions named |
| Q2 | Pin the development commit `9996b04`? | Moved to X59 (section "Deferred to X59"). The rev-3.1 answer (yes, behind G0, with a declared fallback to `f04a2b4`) is recorded there |
| Q3 | Re-point the shipped two-node cross-fitted studies to `9996b04`? | No. No result-determining change touches them, and their pages label the training-fold construction. X59 may revisit it |
| Q4 | Survival or competing-risk curves over 3 to 5 nodes? | No. The row names end-of-study studies (`roadmap.md:654`); X14 and X32 own curves |
| Q5 | Gate static plans at K = 5 on the realistic law? | Binary: yes. With $N_{\max} = 128{,}000$ the `always` mean (75,504) and `always_vs_never` (34,500) are gated on $L_R$. Three levels: no; `high` needs 4.2 million rows on $L_R$. The K = 5 `high` mean is gated on (0.25, 0, 3.5), `high_vs_low` on (0.5, 0.05, 3.5), and the K = 4 ones on (0.75, 0.1, 3.5) and (1, 0, 4.5), each the most depleted grid law that admits it (section 5.1). The static top plan on $L_R$ is a `support_loss` reporting cell with an exact-law prediction and a two-sided tripwire |
| Q6 | Three studies? | Yes, kept in rev 4; rev 4.1 registers each with the #302 pending state (`pending_reference` `ltmle`, `lmtp`, `lmtp`; `pending_reason` X59). The split lets X59 attach one reference per record (`method-benchmarking.md:205-208`) without a new registration |
| Q7 | Which contrast carries the covariance control? | `policy_vs_policylast`, "stop the policy at the last decision". Rev 1's `switch_vs_always` carries no covariance: exact corr at most 0.011 at every K and arm count |
| Q8 | How many independent pilot arms? | One stream of 3,200 replicates per gated arm, read through the study-level random-effects posterior (section 5.3) |
| Q9 | May X39 declare before X32a merges? | Only with the byte-identity smoke at the merged head |
| Q10 | Per-scenario n? | **Decided by the user: (a).** Each scenario runs at its own criterion n (section 5.4); the harness change is step 4a0 |
| Q11 | Where do the phases run? | **Decided by the user: the cloud** for the property phase, with RM39b2's per-replicate checkpoints (a hard dependency). Rev 4 also runs the primary Python phase in the cloud, resumed through the merged RM39b1 checkpoints (section 5.6). Budget and resume count in section 5.6 |
| Q12 | Raise $N_{\max}$ to 128,000? | **Decided by the user (rev 3.1): yes.** Every quantity that $L_R$ admits at $n \le 128{,}000$ runs on $L_R$; the others run on their own fallback laws (section 5.1). Feasibility is in the section 5.1 table: Python fits at 128,000 in about 1.3 GB per fit set; the R peak is unmeasured here, and G0 sets the worker count or stops a scenario whose one replicate exceeds 15 GB, without lowering n |
| Q13 | The rev-2 "corr at least 0.5" requirement of the covariance witness | **Decided by the user (rev 3.1): inflation at least 1.3** is the declared criterion, fixed before any run. Corr was a rev-2 design proxy; inflation is the SE ratio the `inflated_se_control` reads (section 4.2). On $L_R$: inflation 1.361 to 1.400, corr 0.480 to 0.537 |
| Q14 | The S2 `LTMLE` third-arm control has no candidate at $n \le 128{,}000$ on any grid law. Refuse it, or raise $N_{\max}$ for this one cell? | **Decided (session, 2026-10-14): raise the cap for this one control.** Rule in section 5.3: $N'_{\max}$ is the smallest $n_{\min}$ of a full eight-candidate scan over the 36 laws, used only in this control's stage-C scan; section 5.1 and every other cell keep 128,000. The full scan (`rev41/third_full_*.log`) gives $N'_{\max}$ = 296,000 and the pick (0.25, 0.05, 5.5), every-node complement, O3, $d$ 3.00; positive at 4,000. Cost about 17.5 CPU-h; one replicate 0.93 to 1.27 GB (`review4/mem296_*.log`). The design test reruns the full scan |
| Q15 | The S2 rule control reaches 3 SD only at K = 3 (112,000 on (0.75, 0.1, 3.5)), through a K step declared after the K = 5 scan stopped. Accept the K = 3 cell? | **Accepted by the review (rev 4) on the narrowed wording.** The K step is stage D (section 5.3). The S2 page says the sample control covers three-level rule reading over 3 decisions, gives the best K = 4 and K = 5 readings (140,000 and 348,000), and rests the K = 5 claim on the S1 sample control and the exact lagged-rule witness (section 6). The positive runs at 4,000, the control at 112,000 |
| Q16 | `targeting_necessity` picks the intercept rung in 11 of 12 cells, so its move is the node-K update. Is that enough for "exercise a nonzero targeting update"? | Yes for "nonzero", with the claim narrowed (rev 4.1, review rev 4 major 2): the sample cells show a material node-K update with a weak outcome learner (O3; O4 in one cell); the declared GLM's move is 0.02 to 1.79 sampling SDs; the update at nodes 1 to K-1 is exact-frame evidence (section 4.2), with the reference node 1 at D3 or one tenth of its record. Section 6 carries this wording. "Material targeting move of the declared GLM" stays open (section 6 table) |

## 9. Commands behind the rev-2 to rev-4 numbers

Rev 2: all run from `/home/claude/cleverly-beta-plans/_x39` with
`P=/home/claude/cleverly-tmle/.venv/bin/python`, exit status 0, outputs redirected to the named log.

| command | log | gives |
| --- | --- | --- |
| `$P exactcrit.py K m s c0 B` for K in {3, 4, 5}, m in {2, 3}, on $L_R$ (0.1, 3.5, 1.0) and the rev-2 milder laws | `ec_{K}_{m}_pilot.log` ($L_R$), `ec_{K}_{m}_decl.log` (milder) | $\sigma$, $\kappa$, $n_\kappa$, minimum cumulative probability, binding share, effective fraction, pair correlation and inflation. Check: `high` at K = 5, m = 2 gives $\psi = 0.8242$, $\sigma = 3.552$, $\kappa = 4{,}720.0$, matching `truth_5_2.json` and the reviewer's `tail3.log` |
| MSM coefficients (`exactcrit.msm`) | `ec_msm.log` | $n_\kappa$ of the projection at K = 3, 4, 5 on both binary laws |
| `$P lawscan.py lawscan.jsonl` and `$P lawscan.py lawscan_lowB.jsonl 0,0.25` | `lawscan.log`, `lawscan_lowB.log` | the grid, 45 laws times 6 (K, m) |
| `$P oraclecurve.py K m s c0 B plan n,... reps` | `oc_test.log`, `oc_L2.log`, `oc_L3.log`, `oc_R3.log` | the oracle-curve table of section 5.1 |
| `$P emptycells.py m s c0 B plan n,...` | `emptycells.log` | rev-1 finding 13 |
| `$P sizing2.py`; `$P sizing3.py` | `sizing2.log`, `sizing3.log` | the bias, root-n, band and truth-row pass-probability tables |
| `OMP_NUM_THREADS=1 $P timing.py`; `$P mem.py` | `timing.log`, `mem.log` | fit-set seconds and memory at n = 8,000 |

Rev 3: run from `_x39/rev3/` with the same interpreter, `OMP_NUM_THREADS=1`, exit status 0 (each
log ends with `exit 0` where the command wrote one).

| command | log | gives |
| --- | --- | --- |
| `$P ../exactcrit.py 5 2 0.1 3.5 1.0 low dur1 dur2 dur3 dur4 dur5` | `ec_5_2_R_dur.log` | duration-plan $n_\kappa$ on $L_R$ (`dur1` 154,599), minor 1 |
| `$P ctl.py 5 m 0.1 3.5 1.0 n`; `ctl2.py`, `ctl3.py`, `ctl4.py`, `ctl5.py`, `ctl6.py` with the same law, m = 2 at 60,000 and m = 3 at 48,000; `ctl5.py 5 3 0.0 3.5 0.25 24000 ...` | `ctl_5_*_R.log`, `ctl2_5_*_R.log`, `ctl3_5_*_R.log`, `ctl4*_5_3_R.log`, `ctl5*_5_*.log`, `ctl6*_5_3_R.log` | the both-wrong candidate displacements of section 5.3 |
| `$P mut.py 5 3 0.1 c0 1.0 intercept` for $c_0$ in {3.5, 1.5}; `$P mut.py 5 2 0.1 0.5 1.0 intercept`; `GLO=1e-12 $P mutg.py K m 0.1 3.5 1.0 4 {GLM,intercept}` | `mut_*.log`, `mutg_*.log` | the $c_t \equiv 1$ shifts of section 4.2 |
| `$P sizing4.py 200 3200`; `$P sizing4.py 200 1600`; `$P sizing4.py 20` | `sizing4_3200.log`, `sizing4_1600.log`, `sizing4_smoke.log` | F1, F2 and their operating characteristics |
| `$P store.py 64000`; `$P store2.py 64000` | `store.log`, `store2.log` | per-replicate R input size |
| `$P perplan.py 5 3` | `perplan.log` | one-plan calls equal the joint call |

Rev 3.1: from `_x39/rev3/`, the same interpreter and settings.

| command | log | gives |
| --- | --- | --- |
| an inline scan of `../lawscan.jsonl` and `../lawscan_lowB.jsonl`: per (K, m) and quantity, the $L_R$ failures at 128,000, then the grid laws ordered by node-K effective fraction of the static top plan, first admitting law | `perq_law.log`, `k53_order.txt` | the fallback-law table of section 5.1 |
| `$P ../exactcrit.py 5 3 s c0 B low mix taper` on the first laws of `k53_order.txt` | `ec_taper_{s}_{c0}_{B}.log` | the `taper` and `taper_vs_mix` fallback laws (not in the lawscan plan set) |

Rev 4: from `_x39/rev4/`, the same interpreter, `OMP_NUM_THREADS=1`, at most two processes, every
log ends with `exit 0`. `engine.py` and `engine2.py` reproduce `cleverly`'s `LTMLE` and `SDR` on the
weighted exact frame (`validate.py`, `validate2.py`: agreement to about $10^{-13}$, with known,
wrong and policy mechanisms, and `OracleOffsetGLM` exact) and add the stacked-equation sampling SD.

| command | log | gives |
| --- | --- | --- |
| `$P validate.py`; `$P validate2.py 3 3` | `val_*.log`, `val2_3_3.log` | the engine against `cleverly` |
| `$P mc.py` | `mc_*.log` | the Monte Carlo check of the exact sampling SD (section 5.3) |
| `$P targeting.py K m s c0 B celln plan` for the 12 cells of section 5.3 | `tg_{K}_{m}_{plan}.log` | the `targeting_necessity` picks |
| `$P bothwrong.py 5 2 0.1 3.5 1.0 40000`; `$P bothwrong.py 5 3 0.1 3.5 1.0 48000` | `bw_5_2.log`, `bw_5_3.log` | the both-wrong picks on the sampling SD |
| `$P necessity.py {policy,rule,censoring,third} 5 m s c0 B celln` | `nec_*.log` | stages A and B of the other families |
| `$P rulescan.py m [K]`; `$P censcan.py m [ltmle\|sdr]` (resumed with `CENS_START=8` after a session limit stopped it); `$P thirdscan.py`, then `THIRD_FAST=1 THIRD_START=4 $P thirdscan.py` | `rulescan_*.log`, `censcan_*.log`, `thirdscan_full_first3.log`, `thirdscan_fast.log` | the stage-C law steps (and the rule K step) |
| `$P s3.py patterns 48000`; `$P s3b.py`; `$P s3.py necessity {policy,third} 5 m s c0 B celln` | `s3_patterns.log`, `s3b.log`, `s3_*.log` | the S3 pattern picks and the S3 necessity picks |
| `$P wit_eps2.py K m s c0 B` on $L_R$ and every fallback law | `wit2_*.log` | the per-node targeting witness |
| `$P witnesses.py {third,pseudo} K m s c0 B gamma`; `$P polwit.py` | `wit_third_*.log`, `wit_pseudo_*.log`, `polwit.log` | the third-arm, pseudo-outcome, policy-input and lagged-rule witnesses |
| `$P timing4.py`; `$P budget.py ...` | `timing4.log`, `budget.log` | the CPU cost per unit and the rev-4 cloud budget (replaced in rev 4.1) |

Rev 4.1: from `_x39/rev41/`, the same interpreter, `OMP_NUM_THREADS=1`, at most two processes,
every log ends with `exit 0`. The review's scripts and logs in `_x39/review4/` are cited as the
review ran them.

| command | log | gives |
| --- | --- | --- |
| `./runQ14.sh 6 21` and `./runQ14.sh 21 36` (each runs `NMAX=296000 THIRD_START=a THIRD_STOP=b $P ../review4/thirdscan_full.py`, unchanged) | `third_full_6_21.log`, `third_full_21_36.log`, `runQ14_status.log` | all eight third-arm candidates on laws 6 to 35; with `rev4/thirdscan_full_first3.log` (laws 1 to 5, all eight) and `review4/third296_law0_LR.log` (law 0), the full 36-law scan of Q14 |
| `$P q14pos.py B s c0 learner nodes n` on the Q14 pick | `q14pos.log` | the positive's $n'$ and the control's $d$ on the picked law (M1, Q14) |
| `$P budget41.py Q14_POS_N Q14_CTL_N` | `budget41.log` | the section 5.6 budget by plan kind |

## Deferred to X59: the comparator design

The user deferred the R comparator phases on 2026-10-14. X39 builds none of the items below. The
full rev-3.1 text stays byte for byte in `_x39/X39-plan-rev3.1.md` (sha256 `bbbf69cc...`), and the
locators below point into that file. Where rev 4 changed a shared decision (the scenario list,
`binary_policy_k5`, no sample hand-off), X59 re-derives the comparator part from rev 4.

**Where X59 starts (rev 4.1).** The three records carry the #302 comparator-pending state
(section 1.1): `pending_reference` `ltmle` (S1) and `lmtp` (S2, S3), `pending_reason` naming X59,
and a declared `Reference` per study whose runner is a stub that stops. X59 writes the real
runners and adapters in place of the stubs (the paths of section 3.4), builds or pins the images,
moves each name to `reference`, clears `pending_reason`, and regenerates each study with its
reference (`method-benchmarking.md:309-330` at `ca535ac9`, row "add the comparator"). The
manifests' `declared_sources_sha256` record the stubs; that is expected, because no test gates
those digests. The rev-3.1 sample hand-off (row "sample hand-off" below) must be rebuilt then,
because a pending run writes no samples. The S2 `lmtp` image in the declared `Reference` is the
shipped `cleverly-lmtp-crossfit:1.5.4` (`f04a2b4`); the `9996b04` pin stays X59's decision.

| item | rev-3.1 design, in one line | rev-3.1 location |
| --- | --- | --- |
| R `ltmle` 1.3-0 runner (S1) | a K-node `long_horizon_ltmle_runner.R` and `ltmle_horizon_adapter.R` in the shipped `cleverly-ltmle-reference:1.3-0` image: K-node `abar`, numeric `gform` from the law's columns, `stratify=TRUE`, `variance.method="ic"`, `gbounds=c(1e-8, 1)`; two calls per plan (targeted, `gcomp=TRUE`) in `binary_k*`, one per plan in the MSM scenario, projected with the joint curves | 3.4 |
| R `lmtp` adapters and image (S2, S3) | `lmtp_9996b04_crossfit_adapter.R` and `lmtp_9996b04_policy_adapter.R` that never read `regressions$fits`, guard its `data.table` structure and publish R's initial as missing; the shipped `lmtp_sdr_adapter.R` unchanged; image `cleverly-lmtp:9996b04` with `origami` and `collapse` pinned by sha256 and a `packageVersion('lmtp') == '1.5.5'` assertion | 3.4 |
| the `9996b04` audit | one fold: the same estimate and curve at both commits; five folds: `9996b04` targets each fold on its validation rows (a mean-zero stitched curve), still not the pooled update, so the cross-fitted pair is "a different estimator of a shared target". Decision: pin `9996b04`, with a declared fallback to `f04a2b4` if G0 fails | 5.5 |
| G0 | image build and version, locators, structure guard, one-fold byte identity against the shipped adapters, five-fold validation score zero to `1e-8`, and R peak memory per scenario, which sets the worker count | 5.5 |
| G-P | per replicate, $\max_r \lvert \texttt{cleverly}_r - \texttt{ltmle}_r\rvert \le \tau_{GP} = \max(0.01\,\mathrm{RMS}_{\mathrm{design}}(\mathrm{move}), 10^{-6})$, for estimands whose targeting move exceeds $10^{-4}$ | 5.4 |
| G1 | the all-policy plans (`coin`, `mix`, one and five folds) against `lmtp`, $\max_r \lvert d_r\rvert \le 10^{-6}$ | 5.4 |
| margins rows | four-leg verdicts of `comparison.py:154-200` (similarity 0.15 SD, RMSE 1.10, coverage -0.025, calibration 0.05), sized from step-6 paired SDs | 5.3, 5.4 |
| sample hand-off | R input per chunk of five or ten replicates, a 1 KB summary per replicate, a raw subsample of eight replicates per scenario | 5.4 (M6) |
| R budget | units 84.8 / 733.1 / 728.9 (S1 / S2 / S3); 2,666 to 3,805 local CPU-h for 1,200 replicates; 20 CPU-h of smoke and gates. The two `*_k5_crossfit` scenarios are 725 units, about half | 5.6 |

**Review notes for X59 (review rev 3, not scored).**

- A. $\tau_{GP}$ comes from "the scenario's 400-replicate pilot", but that pilot is Python and runs
  in the cloud, where R never runs. R's move (`ltmle` targeted minus `gcomp=TRUE`) is not available
  at the design step. X59 must compute it locally, or define the move from `cleverly`'s own
  targeted fit minus `untargeted_plugin`.
- B. G0's memory gate measures one replicate in a fresh process. A worker holds a chunk and grows
  its heap over many replicates, and the design does not say what is measured (the R process
  high-water mark or the container's cgroup peak). X59 should measure a full chunk in one worker,
  read the cgroup peak, and run with `--memory` set.
- C. The chunked hand-off assumes that R consumes each chunk as Python writes it. The shipped driver
  runs the Python phase to the end first, so all chunks exist at once (12, 85 and 73 GB at rev-3.1
  sizes). X59 must either interleave the two phases or budget that disk.
