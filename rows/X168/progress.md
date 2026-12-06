# X168 progress

## Current state (2026-12-06 23:40Z)

- Audit thread "Audit discrete-time survival and competing risks". Pinned cleverly-tmle `main`
  7fec4e78. Venv: `python -m venv venv && pip install -e "cleverly-tmle[dev]"`; probes run from
  `rows/X168/probes/` (they import `_cells.py` from there).
- Done: [promises.md](promises.md) (C1), probes p01 to p19, [coverage.md](coverage.md) (every C1 to
  C5, C7 and T9 item has a verdict; C6 and the X145-dependent items are pending).
- Findings: X168-F1 (minor, H13 refusal names `algorithm=` on the study route), X168-F2 (minor,
  `make_point_survival(dose=)` unvalidated; X183's module). Two more were duplicates of X163's and
  became "also seen in X168" lines: X163-F4 (positivity violation silent and `supported`, fix table)
  and X163-F1 (string covariates crash), both owned by the X163 thread.
- Smoke: 10 configurations x 200 replicates, no alarm ([probes/p11_results.md](probes/p11_results.md)).
- X168-F4 (major, fix table rank 3b, after X163-F4): hazard fits keep the follower-only positivity reading that X163-F4's fix leaves out of scope.
- X168-F3 (nit, docs): the user-guide row on an arm with no event omits the contrast.
- Findings review 1 and a narrow re-review done and remediated ([findings-review-1.md](findings-review-1.md)); clean of blockers and majors.
- Next: remediation of the review, plans PR, summary to coordinator; F1 fix-table entry once the
  review confirms it; scale cells (C6) when X145's harness lands, evidence to
  `rows/X137/audit-evidence-X168.md`.

## Scale (C6), started 2026-12-06 22:45Z

- Scratch: /tmp/audit-X168 (data and records; delete when the tables are committed).
- Route: `probes/survival_route.py` (TimeToEvent, 20 intervals, iterated mean or hazard one step).
- Pilot: n 10k x p 100, L0, iterated mean, cross-fitted: wall 10.5 s, overhead 8.4 s, peak 0.40 GB,
  1,200 fits = planned.
- Running in-thread: `harness ladder --groups R0,n,p` for iterated mean, then hazard.
- R1, R2, threads, default: runner brief `brief-scale-R1.md`, sent to the coordinator; results land in `scale/R1-results.md`.
