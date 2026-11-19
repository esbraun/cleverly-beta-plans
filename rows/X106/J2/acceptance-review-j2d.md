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
