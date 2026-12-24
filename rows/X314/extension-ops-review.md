Queue as is for operations. Blockers 0, should-fix 0, nits 1. No declaration changes.

| Development cell at n = 8,000 | Fresh draws | Pilot pass probability | Control power | Expected smallest inner cell / minority |
| --- | ---: | --- | --- | ---: |
| D, paired EY1 and ATE | 6,400 | No gate | No control gate | 480 / 96 |
| W, paired EY1 and ATE | 6,400 | No gate | No control gate | 480 / 96 |

Joint pass probability is inapplicable. This is a precision extension under extension.md. The expected counts are 8,000 x .8 x .3 x .25 and one fifth of that. Registration and the independent statistical review remain separate.

### Evidence

Static review of plans ebc779517d07..ad5135b03564 and library e8935ffeb594. No cloud calls, imports, study tests, simulations or fits. Library references below are under tests/studies/ with the prefix drtmle_sparse_support.

- **Pinned inputs and API.** pilot.sh lines 14–51 and 69–89 select the harness commit, isolate the prior from output and pass --prior for both phases. Git tree enumeration at 11b74042d4ff returned 4,002 prior files. _extension.py lines 11–69 and 78–126 bind both prior hashes, schedule, run, row validation and complete draw digest. pilot_records.py lines 37–65 use the same schedule, environment, manifest and validator, hashing the original summaries separately. The reference must match after replacement.
- **Durability.** The core .py lines 268–295, 472–511 and 596–640 publish via flushed temporary files and replacement, validate existing draws and execute only missing keys. pilot_records.py lines 68–107 and 300–355 freeze terminal presence first, skip temporary files and require complete smoke with pilot. Two laws times two smoke draws plus manifest and summary give 6 files. Pilot adds 12,800 draws and two files for 12,808 cumulative. Five digits fit indices 0 through 6,399. At 165 draws/minute, fit time is 77.6 minutes. The 20-minute checkpoint interval allows margin against the hourly requirement. Actual transfer and aggregation times remain unmeasured.
- **Exit and transfer.** pilot.sh lines 89–138 use a success marker after a clean driver exit, separate observation from packaging, and issue a receipt only after two create-only writes. A stopped process retains code 11 even on backup failure. A live upload cannot authorize completion. The 120-second observation plus 600-second transfer and 10-second grace leave 170 seconds within the 900-second allowance. extension-brief.md lines 78–80 and 112–139 require terminal verification, reconciliation across attempts and restore into empty output.
- **Operator checks.** pilot_records.py lines 234–355 and 371–428 bind original evidence, fresh and pooled sizes (6,400 and 6,800 per law), bypasses (20 and 40), projection size, diagnostic paths and exit totals to the report structure from _confirmation.py lines 124–182. The operator checks canonical bytes and cumulative Git blob identities before pushing. A failure file blocks staging. The VM validates rows. Neither operator verification nor restore repeats the statistical analysis.

### Nit 1

pilot_records.py lines 254–259 require the descriptive_checks key but accept an empty object, as illustrated by test_pilot_records.py line 234. _metrics.py lines 311–315 supply yield, all_calibration and unlabelled_calibration for both laws. Optionally require those three Boolean fields and exercise a missing key in the synthetic fixture. The pinned producer already supplies them and the receipt protects the transferred bytes. No gate, sample size, schedule or declaration changes.

## Remediation

| Finding | Decision | Change |
| --- | --- | --- |
| Nit 1 | Adopted | 0db27622f711 checks all three Boolean fields. Five synthetic checks passed, including missing and integer-valued fields. No scientific or declaration change. |
