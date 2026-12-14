# X138 plan A1, review 6 (Opus study-design reviewer, 2026-12-11)

Reviewed: `plan-a1-rev6.md` (commit 639d061), mainly section 3 (p02c) and section 5 (witnesses),
against review 5's findings, review 4 N4, `probes/p03b_fit.py`, `p03b-results.json` and the p02b
records. The scratch scripts are in `/tmp/rv6/`: `band.py`, `light.py`, `sealed.py`, `hull.py`,
`lr.py` and `e.py`. All of them only read records. Estimates below that use p03b form A or a
scratch LR2 fit are order-of-magnitude margins, not predictions.

**Verdict: not ready, with no blockers.** Every review 5 finding is addressed in the text, not
only in the response table, and nothing is widened. The 16 h budget is credible. Four majors
remain, and all of them can be fixed in the text without new data:
- the fixed 60-minute burn-in can set the reference in the slow phase that D2 describes;
- heavy sealed designs get two measurements, justified by cost when the budget can afford three;
- two witness margins were never checked, and on estimates they fall below the bar;
- several items a runner brief needs are not pinned down.

Re-review only 3.1 (burn-in, windows, restart), the 3.3 sealed table, 3.4 and the 5.4 witness table.

## 1. Are review 5's findings resolved in the text?

| finding | in the text | note |
| --- | --- | --- |
| B1 | yes | Window as the discard unit, median-of-3 readings, burn-in reference, requeue, the 25% stop, per-fit checkpoints, one projection, the first trim committed, a 20 h stop. The burn-in rule is still too weak (R6-M1), and the trim list cannot move the projection (R6-m1). |
| B2 | partly | N4 restored; (c) withdraws a claim only; (d) moved to sealed brackets. The pre-run margins were not checked for (e) on forest or for (h), and both fall below 2.25 (R6-M3). |
| M1 | yes | The header states what changed; shared blocks; `thread_limit` everywhere. The heavy-cell deviation is declared (R6-M2). |
| M2 | yes | Unpriced below v0, a ceiling from maxima, a ceiling grid check, the sanity-check label, brackets at 1.2 v0, D3 corrected. The ceiling's definitions are circular (R6-m4). |
| M3 | yes | Section 4 as recommended. |
| M4 | yes | Every rule restated. The "moment start" is undefined (R6-M4). |
| M5 | yes | Hull check added. It can be run now (R6-m5). |
| M6 | yes | (e)-(h) are present; see R6-M3 for their margins. |
| m1-m3, Q3 | yes | |

## 2. The declared deviations

- **(d) as a refusal witness: sound.** Below v0 the model has no point price, so N4's r is
  undefined. Comparing the mutant (LC1) directly with the measurement is the gate applied to the
  mutant, and it can go either way. The consequence is a withdrawn docs claim with the refusal
  kept, which edits nothing after unsealing.
  - One caution for the docs: if (d) passes, the refusal text should say "outside the validated
    domain", not "unpredictable".
- **Heavy grid cells measured once: sound.** I confirmed the forest repeat spread at 60 s or
  more: 22 of 24 cells fall in 1.005-1.08, with outliers at 1.31 (classification 30k x 355
  continuous) and 1.45 (regression 10k x 355 continuous).
  - One measurement of each of 43 cells puts about 3 bursts into the grid fit. That is tolerable
    among about 900 cells, and window discards remove machine-wide drift.
  - Three measurements would add about 6.8 h, which breaches the 20 h stop. The cap is a real
    constraint here.
- **Heavy sealed cells measured twice: not sound** (R6-M2).
- **One parent with a worker restarted each window: sound.**
  - Imports are paid every 30 minutes instead of every fit.
  - The per-member warm-up removes the cold first fit, which a fresh child per fit would still
    have.
  - The sentinels at both ends of a window would show heap carry-over as drift.

## 3. Can every check and witness fail?

- **The gate** is two-sided on every sealed design and engine design, and the lasso v < v0
  sanity check fails on its low side. Both can fail.
- **The witness arithmetic.** Under N4 a counting design has a model ratio q in
  [1/1.5, 1.5] and a mutation ratio r with max(r, 1/r) ≥ 2.25. Then
  |log(rq)| ≥ log 2.25 - log 1.5 = log 1.5, so the mutant is at or outside the 1.5x edge by
  arithmetic.
  - The bar is meaningful as a power guarantee: the sealed data could reject the mutant there.
  - "Witness passes" is impossible on a counting design. The informative outcome is whether any
    counting design exists after unsealing (R6-m2).
