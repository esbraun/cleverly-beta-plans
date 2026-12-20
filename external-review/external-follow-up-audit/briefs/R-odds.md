# X157 fixed input checks

Run once on the private budget launcher from a clean pinned plans SHA including these files.
Use an 8 CPU 32 GiB two-hour worker with the short.sh locked dev environment, single
thread, Python 3.13 and library e42b72ba6b8aea7dde178f4c02ab8eb85654a62e.

```bash
bash briefs/short.sh odds-a "$REV" odds-plus
```

The [dispatcher](../probes/R/odds.sh) verifies four historical Git blobs in the
parent of the row closure. It runs [the fixed checks](../probes/R/odds.py) for up
to 480 seconds. Expect minutes. After that packet it includes the entire [recovered
list](R-recovered.md) under the original caps within the same reservation. If those
15 commands have already been assigned, use `odds` in place of `odds-plus`.
No registered studies, coverage replay or large truth calculation. Maximum 3,000 rows.

* X157-F1 uses the original p01 data and estimands with an outer construction
  handler and explicit seed for splitting. One intervention should refuse before a
  fit, including with a horizon. An incremental mean and a two-tilt contrast must work.
* X157-F2 repeats the paired p04 swapped density frame and positional array, with
  a three-arm extension. Reversed arrays should move the estimate and mismatched
  labels should refuse. Inspect the support of each result.
* X157-F3 uses p06 repetition zero at each overlap for its original tilt vector and
  isolated upper and reciprocal extremes, with an in-range comparison and just-outside
  controls. The prior defect is the unsupported extrapolation of T23's label.
  A single fixed witness conveys no coverage evidence. F10 is in continuation_routes.

The packet `odds` contains runs/R-odds/requests.{jsonl,stderr,time,status}, where
stdout is plain text. Review each named exception and control even at status zero.
Preserve failed and interrupted cases. Sol monitors with foreground sleep and
checks every few minutes until exit, including after restarts. The lead verifies
private snapshots, commits and pushes them as they arrive, checks the VM and
all backups and assigns only unstarted cases under unique suffixes after a stop.
Use the recovered dispatch for its unstarted IDs. Never repeat a started check.
Keep the common 3 GiB available memory floor and 6,750 second start guard.
