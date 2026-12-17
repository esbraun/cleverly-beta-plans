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
That assumed no dilution, but at the shipped F = 20 the reading is diluted. The plan
(`plan.md:1784`) and D3 meant the mutation to be read on fits the shipped rule labels; at F = 20
the registered reading no longer meant that. Review 2 (M1) fixed the opposite defect in
`att_weight` (a control that fired when the mutation changed nothing), with the rule used here.

## Amendment (cleverly-tmle `claude/x151-f5-floor24` 72501fc3)

- `wrong_arm` reads only the fits it newly supports (`supported(z, "wrong_arm_") & ~supported(z)`),
  the same rule `att_weight` uses.
- One shared minimum, `NEWLY_SUPPORTED_MIN = 200`, replaces `ATT_WEIGHT_MIN`.
- The power forecast uses data from before the run: D5's 1804/2000 coverage (a proxy, now
  labelled so in the inputs; power is 0.62 if the input were 0.934, 0.996 at D3's 0.917), with the expected
  count R × (1 − D6 A2 shipped share 0.8225) ≈ 1,846. The forecast power is 0.99995.
- The family forecast is unchanged (0.888); the mutations are not in it.
- New unit test `test_wrong_arm_reads_only_the_fits_it_newly_supports`.

Re-reading the same units at the amended code (`result/summary-report-amended.txt`) gives
`wrong_arm` 0.897 over 1,861 fits, which fires. Every gate passes, so the verdict is **pass**.

## Deviation record

- **Registered verdict: fail (mutations).** It stands as the registered verdict.
- **Amended verdict: pass**, under a reading chosen after the result was seen. It needs Eric's
  sign-off.
- What the run showed: on `L0.02_id` EY1, the registered reading would not catch mutation 3
  (0.932 passes). Only the noid twin would (0.923, lower end 0.914).
- A fresh-seed rerun of the cell can't remove the post-hoc choice of reading. The 99% upper end is
  0.915, so noise is not the question. The rerun is optional, at about 0.5 core-h.

## Why the amendment is sound on design merits

- It changes what the control reads, not any claim's reading. Every claim gate passed under the
  registered code.
- The rule is the one review 2 already set for `att_weight` before the run, and it is now applied
  consistently.
- The replay is deterministic on the recorded counts. A rerun at the amended code would produce
  identical units, so it would add no independence. The numbers above are what a rerun would read.

The registered summary, with its fail verdict, stays committed beside the amended one. The Opus
design review is in `amendment-review.md`.

## Rule 4' filed cells and other readings

- Rule 4' filed `S0.01_4` (ATE, EY1), `SATT0.01_3` (ATT) and `scale_L0.0065_{id,noid}` (ATE,
  EY1).
- These do not match D7's list. D7's rule 4' was the Holm test alone. This study also needs a
  point coverage under 0.92, so `SATT0.015_3` (0.939), `SATT0.02_4` (0.931) and `mix6_noid` ATT
  (0.921) are reported, not filed.
- The `scale_L0.0065` filings were not forecast. They are filed as X151-F18 (major).
- `S0.01_4` reads under the plan's documented limit. That is added to X151-F16.
- D7's twelve-cell ATT pool fails D7's own rule 2' on fresh seeds: [F_att, 2F_att) reads 0.938,
  p = 0.00025, where D7 read 0.9414, p = 0.031.
  - Under E1 this pool is reported only. It holds the four filed k=6 and steep-tail cells
    (X151-F15, F16).
  - The gated eight-cell pool passes.
- `mix6_noid` EY0 reads 0.930 (lower end 0.918). It is reported only.
