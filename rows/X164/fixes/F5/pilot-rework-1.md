# X164-F5 pilot rework 1: `cumulative-bound-rate`

The first pilot ran at cleverly-tmle `3c204177`. `pilot` proceeded. `pilot_c4` did not proceed,
but no stop rule fired: `proceed` was false only because its multipliers did not match. Its rows
and checkpoints are on `claude/x164-f5-ckpt` at `bf346cb0`
(`runs/cumulative-bound-rate/pilot.tar.gz`). This rework revises the design at cleverly-tmle
`7ce607ec` (`claude/x164-f5`). It changes the decision rules only. Nothing is refitted, and the
runner rereads the pilot's rows.

## What the pilot showed

- **`pilot` (C1, 32k, against ref).** It proceeds. Scaled MCSE_pair: coverage 0.0016, SE ratio
  0.0021, bias 0.0020, all below eta/2, so C1 and C2 keep m = 2/2/2.
- **`pilot_c4` (C4, 8k).** `proceed` was false only because the multiplier rule's values (3/2/3)
  differed from the declared 2/2/2:
  - Coverage called for m = 3: its scaled MCSE_pair, 0.0033, exceeds eta/2. That is a real
    reading, and C4 now declares 3 on coverage.
  - The bias MCSE_pair against old read 0.036 (scaled), which called for m = 3 on the bias. That
    was a defect, not noise. The delta method of |b| is singular at 0. Each arm's term carried
    sign(b), so on an estimand where the arms' biases straddle 0 the paired difference became a
    sum. With signed linearizations the value is 0.0024, and m stays 2. The per-arm bias MCSE of
    about 0.05 was correct.
  - The shown-coverage stop did **not** fire. It read only the contrast, where auto showed 7 fits
    and covered 7 of 7, and `pilot_c4-run.json` records `stopped: false`.
- **The gate change is a voluntary post-pilot design change.** The old absolute gate (shown
  coverage >= 0.925) and its stop read only the contrast. On never, which they did not read,
  auto's shown fits covered 9 of 11 (0.82), and ref covers about 0.90 over all draws there in
  sample at 8k. The gate could fail for a reason no bound causes. With 50-80 shown fits per check
  at R = 3000, its pass probability per check was 0.22-0.75, so the old design's joint pass
  probability was about 0.03-0.25, not the declared 0.96-0.98. The pilot motivated the change but
  did not force it.
- **The main run is not contaminated.** Pilot draws come from their own seed stream
  (`x164f5-pilot`), so no pilot draw is a draw of the declared run, and changing the design after
  seeing them spends none of the main run's data.

## Method finding (F5)

At n = 8,000 on `law5` in sample, `g_bounds="auto"` (0.0062) **withholds about 97-98% of the
intervals**. T2 (the IC-Kish flag) fires on nearly every fit, and the contrast inherits the
status. The plan's M5 assumption that about 99% would be shown was wrong.

The flag does not select the fits that under-cover. On the same draws, ref covers 0.902 where
auto withholds never and 0.818 where it shows (11 fits). For the contrast the figures are 0.953
flagged against 0.921 clear. The remaining under-coverage at 8k (ref about 0.90 in sample) is the
estimator's small-n deficit. The status neither causes it nor targets it.

Auto's shown intervals are close to ref's but not equal: SE ratio 0.963-1.0, estimate shifts up to
0.2 SE. No interval was discordant in the pilot.

## Changes (cleverly-tmle `7ce607ec`)

- **Signed bias MCSE_pair** (`relative`, `abs_bias`). Mutation witness:
  `test_the_bias_mcse_pair_reads_the_signed_bias_across_a_sign_flip`.
- **Multipliers per cell.** `RELATIVE_MULTIPLIER` has C1 and C2 at 2/2/2 and C4 at 3/2/2
  (coverage/SE ratio/bias). The C4 coverage MCSE_pair, 0.0033, exceeds eta/2 = 0.0025. The pilot
  compares the declared values per governed cell (`MULTIPLIER_STAGES`), and both stages match.
- **Shown-fit gate, paired** (`shown_gate`). At C4, on the draws where auto shows, auto's coverage
  minus ref's on the same draws must clear C4's relative coverage line. The gate is vacuous when
  nothing shows. The absolute shown coverage, with a Clopper-Pearson interval, and ref's coverage
  by auto's status are readings for every group with ref. (The re-review below demotes this gate
  to a reading.)
- **Pilot stop rule (3)** is now the main shown gate on the pilot's draws (`c4_stops`, rule
  `c4_shown_vs_ref`). On the first pilot's rows it reads 0 on both estimands and proceeds. (The
  re-review below withdraws it.)
