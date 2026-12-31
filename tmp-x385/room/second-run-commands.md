# X385, second run: commands after the stop of 10:44 UTC on December 31

**State: waits for an independent reading of `replay_room.py`. Don't use it before the reviewer sends the go.**

Cause: the driver checks its time reservation once before a draw, renews it at 90 CPU-seconds or less, and is killed past it. A draw above 90 can die. `replay_room.py` starts the same pinned driver with 600 and 1200 in place of 90 and 300. The driver commit, the checkout, the ledger, the cap of 110 CPU-hours, the stamps and all finished draws stay.

1. Copy `replay_room.py` from this folder next to the plans checkout, never into it. Check it:

   ```sh
   test "$(sha256sum replay_room.py | cut -d' ' -f1)" = 18f7fb185d435cf0a9d3a30696f0fd47f0bb444a0eaac3b8f05bb39a79ea9448
   ```

2. Keep the shell setup of the brief (`R`, `D`, `PYTHONPATH`, one thread each). Wait until no process of the second run is left from the old commands, or let those that still run end by themselves. Never start a shard whose old process still runs.
3. Repeat the shards that died, then the rest of the queue, as `python replay_room.py run <study> <start>`. Up to four at a time, the largest price first. Finished draws are skipped.
4. Use `python replay_room.py` for `check`, `reduce`, `extend` and `final` too. The rule stays: `check`, then report, and no `reduce` before the reviewer's answer.
5. Stop dispatch and report if a process dies again, at any `.stop` or `STOP`, or when the ledger passes 95 CPU-hours.
