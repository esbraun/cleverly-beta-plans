# X310 round 2: design review

2026-12-24, fresh context. Reviewed: `round-2/declaration.md` (rev 1, uncommitted), `runner-brief-8.md` (rev 1, uncommitted), cleverly-tmle `86644706` against `claude/x310-two-fold`.

**Verdict: revise.** No blocker. A new run is valid, the seeds are separate, and the driver draws round 2 correctly. Two things must change: the declaration must say what it expects in
`tmle:ad` and how likely five folds are to pass, and the packaging command must learn round 2. The second can wait until after the run.

| # | severity | finding | before the run? |
| --- | --- | --- | --- |
| 1 | major | The five-fold excess expected in `tmle:ad` is 0.024, not 0.02, and the declaration states no chance of a pass | yes |
| 2 | major | The packaging command refuses every round-2 reading | no, before packing |
| 3 | minor | The declaration names the expected result for `tmle:cs` only. `tmle:ad` should read "K defect" | yes |
| 4 | minor | The outcome table does not say what happens to the advice when five folds stay undetermined, or fail | yes |
| 5 | minor | Four mutations of the driver's round wiring survive the design test | yes, cheap |
| 6 | minor | `--round` defaults to 1, and neither the rows nor the file names hold the round | yes, one line in the brief |
| 7 | minor | The conditional argument is right, but its limits are not stated | with the page |
| 8 | minor | The cost to a verdict is about 345 CPU-h, not 140 | yes |
| 9 | nit | "No draw of round 1 returns" is not exact | yes |
| 10 | nit | Small text errors in the brief and the docstring | yes |

## 1. The chance that five folds pass in `tmle:ad` (major)

**Evidence.** I took round 1's 20,000 stored draws of `tmle:ad` from the checkpoint branches and paired the first 240 with the probe's rows. The estimates are equal to every bit.

| quantity | value |
| --- | --- |
| round 1's five-fold excess, 20,000 draws | 0.0108 (SE 0.0039) |
| change of the log ratio from the new standard error, 240 paired draws | +0.0129 (SE 0.0072) |
| **expected present excess** | **0.024** (SE about 0.008) |

The mean standard errors give the same change: twice the log of 0.9844 / 0.9783 is 0.0125.

I then simulated both looks at the declared levels. The population was the 20,000 draws with the probe's standard error ratios drawn at random, rescaled to a chosen five-fold excess.
150 simulations a line, with the normal stand-in for the bootstrap.

| true five-fold excess | pass at the first look | pass by 20,000 draws | pass by 40,000 draws |
| --- | --- | --- | --- |
| 0.010 | 0.75 | 1.00 | 1.00 |
| 0.015 | 0.53 | 1.00 | 1.00 |
| 0.020 | 0.31 | 1.00 | 1.00 |
| 0.024 | 0.20 | 0.95 | 1.00 |
| 0.028 | 0.10 | 0.63 | 0.95 |
| 0.032 | 0.00 | 0.30 | 0.59 |
| 0.040 | 0.00 | 0.01 | 0.00 |

- The design is adequate at the central value, and at a right method's 0 to 0.02.
- The central value is uncertain. Averaged over that uncertainty the chance of a pass is about 0.74 at 20,000 draws and 0.84 at 40,000. Almost all of the rest is "undetermined". A defect is unlikely.
- The false-pass chance at 0.04 is about 0.01, as designed.
- Simulating from the probe's 240 draws alone gives lower chances (0.78 at 0.025), because that sample overstates the noise: 0.0047 against 0.0040 for the log ratio at 20,000 draws.

**What the separate simulation must show.**
1. The present five-fold excess of `tmle:ad`, from round 1's 20,000 draws plus a paired change, with its error. More paired draws shrink the larger part of that error: about 1,000 give 0.0035 for the change.
2. The chance of pass, undetermined and defect for five folds over both looks, on a grid of 0.01 to 0.04, and averaged over the error of item 1.
3. The false-pass chance at 0.04.
4. The chance of each verdict for the seven controls, on two real ten-fold splits at the present standard error.
5. The outcome lines expected in both cells (finding 3).

**Smallest fix.** Put items 1 and 2 in the declaration. Keep 20,000 draws if the refined value is at most about 0.024. If it is higher, raise the last look of `tmle:ad` in round 2 to 40,000 before any round-2 draw.
That changes no margin or level, and it must be written as a change of size with its reason. It costs up to about 270 CPU-h more. If the size stays, say that "undetermined" is a likely enough result, and settle finding 4.

## 2. The packaging command cannot take round 2 (major)

**Evidence.** `two_fold_package.words` computes `holds = set(controls) == set(study.CONTROLS)`. Round 2 has 7 of 18 controls. I built a clean round-2 record with `record_of` and called `contradictions`:
`/instrument_holds: False against True` and `/outcomes/tmle: missing`. Both `pack` and `check` refuse on that.

Two more parts know one round only:
- The committed files have one place (`tests/canonical/two_fold/`).
- `render` and `fill` write one `gates` and one `calibration` block. The declaration wants both rounds side by side.