- **Pre-run margins, checked independently:**

  | witness | plan's margin | my check | status |
  | --- | --- | --- | --- |
  | (a) | r about 0.18 | Floor about 47 ms per dense column per fit (5.36 s continuous against 0.33 s binary at 500 x 106), so r is about 0.2 | qualifies |
  | (b) | boosting r about 5 | About 190 extra dense floors on a fit of about 2.5 s; forest continuous/binary is 5.2x (classification) and 7.5x (regression) at 5k x 106 | qualifies |
  | (c) | likely cannot fail | D5's prevalence effect (0.85-1.1) implies h of about 0.03 | declared in advance, correctly |
  | (e) boosting, as dense | r about 7 | continuous/coded is about 9 at 2k x 106 | qualifies |
  | (e) forest, as coded | "from the frozen model" | About 0.49 (regression) and 0.55 (classification) at 2,500 x 60; 0.65 at 7,000 x 40 | **below the bar** |
  | (f) | r about 0.2 | binary 1k x 12: k=1 0.09 s, k=4 0.49 s | qualifies |
  | (g) | r about 0.1 | p03b cpu_factor at k=4, 1k rows, is 5.0 | qualifies |
  | (h) | "from the frozen model" | LR2 on the p02b grid, r about 0.57 at 500 x 250 (kappa 1.6) | **below the bar** |

## 4. Budget, checkpoints and restart

I spot-checked against p02b medians (`light.py`, `sealed.py`), with 90k cells scaled from 30k by
the measured holdout 90k/30k ratios (2.0-3.3).
- **Heavy grid.** 20 core and interior forest cells take 1.46 h. At 90k, 15 forest cells take
  about 1.54 h. Rare-prevalence 90k x 106 forest takes 6 cells and 0.22 h, and forest `mid` at
  10k x 106 takes 2 cells and 0.06 h. That is **43 fits and about 3.3 h**, against the plan's
  43 and 3.4.
- **Heavy sealed.** 8 forest cells of 60 s or more, the largest being regression at 45k x 250
  (about 1,500 s). Twice, that is **16 fits and about 1.8 h**, against the plan's "8 fits,
  1.6 h".
- **Light cells.** About 2.3 h per pass with a 0.5 s floor, so about 6.9 h for three passes,
  against 7.3.
- **Thread triples.** p02b `threads-vm` medians give about 0.25 h per pass. The plan's 1.9 h is
  generous.
- **Bias of the reference session.** p02b core times come from D2's slow state, so they
  overestimate by about 1.25.
- **Total.** About 16 h is credible, with about 4 h to the hard stop.
- **Sentinel false-discard rate.** Resampling the empirical p02b repeat deviations gives about
  1-2% of windows from a stable machine (`band.py`), not 0.5-0.6%. That is still far below the
  25% stop.
- **Power of the band.** A drift of 1.1 on all members trips about half of the sets, a drift of
  1.15 almost all of them, and a 1.2 drift on boosting alone about half. This is adequate for a
  1.5x gate.
- **Checkpoints** are per fit and append-only, with a timing-free ledger. Gaps in restart and
  requeue are in R6-M4.

## 5. Widening

None found.
- 1.5x, `SPREAD`, the v0 ladder, the kappa ladder and the 25% stop are fixed before any p02c
  data.
- Designs outside the hull still gate, and the lasso classification domain narrows.
- The kappa extension widens the domain only by a rule fixed now, on grid data, and it is gated
  by a sealed design. R6-M3 asks for a second such design.

## Findings

### R6-M1. Major: a fixed 60-minute burn-in can take D2's slow phase as the reference, and the run then stops itself

**Problem.**
- **D2's timeline.** Core over thread k=1 is 1.35-1.70 in the first hour, then 1.26-1.28 in
  hours 1.5-3.5. The machine sped up by about 1.1-1.25 after the first hour.
- **What follows here.** If p02c repeats this, a reference from minutes 0-60 is slow. Readings
  after the burn-in sit near 0.8-0.9 of it, which is outside 1/1.10 on the median arm. Almost
  every window is then discarded, and the 25% stop calls the machine unsuitable after hours of
  running.
- **The restart has the same problem.** It compares 20 minutes of fresh-process sentinels with
  the original reference, with no settling rule.
- **The confound.** D2 is partly confounded with the environment variable against
  `thread_limit`, so the drift may not recur. The protocol must not depend on that.

**Fix.**
- **End the burn-in on stability, not on the clock.** Run sentinel sets for at least 60 minutes.
  Stop when, for every member, the median reading of the last 20 minutes is within 1.05x of the
  median of the 20 minutes before.
- **Take the reference** as the median over the last 40 minutes of the burn-in.
- **Cap the burn-in at 3 h.** If it is not stable by then, stop and report the machine
  unsuitable.
