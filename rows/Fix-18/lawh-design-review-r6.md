# Fix-18 law H design review, round 6: the remedy pilot's sizing rule (rev 7)

Reviewed: plans 1cab042f (`lawh-study.md` "Pilot reading", "Remedy pilot (rev 7)";
`runner-brief-lawh-remedy-pilot.md`); cleverly-tmle `claude/fix18-lawh` 6b99917 (diff vs 572bb65,
and vs b87dbcd for the runner). The unit file passes (26 in 38 s).

**Verdict: queue after fixes.** None of the fixes touches the runner or its commit. The runner
from b87dbcd to 6b99917 changes only the resume, and the draws use the H1/H3 pilot's frames
(`SeedSequence([ROOT, phase, n, r])`, with no arm in it). So the brief can be queued once S1 to S4
are declared and committed. They must be fixed before any remedy line exists, because choosing the
inflation or the stop rule after seeing H2's noise is a forking path.

## Blocking
None.

## Should fix
- **S1. The x1.0995 inflation is a normal-theory bound that this statistic does not follow**
  (read.py:108, :483; lawh-study.md:305-309). I ran a probe with the reader's own `bootstrap` and
  `stats_of`. On the matched law's X-minus-O pairs (4b-4g, 4a-4e, 4c-1b), I split the 400 draws
  into 8 disjoint 50-draw blocks and took each block's bootstrap SD times sqrt(50/400), as a
  ratio to the 400-draw SD. Across the 9 statistic and size cells, that ratio has a CV of 0.10 to
  0.25. Net, the binding statistic, has 0.19 to 0.25. The chi-square(49) bound assumes about 0.10.
  After x1.0995, 21 of 72 blocks still fall below the 400-draw SD (about 29%, not 20%). The
  median-based curve at 8,000 is also biased low: the block mean is 0.81 of the 400-draw SD
  (5 of 8 blocks below after inflation). The sizing is sensitive to this. With
  `pilot_reading.json` and a remedy at exactly matched noise, R is H123 800 / 400 and H45 400 / 800.
  At 1.25x it is 1,200 for both H123 n=2000 and H45 n=8000. At 1.5x it is 1,600, and at 2x it is
  None. The binding readings are 5's net at 2,000 and H4's net at 8,000. So a 50-draw SD that comes
  out 20% low costs one ladder step, and the full-run false-fail rate of a binding reading rises
  from 5% to about 8 to 10%. The max over `up` and `scale` helps by an unknown amount (the matched
  law has one contrast). Heavy tails would make it worse: H1's var_R was 0.6 to 0.95, and a
  50-draw bootstrap of a variance ratio under-reads rare tails.
  *Fix:* replace the chi-square factor with an empirical one, declared now:
  `REMEDY_INFLATION[(stat, n)] = 1 / q20` of the 8 matched block ratios above, after first
  dividing by the block mean to remove the bias. Equivalently, go back to the ratio form: noise =
  matched SD x (law H's X-minus-O 50-draw SD / the matched X-minus-O 8-block mean) x an
  empirical 80% factor (about 1.3 for net), floored at 1. Add the X-minus-O block means to
  `MATCHED` and `matched_constants.py`.
- **S2. "Clearly failing" is undefined, and so is what a stop means** (lawh-study.md:313-317).
  It is the one place where H2's law H values can change the course of the study, and it has no
  threshold. *Fix:* declare a number now. For example: a gated reading's pilot estimate beyond its
  margin by more than 2 pilot bootstrap SDs, on both contrasts. Also declare that a stop is a
  recorded result: H2 does not pass law H, the pilot is written up, and the law, margins and
  readings stay frozen. A stop must not trigger a redesign, so a failing study cannot be quietly
  replaced. Say too that a pilot that looks good never shortens the run.
- **S3. The ladder-exhausted branch is undeclared again** (lawh-study.md:311-312). By S1's probe,
  None is reached when the remedy's net noise is about 2x the matched law's. H1's own noise was
  2.3x to 5.9x, so this outcome is plausible, and it would send a third design choice to Eric
  after data. *Fix:* pre-declare the fallback now, for example: run at 1,600 and report each
  reading's predicted power, or drop H4's net at 8,000 to reported.
- **S4. `remedy DIR` needs H1/H3 and H2/H4/H5 in one directory, but the brief writes them to
  `lawh/remedy-pilot/` and H1/H3 live in `lawh/pilot/`** (read.py:636; brief:55). The declared
  command fails at `load`. *Fix:* give the reader `remedy PILOT_DIR REMEDY_DIR H1H3_COMMIT COMMIT`
  and update the declaration's command.

## Nits
- **N1. The rest of the rule is right.** I checked the keys passed to `predict` and the H45 pair:
  readings 1 (H4 at 8,000), 3's curve and 4 use `remedy_sd["H45"]`, so they read H4-H5 noise
  (read.py:515, :525). The bootstrap is paired. `same_frames` ties H2, H4 and H5 to the H1/H3
  pilot's H3. The commit checks are right (H3 at b87dbcd, H5 at 6b99917). Keeping the matched gaps
  is right: at 50 draws, a net gap's SD is about 0.07 against margins of 0.02 to 0.05, so the
  pilot gaps could only add a fork. "Prediction at 400" (read.py:673) prints every key for both
  pairs (H2's reading 5 computed from H4 noise, for example). *Fix:* filter each pair to
  `SIZED_ON`.
- **N2.** Reading 5's v keeps H1's raw 50-draw SD (read.py:493). That SD is not deflated, and
  `max(ratio, 1)` floors it upward, which is the anti-conservative direction for a folded `|v|`.
  The simulation also treats u and v as independent, although both share net(H3). Measured effect:
  0.8x on v moves reading 5 at 2,000 from 0.940 to 0.929. *Fix:* deflate v by the same empirical
  factor, or take the u-v correlation from the paired H1/H2/H3 pilot bootstrap, and say so.
- **N3. The test cannot see the inflation** (test_mtp_ratio_second_order_law.py:500-514). With
  `REMEDY_INFLATION` set to 1.0 or 0.5, the test still passes. Nothing pins the max over contrasts,
  that H45 reads H4-H5 rather than H2-H3, or that H1's noise stays out of readings 1, 3 and 4.
  *Fix:* add a `predict` witness at a remedy_sd where the factor flips the R pick. Make H4 noisy and
  H2 quiet, and assert that only H45 n=8000 moves. Vary H1's noise with the remedy fixed, and assert
  that H45's R and readings 1/3/4 of H123 do not move. Add refusals for H2 on another frame and for
  H5 at the old commit.
- **N4. Brief.** `check` prints one JSON line per arm, so three lines is right, but warnings go to
  the same `check.log` (2>&1). Count lines that start with `{`. The `wait` loop has to run detached
  (`nohup bash -c '...' &`) while the foreground poll runs. The H1/H3 pilot did this, but the brief
  does not say so.
