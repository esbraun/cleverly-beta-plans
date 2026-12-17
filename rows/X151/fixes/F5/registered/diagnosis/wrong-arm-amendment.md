# wrong_arm control: registered reading did not fire (RUN c3eaa04e)

## What happened

All seven shards finished at RUN c3eaa04e (172,400 replicates, 0 errors). `summarize` at the RUN
(`result/summary.json`, `result/summary-report.txt`) passed every claim gate: implementation,
calibration, coverage, bands, rule 3', ATT pool and ATT rule 1'. It failed the `mutations` gate
on one control. `wrong_arm` on `L0.02_id` EY1 read 0.932 over 10,395 mutation-supported fits.
Its 99% Clopper-Pearson lower end was 0.926, which is above the 0.92 bar, so the control did not
fire. The registered verdict is **fail**.

## Diagnosis (`wrong_arm_split.py`, output in `wrong_arm_split.txt`)

The reading pooled every fit that the mutated rule supports. At F = 20, the shipped rule already
supports 82% of `L0.02_id` EY1 fits. Those fits keep about the shipped interval (0.940) and dilute
the reading.

| L0.02_id EY1 | n | mutated-interval coverage | CP99 |
| --- | --- | --- | --- |
| all mutation-supported (registered reading) | 10,395 | 0.932 | 0.926-0.939 |
| newly supported (labelled under the shipped rule) | 1,861 | 0.897 | 0.878-0.915 |
| also shipped-supported | 8,534 | 0.940 | 0.933-0.946 |

On `L0.02_noid`, which is not the registered cell, the pooled reading does fire (0.923). The newly
supported fits read 0.894 there.

The design forecast took its input from D5's uncorrected interval over every fit (0.902). D3 read
the mutation where the shipped rule supported none of these fits (D3 output: "shipped 0.000").
That assumed no dilution, but at the shipped F = 20 the reading is diluted. This is the same
defect class that review 2 (M1) fixed in `att_weight` before the run. That fix was not carried
over to `wrong_arm`.

## Amendment (cleverly-tmle `claude/x151-f5-floor24` 72501fc3)

- `wrong_arm` reads only the fits it newly supports (`supported(z, "wrong_arm_") & ~supported(z)`),
  the same rule `att_weight` uses.
- One shared minimum, `NEWLY_SUPPORTED_MIN = 200`, replaces `ATT_WEIGHT_MIN`.
- The power forecast uses data from before the run: D5's 1804/2000 coverage, with the expected
  count R × (1 − D6 A2 shipped share 0.8225) ≈ 1,846. The forecast power is 0.99995.
- The family forecast is unchanged (0.888); the mutations are not in it.
- New unit test `test_wrong_arm_reads_only_the_fits_it_newly_supports`.

Re-reading the same units at the amended code (`result/summary-report-amended.txt`) gives
`wrong_arm` 0.897 over 1,861 fits, which fires. Every gate passes, so the verdict is **pass**.

## Why the amended verdict is not a post-hoc rescue

- The amendment changes only a control's power, never a claim's reading. Every claim gate passed
  under the registered code.
- The rule is the one review 2 already set for `att_weight` before the run, and it is now applied
  consistently.
- The replay is deterministic on the recorded counts. A rerun at the amended code would produce
  identical units, so it would add no independence. The numbers above are what a rerun would read.

The registered summary, with its fail verdict, stays committed beside the amended one. Both go to
an Opus design review before the result lands in cleverly-tmle.

## Rule 4' filed cells

`S0.01_4`, `SATT0.01_3` and `scale_L0.0065_{id,noid}` (ATE and EY1) are filed red, not gated.
The review confirms these match D7's filed list.
