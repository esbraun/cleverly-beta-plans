# X385, start scripts of the second replay run

The second run keeps the driver commit `d04f6e10`, its ledger, its stamps and all finished draws. These scripts start that driver with other numbers. They live outside `replay/`, because the stamp names the files of that folder. The runner keeps a copy next to its plans checkout, never in it, and checks the sha256 first.

| script | from (UTC, 2026-12-31) | change | sha256 |
| --- | --- | --- | --- |
| [replay_room.py](replay_room.py) | 10:59 | The time reservation renews at 600 CPU-seconds, not 90, and adds 1200, not 300. | `18f7fb185d435cf0a9d3a30696f0fd47f0bb444a0eaac3b8f05bb39a79ea9448` |
| [replay_room2.py](replay_room2.py) | when the runner takes it | The same, and the limit is 150 CPU-hours, not 110. | `6393fdf14ffdd43a9dbc4898af60b4f82608a7d01497af47373435872f482baa` |

**Why the reservation.** The driver checks its reservation once before each draw and sets the CPU limit there. A draw of `learned-rule-ep-declared` at the larger learner takes 100 to 115 CPU-seconds. Four shards died with SIGXCPU at 10:44 and 10:53. Each lost its open draw only. A stub that burns 8 CPU-seconds a draw against scaled numbers dies in the driver and finishes here, with 48.1 seconds charged for 48.

**Why the limit.** The runner measured about 7.5 CPU-hours for a block priced at 5.8. The raise rests on this price. No result had been read.

**Independent reading of the first script.** No blocker and no major. The ledger can't pass the limit, and a killed process is charged with its whole reservation, so it can only charge too much. Start `extend` only when every shard process has ended, or the last seconds of the limit can trip the shared stop.
