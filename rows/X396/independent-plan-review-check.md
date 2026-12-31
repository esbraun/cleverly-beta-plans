# X396 and X384 independent plan review check

1. **Major, confirmed.** Main passed the thin floor. §5 adds three fault laws, all shown fits, paired main controls, decision errors, power, seeds and cost.
2. **Major, confirmed.** §§1, 2a.2, 3–5 and 7 include supported static differences above .3, a boundary test, user effects and named study draws.
3. **Minor, confirmed.** §§2a.3 and 7 compare lengths with main's median, first split and the true first-order benchmark. The maximum is 298 at index 24.
4. **Minor, confirmed.** §§3.4 and 4E require the loss notice on derived differences for one split and a median. The seed-4 magnitude differs here, as detailed below.
5. **Minor, confirmed.** §§3.3–4 and 4D use the stored base for a direct two-name band's critical value and full SEs for width.
6. **Minor, confirmed.** §5 gives the approximate ratio uncertainty and the fresh confirmation rule before the screen runs.

## Checks run

Verified the library import from the source checkout at `145084bb` with Python 3.13, bytecode off and one numerical thread.
Read the split and median paths in inference/influence.py:2887–2934,3113–3187,6182–6230,
results.py:1100,1794,1852 and multiplier.py:1537–1556 against the probes and study declarations.

- [fault.py](evidence/fault.py) on development root 39638971, indices 0–119, used main fits and recomputed intervals in memory.
  [All ten comparisons](evidence/fault.txt) showed 120 intervals each. Main hit 85–101, skew alone 87–101, repair 117–120.
  At least one split added variance in 18–120 fits per comparison. Peak 257 MiB.
- [limits.py](evidence/limits.py) gives [exact binomial tails](evidence/limits.txt).
  At 1000 shown require repair ≥942 and main ≤881. At .98 and .86 coverage, paired power exceeds .976.
  At the respective boundaries the first decisions clear with probabilities .0208 and .0278.
  A normal approximation gives ratio limits near 1 ± .044. The screen costs about 1.68 CPU-hours plus up to 5.05 for confirmation.
- [static.py](evidence/static.py) replayed [66 fits](evidence/static.txt), replicates 0–2 of the 22 sets in §5.
  Six changed, all law D dynamic, SE unchanged and length ×1.0050–1.0056. No additional moving cell. CPU 88.5 seconds, peak 359 MiB.
- [witnesses.py](evidence/witnesses.py) found [static correlations](evidence/witnesses.txt) .4043–.4085 with zero additions and supported inference.
  The upper endpoint moves from .051063 to .051125. Two-decision length factors were 263.14 and 297.93 at indices 2 and 24.
  Main gave 1.15% and 1.08% of benchmark. Direct band critical values were 2.201 and 1.960.
  Both subtractions gave the same point at one and five splits. Both inputs had positive additions in every split.
- Reran [two.py](evidence-review/two.py) with probes on the import path. Its printed number is √T.
  [Here](evidence/two.txt) it was .005691 versus [.004925](evidence-review/two.txt) in the review.
  Adding T to .001098² gives SE .005796. I could not isolate the difference. The reviewer can choose which illustration to keep.
  The test computes T from the fitted arrays.
- git diff --check passed. python tools/plans_check.py returned 0 errors and five warnings for unavailable archive commits.

## Limits

The new screen seeds remain unused. The implementation and R comparison were outside these checks. The 222 support cases and ordinary and thin summaries were read from saved output.
Git marks the four affected studies' replicates.parquet and property-replicates.parquet and adaptive-iptw-repeats' sizing-replicates.parquet
absent (S). This prevents counting changed hits across all recorded draws, including sizing, or recomputing the full verdicts.
The other replays sample only the named cells. Unreplayed gates and floors remain unchecked.
