# X94 S-d primary: reading (declared run, 2026-12-05)

Run: twelve shards at cleverly-tmle 336ce617d3, merged with `--merge` in the declared form
(Python 3.13.14, NumPy 2.5.4, SciPy 1.18.1, pandas 3.1.1, scikit-learn 1.9.1). Artifacts are
committed at cleverly-tmle 04b9844fd6, `tests/canonical/deep_ltmle_stack/`. The run fitted 3,600
property draws and 1,000 table fits, with no failed replicates. The shard results branches are
`claude/x94-sd-results-1..12`.

## Read against `sd-declaration.md` section 4a

| check | result |
| --- | --- |
| KS calibration (6) | all green, SE ratio 0.998 to 1.007, coverage 0.948 to 0.952 |
| KS bias (6) | all green, within 0.038 SD |
| XS1 coverage gate (6) | all pass, coverage 0.000 to 0.012 |
| declared shifts (15) | all hold (`shift_failures` empty) |
| JS calibration (6) | calibrated on 4. `conservative` on risk_always_t3 (1.058, 99% CI 1.028 to 1.090, coverage 0.964) and risk_always_t5 (1.053, 1.023 to 1.086, 0.961) |
| JS bias (6) | `within` on 5. `remainder_limit` on ate_t5: 0.218 SD; the paired JS − KS is 0.00541 (99% CI 0.00510 to 0.00572), matching JS's bias of 0.00550 |

**Outcome: registers.** Under section 4a, the stacked initial (`joint_initial="stack"`) can leave
experimental, with these limits stated:
- a conservative SE of up to about 6% at the always-treat risks;
- a learner-remainder bias of 0.22 SD on the five-step ATE at n = 2,000, attributed to
  `TDTransformer.full_path_ensemble()` as selected by the stack with the degree-2 quasibinomial
  `S` on this law.

Both stay red under `reporting`, with owner X94.

## Readings (no verdict)

- Five-step ATE bias in SD:
  - JI (network only) 0.52;
  - JSm 0.51;
  - JSn 0.28;
  - JS 0.22;
  - JS0 0.02.

  The stack cuts the network's bias by about 60%.
- The same SE excess at risk_always shows in JS0 (1.051 to 1.058) and in every arm on the
  estimated g, and not in KS. That traces it to the estimated mechanism.
- Table phase (JS, 1,000 fits): bias 0.21 to 0.22 SD on both ATEs and 0.18 on risk_always_t5,
  with coverage 0.935 to 0.953. This agrees with the property run.

## Left for after the pause (not started; Eric paused all non-study work 2026-12-05)

1. Red-cell owner rows for the two conservative JS rows and the ate_t5 bias row (roadmap "Red-cell
   owners", ledger regenerated).
2. Method-evidence page `docs/technical-reference/method-evidence/deep-ltmle-stack.md`, the
   evidence registry entry, and the support row leaving experimental.
3. The cleverly-tmle PR (docs-impact check; CI runs the full suite).