- **Rereadable pilot.** A stage whose output holds `<stage>-rows.csv.gz` rereads it. It first
  verifies 2 keys by refitting them without the checkpoint, at rtol 1e-9 with timings excluded.
  On a difference it refits the stage into `refit-<head>`. `run.json` records `rows`,
  `fitted_head`, `verify_keys` and `verify_differs`. A local reread of the real pilot gave
  `reread` with `verify_differs` `[]`.
- Tests: 65 passed in `test_cumulative_bound_rate_design.py` and `test_longitudinal_bounds.py`.
  Ruff is clean.

## Joint pass probability

It stays about 0.96-0.98 after the re-review.

- C1 and C2 are unchanged from plan section 4.
- C4, from the pilot scaled to R = 3000:
  - At the point estimates the 12 relative checks fail with probability below 1e-6. Auto leads old
    by +0.010 to +0.023 in coverage and +0.044 to +0.054 in the SE ratio, and trails it by about
    0.008 SD in bias.
  - At a zero true difference they pass jointly with probability at least 0.9946.
  - The re-review leaves C4 with no other verdict. The shown-fit comparison is a reading and the
    C4 control is gone. Both had a failure probability of about 0, so removing them does not move
    the figure.
- The residual risk is the C4 bias against old. At the one-sided 95% lower bound of the pilot's
  difference (-0.018 SD), the normal approximation gives each of the 4 checks a failure
  probability of 0.16-0.23, and the 4 are correlated. That figure is conservative by about 2x.
  The arms share most of their Monte Carlo noise, and Delta is near -|d| only when both biases
  fall on the side where auto's is larger. A simulation gives 0.08-0.12.

## Runner brief

`runner-brief.md` now:

- runs at `7ce607ec`;
- pins `scikit-learn<1.10` (cleverly-tmle #1120);
- restores `pilot.tar.gz` from `bf346cb0` before section A;
- rereads `pilot` and `pilot_c4` and fits only `pilot_c7`, in 12-20 min on the runner's 4 cores;
- accepts in the pilot check rows that were fitted at the pushed head or rereads verified against
  the first pilot.

## Re-review edits (cleverly-tmle `634a64bb`)

- **Pilot account corrected.** The first pilot's C4 shown-coverage stop did not fire (contrast 7 of
  7, `stopped: false`). `proceed` was false only because of the multiplier mismatch. The gate
  change is recorded as a voluntary post-pilot design change, prompted by never (9 of 11), and the
  pilot's separate seed stream keeps the main run uncontaminated. The same correction is in plan
  section 4 (pilot operating characteristics).
- **Bias rationale.** The `relative` docstring, plan section 4 gate 2 and the sign-flip witness's
  docstring now give the reverse triangle inequality, Delta >= -|d|, and state that the bias row's
  `mcse` is the MCSE of the signed difference. The quoted C4 bias risk (0.16-0.23) is noted as
  about 2x conservative (0.08-0.12 by simulation).
- **The C4 shown-fit gate is a reading** (`shown_pair_reading`, verdict `reading`). Below 10 shown
  fits it names no line or margin. Pilot stop rule (3) is withdrawn. `pilot_c4` publishes
  `c4_shown`, which cannot stop the stage, and the brief's stop item 5 is marked withdrawn.
- **T2 selectivity is pre-registered** (`t2_selectivity`). The comparator readings now carry
  Clopper-Pearson intervals and MCSEs, plus a shown-minus-withheld difference with its MCSE.
  If, at R = 3000 and pooled over the estimators, auto's shown coverage has a CP upper bound below
  0.925, or ref's shown-minus-withheld coverage is below -2 MCSE, then T2 is not selective at about
  8k. The row then fixes T2 inside F5 before merge and does not defer it. Otherwise the docs say
  "not flagged", not "validated". Plan section 5 now notes that the 8k A1 split did not replicate
  on `law5`. On the first pilot's rows the reading is `not_refuted` on both estimands.
- **C4 old control dropped.** At 8k even ref's SE ratio (0.89 / 0.93) is below 0.955. The C1
  controls (old fails SE, ref passes) remain declared and tested.
- **Runner brief.** Polling is `--checkpoint-every 8 --max-minutes 9` with `timeout: 600000`.
  scikit-learn is pinned to exactly 1.9.1, and every `<stage>-run.json` now records `versions`
  (numpy, scipy, scikit-learn, pandas, cleverly). A new stop item 7 checks that scikit-learn
  reads 1.9.1. The head is now `634a64bb`.
- **Joint pass probability** stays about 0.96-0.98. The removed verdicts each had P(fail) of
  about 0, and the C4 zero-difference figure is now stated as "at least 0.9946".
- **Checks.** 66 passed in `test_cumulative_bound_rate_design.py` and
  `test_longitudinal_bounds.py`, and ruff is clean. A local reread of `pilot.tar.gz` gives `pilot`
  and `pilot_c4` `rows: reread`, `verify_differs: []`, no stop fired, `proceed: true`, and
  scikit-learn 1.9.1 in `versions`.
