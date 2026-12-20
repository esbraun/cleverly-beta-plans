# D · Which target receives the percentile bootstrap label

Hold for independent preflight and coordinator release on a clean plans revision with the dispatcher wired. Use library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. [Fixed probe](../probes/D/boot_targets.py). No study regeneration, Monte Carlo comparison, interval calibration, or repeat of an earlier draw.

## Comparison

One n = 1,000 sample of the finite point law in `tests/discrete_law.py`, seed 78035. Four fresh in-sample TMLE calls in order, each with a single target, saturated CellMeans learners, the same data and fit seed 78036, nominal 95% percentile inference, 200 requested refits, one job and simultaneous bands off. Only the requested target changes. The random resampling is part of the public operation.

* **ATE** is the measured positive anchor. Expect T01.binary with supported analytic and bootstrap readings. See `tests/studies/canonical_full_refit_bootstrap.py:48–55,81–91`, `full_refit_bootstrap_properties.py:268–298` and `tests/canonical/full_refit_bootstrap/properties.csv:6`. The other bootstrap mean checks use longitudinal laws.
* **ey0 and ey1** are the two questions. The same P1 key applies to each level and to ATE (`src/cleverly/_support.py:1904–1907,3015–3032,3463–3477`, `_support_rows.py:346–355`). The support call in `inference/results.py:2001–2037` lacks a target name. Look for separate calibration evidence or an explicit restriction before claiming unqualified extrapolation. The ordinary means at `tests/canonical/tmle3/summary.csv:5–6` concern a different interval. An additive error common to both means cancels from the difference.
* **RR** is a planted out-of-family control. Expect analytic support and an experimental bootstrap citing the P1 restriction. A mixed request would change the family set of the whole fit. The classifier tests at `tests/unit/test_support_review_fixes.py:252–283` do not test the individual means.

Require one named estimate per call, analytic support on T01.binary, influence-curve status, alpha .05, empirical standardization error at most 1e−8 for each point and reversed-arm error above 1e−5. These checks distinguish the requests. Require all 200 finite draws with zero failures, finite ordered limits, percentile interval, no diagnostic, floor or boundary flags, and matching object/export labels and limits for any affirmative interval. Inspect both summaries, reasons, limits, citations and every warning. Retain refusals, exceptions or missing fields as such. A failed anchor or control makes the affected comparison inconclusive. A qualified warning or withholding refutes a silent extension on that call. An unqualified supported level requires separate challenge against all applicable evidence before numbering. Keep EFA-024 (number of refits) separate.

## Mechanical capsule

After preflight use the [VM guide](../../../guide/study-vm.md), one fresh private eight-vCPU, 32 GiB GCP VM, a one-hour lease, unused prefix, preview, slot and spend checks. From this audit directory on the approved plans revision run

```bash
bash briefs/short.sh support-boot-targets "$REV"
```

The coordinator adds the job to the process-group cleanup list and dispatches only

```bash
one boot-targets runs/evidence/boot-targets 600 -I probes/D/boot_targets.py "$root"
```

The support prefix enables the test fixtures. Use the locked dev environment, Python 3.13, single native threads and the 3 GiB available-memory stop. Expect a few minutes, with a 600-second probe timeout. Keep the session active and poll in the foreground every few minutes to completion. Verify both archived packets, hashes, zero exit, empty stderr, clean library tree, no surviving processes, and six JSONL records (start, four requests, end). Inspect exceptions independently of exit status. Preserve `runs/wave-support-boot-targets.txt` and `runs/evidence/boot-targets.{jsonl,status,stderr,time}`. The coordinator commits and pushes verified checkpoints, including partials, to the audit branch. After interruption reconcile existing records first and resume only unstarted work under separate review. No replacement seeds, repeated calls, or other fits. Verify VM and disk removal.
