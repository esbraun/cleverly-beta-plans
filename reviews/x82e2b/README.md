# X82 E2b probes

Scripts and logs of the DR-TMLE plasmode witness probes (cleverly-tmle #434, roadmap X82 E (e)).

| log prefix | script | env |
| --- | --- | --- |
| dr2_c{2,6,10} | dr2.py (law-M direction, outcome GLM on W1 and A) | N=500 C=c R=60 |
| dr2_n2k_c{2,4}, dr2_n4k_c2 | dr2.py | N=2000/4000 R=60 |
| dr3_n{2000,4000}_c{2,4} | dr2.py | R=200 |
| dr4_n{1000,2000}_c4_k{0,1} | dr4.py (index W1-W2, offset along W1+W2, outcome GLM on A only; k1 = correct GLM missingness) | R=100 |
| dr5_m16k / dr5_o16k / dr5_k16k | dr2.py / dr4.py / dr4.py KNOWN=1 | N=16000 R=40 |

Run: `N=... C=... R=... OMP_NUM_THREADS=1 PYTHONPATH=<cleverly-tmle>/src python dr2.py`.
