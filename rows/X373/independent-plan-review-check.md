# X373 review check at ab7b9df6

Run probes/amend.py in isolation. Pairs give reported and hidden counts. Real measurements belong to independent-plan-review.md on Linux CPU torch 2.16.0.

- B1 confirmed by stub. Rev 1 sees native and reported 1 but leaves explicit MKL at 4. The review measured 4.03 cores and a training difference up to 4e-7.
- B2 confirmed by stub. The first getter in a fresh worker turns native 1 into 4. The review measured five misses in five threaded fits.
- B3 confirmed by stub. A fresh thread sees 2 during the adapter's block. Base serial exit leaves (4,1) and fresh (1,1). The review measured fresh (2,2) after rev 1 overlap.
- Major 1 confirmed by stub. Both visible checks pass at (1,4). Only the review measured actual training bits.
- Major 2 confirmed by stub. Late import in the learner yields five 4s then five 1s under rev 1, ATE .40834 then .46498.
- Minor 1 confirmed for the stub. A single scope misses the fresh-thread effect. No measured unknown provider warrants probing.
- Minor 2 confirmed by inspection of the zero threshold. Stub timing cannot price real setters. The review measured about .40 ms outer and .025 ms nested.
- Minor 3 confirmed by reading _core.py and _threads.py. The stub contradicts a single process count and shows why native coverage alone is insufficient.
