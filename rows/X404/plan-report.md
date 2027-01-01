# X404 report

**Verdict** Ready for independent challenge. Keep S3. No Google job pending.

**Rule** Compute the signed risk difference in units of one spacing. Apply all existing unit-scale safeguards before multiplying the limits by the spacing. For longer sums retain every weighted risk and its covariance.

**User impact** All 60 ordinary two-arm comparisons changed endpoints on BASE when converted, with no zero-inclusion flips. This is conditional on that design. The proposed fix preserves the unit interval and changes the other units to match.

**Evidence** A known-risk law removed the entire 0.285038-day discrepancy. The fitted prototype also had zero gap. The hardest cases were spacings near one, 1e-180 and 1e140, which respectively switched rules, collapsed variance and overflowed.

**Studies** Zero of 253 registered studies projected to move. No rerun, 0 CPU-hours.

**Open question** Keep the fix specific to named grid functionals. A generic callback also switched, but its local derivative cannot certify global linearity.

**Limits** Five folds replaced the refused two-fold example. Only the interval prototype ran. The full implementation, extreme-unit storage, independent review and coverage remain unverified. Lean checkout omitted raw replicate rows. No external paper used.

## Commands and last results

- Start date -u gave Fri Jan  1 18:19:03 UTC 2027.
- git clone --filter=blob:none --no-checkout for both repositories, sparse-checkout set --no-cone and checkout gave HEAD ab7b9df6a and c0033762a.
- uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project ended with + wcwidth==0.9.4. Import resolved to the checked-out source.
- python probes/check.py gave [-0.8805275,1.2908396] vs [-0.9097309,1.1754788].
- python probes/frequency.py ended with 30 mismatches, median 0.002168, max 0.005567, 0 flips.
- python probes/unit.py ended with 0.0. python probes/truth.py ended with 0.2850378323804934 0.0.
- python probes/attack.py ended with bounded-fit SE 0.07473963299052848.
- python probes/studies.py ended with both grid horizons 5, moved 0.
- wc -lc gave 249 lines and 15244 bytes for plan.md.
- Network destinations were GitHub for both repositories, including one lazy object during plans status, and the Python package index and its file host for locked packages.
- End date -u gave Fri Jan  1 18:33:51 UTC 2027.

