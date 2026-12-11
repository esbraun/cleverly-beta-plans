# H5 results (heldout-5)

- Machine: 4 vCPU (`nproc` 4), 15 GiB, GenuineIntel "Intel(R) Xeon(R) Processor @ 2.10GHz" (family 6 model 207, KVM; flags: avx512f/avx512_bf16/amx_bf16/amx_tile/amx_int8 etc., full list from `lscpu` omitted here, capture on request). Clock differs from the original 2.30GHz; the brief at 85ca012 accepts any Intel Xeon clock.
- torch 2.15.0+cpu. Smoke passed (hwm_reset true, baseline 297 MB < before-reset 635 MB).
- Commits: tmle claude/x167-f1 278c3f6e5fdd5b8e6357435ffb164dfa04b9fc1e; plans 85ca01288.
- Run started 2026-12-11 04:09Z; finished by about 05:00Z.

| cell | status | peak_rss (bytes) |
| --- | --- | --- |
| held-n20000-p100-T5-R2-tiny-j4-rss | completed | 2811970560 |
| held-n20000-p100-T5-R2-tiny-j4-traced | completed | 2877163520 |
| held-n100000-p400-T5-R2-tiny-rss | completed | 4843859968 |
| held-n100000-p400-T5-R2-tiny-traced | completed | 4907741184 |
| held-n10000-p100-T5-R2-tiny-f2-j4-rep-rss | completed | 1575761920 |

run.py printed no walls (`wall=-s`). `held-cells.jsonl` from collect.py is included.
