# X147 evidence kept after the row closed

Row X147 (Study API and data ingestion) closed on 2026-12-16. These files outlive it because findings X147-F1 to F13, the harness HOWTO and the X136 evidence file cite them.

- `coverage.md`: the plan's section 2 and 3 checklist with a verdict per item, C1 to C7.
- `promises.md`: the promises the audit checked.
- `probes/`: the probes the coverage file and the findings name, and the scale route `study_entry_route.py` and `att_route.py` (the harness HOWTO's route example). Run them with the cleverly venv. `probes/c45/` holds the 2026-12-16 C4/C5 probes; run each as `python <probe> <audit folder>` from the audit folder with `PYTHONPATH` set to it.
- `fuzz-2026-12-16/`: `fuzz.md` and `crosscheck.md` from the full X145 fuzzer and support cross-check on cleverly-tmle e211f7cd (n = 600, L0). Rerun with `python -m harness fuzz` and `python -m harness crosscheck --fuzz` for the raw lines.

The row's other files (progress, scope, findings review) are in git history before the close.