**Smallest fix.** Use `study.controls_of(run.round_of(record))` in `words`, and add a test that packs a round-2 reading. Declare the folder of round 2 and give its tables their own block names. The command reads with `here=False`,
so this can land after the run. It must land on the library branch and never on the pinned one.

## 3. What to expect in `tmle:ad` (minor)

"Known beforehand" gives 0.07 for `tmle:cs` and nothing for `tmle:ad`. The same data give:

| cell | two-fold excess | coverage, two and ten folds | coverage clause | likely line |
| --- | --- | --- | --- | --- |
| `tmle:cs` | 0.070 | 0.949, 0.956 | covers (loss 0.008, margin 0.010) | "K sensitivity" in 99 of 100 simulations; 43 settle at the first look |
| `tmle:ad` | 0.13 | 0.939, 0.957 | under-covers (loss 0.018) | "K defect" in 150 of 150 |

- Round 1's line for `TMLE` was "not shown to cover". The likely line of round 2 is "K defect", which is stronger. The refusal does not depend on the difference. The page's text does.
- "Its coverage clause is likely to" ask for a second look of `tmle:cs` holds in only a little over half of the runs.
- `tmle:ad` will almost surely need its second look. Its two-fold shift is -0.094 against a margin of 0.10. At 5,000 draws the gate stays open in 140 of 150 simulations, and in 48 of 150 it stays open after 20,000.
- The figures for `tmle:ad` assume that the ratio of new to old standard error does not depend on the error. In the 240 draws that correlation is -0.07 at two folds and smaller at five and ten.

**Smallest fix.** Add these expectations. Nothing in the design changes.

## 4. The outcome table (minor)

The two-fold lines are complete: each line of `study.outcome` is covered, and a design bug is a control failure or a refused reading. The table has three gaps.

- **Five folds undetermined.** The page then says so, but the library's error message still says `n_folds >= 5`. By finding 1 this is about a one in four result. Say who decides, and what the message and the page then rest on: the pass in `tmle:cs`, round 1's pass at the
  earlier standard error, `five-fold-cvtmle`, and the estimate with its bounds.
- **Five folds a defect.** The message then has no alternative. Repeats would become relevant, and round 2 has no conditional stage. Say that this needs a new declaration.
- **Calibration.** The table is silent on it. Say that round 1's routes hold. The expected ten-fold ratio in `tmle:ad` is 1.04, so *over-conservative* at the first look is possible.

**Bias.** I found none in the reading. The gates are fixed, the rounds are not pooled, and both are published. The rule that asks for round 2 was written before the refit was read. "Two folds `no_k_defect`" goes to Eric and does not quietly drop the refusal.
Add one sentence: for the shipped interval, round 2 governs, also where it is less favourable than round 1.

## 5. Mutations that survive (minor)

I ran the round tests, the whole-reading test and the plan, key and error tests on a copy of the tree with eleven mutations. Seven are caught.

| mutation | result |
| --- | --- |
| `draw` passes round 1 to every chunk | **survives** |
| `draw` leaves the round out of the run key | **survives** |
| `_chunk` drops the round | **survives** |
| `--round` defaults to 2 | **survives** |
| draw and control roots equal; roots of round 1 with the streams crossed | caught |
| mixed rounds accepted by `read`; reading of another round accepted by `plan` | caught |
| all 18 controls asked of round 2; the reading drops its round; other streams accepted | caught |

The first three are the failures that matter. The first and third draw round 1's seeds under the name of round 2. The second reads round-2 rows as round 1. No test calls `draw` itself, and round 2 refuses a smoke.

**The code is right.** I ran the real `draw` command for round 2 on a copy, with looks of 6 draws, two shards and the checkout guards patched out. The rows equal `draw_rows(..., 2)`, `run.json` says round 2, and a resume without `--round 2` is refused.

**Smallest fix.** Turn that run into a test: call `run.main(["draw", "--round", "2", ...])` with a small look, compare the rows with `draw_rows(..., 2)`, and check the key's round. It takes about 2 seconds, and kills the first three.
Assert `round == 1` on a call without the flag for the fourth. Add the test before the pin.

## 6. Can a row be read in the wrong round? (minor)

- **Mixed inputs:** refused. A run key without a round reads as round 1, which is right for the old directories. A round-1 reading cannot start a round-2 second look, or the reverse.
- **What is left:** only `run.json` names the round. The rows and the chunk names do not. Chunks copied into the other round's folder would pass. The brief copies whole folders, so this needs a mistake by hand.
- **A forgotten `--round 2`** draws round 1 again, without a word, and `read` then calls it round 1 with 11 controls missing. The brief has the flag in one place, which is good. The later briefs need it too.

**Smallest fix.** In the brief's first check, print the round of `cs-1/run.json`, and make anything but 2 a STOP. A `round` column in the rows would be stronger, but it is not needed.

## 7. No conditional stage (minor)

**The argument holds.**
- `shift` is the mean gap of the estimates over the spread of the ten-fold error. The code reads the standard error there only to drop withheld fits, and no `TMLE` fit is withheld. So no new standard error can move that verdict, and "clean" needs all three gates.
- New draws would probably not settle it either. The shift is about -0.094 for single splits, averaging over splits does not change its mean, and the stage reads 5,000 draws.

