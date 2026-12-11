# H6 (heldout-6): plan A7 replacements, default network

- Machine: nproc 4, 15 GiB total, Intel Xeon @ 2.30GHz (GenuineIntel), torch 2.15.0+cpu, Python 3.13
- lscpu flags: fpu vme de pse tsc msr pae mce cx8 apic sep mtrr pge mca cmov pat pse36 clflush mmx fxsr sse sse2 ss ht syscall nx pdpe1gb rdtscp lm constant_tsc rep_good nopl xtopology nonstop_tsc cpuid tsc_known_freq pni pclmulqdq ssse3 fma cx16 pcid sse4_1 sse4_2 x2apic movbe popcnt tsc_deadline_timer aes xsave avx f16c rdrand hypervisor lahf_lm abm 3dnowprefetch cpuid_fault ssbd ibrs ibpb stibp ibrs_enhanced fsgsbase tsc_adjust bmi1 hle avx2 smep bmi2 erms invpcid rtm avx512f avx512dq rdseed adx smap avx512ifma clflushopt clwb avx512cd sha_ni avx512bw avx512vl xsaveopt xsavec xgetbv1 xsaves avx_vnni avx512_bf16 wbnoinvd arat avx512vbmi umip pku ospke avx512_vbmi2 gfni vaes vpclmulqdq avx512_vnni avx512_bitalg avx512_vpopcntdq rdpid bus_lock_detect cldemote movdiri movdir64b fsrm md_clear serialize tsxldtrk amx_bf16 avx512_fp16 amx_tile amx_int8 flush_l1d arch_capabilities
- tmle commit: 278c3f6e5fdd5b8e6357435ffb164dfa04b9fc1e (claude/x167-f1); plans scripts 54dfdfeac
- Start 2026-12-11 04:08Z, end about 05:55Z (one worker restart mid-run; run.py kept running, no cell rerun)

| cell | status | peak_rss (bytes) | wall (s) |
| --- | --- | --- | --- |
| held-n100000-p400-T5-R2-default-rss | completed | 4830347264 | 5962 |
| held-n5000-p100-T5-R2-default-b256-rep-rss | completed | 874672128 | 159 |

held-cells.jsonl is in each cell's parent copy under out (collect.py output, 2 records).
