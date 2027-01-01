# X138 launcher repair

Finding 1 was withdrawn. Row references below are relative to `rows/X138/`.

## Launcher and regression tests

`tools/study_vm.py:20–33,146` reserves the timing namespace, requires full switches and rejects timing rates at or below Spot.
`tools/study_vm.py:45–94,196–198` checks the Pacific month, instance ID, target, completion and chronology. Ambiguous histories retain the reservation. Negative ledger hours block booking.
`guide/study-vm.md:30–38` requires every operator to update from main and retire old copies before the first timing reservation.

Before repair, the new tests in `tools/test_study_vm.py` showed the following with cloud calls stubbed.

- `:57` Bare `timing`, `--t`, `--la` and `--hou=24` all reached the month check.
- `:71` A stale delete yielded −23 hours. Mismatched, missing or ambiguous instance evidence settled 24 hours to one.
- `:92` An existing −23-hour entry gave credit instead of blocking the reservation.
- `:96` With the timing rate deliberately set to Spot, both new and carried timing hours passed. Normal mixed pricing already worked.

`tools/test_study_vm.py:15–56,96–108,173–235` confirms unchanged Spot shard names, USD 0.13/hour and 12-hour limit. Two three-hour Spot VMs show USD 0.78. One 24-hour timing VM shows USD 10.08. Adding 12 Spot hours leaves USD 38.36 of 50.

## Runner handoff

- `probes/p02c_vm_checkpoint.sh:10–63` logs UTC and exit status per copy and snapshot. Each final retry gets a unique create-only destination. Saves start hourly. The harness's 5% rule judges overlap.
- `brief-calibrate-google.md:22–132` checks billed spend against the USD 40 fleet stop, uses a fresh label for zone retries, checks readiness and SSH, requires `IDLE PASS:` with metrics and deletes after a second failure.
- `brief-calibrate-google.md:134–225,322–339` covers recovery, CPU comparison, verifying a fresh archive and checksum, deletion and disk checks. Changed CPU strings preclude fitting.
- `brief-calibrate-google.md:229–309` preserves incomplete records, hashes empty input for an absent file and marks it absent. STOP clears both branch folders before copying verified public files. Every push checks staging and the branch for sealed data.
- Only the sealed hash and size go to Git. Verify the unopened final copy in private project storage immediately. Keep the bucket copy until owner confirmation before 30-day expiry.
- `probes/p02c_calibrate.py:1154–1157,1843–1859` and `plan-a1-rev7.md:276–282,293–295,434–436` require no sealed file in Git. The owner restores it privately after freeze for `--final` (`brief-calibrate-google.md:311–320`).
- `plan-a1-rev7.md:154–161,455–457,473–481` limits the earlier comparison to those sessions, describes SPREAD as an allowance and qualifies pace by burn-in and overhead.

## Offline checks and limits

- `python -` with filtered `unittest` and verified `cleverly.__file__` under `tmle/src` ended before repair with `FAILED (failures=13)` and after with `Ran 12 tests in 0.147s` and `OK`.
- `python tools/plans_check.py` ended with `plans-check: 0 error(s), 5 warning(s)`. Five `archive/INDEX.md` commits were unavailable locally.
- `bash --noprofile --norc -n rows/X138/probes/p02c_vm_checkpoint.sh` and `bash -n` on 13 brief blocks exited 0 silently. Scoped `git diff --check` exited 0 silently.
- Skipped `tools/test_study_vm.py:149` because it creates commits. No network, VM, billing, transfer, live recovery, calibration or sealed-file access. No harness changes, commits or pushes.
- No open questions.
