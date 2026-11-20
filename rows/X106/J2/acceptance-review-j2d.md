# Acceptance review: X106 J2d, the longitudinal memory guard

Reviewer: Opus, read-only on code and plans, 2026-11-19. Packet: `acceptance-j2d.md`. Candidate
`claude/x106-part-j2d` at `98082ffa5` (worktree `/tmp/claude-0/wt_j2d`), base main `8e339be`.

**Verdict: REVISE.** 2 major, 2 should and 4 minor findings. The plumbing items pass (bitwise,
cost, generated constants, rev 11c fitted, held-out and floor checks, fast tests). The
registered-cell item does not pass. The packet covers 30 of about 60 registered studies whose fits
reach `LTMLE`, `SDR` or `IPSI`. Among the uncovered studies, the guard refuses `mtp_boundaries` on
the assessment machine and predicts 21 TiB for fits of `mtp_policy_variance`. The cause is a
counting gap that also undermines the framing of the "two studies above the local share".

## Verified (passes as stated)

- **Constants.** `tests/diagnostics/x106_j2d_memory/constants.json` and `extbox.out` are
  byte-identical to `rev9/constants.json` and `rev9/extbox.out`. `_memory_guard.CONSTANTS` equals
  `constants.json` per family. Against `constants-rev11b.json`, only `ltmle_continuous` and
  `sdr_continuous` differ. In `FITTED`, only the continuous families changed (n 2,000, width 4,
  B 320). They have no `EXTENSIONS`. The source diff `ac50f857e..98082ffa5` changes only literals.
- **Bitwise.** 48 of 48 configurations match on digest, status, warnings and extras. The base
  head is `8e339be` and the candidate head is `98082ffa5` (imported from the worktree). Both
  refusals (`reg_incremental_ltmle`, `hazard_policy_paths_t8`) are unchanged.
- **Rev 11c numbers.** In `fit.out`, the continuous fitted cells read 1.35 to 2.19 and
  `bins_check` reads 1.38 to 2.08. The floor check finds none, the `gap` rows read 0.94 and
  0.97, and the fitted maximum is 2.50. `rss11c.jsonl` gives an RSS rise of 1.68e9 B over a
  1,600 MiB trace, which is 1.00. `coldterm.out` reads 1.48 to 1.94. There are 80 + 80 + 72 + 6
  = 238 new cells.
- **Technical reference.** "## Memory" matches `fit.out` and `extbox.out` on 1.35 to 2.50, 1.33
  to 3.31, 1.19, the eight `gap` cells at 0.94 to 1.40, the per-family objective sentence, the
  2,000-unit fitted bounds and the range table.
- **Third amendment.** Findings 1, 3, 4, 5, 6, 8 and 9 are applied: `bins_low` is fitted,
  `bins_check` is held out, and `extbox.py` exits non-zero on a floor breach. There is a fast
  test over the `bins_check` literals, the reference sentences are in, `fit.py`'s docstring is
  updated, the file names are corrected, and `merge11c.py` exists. Finding 2 is recorded, but
  only the B 20 cell is reported under both objectives.
- **Tests.** `test_longitudinal_memory_guard.py`: 88 passed (25 s, `-n 4`).
- **Study logs.** No log under `cells-out/*/log*` contains `LongitudinalMemoryError` or
  "predicted to need". The non-zero exits are harness gates, a missing parity file, the
  `--skip-reference` refusal and a docker build.

## Findings

