# X330 part B: repeat review of plan section 5 (rev 3)

2026-12-25, in a fresh context, against cleverly-tmle `36e56a91`. Verdict: ready after listed fixes. No blocker.

Findings 3 and 8 of [the independent review](independent-plan-review.md) are resolved. Finding 1 is resolved. Finding 2 is resolved in
part (findings 1 and 5 here).

| finding | severity | what | answer (plan rev 4) |
| --- | --- | --- | --- |
| 1 | major | the `kind_families` rule compared with scored cells, but `licenses` reads the families of the whole fit, and a row with no pair is the wide state | adopted: families of the fit, rows with no pair included |
| 2 | major | no artifact holds the key of a band cell's fit, and only about 14 of 60 cells have a case | adopted: one fit through the study's own loop. A trial confirmed it |
| 3 | major | "every scored log-ratio cell" collects cells of rows whose interval is withheld, and one cited cell is red | adopted: rows with the `derived` kind, joined by cell; a red cell needs a stated limit |
| 4 | major | `tilt_ratio` and `rr_delta` in a row key are measured scope, checked against literals only | adopted: a new line |
| 5 | minor | four other row fields are not mentioned | adopted: two are checked today, two get a line |
| 6 | minor | `T31` bootstrap and `C11.binary` derived are wider than their cells | adopted: listed as known mismatches |
| 7 | minor | equality fails on `T12` (40 clusters against 80) | adopted: listed as a known mismatch |
| 8 | minor | `POLICY_CELLS`: filter by `role`, and check the row of each cell | adopted |
| 9 | nit | limit the restricted-mean reverse check to cited studies | adopted |

## Second repeat review (rev 4)

2026-12-25, in a fresh context. No blocker. Every finding is adopted in rev 5.

| finding | severity | what |
| --- | --- | --- |
| 1 | major | the check for a passing band cell with no entry covered only the studies that a band row cites |
| 2 | major | the three `.continuous` point rows hold the `derived` kind, and no ratio of a continuous outcome is licensed |
| 3 | major | the cases of `T15`, `T21`, `T23`, `T31.incremental` and `C10.*` copy a configuration and do not run the study's fit |
| 4 | minor | point `STUDIED_DESIGNS`: use the declared cluster counts and coverage cells, and drop designs that another covers |
| 5 | minor | the band families of `T02.binary` are stated in `band_requirement` |
| 6 | minor | `KNOWN` must compare for equality in both directions and give a reason |
| 7 | nit | a lost `band_requirement` or point `targets` also widens a label |
