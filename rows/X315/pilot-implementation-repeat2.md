# X315 second independent driver repeat

Pass. No blockers, majors or minors on 16e98f3f6fd..c7f6f61e36b. Static
review of the [two remaining findings and fixes](pilot-implementation-repeat.md).

- Major 2 resolved. fits.py:137–159 isolates nonfinite fits, retains errors
  and timing, and records the original reason even when the diagnostic
  fails. run.py:135–165 publishes and replays that reason.
- Minor 2 resolved. controls.py:121–131 and records.py:178–204 restore
  declared fit order before choosing the first error on publication and replay.
- test_x315_safety_driver.py:352–411 covers nonfinite guarded, M1 and
  diagnostic fits, corrupted diagnostic reasons and simultaneous failures
  through checkpoint recovery.
