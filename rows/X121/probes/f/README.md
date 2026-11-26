# X121 (f) probes

Run from a cleverly-tmle checkout with `.venv/bin/python`.

- `sweep_gen.py <variant> 200 260`: 60 draws of the page's law with the records' offset
  `3 + 2u` (A, the law at e671bb7c), `3` (B, the rev 2 law) or `3 + u` (C); ratio of the
  adaptive to the pilot-alone standard error, coverage, error. Outputs `sweep_[ABC].out`,
  summarized by `summ.py`.
- `sweepB_opts.py <seeds>`: law B, seeds 300 to 359; pilot alone, default, forced arm,
  controls-only and binary-outcome fits. Outputs `optsB1.out`, `optsB2.out`, summarized by
  `summ_opts.py` (from the plan review's scratch `summ.py`).
