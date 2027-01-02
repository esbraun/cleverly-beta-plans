**X428 rev 2 is ready for independent review.** The Google study is pending. Mixed coverage remains a release risk. No change to the library or X424, no registered draws, commit or push.

1. **M1 confirmed.** On 450 fresh five-fold extrap fits, PAF covered 270 on BASE, 406 under rev 1 and 448 under rev 2. Empty groups improved from 121 to 163 of 163. The truth-slope comparison also covered 448. On 60 fits each, shared, unequal, 20 clusters, additive outcome regression and zero weights improved from 46, 45, 59, 53 and 52 to 60 each. Rev 2 keeps the old reach and also tries (d+zs′)²−(zs)² for empty PAF cuts. Draw 1 widened from 2.133 to 2.538. PAR stays unchanged.
2. **Cost.** At 10% events with good overlap, median PAF width was unchanged. At 2% with good overlap it rose 18%. At 5% with poor overlap it rose 26% and 43% for 200 and 50 clusters.
3. **Interface.** Adopted X424 rev 3 with distinct counts, cluster credit and optional noise on empty cuts.
4. **Mixed.** PAF covered 279/300, including 60/81 with both outcomes. If .930 is the true rate the study passes this gate with probability .4175. Keep the gate and name poor_overlap. Integrated cautions remain unverified.
5. **Unclustered comparison only.** X424 rev 3 versus the sum gave 435 versus 448 hits in 450, mean widths 7.144 versus 7.294 and median 8.053 for both.
6. **Google.** 15 cells, 4,000 fits each. Require 3,724 hits on production, fewer on controls. Added an isolated M1 control and reported ordinary widths. Budget 2.30 CPU-hours before overhead, reserve 4. No production result yet.

### Commands and last results

Start date -u — Fri Jan  1 22:44:57 UTC 2027. Sites used were GitHub and the Python package index.

- git clone --filter=blob:none --no-checkout, sparse checkouts — f53face3e and 520dbaed. git show — X424 at 7645563f, X428 review at 6b189bbf.
- uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project — wcwidth==0.9.4. Verified cleverly.__file__ on BASE.
- python amend.py with arguments in the review check — extrap 448, mixed 279, iid 448. Review replay — 24 paired bounds agree.
- python study.py smoke — CPU 8.272912749, conditional joint bound .995096051. Synthetic merge OK. git diff --check clean.
End date -u — Fri Jan  1 22:54:12 UTC 2027

