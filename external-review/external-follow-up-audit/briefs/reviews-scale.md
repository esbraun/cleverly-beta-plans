# First independent replay and scale assignment

At the pushed SHA of this brief run `bash briefs/short.sh scale1 "$sha"` in the clean
audit checkout. Use the same library pin, eight-vCPU host, thread limits, private
snapshot verification and cleanup as the [short jobs](short.md). Reserve three
hours through the launcher, including setup, per the upper planning estimate in
[the pilot brief](H-ladder-pilot.md). User requires remote computation.

Run the independent reviewers’ fixed witnesses first. Check the direct sklearn
equivalence and both screened learners with and without sampling weights (seed
7139). Trace which subsets have positive weight with shared versus disjoint event
times and enforce the stop before the large table (81723). Compare dose-response
plot notes and frame status to the result, varying multiplier count, kernel and n
(61871). No Monte Carlo inference. Keep stdout including exceptions, warnings,
exit codes and timings in runs/review1. The screen transcript is plain text.

Once those processes exit, dedicate the worker to the 16 reviewed pilot cells.
Astra 6.3 medium checked targets, fit counts, controls, resources and refusal
handling. Look at all four increments when screening for possible copies.
Inspect the first L1 timings before allocating further workers. Each cell has its
own watchdog. Stop the assignment on any incomplete timing or after 7,000 seconds
before starting the next cell. Leave unstarted cells queued.

Poll the live job in the foreground every few minutes, never end mid-run, verify
each uploaded archive, inspect and push each individual checkpoint to the audit
branch. Preserve partials, inspect process and snapshot state before a restart
and resume unstarted pairs only. Confirm a clean library and remove worker and disk
after verification.
