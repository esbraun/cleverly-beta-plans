# X151 main release · assignment a

Use [R-primary-main](R-primary-main.md) and [R-release](R-release.md) unchanged
at plans SHA **a00696dcaf84a0fbe8d57ef8a4ec494fb4b87d30**. Use this checkout for
all execution and recovery. Pin source e42b72ba6b8aea7dde178f4c02ab8eb85654a62e.
No confirmation is authorized. Results go to external/follow-up-audit-2026-12-19
via the coordinator. No estimator changes or study regeneration.

Independent design review cleared the main after examining [pilot records](../runs/R-primary-sampling/pilot)
at efec4ac7289, [implementation checks](../runs/evidence/rsmoke.jsonl) and
[supervisor checks](../runs/evidence/rwrap.jsonl) on the same SHA. The pilot
completed 54 excluded attempts, no fit errors. Six giant-cluster intervals were
absent. Verify their precise status on main. All equal-size control samples
issued intervals. All three issued experimental intervals for equal and ct100.
Several other subsets can be small. Do not change the primary denominators or
substitute pooled comparisons. Below 500 eligible, report insufficient evidence.
All 15 ATT label counts were finite and consistent with the floor. Five driver
checks and seven supervisor checks passed, including the actual timeout branch,
signal handling and rejection of wrong or out-of-range restoration.

The coordinator checks reported spend, fleet and boot before dispatch through
the budget-controlled launcher. One dedicated eight-vCPU host for three hours,
allowing up to 380 s before dispatch and 120 s after the script. Seven processes.
The pilot cost 0.30–1.57 s per three attempts. A 100-chunk window at the upper
rate projects to about 374 s on seven processes before transfer and setup.
Allow about an hour for draws, extra time for imports, summaries and snapshots.
From the frozen checkout run only

~~~bash
bash briefs/short.sh rmain-a a00696dcaf84a0fbe8d57ef8a4ec494fb4b87d30 10300 100 giant90 giant70 equal mix6att mix6 mix6no mix30 ct40 ct100 att6 att15 tail10 tail15 rare rare20 scale scaleno known
~~~

Keep the 4,350 s final-window reserve. An exit 75 means stop, reconcile and
reassign unfinished work under the exact same SHA with a new unique suffix.
Inspect emergency records and pending files before recovery. Sol monitors
in the foreground every few minutes until completion. Never end mid-run.
Coordinator verifies SHA-256, filenames, version and seed identity, complete
replicate index and statuses, and pushes checkpoints during the run. Preserve
partial work. No repeated attempts to change results. Confirm worker and disk
removal only after verified backup. Report any deviations to the coordinator.
