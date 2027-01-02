# X413 `caution_counts` run on Google Cloud

| item | value |
| --- | --- |
| library revision | `d78172a3804af42e3e56025da46c99f4b563520c`, clean except for the run's own untracked `counts.sqlite` |
| started, ended | 2027-01-01T21:53:52Z, 2027-01-02T03:28:59Z |
| exit code | 0 |
| draws | 198,696, continuous from draw 0 in every law |
| CPU time | 19,493.01 s, 5.41 CPU-hours |
| lost time | none; no interruption or restart |
| machine | Spot `c3d-standard-8` |

- `report.txt`: standard output, the import path line and then the JSON report as printed.
- `samples.jsonl.gz`: one line for each sample, in the order of the study's list of laws.
- `counts.sqlite.gz`: the ledger at the end of the run.
- `stderr.txt.gz`: standard error, with the home path replaced by `<redacted-vm-home>`.
- `packages.txt`: the package list, with the home path replaced in the same way.
- `draws-per-law.json`, `started.txt`, `exit.txt`.
- `SHA256SUMS`: the files here. Unpacked, `samples.jsonl` is
  `1b48ddf69ea7cedb77019b81e8d579100f133ccd818464c55f24f435b01e9891` and `counts.sqlite` is
  `05188bc5a6771e46ee31727fd4ce2c5294724fab4a1e2e04a8bd272d2283e403`.
