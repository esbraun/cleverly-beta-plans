# Independent findings review of A

**A-003 confirmed, S2.** No revision needed. A contained no other S1 or S2 finding at `89752fc4889`.

I reran `probes/A/reading.py` (seed 7) on `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e` and the 0.2.11 wheel with Windows Python 3.13, `-B`, Agg and one thread each for OMP, OpenBLAS and MKL. Both gave an approximate risk ratio of 2.051475, an E-value of 3.520173 and a point (3.002088, 4.320616) on the estimate curve. By [Ding and VanderWeele, section 2, equation (1) and pp. 9-10](https://arxiv.org/pdf/1507.03984#page=7), the pair (3, 4.5) gives 2.077, enough to allow the null on this scale. The control (3, 3) gives 1.8.

The standalone report's first note and sensitivity guide explicitly allow unequal strengths. The short assessment omits that note. The quickstart at lines 253-257 gives a decision rule that excludes the unequal pair, reinforced by README lines 128-129. The approximation caveat does not correct this rule. Earlier findings X176-F10/F11 concern extreme inputs and standardization. The evidence on interval-limit coverage addresses a separate question.

Spot checks also support A-001 (S3) and A-002 (S4). `probes/A/catalog.py` returned `experimental RZ01` on the checkout, citing an unavailable arm count as documented in `inference.md:377-379`. The catalog's assurance conflicts with that override. Both installations gave an upper limit of 1.603531814, which rounds to 1.604.
