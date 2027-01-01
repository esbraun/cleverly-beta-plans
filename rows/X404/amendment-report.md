# X404 rev 2

**Verdict** One major and three minors confirmed and addressed in the plan. Ready for independent recheck. No Google job pending.

**Rule** Recognize exactly opposite nonzero weights on two inputs with zero constant. Keep the risks unscaled, subtract before multiplying and store one factor on the difference. Choose the method from unscaled inputs and scale the limits and hidden variance once.

**Impact and evidence** The original 60/60 endpoint changes remain S3. Both patched copies passed 120 review comparisons, 300 random pairs and the copy probe. The patch alone switched at correlation .3 for 9 of 46 scale checks. Using unit variance for the decision passed all 138 cutoff checks on each source.

**Hard cases and merge order** At spacing 5 the normalized lower limit changed from -.17652948 to -.23524291. Equal first visits need exact cancellation. Shared rows exposed a doubled variance addition of .001316766 instead of .000658383. Both source patch orders apply cleanly. Merge interval-reference first to fix that double count and protect pooled endpoints.

**Studies and limits** The previous census projects 0 of 253 studies moving, 0 CPU-hours. No new study. The original shell and files were gone, so I rebuilt them. I tested source copies and a separate cutoff correction, not the complete amended implementation or full suite. The copy inventory includes static checks. Raw study draws were absent. No commit or push.

## Commands and last results

- Start date -u gave Fri Jan  1 19:25:42 UTC 2027.
- git clone --filter=blob:none --no-checkout and sparse checkout restored ab7b9df6a and c0033762a. uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project ended with + wcwidth==0.9.4. Import resolved to BASE.
- git fetch origin 281d74590678eee1fc7c63b21f066eeef807c91f and checkout gave HEAD 281d74590. git fetch origin codex/interval-reference gave c285abc5d4488062ffb05178a2c2b691322110fe.
- Stopped a slow git archive and reconstructed the branch source from the 24 changed paths. git apply one-factor.patch succeeded on both copies. Reverse-order git apply --check succeeded.
- python review/units.py gave 120 matches per copy, largest gap 2.22e-16. python review/boundary.py gave 126 MOVER, 174 skew-t, bad 0. python review/replay.py on the branch gave gap 8.33e-17.
- python probes/factor.py ended with refit, draws and report 3. python probes/cutoff.py ended with unscaled decision passed. python probes/reference.py on the branch ended with normalized limits [.16230919,.49618929] and pooled refusal True.
- GitHub and the Python package index and its file host supplied the repositories and locked dependencies.
- End date -u gave Fri Jan  1 19:37:31 UTC 2027.

