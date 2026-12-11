# X167-F1 job B: guard calibration results
Machine: cloud container, nproc --all 4, Intel Xeon Processor @ 2.30GHz, 15 GiB RAM.
Commits: plans 79a3ef6de; cleverly-tmle claude/x167-f1 b9e2509ff2b5858562f3bcb1376b4afae0fc50ff; torch 2.15.0+cpu.
Run: 2026-12-10 about 20:55Z to 21:35Z (finished cell dirs are the checkpoints). 41 of 41 cells ran, all status completed. Smoke: hwm_reset true, hwm_baseline 297 MB < hwm_before_reset 636 MB.
Walls are in each record.json (run.py printed wall=-s for the traced twins).

- `cal-n10000-p100-T5-R2-default-m1-j1-full-rss`: completed, peak_rss 867213312
- `cal-n10000-p100-T5-R2-default-m1-j1-rss`: completed, peak_rss 866242560
- `cal-n10000-p100-T5-R2-default-m1-j1-traced`: completed, peak_rss 952860672
- `cal-n10000-p100-T5-R2-tiny-m1-j1-rss`: completed, peak_rss 881160192
- `cal-n10000-p100-T5-R2-tiny-m1-j1-traced`: completed, peak_rss 994488320
- `cal-n2000-p100-T5-R2-default-m1-j1-rss`: completed, peak_rss 780218368
- `cal-n2000-p100-T5-R2-default-m1-j1-traced`: completed, peak_rss 864501760
- `cal-n2000-p100-T5-R2-tiny-m1-j1-rss`: completed, peak_rss 806154240
- `cal-n2000-p100-T5-R2-tiny-m1-j1-traced`: completed, peak_rss 888774656
- `cal-n30000-p100-T5-R2-default-m1-j1-rss`: completed, peak_rss 1027047424
- `cal-n30000-p100-T5-R2-default-m1-j1-traced`: completed, peak_rss 1105510400
- `cal-n30000-p100-T5-R2-default-m1-j4-rss`: completed, peak_rss 2804002816
- `cal-n30000-p100-T5-R2-default-m1-j4-traced`: completed, peak_rss 2888700928
- `cal-n30000-p100-T5-R2-tiny-m1-j1-rss`: completed, peak_rss 1083211776
- `cal-n30000-p100-T5-R2-tiny-m1-j1-traced`: completed, peak_rss 1206362112
- `cal-n5000-p100-T3-R2-tiny-m1-j1-rss`: completed, peak_rss 813301760
- `cal-n5000-p100-T3-R2-tiny-m1-j1-traced`: completed, peak_rss 895733760
- `cal-n5000-p100-T5-R1-tiny-m1-j1-rss`: completed, peak_rss 831451136
- `cal-n5000-p100-T5-R1-tiny-m1-j1-traced`: completed, peak_rss 929742848
- `cal-n5000-p100-T5-R2-default-m1-j1-b1024-rss`: completed, peak_rss 963788800
- `cal-n5000-p100-T5-R2-default-m1-j1-b1024-traced`: completed, peak_rss 1128292352
- `cal-n5000-p100-T5-R2-default-m1-j1-rss`: completed, peak_rss 813137920
- `cal-n5000-p100-T5-R2-default-m1-j1-traced`: completed, peak_rss 901394432
- `cal-n5000-p100-T5-R2-tiny-m1-j1-rss`: completed, peak_rss 839319552
- `cal-n5000-p100-T5-R2-tiny-m1-j1-traced`: completed, peak_rss 928555008
- `cal-n5000-p100-T5-R2-tiny-m1-j4-rss`: completed, peak_rss 2417213440
- `cal-n5000-p100-T5-R2-tiny-m1-j4-traced`: completed, peak_rss 2601643008
- `cal-n5000-p100-T5-R2-tiny-m5-j1-rss`: completed, peak_rss 873771008
- `cal-n5000-p100-T5-R2-tiny-m5-j1-traced`: completed, peak_rss 970215424
- `cal-n5000-p100-T5-R4-default-m1-j1-rss`: completed, peak_rss 824545280
- `cal-n5000-p100-T5-R4-default-m1-j1-traced`: completed, peak_rss 901185536
- `cal-n5000-p100-T5-R4-tiny-m1-j1-rss`: completed, peak_rss 844496896
- `cal-n5000-p100-T5-R4-tiny-m1-j1-traced`: completed, peak_rss 943616000
- `cal-n5000-p100-T8-R2-default-m1-j1-rss`: completed, peak_rss 850448384
- `cal-n5000-p100-T8-R2-default-m1-j1-traced`: completed, peak_rss 947691520
- `cal-n5000-p100-T8-R2-tiny-m1-j1-rss`: completed, peak_rss 846151680
- `cal-n5000-p100-T8-R2-tiny-m1-j1-traced`: completed, peak_rss 954146816
- `cal-n5000-p20-T5-R2-tiny-m1-j1-rss`: completed, peak_rss 715911168
- `cal-n5000-p20-T5-R2-tiny-m1-j1-traced`: completed, peak_rss 836915200
- `cal-n5000-p400-T5-R2-tiny-m1-j1-rss`: completed, peak_rss 1634091008
- `cal-n5000-p400-T5-R2-tiny-m1-j1-traced`: completed, peak_rss 1434955776