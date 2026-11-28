# E2 second pilot reading (2026-11-25, pilot cae91ae0)

The fixed engine (stratified treatment default) ran 400 draws of each pilot cell with no failure.
Pooled by cell, the SE ratio and coverage are on target:

| cells | rows | mean SE ratio | mean coverage | mean standardized bias |
| --- | ---: | ---: | ---: | ---: |
| `cont_cf` static | 18 | 0.990 | 0.945 | +0.004 |
| `day_cf` static | 18 | 0.988 | 0.943 | +0.047 |
| `mechanism_correct` | 12 | 0.994 | 0.941 | +0.022 |
| `day_cf` rule | 12 | 0.937 | 0.930 | +0.078 |

The rule regime keeps a finite-sample deficit at n = 1,000 (SE about 6% low, a cause-1 bias of
about 0.13 SD), measured near 0.99 at n = 10,000 in the first diagnosis.

`pilot_refusals()` still refuses: read row by row, the 400-draw point readings put the family
pass at 0.001 to 0.025 for every rung. After the plan's remedy, which moves the three rows with
pilot coverage below 0.925 to reported, the pass is 0.13 at 2,400/1,600 and 0.50 at 3,200/2,400.
The per-row readings carry a coverage SE of about 0.011 and an SE-ratio SD of about 0.035, so a
60-row product of them is pessimistic. This is the same problem as the bootstrap pilot.

Read on the pooled values with each row's own bias, the pass is 0.20 at 2,400/1,600. With the
pooled bias it is 0.947, and 0.997 at 3,200/2,400. With the 12 rule rows reported, the static rows
alone pass 0.998 at 2,400/1,600.

## Options (cloud CPU-h at the pilot's seconds per fit)

| option | gated rows | rung | anchored pass | declared run |
| --- | --- | --- | ---: | ---: |
| A: gate every row, anchored readings | 60 | 3,200/2,400 | 0.997 | about 160 |
| B: report the rule rows | 48 static | 2,400/1,600 | 0.998 | about 122 |

Under B, rule regimes read experimental; that is plan 3.5.9's floors rule, which licenses rules
only if every rule row passes. Under A, rules can earn `supported`, and a red rule row would follow
the declared red-cell route. Both stay under the 200 CPU-h hold.

Either way, the `cont_cf` calibration row needs the declared 800-draw extension first: its plug-in
pass is 0.43, below 0.90. That costs about 12 CPU-h.