**Its limits.**
- "Not clean" comes from an *undetermined* shift, not from a defect. Do not write that repeats failed.
- The library still runs two or more distinct splits. The study measured eleven. Two to ten splits were never measured, under either standard error.
- The excess, coverage and SE ratio of the repeated fits (0.966 and 0.985; 1.08 and 1.18) do belong to the earlier standard error. The present one is smaller, so these intervals are now less wide.

**Smallest fix.** One sentence for each limit in the declaration, and the same on the page. A repeated fit must not be offered as an alternative. No new stage is needed for the refusal.

## 8. Costs and the order of the stages (minor)

- **Feasible as coded.** `read` on `cs-1` and `control` gives a reading in which the seven controls hold or fail. `draw --look 2` needs that, the same commit and the same round. `ad-1` is refused until `tmle:cs` is done. The declared order meets all of this.
- **Rates.** A control draw of `tmle:ad` took 43 CPU-seconds here on a busy machine, and the brief says 42. A probe draw took about 48, and the brief says 49.
- **Total.** The second look of `tmle:ad` is about 200 CPU-h and almost certain (finding 3). The run to a verdict is then about 345 CPU-h and two waves of runners.

**Smallest fix.** State the total in the declaration, and write brief 9 for the second look of `tmle:ad` now, so that the second wave does not wait.

## 9. Seeds (nit)

- The roots 2026122405 and 2026122406 appear in no other study or test of the library, nor in the plans repo's scripts. `five-fold-cvtmle` uses 2026122401 and 2026122402, and its pilot 03 and 04.
- Seeds have 31 bits, so chance collisions occur. I listed every data seed of both rounds at full size (140,000). Two pairs collide: control draw 13,423 of round 1 with control draw 11,000 of round 2 in `tmle:cs`, and gated draw 41,158 with control draw 363 inside round 2. The effect is nil. The docstring already allows this within a round.
- The bootstrap and the pseudo-splits use the same `READING_SEED` in both rounds, so the noise added to a control has the same picks. The data differ, so this harms nothing.

**Smallest fix.** "The seed roots are new. A draw returns only by a chance collision of 31-bit seeds."

## 10. Small text (nit)

- The brief's commit message says "X310 run 2 checkpoint". It should say run 3.
- The brief gives "about 2 CPU-h" for the second look of `tmle:cs`. At 0.3 CPU-seconds a draw it is about 3.
- The status line at the top of `two_fold.py` still says that all but `BlipProjection` is read. Add that round 2 is open.
- The declaration says that a refusal rests on five folds that were "never read at the present standard error". That holds for `tmle:ad` with the Super Learner. `five-fold-cvtmle` did read five folds with other learners.

## What I found in order

**Validity.** Reading the refit first does no harm. The new draws are independent of it, the gates and levels did not move, and each round spends its own error rate. The refit could only bias the design, and the design did not change.
If the last look is raised under finding 1, the refit drives that choice. That is sound, because no round-2 draw exists yet.

**Controls.** I resampled round 1's own control pairs at the present standard error. In `tmle:ad` the standard errors took the probe's ratios. In `tmle:cs` they took the mean ratio of 0.9926.

| control | returns its verdict |
| --- | --- |
| A/A, excess 0.08, exploding SE, blow-up and shift in `tmle:cs` | 40 of 40 each |
| A/A and excess 0.08 in `tmle:ad` | 200 of 200 each |

- The pilot's splits enter as deviations scaled to variance 1, so the pilot's old standard errors do not enter. The added noise scales with the drawn ten-fold `z`.
- Every control has a gate to move, and every gated fit has both sides. No `TMLE` fit failed or was withheld in round 1.
- No control makes the standard error too *small*, which is how the new excess arises. The gate reads `Var(z)`, so it sees both causes alike. I ask for no change.

**The present code gives the probe's rows.** Three draws of `tmle:cs` (seven fits each) and the two-fold fits of one draw of `tmle:ad` at this commit equal the probe's rows, although the library now refuses such fits. The study's exemption works, so no two-fold fit turns into a silent failed fit.

**Brief.** I compared it line by line with brief 5, which ran.
- Branch, checkpoint and folder names agree with each other. The stream names match the driver.
- Chunks per shard are right: 48, 656 and 500 chunks over four shards give 12, 164 and 125, together 301.
- The version line `0.2.12 1.9.1 1.2.10` matches this environment.
- The restore path copies `run.json`, `done.json` and the chunks back, and the driver accepts them when the key is the same. The STOP rules cover a refusal and a traceback.

## Not checked

- The full test suite, `mypy`, `ruff` and the docs build. The mutations ran against seven tests of the design module and not all 87.
- The sizing simulation that is being prepared.
- The real 50,000-resample bootstrap. All my simulations use the normal stand-in.
- The brief's shell blocks were read, not run. `claude/x310-run-3` does not exist yet, so the pin, the fetch and the push are open.
- Whether the present standard error is right in itself (PR #1257). The review takes it as shipped.
- The twelve expected failures in `test_two_fold_package.py`.