1. **major: registered-cell coverage is incomplete, and an uncovered study is refused.**
   `cells.sh` selects studies with `grep "LTMLE|SDR\b|IPSI|longitudinal"` on `regenerate.py`
   alone. Most studies build their estimators in `tests/studies/canonical_*.py`, so the grep
   misses them. About 30 further registered studies construct `LTMLE`, `SDR` or `IPSI`. Examples:
   `mtp_boundaries`, `mtp_policy_variance`, `mtp_pricing(_censored)`, `mtp_tuning`, `vector_mtp`,
   the `hazard_*` studies (`msm`, `mtp`, `multinode`, `time_varying(_multinode)`),
   `point_survival*`, `separable_effects`, `eliminated_competing_events`, `boundary_node_ltmle`,
   `learned_regimen_ltmle`, `option_stopping_ltmle`, `option_markov_order`, `isotonic_binding`,
   `survival_dr_tmle`, `survival_node_bounds` and `full_refit_bootstrap`. I probed them with a
   hook that records `fit_counts` and `predicted_bytes`, then stops before any learner:
   - `mtp_boundaries`: n 5,000, B 590, predicted **18.3 GiB**. Run with the real guard on this
     15 GiB machine, the first fit is refused: "predicted to need about 18.3 GiB ... the budget
     is 12.4 GiB ... the memory available now". The study cannot regenerate on the assessment
     machine.
   - `mtp_policy_variance`: n 104,400, B 4,470, predicted **21 TiB** (the `p4_*_tail`
     scenarios). The atom twins (n 6,400, B 695) predict 32 GiB, and the tau 5 twins (n 72,800,
     B 84) predict 6.4 GiB, which is in range and above the 4 GiB cloud share.
   - `vector_mtp`: n 2,000, B 320, predicted 2.2 GiB. This is a third study above the local
     share.
   - The hazard, point-survival and other studies predict under 61 MiB.

   The item "none refuses" therefore fails. The packet's "30 studies, 237 fits" is the grep's
   set, not the plan's ("every registered study whose fits reach LTMLE, SDR or IPSI").
