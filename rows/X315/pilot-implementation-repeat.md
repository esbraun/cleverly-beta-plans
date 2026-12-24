# X315 driver repeat

Needs another review. No blockers, one major and one minor. Static review
of fbbda62f121..16e98f3f6fd using the [remediation table](pilot-implementation-review.md).

- Verified Major 1 at run.py:259–295 and Minor 1 at aggregate.py:317–349.
  Stopped runs cannot forecast. Ordinary post-prefix center mismatches and
  single fit errors now trigger one diagnostic.
- Major 2 remains open for nonfinite records. fits.py:155–159 serializes
  the entire draw first. A NaN center raises in records.py:175 before
  diagnosis. run.py:132–149,164 then saves an empty draw and skips replay.
  A nonfinite diagnostic can likewise discard the first error. Check JSON
  safety per fit, preserve a serializable version error and test both paths
  through checkpoint recovery.
- Minor 2. records.py:190–193 selects the first error alphabetically.
  When guarded and M1 both fail on law 11 this reports M1 first. Use
  declared fit order in publication and replay. Test both failures together.
