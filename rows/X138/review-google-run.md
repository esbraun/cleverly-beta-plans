VERDICT: not clear — 0 blockers, 6 majors, 3 minors

Correction after the reading: it first counted finding 1 as a blocker, because its instructions wrongly called the plans repository private. The repository is public, so the clone in the brief needs no sign-in and finding 1 falls. The last point of answer (c) changes with it: whatever is pushed, the sealed records included, is public.

Reviewed `a1a67f9b` against `d036b844`. Row filenames below are relative to `rows/X138/`.

## Findings

1. **Withdrawn, see the correction** — `brief-calibrate-google.md:42-45`, `guide/study-vm.md:12-21,119-122`. The VM gets an HTTPS clone command for private plans and no GitHub read access. The guide assumes public code and forbids copying user credentials. Stage the required inputs from a pinned, reviewed plans commit on the operator side, transfer privately and verify the digest before setup. Keep Git access on the operator.
2. **Major** — `tools/study_vm.py:27,38,66-68,192-196`. Bare `timing` passes the label guard. The shard suffix makes `study-timing-s1-of-1` match the premium prefix. The stub saw a 24 h template launch without STANDARD and a $10.08 estimate. Reject both `timing` and `timing-*` and test the bare label.
3. **Major** — `tools/study_vm.py:124-134`. Default argument abbreviation made `row --t --hours 24 --launch` request STANDARD. Even `--launch` can be shortened. Set `allow_abbrev=False` and test that abbreviated switches fail before reservation.
4. **Major** — `tools/study_vm.py:41-61,173-177`. Existing settlement matches by name across operations. With a reused name, a prior month's delete and a newer insert missing its delete produced −23 hours, a $9.66 credit at the timing rate. Keep the reservation for ambiguous or out-of-order histories and match operations to the reserved instance.
5. **Major** — `tools/study_vm.py:72,176-177`, `guide/study-vm.md:30-36`. A runner still using d036b844 prices every ledger hour at $0.13. It counts a 24 h timing reservation as $3.12, understating spend by $6.96. Require all operators to update before the first timing reservation and retire old launcher copies.
6. **Major** — `brief-calibrate-google.md:103-106,115-131`, `probes/p02c_calibrate.py:1150-1157,1848-1859`. STOP moves records into the attempt directory. Overlaying it leaves old checkpoint files in the branch. Early STOP can hash empty input with no sealed file. Refusals and tracebacks may have no hash. Mirror both directories including deletions, verify in the actual destination, and preserve incomplete runs with explicit missing-file status.
7. **Major** — `probes/p02c_vm_checkpoint.sh:13-24,32-36`, `brief-calibrate-google.md:89-106,127-132`. A failed copy returns before logging, so an old exit 0 can look current. A partial upload of fixed label `final` cannot simply be overwritten. Log every failure, require a fresh complete pair, retry under a unique label and retain the VM until verified.
8. **Minor** — `brief-calibrate-google.md:30-33`, `tools/study_vm.py:70-71,189-192`. A failed create already reserved the name. Even zero settled hours block reuse. After checking the fleet, give a zone retry a fresh label and update the VM and snapshot names.
9. **Minor** — `brief-calibrate-google.md:76-77,126-138`, `probes/p02c_calibrate.py:1969`, `plan-a1-rev7.md:471-473`. Match the prefix `IDLE PASS:` with metrics. Delete after a second failure. Explicitly compare start/end CPU strings and flag changes as ineligible for fitting.
10. **Minor** — `plan-a1-rev7.md:154-160,453-455,475-479`. The 1.37× observation concerns earlier sessions. It cannot establish universal 3× coverage. Describe SPREAD as an allowance and qualify the pace threshold by burn-in and overhead.

## Answers

- **(a)** Yes for a fresh attempt on one machine (`plan-a1-rev7.md:16-27,88-109,187-205,266-267,393-395`). Faster fits generally increase repeats per window. At 0.6×, 14.08 × 0.6 gives 8.45 h of work, roughly 17 half-hours. Only estimable plus discarded windows count toward eight. Certain exclusions plus discards must exceed 25%. Fewer than eight disables that stop. Connectivity, V1 and raw checks still apply.
- Four cores accommodate 1/2/4 in one window. Common scaling preserves within-triple ratios, though differential contention remains untested. Projection uses observed block 1 pace plus 0.5 h reserve and trims against 18 h. A longer burn-in lowers the 1.19× break-even pace (`probes/p02c_calibrate.py:1770-1809`). No AMD-specific design break found.
- **(b)** Yes, see 2–5. With unique names and the updated launcher, mixed rates carry forward correctly. Ordinary 13 h, timing 25 h and two-shard timing requests failed.
- **(c)** No. Also include the guide's ready, SSH, verification and deletion commands. Checkpoints and status consume other CPU during fits. At 5%, a 60 s tail allows just 3 CPU-seconds. Measure checkpoint overhead before idle and avoid overlapping checks (`probes/p02c_calibrate.py:1604-1618`).
- Status replays progress and the log suppresses sealed timings (`probes/p02c_calibrate.py:1588-1591,1822-1840`). Git pushes make raw records readable to repository readers and PR diffs can display them. Confirm private access, disable text diffs for sealed records before the first push and avoid diff views.

## Offline checks and limits

- `git rev-parse HEAD HEAD^` ended with `d036b844b7305aac48c214282ae3ff09081fd017`. Scoped `git diff --stat` ended with `6 files changed, 288 insertions(+), 149 deletions(-)`.
- Python 3.13 from plans, `python -` with filtered `unittest` suite for `tools/test_study_vm.py` ended with `Ran 8 tests in 0.077s` and `OK`. Skipped the temporary Git commit test at lines 96–118. Verified `cleverly.__file__` under `tmle/src` both times.
- `python -` with stubbed CLI, settings, hold and month, plus reserve/settle probes ended with `after 24 timing + 12 Spot 38.36` and `stale delete {'study-timing-row-s1-of-1': -23.0}`.
- Windows Git Bash `bash --noprofile --norc -n rows/X138/probes/p02c_vm_checkpoint.sh` exited 0. Syntax only. No network, cloud execution, VM, real template or pricing validation, upload, calibration or sealed-file access.
