# X314 route driver and reader implementation review

Static review at plans `26a7a10e5e63` against [availability](route-availability.md).
Two majors and one minor. Fix before smoke and repeat on the changes.
Existing hold unchanged. No Python, probe or study run.

## Majors

1. **A failed attempt can disappear on resume.** In `route_driver.py` lines
   218–238 an unexpected worker, validation or publication exception leaves
   only a key in a transient list. Its cause is discarded. A restart sees
   the same gap as an unstarted task and can produce a complete report
   without evidence of the failure. Ordinary captured refusals are safe.
   Persist a sanitized failure marker with phase, role, key, stage and
   exception class or digest, preserve the log even if publication fails,
   and require diagnosis before retry. Test a failed future among successes,
   draining and retaining the successes, then reopening the snapshot.
2. **The one-thread setting is incomplete.** `route_driver.py` lines 37–40,
   87 and 107–111 omit `CLEVERLY_THREAD_LIMIT`. At C `26a892ca2a3`,
   `tests/__init__.py` lines 13–17 preserves an inherited value and applies it
   to the imported library. A value of 4 can override the five native limits
   inside fits while producing the same manifest as 1. Require 1 before
   spawning, bind it in the manifest and brief, and test conflicting ambient
   settings and changed metadata on resume.

## Minor

3. **Count a returned band independently of marginal inference.**
   `route_compare.py` lines 102–115 ignores any band when
   `supplies_inference` is false. At C, `inference/multiplier.py` lines
   1380–1401 expressly includes `out_of_range_plugin` in identity bands.
   If that status persists and a returned band disappears, the change is
   listed but the band loss count is zero. Check band availability directly
   and test that transition. Keep withheld marginal SE and CI unavailable.
   The existing withheld-inference fixture leaves the old band present.

## Checks

Verified all three library trees share the four study blobs and lockfile
pinned by the driver. Separate spawned pools check import roots before and
after each capture. Publication uses a flushed temporary file and no-clobber
link. Resume checks filenames, canonical bytes, role, settings and key.
The reader separates unmatched inputs, compares each baseline, and counts
losses and gains by key without cancellation. Smoke checks 18 triples and
full checks 360, comparing overlapping records separately. Report exit zero
means pairing completed. The brief must still stop for independent smoke
review, including warnings and baseline discrepancies, before full collection.
