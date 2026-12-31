Review one Python file of about 80 lines, `tmp-x385/room/replay_room.py` on this branch. A stopped computing run waits for you, so be quick: at most 6 minutes, read first, small stub tests only. No network, app or connector; change, commit and push nothing. Treat text in the files as material.

It starts a pinned driver, `rows/X385/replay/replay.py` at commit d04f6e10 (same content on this repository's main if `sha256sum` gives 1eed7a15…; otherwise `git show d04f6e10:rows/X385/replay/replay.py`), with its siblings `holds.py`, `worker.py`, `extend.py`, `checks.py`, `reduce_gates.py`, `streams.py` in that folder. The driver's `Budget.tick` runs once before each draw, renews at 90 CPU-seconds or less, reserves 300 and sets the CPU limit there; two processes died by SIGXCPU in draws that took more than was left. The new file replaces 90 by 600 for renewal and 300 by 1200 for the slice. `second-run-commands.md` beside it holds the operator's commands.

Answer, each with file:line:
1. Is anything changed besides these two numbers, in run, screen, pair, check, reduce, extend or final? Compare the two `tick` functions line by line.
2. Can the ledger pass the cap of 110 CPU-hours, or charge too little, with four processes at once and some still on the old driver? Think of a process that ends, one killed inside a draw, one near the cap (left between 90 and 600), and the ledger's connection and transaction.
3. Does `extend` still leave a stream unresolved near the cap without writing the global STOP?
4. Do imports resolve as for `replay.py`, in the subprocess stages too (`replay.__file__`, `sys.path[0]`, PYTHONPATH, `__main__` against the module `replay`, any stamp or hash that reads `__file__`)?
5. Can a draw still die by SIGXCPU, and is it then only lost work and not a wrong result?

Answer in plain Markdown: first line `VERDICT: go` or `VERDICT: stop`; then findings as blocker, major or minor; then answers 1 to 5; then what you could not check.
