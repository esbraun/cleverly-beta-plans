# ensemble-n2k: partial record

Spec `ensemble-n2k.spec.json` (`full_path_ensemble`, n = 2,000, p = 100, 10 folds, `n_jobs=1`).
The cell was stopped after its first timed fit, when the plan was ready, so no `record.json`
exists. From `ensemble-n2k.markers.jsonl`: fit0 took 1,061 s end to end (RSS 265 MB at start,
594 MB at end), against 439 s for the default network (`default-n2k.record.json`), about 2.4x on
the same loaded machine. One fit, not a median of 3: indicative only. The X167-F1 check cells
(change 11) measure the ensemble at 10k under the audit plan's timing rule.