- **Use the same settling rule on restart** before the comparison with the original reference.
  Cap it at 1 h.
- **Budget** up to 2 more hours for this. That stays inside 20 h.

### R6-M2. Major: heavy sealed designs are gating cells, and two measurements are justified by cost when three fit the budget

**Problem.**
- **No protection from one burst.** With two measurements, the median is their mean. The p02b
  forest bursts (1.31x and 1.45x, 2 of 24 heavy cells) would move a gated design by up to 1.2x.
  That uses about 45% of the log tolerance, and with two values a burst cannot even be
  identified.
- **The reason given is cost.** The 20 h cap is cited, but a third measurement of the 8 heavy
  sealed cells costs about 0.9 h (16 h to 17 h, or about 19 h with R6-M1's worst-case burn-in).
- **The project rule** is statistical merit, not cost.

**Fix.**
- **Measure heavy sealed cells three times**, one in each block. This also removes the
  block-pair rotation for sealed cells.
- **Keep heavy grid cells at one measurement**, as declared.
- **Update the 3.4 table:** "heavy sealed cells, three times (8 cells, 24 fits), about 2.7 h".

### R6-M3. Major: two witnesses have no counting design, contrary to B2's "check margins before p02c; where none does, add one"

**Problem.**
- **(e) on forest ("mid as coded")** has r of about 0.49-0.55 at 2,500 x 60 and about 0.65 at
  7,000 x 40 (p03b form A, `e.py`). Both are below the bar (max(r, 1/r) < 2.25).
  - The mutant's distance from the model grows with n.
  - A mid-only design at 15,000-20,000 x 60 gives r of about 0.33-0.37 for both forest tasks, and
    a forest regression fit of about 1-2 minutes.
- **(h) ("kappa term removed")** has r of about 0.57 at 500 x 250 (kappa 1.6) under a scratch LR2
  fit to p02b (`lr.py`).
  - The kappa term matters most near the bottom of the extension: r is about 0.35 at kappa 1.25
    and width 250.
  - As drafted, (h) is "cannot fail here", and the extension, once adopted, is gated by a single
    design in its least informative part.

**Fix.**
- **Add sealed mid-only 18,000 x 60** (64 levels, prevalence 0.5, both tasks) for (e) on forest.
- **Add sealed 560 x 355 regression** (kappa 1.26) as a second extension gate and as (h)'s
  target.
- **Before the run, compute each witness's margin with p02b candidates** and fill in the table.
  Replace "from the frozen model" with numbers; the frozen r still governs.
- **Add any new design to the heavy manifest if needed.** The 18,000 x 60 forest regression fit
  is probably light, at about 60-100 s; check it.

### R6-M4. Major: the plan does not yet pin down a mechanical runner brief

Each of these is a choice the runner would otherwise make:
1. **Lasso classification boundary cells.** "Two cells per v per family ... at widths 106 and
   355" gives no rows and no pi. For example, v = 10 at width 355 needs n ≥ 8,875 at pi = 0.5.
   List the 24 (family, rows, width, pi) tuples.
2. **Lasso regression boundary cells.** The family is unstated. Kappa 1.1 at width 106 means 146
   rows, below the 500-row floor elsewhere. List the 10 (family, rows, width) tuples, and say
   whether rows below 500 are intended.
3. **The window boundary rule.** State it, for example: "a sentinel set runs after the first fit
   that ends 30 minutes or more after the previous set".
4. **Requeue at the end of a block.** Fits from a discarded last window of a block need a
   declared home, such as an appended window.
5. **The window open at a crash.** It has no closing set. Declare it discarded and its completed
   fits requeued. Say whether the 20 h clock counts downtime.
6. **When the 25% stop is evaluated.** It needs a minimum count, for example evaluated at each
   window from the 8th onward. Otherwise one early discard out of 4 windows stops the run.
7. **The "moment start" in the fitting rules.** It is undefined. Name it (for example, a
   log-linear least-squares start as in `p03b_fit.loglinear`) or drop it for a box-uniform start.
8. **Where each fit is recorded.** Say explicitly that engine designs, sealed thread checks and
   v brackets go to `sealed.jsonl`, and grid cells, thread triples and sentinels go to
   `grid.jsonl`. The sentinel records should not enter any fit.
9. **Seeds.** Name the seed streams for the block shuffles, the heavy allocation and the requeue,
   as section 2 does for the starts.
10. **The `mid` levels of sealed designs** other than 2,500 x 60 (128 levels). Give the 1,400 x
    180, 5,000 x 40, 7,000 x 40, 22,000 x 250 and 70,000 x 180 mid columns a level count.

### R6-m1. Minor: the trim list cannot move the projection, and item 3 is not heavy

- **How little it saves.** By p02b scaling, items 1-3 save about 0.27 h in total: forest
  regression 90k x 106 binary (about 176 s) and coded (about 510 s), classification 90k x 355
  binary (63 s) and coded (137 s), and regression 90k x 12 binary (16 s) and coded (59 s).
- **What that does.** A projection between 18.0 and about 20.3 h is trimmed to just under 20 h,
  and the run proceeds with no slack. The 20 h hard stop then discards the whole run.
- **Item 3 is mislabelled.** Its cells are under 60 s, so they are light cells, not "heavy grid
  cells".
- **Fix.**
  - Stop if the projection after trimming exceeds 18 h, not 20 h, which is the 2 h slack the plan
    itself names.
  - Either move item 3 out of "heavy", or drop it.
- **Related.** The 3.3 note "other three cells would cost about 2.7 h" and the restore estimate
  of 1,481 s look high: by scaling, 90k x 355 binary forest regression takes about 570 s.
  Recheck both.

### R6-m2. Minor: name the post-unseal "uninformative" outcome of a witness

- **The definitions are mixed.** "A witness with no such design is 'cannot fail here', recorded
  before unsealing" combines the pre-unseal condition (no design with the r bar) with the
  post-unseal one (the main model failed on every design that cleared the bar). Only the first
  is known before unsealing.
- **Fix.**
  - Define "cannot fail here" by r alone, before unsealing.
  - Define "uninformative" as every design that clears the bar failing the main gate.
  - State that an uninformative witness also withdraws the component's claim. The text should
    also say that, by section 3 above, a counting design cannot produce a passing mutant, except
    exactly at the 1.5x edge, which counts as outside.

### R6-m3. Minor: the v0 and kappa rules require *all repeats* within 1.5x, while the gate uses cell medians

- **The problem.** The p02b lasso repeat bursts (about 4% of single fits deviate by more than
  1.16x from their cell mean) leave the model only about 1.25x of room on a few hundred repeats.
  "No ladder value qualifies" can then follow from timing noise and not from the regime.
- **Why this is a narrowing.** It never widens anything, but it decides pricing on noise. It can
  be changed now, before any p02c data.
- **Fix.** Use cell medians, as the gate does, or state why single repeats are the right unit for
  a domain rule. Apply the same choice to the kappa extension.

### R6-m4. Minor: the ceiling's c_ep and u are defined in terms of each other

- **The circularity.** c_ep = (s - overhead) / (p x epoch work), and u = (s - c_ep x epoch work) /
  (n p).
- **Fix.** Declare an estimator, for example:
  - c_ep per fit as s / (p x epoch work), over fits of at least 5,000 epochs. This is
    conservative and includes the overhead.
  - u_max as the maximum of s / (n p) over fits of at most 200 total epochs.

  The grid check still protects the bound.

### R6-m5. Minor: the hull check can be run now, and forest and lasso need pooled coordinates

- **What I ran.** An LP over the planned forest regression grid (core, interior, 90k without the
  three dropped 355 cells, and forest `mid` at 10k x 106) puts every sealed design in the hull in
  (log n, w_b, w_c, w_m, w_d), including 70,000 x 180. The only exception is 2,500 x 60 mid-only,
  whose mid columns exist only at 10k rows.
- **What it means.** In pooled coordinates (w_m + w_d), which forest and lasso use, that design
  is inside the hull. So the restore clause is moot.
- **Fix.** Run the LP now, write the hull list into the plan, and state that forest and lasso use
  pooled class coordinates.

## Summary for the reviser

| id | severity | section | change |
| --- | --- | --- | --- |
| R6-M1 | major | 3.1 | stability-ended burn-in (60 min to 3 h), reference from the last 40 min, the same rule on restart |
| R6-M2 | major | 3.2, 3.4 | heavy sealed cells measured 3 times |
| R6-M3 | major | 3.3, 5.4 | add 18,000 x 60 mid-only and 560 x 355 (kappa 1.26); compute every pre-run margin numerically |
| R6-M4 | major | 3.1, 3.3, 2 | the ten runner-brief items |
| R6-m1 | minor | 3.4 | stop above 18 h after trimming; fix item 3; recheck two cost estimates |
| R6-m2 | minor | 5.4 | separate "cannot fail here" from "uninformative" |
| R6-m3 | minor | 2 | cell medians in the v0 and kappa rules |
| R6-m4 | minor | 2 | a non-circular ceiling estimator |
| R6-m5 | minor | 3.3 | run the hull LP now, with pooled coordinates |
