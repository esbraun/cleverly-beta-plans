F2 stage A C2 (5fe99ecb, 4-core cloud, BLAS 1 thread, harness point law, L0, one cold fit):
- n 600 x 10: 3.5-5.5 s (bcf54f01 10.5 s; f152f0ce 10.4 s)
- n 1,000 x 20: about 55 s quiet / 88 s loaded (f152f0ce 366 s; bar 120 s) PASS
- n 10,000 x 20: 653 s (part 1 4,101 s; bar 300 s) miss
- n 100,000 x 20: 2,133 s (bar 900 s) miss. Profile (2,257 s with cProfile): _RLoss moments 1,054 s (47%), WorkingDictionary.fit (screen) 575 s, homotopy paths 354 s, held-out loss 99 s, units 123 s.
Stage B gate (moments > 1/3 of overhead at 100k): MET -> stage B needed; plus the dictionary screen.
