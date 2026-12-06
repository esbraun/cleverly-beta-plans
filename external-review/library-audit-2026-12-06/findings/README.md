# Audit findings

One file per finding, `<ID>-F<n>.md`, written by the audit row that found it (plan
[section 6](../README.md#6-filing-and-fixing-findings)). Grep this folder by root-cause
`file:line` before filing; a duplicate adds one "also seen in <ID>" line to the existing file.

Each file holds: severity, class, root cause (`file:line` at the pinned cleverly-tmle commit),
the promise broken (with link), observed behavior, a minimal repro command, the pinned commit,
and the disposition (fix-table entry, scaling row, F item, docs fix, or declared study).
