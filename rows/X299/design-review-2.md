# Queue as is

| Gated cells | Pass probability | Control power | Smallest cell |
| --- | --- | --- | --- |
| None (reporting only) | N/A | N/A | N/A |

Joint pass probability is inapplicable. No blockers, should-fixes or nits.

Fresh static repeat of the two runner-brief.md changes from 53b5a2479818 to bdf25056d71a against design-review.md and design-fixes.md. No workload executed. The declaration and library pins are unchanged.

- **Setup blocker resolved** (lines 44-58). All three trees use a checked, NUL-delimited path listing. Only materialized regular source and lock files are read for CRLF. Omitted paths require no blob content. Listing errors propagate through Python and shell errexit.
- **Recovery should-fix resolved** (lines 62-74 and 94-96). The detached wrapper captures the child script's exit independently of its errexit setting and renames the temporary status file atomically. Wait status 0 continues polling. Status 10 requires a zero marker and verified outputs. Failure stops advancement. Private snapshots cover all of OUT including partials on failure, preserving validation inputs. Only inspected completed cell and summary receipts go to the results branch.
