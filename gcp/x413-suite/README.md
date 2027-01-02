# X413 fast suite on Google Cloud

Branch `08388378bc1e77a50b638f26d8c688e3fdde2d0a`, compared with main
`fc3b85b919e2ca13c76755bb6c8c03585ebaebd9`. Full checkouts, eight pytest workers, Python 3.13, started 2027-01-02.

| part | machine | passed | failed | errors | skipped | xfailed | time |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 1 | 11,960 | 7 | 1 | 340 | 1 | 46:16 |
| 2 | 1 | 12,176 | 3 | 1 | 395 | 2 | 1:10:07 |
| 3 | 1 | 13,122 | 4 | 2 | 537 | 0 | 56:20 |
| 4 | 3 | 12,359 | 4 | 2 | 257 | 0 | 47:05 |
| 5 | 2 | 12,619 | 2 | 1 | 546 | 0 | 1:04:58 |
| 6 | 2 | 13,259 | 2 | 1 | 497 | 1 | 1:10:05 |
| 7 | 2 | 12,657 | 3 | 1 | 525 | 2 | 50:06 |
| 8 | 3 | 11,706 | 5 | 1 | 202 | 3 | 1:00:24 |
| all | | 99,858 | 30 | 10 | 3,299 | 9 | |

- `failures.md` lists the 40 failures and errors. The 11 new ones were run alone on both revisions. The
  other 29 were not: the owner had explained 11, and 18 raise the `Plan.with_tilts` ValueError.
- `fast-N.log.gz` and `fast-N.xml.gz` are the log and the junit file of part N. Home paths and host names are
  replaced by `<redacted-vm-home>` and `<redacted-vm-host>`.
- `packages.txt` is the package list of the branch environment.
