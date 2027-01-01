# X415 — Ready for review

The battery is needed. I found partial coverage in 17 of 140 estimator-by-change cells. I ran a binary recoding on all 28 routes and targeted the other changes at selected routes. All three repair reversions failed by name.

| Routes | Additional checks |
|---|---|
| Point | Units, arms, weights, folds, clusters, score and basis thresholds |
| Longitudinal | Order, zero weights and boundary nodes |
| Continuous survival | Time units including restricted means |
| Remaining routes | Binary recoding |

**One defect** already has an open row, X410 S3. One of four shuffles narrowed both intervals without moving the risk. The minimal script is in evidence.md and runs with probes/check.py. There was no new defect to file.

**Tolerance** is 1e-6 baseline SE after mapping, with a rounding floor for outputs lacking a positive SE. **CI** gets 32.877 seconds of selected pairs in every, plus setup and guard checks. The largest pair took 8.55 seconds.

**Open decisions** — Keep X410 visible with a narrow expected failure. Proceed before X413 and switch to caution reasons when it lands. No Google run is needed.

**Limits** — One locked interpreter, no CI hardware or cross-version check. The prototype uses positional pairing and some helpers suppress emitted warnings. The plan requires key matching and unsuppressed calls. No study-row counts or full suite in the lean checkout. Pytest reported 15,327 missing files including tests/canonical/adaptive_iptw/property-replicates.parquet. I left the library unchanged.

## Commands and last results

- Start date -u — Fri Jan  1 18:17:58 UTC 2027
- git clone --filter=blob:none --no-checkout for each repository, sparse-checkout set --no-cone and checkout, then rev-parse HEAD — ab7b9df6ae9d323ca24831803b1a2ad1e06a211b and c0033762af8be4a051284bddd2967cfa9b2ed17f.
- uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project — + wcwidth==0.9.4. Import resolved to tmle/src/cleverly/__init__.py.
- rg over test names and python -m pytest -o addopts= -p no:cacheprovider -q on focused selections — 107 passed, 40 passed, 1 passed.
- time python -u probes/check.py — real 38.478s, user 36.775s, sys 1.670s.
- python -u probes/check.py edges in independent source copies — exit 1 for X382 deletion, X388 term refusal and X356 basis.
- git status --short — clean library, five new row files. Git also fetched one 193-byte object during plans status.
- Sites reached for checkout and packages — github.com, pypi.org and files.pythonhosted.org.
- End date -u — Fri Jan  1 18:29:16 UTC 2027

