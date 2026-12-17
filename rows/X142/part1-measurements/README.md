# X142 part 1 measurements (plan `../plan-part1.md` section 5)

Baseline: cleverly-tmle main `e211f7cd` (side A). Candidate: branch `claude/x142-part1` (side B),
cleverly-tmle PR #1184. Same 4-core, 15 GB cloud machine, same seeds, one cell at a time.

- `cells.jsonl`: H-S (10k five pairs, 100k, 300k, 1M candidate only), H-P, H-W, C-D, from
  `measure.sh` with `p05_memory.py` (X179's probe, JSON output) and `coverage_probe.py`. Its
  H-S-100k candidate row overlapped a test run on the same machine and is void;
  `cells-H-S-100k-rerun.jsonl` is the A B B A rerun on an idle machine.
- `H-L-{A,B}-record.json`: X145 harness cell `external-review/library-audit-2026-12-06/evidence/X179/scale/specs/R0-ltmle-history.json` from
  `measure_hl.sh`. `H-L-B2-record.json`: the candidate after the plan-stage column checks.
- `band.py` / `band.log`: plan section 7: no committed local-p-value design has a singular value
  between pinv's cut and the rank cut. `replay.py` / `replay.log`: 9 supplement keys replayed on the
  candidate; all 216 readings match the committed ones.

Results and verdicts are in PR #1184's body and `../progress.md`.