2. **major: the guard ignores index-only bin designs and the classifier ratio route. The
   two-study framing rests on a calibration case, not on the studies' fits.** `fit_counts` sets
   `bins = estimator.density_bins` for every continuous fit. The `B²` term models the pooled
   design's indicator block. `learners/density.py` omits that block when the hazard learner sets
   `bin_design = "index"` (`_index_only`, `hazard_design_bytes(index_only=)`), and every oracle
   hazard in these studies sets it (`longitudinal_mtp_common.py:488`,
   `mtp_boundaries_common.py:704`). The `p4` tail fits use `ratio="classifier"`, which builds no
   binned density, yet still pass `density_bins=oracle_bins(n)`.

   I traced the whole `fit` call of `longitudinal_mtp`'s own fits on the candidate. The peak is
   37 to 49 MiB, against the guard's 2,220 MiB, so the guard over-predicts about **45 times**.
   That breaks the k 3.5 statement in every refusal ("can exceed the true peak by up to 3.5
   times"). `bins.out`'s 1.6 GiB comes from `cases.py`, a GLM hazard with indicators, not from
   the studies. `oracle_density_bins.fit_bytes` already records 0.36 GiB at n 8,000 and 807
   bins.

   So the packet's statement that the two studies need more than 1.5 GiB per worker locally is
   not supported. With the guard, they would be refused on a busy machine for memory they do not
   use. The same gap causes the refusals in finding 1. The fix belongs in J2d: count
   `bins = 0` or an index-only term when `_index_only(treatment_learner)` holds or
   `ratio == "classifier"`, and add cells for both. Calibrate them with a witness that fails if
   the indicator term is applied to an index-only learner. Then re-run the full registered set
   and re-put the `--jobs` question, if one remains.
3. **should: rev 11c code is not implementation-reviewed.** `review-j2d.md`'s second pass is on
   `ac50f857e`. Commits `52c1fd2ed` and `98082ffa5` (refit literals, generate.py, about 144 test
   lines, and reference text) are after it. The packet's "implementation: READY on the second
   pass" reads as covering the candidate. Either review the two commits or say the review
   predates them.
4. **should: the cost check deviates from the plan without saying so.** Rev 8 commits to "the
   median of 1,000 preflight-guard calls on S8 at 100k". `cost.py` takes 5 calls on each of 8
   families. The result is comfortably inside the limit (worst median 0.254 ms), and the packet
   reports the 1.19 ms first call honestly. Record the deviation, or run the declared 1,000
   calls.
5. **minor:** "The traced peak is 1.6 GiB per fit on both main and the candidate (`bins.out`)"
   is wrong on two counts. `bins.py` imports `_memory_guard` and runs only on the candidate. It
   also traces a calibration case, not a study fit (finding 2).
6. **minor:** The "cold workers" row cites "j 1, 2 and 4". The j 1 rows are the denominators,
   and the ratios 1.48 to 1.94 are j 2 and j 4 only. `coldterm.out` rows 80 to 87 do not label
   B either.
7. **minor:** `bins.out` gives predictions under the rev 11b constants (2,211 MiB). The packet
   quotes the rev 11c figure (2,220.6 MiB, 1.39 times). Say which constants each figure uses.
8. **minor:** Rev 11c finding 2 asked for both objectives' readings on every checked continuous
   cell. The amendment did not adopt that, and the packet gives only the B 20 cell. Either is
   acceptable once recorded.

## Answers to the brief

- **Every acceptance item evidenced and passing?** Bitwise, cost (with finding 4), the rev 11c
  checks, RSS, cold workers, floor and tests: yes. Registered cells: no (findings 1 and 2).
- **Claims wrong or overstated?** "Every registered study ... 30 studies, 0 refusals". "The
  traced peak is 1.6 GiB per fit". "A local run ... needs more than 1.5 GiB per worker".
  "Implementation READY" as applied to `98082ffa5`.
- **Committed but undone?** The full registered set, the declared 1,000-call cost median, and a
  review of the rev 11c commits. `nox -s docs` is disclosed as not run.
- **Decision framing on the two studies?** Not accurate. Their own fits peak near 50 MiB. The
  2.2 GiB is a counting artefact of index-only oracle hazards, so the `--jobs` question should
  not go to Eric in this form.

Probe artefacts (scratch, not committed) are in
`/tmp/claude-0/-home-user/6775bede-638d-5e80-a1dc-518b3a268ed8/scratchpad/`: `probe.jsonl`,
`trace.jsonl`, `trace-mb.jsonl`, `hook/`, `hook2/` and `out/*/log`.

## Second pass (packet at plans `20b74cf2`, candidate `f795f65ba`, runs on `6a6e88589`)

**Verdict: ACCEPT WITH CHANGES.** All eight first-pass findings are resolved. No new major
finding. 1 should and 4 minor findings remain, all packet wording. The worktree is clean at
`f795f65ba`.

### What I checked

- **Code.** `src` changes only a comment over `6a6e88589..f795f65ba`. The three later commits
  (docs, `scope-and-refusals.md` template, a once-per-call band test) answer the second pass of
  `review-j2d-rev11cd.md` (S1, m1 to m3), and I read them. `test_longitudinal_memory_guard.py`
  gives 115 passed (`-n 2`).
- **Generated literals.** `constants.json`, `extbox.out` and `worker-share.json` in
  `tests/diagnostics/x106_j2d_memory/` match `rev9/` byte for byte. Against `98082ffa5`, only the
  four route families are new.
- **Registered cells.** The packet table (62 rows) matches what I recompute from `cells-all.jsonl`
  plus the long-horizon rows of `cells.jsonl` (518 records), on every column: records, family, n,
  T, plans, folds, bins, MiB, and MiB with `1.35 · 2 · _block_size(n, 1000) · 8n` added, and in
  range. Every study in my first-pass `probe.jsonl` has rows. A static scan of all 170
  `regenerate.py` files and the `tests/studies` modules they import finds three more studies that
  build `LTMLE`, `SDR` or `IPSI`: `default_bands`, `parametric_gformula_study` and
  `refuter_calibration_band`. All three build them only in property phases, which the declared
  `--primary-only --skip-properties` probe excludes. None of the 19 zero-row studies with a
  non-zero exit reaches the guard. No log contains a refusal.
- **Re-probe on `f795f65ba`** (isolated HOME, stopping before learners):
  - `mtp_boundaries`: 306 to 318 MiB on the index route, out of range at B 590;
  - `mtp_policy_variance`: tails at 142 to 164 MiB on the classifier route, at most 495 MiB at
    n 6,400 and B 695;
  - `longitudinal_mtp`: 58.5 and 59.5 MiB.

  These match the packet. None is near either share.
- **Numbers.**
  - `bitcompare-11e.out`: 48 of 48 equal and 2 refusals, base `8e339be`, candidate `6a6e88589`.
  - `cost-11e-1000.out`: worst median 0.152 ms, largest single call 0.755 ms.
  - `fit.out`: fitted cells read 1.35 to 2.19 (binned), 1.35 to 2.39 (index-only) and 1.35 to
    1.56 (classifier). Held-out `bins_check` and `dens_check` read 1.34 to 2.08.
  - `fit-sum-objective.out`: 1.35 to 2.19, with a largest fitted reading of 3.49.
  - `band_check.out`: 280 cells, band on 1.54 to 5.02, band off 1.35 and up, `hazard_one_node` at
    R 2 only. `band_check-outside.out` reads 1.30.
  - `rss11d.jsonl`: 405.4 MB over 450.5 MB traced, a ratio of 0.90.
  - `coldterm.out`: 92 rows from j 2 and 4, reading 1.29 to 1.94, now labelled by route and B.
  - All of these match the packet.

### First-pass findings

| # | status |
| --- | --- |
| 1 coverage | resolved: every directory probed with an isolated cache; 62 studies, 0 refusals |
| 2 density route | resolved: three route families, index or classifier read from the learner and its clone, witnesses and a mutation control; residual in S1 below |
| 3 implementation review | resolved: `review-j2d-rev11cd.md` covers `ac50f857e..6a6e88589`; I read the three later commits |
| 4 cost | resolved: 1,000 calls per family; the S8 reading is recorded |
| 5 `bins.out` | resolved: the packet cites the calibration case in `bins.jsonl` and `dens.jsonl` |
| 6 cold workers | resolved: j 2 and 4, route and B labelled |
| 7 constants per figure | resolved: the probe commit and the band addition are stated |
| 8 both objectives | resolved for `bins_check`; see m4 |

### Findings

- **S1 (should): report the one direct check of a study's own fit, which reads 1.19.** On
  `f795f65ba` the guard predicts 58.5 MiB (61,349,579 B) for `longitudinal_mtp`'s one-fold fit.
  Its traced peak was 49.1 MiB (51,486,715 B, `review-trace.jsonl`). That is 1.19: above 1, but
  below the 1.32 that covers RSS over the traced peak. The shape is outside the range (width 4),
  so the refusal and the preview already carry the extrapolation clause, and nothing in the
  acceptance table fails. The packet should still give the ratio next to the 37 to 49 MiB
  sentence.
  - It should also correct "plus the band": this study's fits run with the band off, so the final
    prediction equals the probe figure, and the "with band" column is an upper bound.
  - It should name width 4 on the index route as a known under-floor shape alongside the
    deferred calibration.
- **m1 (minor):** "adds four families fitted on 370 cells". The `dens` records hold 340 fitted
  cells: 144 + 144 + 48 + 4, which is also the plan's grid. With `dens_check` it is 344.
- **m2 (minor):** "The constants of the other nine families are byte-identical to rev 11b." Seven
  are identical to rev 11b. `ltmle_continuous` and `sdr_continuous` are identical to rev 11c
  (`98082ffa5`).
- **m3 (minor):** "every directory in `tests/canonical/` (201 entries)" and "the 139 directories
  with no guarded fit" both count 31 files and helper directories with no `regenerate.py`
  (`LICENSE`, the `*.R` adapters, `lmtp_crossfit`, and others). There are 170 studies, and 108 of
  them have no guarded fit. Also say that property-phase fits are outside the probe, and name the
  three studies above.
- **m4 (minor):** `fit-sum-objective.out` refits only the binned families, so the four
  `dens_check` cells have no sum-objective reading. That is acceptable, because rev 11d declared
  the relative objective before those runs. The packet should say so rather than imply that every
  checked continuous cell has both readings.

### Still open outside the packet

The 28 checkpoint directories that my first-pass probe left under `/root/.cache/cleverly/runs/`
remain. The packet records them correctly. They should be deleted by someone with permission
before anyone regenerates those studies in this container with the default cache. All of this
pass's study runs used `HOME=/tmp/claude-0/scratch/home-review`.

### Response to the second pass

S1 and m1 to m4 are applied in `acceptance-j2d.md`: the 1.19 reading for `longitudinal_mtp`'s
one-fold fit is stated, width 4 on the index route is named as a known shape below the floor,
"plus the band" is replaced by the upper-bound note, the cell count reads 340 (344 with
`dens_check`), the nine families are split into seven at rev 11b and two at rev 11c, the probe
counts read 170 and 108 with the property-phase exclusion and its three studies named, and the
sum-objective table says which cells have both readings. No code or evidence changed.
