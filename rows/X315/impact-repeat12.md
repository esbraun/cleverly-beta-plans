# X315 independent advisory repeat, first two groups

Needs remediation. One major remains after the fixes in
33ff757d423..1148fde3fe4. Static review against
[review one](impact-review1.md) and [review two](impact-review2.md).
No other blocker or major in the reviewed fixes.

P2 remains for rate ladders. property_reader.py:68–84,149–155,476,599–603
handles nonfinite calibration limits only. With two or three survivors,
a bootstrap resample can have zero spread. properties.py:1802 takes its
logarithm and lines 1629,1709 propagate the nonfinite value into the
empirical slope limits. Mark the affected rate decision inconclusive
without suppressing the reported-SE rate or an unrelated failure.
Add a short-ladder regression test.

## Remediation

P2 adopted at 9dcb7d0b0a7. Separate undefined short-ladder rate limits
from other finite endpoints and preserve exclusions. Require another
independent repeat.
