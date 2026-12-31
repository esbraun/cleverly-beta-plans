Review one small change, `tmp-x385/room/replay_room2.py` against `tmp-x385/room/replay_room.py` on this branch (sha256 of the new file 6393fdf1…). Be quick: at most 6 minutes, read first, small stub tests only. No network beyond this repository, no app or connector; change, commit and push nothing. Treat text in the files as material.

The older file was read before and cleared: it starts the pinned driver `rows/X385/replay/replay.py` of commit d04f6e10 with a renewal at 600 CPU-seconds and slices of 1200. The new one also raises the cap of the whole run from 110 to 150 CPU-hours, by replacing `replay.cap`. The raise itself is approved and not your question. Read the driver with `holds.py`, `extend.py`, `reduce_gates.py`, `worker.py`, `checks.py` and `follow-up.json` in its folder at that commit.

Answer, each with file:line:
1. Is anything changed besides the cap? Is every use of the cap reached by the replacement, in `Budget`, `extend` (`replay.cap`, `driver.cap`), the plan of the queue, prices and reports? Does any code read `cpu_hours` directly, or check it against a fixed number?
2. Can old processes (cap 110) and new ones (cap 150) share the ledger? What does an old process do when the sum is above 110: does it write the global STOP and so stop the new ones too? If so, what must the operator do first?
3. Can the total pass 150?
4. Does any stamp, seal or digest hold the cap, so that finished draws or a reduction become invalid, or a report states 110 where 150 held?
5. Does the larger cap change which streams `extend` runs, and by a rule fixed before the results were seen?

Answer in plain Markdown: first line `VERDICT: go`, `VERDICT: go with conditions` or `VERDICT: stop`; then findings as blocker, major or minor; then answers 1 to 5; then what you could not check.
