# X164-F5 pilot rework 1: `cumulative-bound-rate`

The first pilot ran at cleverly-tmle `3c204177`. `pilot` proceeded and `pilot_c4` stopped. Its rows
and checkpoints are on `claude/x164-f5-ckpt` at `bf346cb0`
(`runs/cumulative-bound-rate/pilot.tar.gz`). This rework revises the design at cleverly-tmle
`7ce607ec` (`claude/x164-f5`). It changes the decision rules only. Nothing is refitted, and the
runner rereads the pilot's rows.

## What the pilot showed

- **`pilot` (C1, 32k, against ref).** It proceeds. Scaled MCSE_pair: coverage 0.0016, SE ratio
  0.0021, bias 0.0020, all below eta/2, so C1 and C2 keep m = 2/2/2.
- **`pilot_c4` (C4, 8k).** Two problems:
  - The bias MCSE_pair against old read 0.036 (scaled), which called for m = 3 on the bias. That
    was a defect, not noise. The delta method of |b| is singular at 0. Each arm's term carried
    sign(b), so on an estimand where the arms' biases straddle 0 the paired difference became a
    sum. With signed linearizations the value is 0.0024, and m stays 2. The per-arm bias MCSE of
    about 0.05 was correct.
  - The stop: auto's shown-fit contrast coverage was below 0.935. The rule guarded an absolute
    gate (shown coverage >= 0.925) that cannot be passed for a reason no bound causes. In sample
    at 8k the unbounded reference itself covers about 0.90 on never and 0.94 on the contrast.
    With only 50-80 shown fits per check at R = 3000, the gate's pass probability per check was
    0.22-0.75, and the old design's real joint pass probability was about 0.03-0.25, not the
    declared 0.96-0.98.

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
  by auto's status are readings for every group with ref.
- **Pilot stop rule (3)** is now the main shown gate on the pilot's draws (`c4_stops`, rule
  `c4_shown_vs_ref`). On the first pilot's rows it reads 0 on both estimands and proceeds.
- **Rereadable pilot.** A stage whose output holds `<stage>-rows.csv.gz` rereads it. It first
  verifies 2 keys by refitting them without the checkpoint, at rtol 1e-9 with timings excluded.
  On a difference it refits the stage into `refit-<head>`. `run.json` records `rows`,
  `fitted_head`, `verify_keys` and `verify_differs`. A local reread of the real pilot gave
  `reread` with `verify_differs` `[]`.
- Tests: 65 passed in `test_cumulative_bound_rate_design.py` and `test_longitudinal_bounds.py`.
  Ruff is clean.

## Joint pass probability

It stays about 0.96-0.98.

- C1 and C2 are unchanged from plan section 4.
- C4, from the pilot scaled to R = 3000:
  - At the point estimates the 12 relative checks fail with probability below 1e-6. Auto leads old
    by +0.010 to +0.023 in coverage and +0.044 to +0.054 in the SE ratio, and trails it by about
    0.008 SD in bias.
  - At a zero true difference they pass jointly with probability 0.9946.
  - The shown gate needs 10 or more one-way discordant intervals to fail, so its failure
    probability is about 0.
- The residual risk is the C4 bias against old. At the one-sided 95% lower bound of the pilot's
  difference (-0.018 SD), each of the 4 checks fails with probability 0.16-0.23, and the 4 are
  correlated.

## Runner brief

`runner-brief.md` now:

- runs at `7ce607ec`;
- pins `scikit-learn<1.10` (cleverly-tmle #1120);
- restores `pilot.tar.gz` from `bf346cb0` before section A;
- rereads `pilot` and `pilot_c4` and fits only `pilot_c7`, in 12-20 min on the runner's 4 cores;
- accepts in the pilot check rows that were fitted at the pushed head or rereads verified against
  the first pilot.
