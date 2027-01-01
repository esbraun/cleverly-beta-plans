# X373: timing and memory checks on Google (briefs at plans 0b71b06a)

**Timing: all nine `lower` values are under the 2% gate; no run printed `BLOCK`. Memory: all 41 tests pass on the build.**
Two ungated figures are clearly slower on the build once torch is loaded (below). The reviewer judges them.

- Build codex/x373 at 18d0c8cb against base ab7b9df6. One on-demand c3d-standard-8, one thread per core (4 CPUs, AMD EPYC 9B14), nothing else running. Load before each timing run 0.38 to 0.61.
- Locked Python 3.13 environment, project not installed, first without torch, then with the CPU wheel 2.15.0+cpu as the only change (`freeze-before.txt`, `freeze-after.txt`).

## Timing (`probes/wheel.py`, unchanged)

| run | exit | bare lower | loaded lower |
| --- | ---: | ---: | ---: |
| without torch, 1 | 1 | -1.06% | - |
| without torch, 2 | 1 | -1.20% | - |
| without torch, 3 | 1 | -1.02% | - |
| with torch, 1 | 0 | -0.98% | +0.47% |
| with torch, 2 | 0 | -0.74% | +0.81% |
| with torch, 3 | 0 | -0.90% | +0.85% |

Exit 1: without torch the probe stops in `loaded` mode, which imports torch. The `bare` line is printed before that.
`lower` is the lower end for the fit with one thread, the only figure the probe tests, and it prints `BLOCK` for `bare` only.

`loaded`, base then build: fit at 1 thread (ms), default fit (ms), outer limit (us), nested limit (us)

    1: [39.467 38.741 18.502 24.393] [39.883 49.785 258.882 18.240]
    2: [39.418 38.860 18.634 24.328] [39.939 49.935 256.232 18.151]
    3: [39.482 38.786 18.561 24.200] [39.946 49.684 251.152 18.319]

In all three runs the default fit goes from about 38.8 to 49.8 ms (+28%), and entering and leaving an outer limit from about 18.6 to 255 us. In `bare` mode neither slows down.

## Memory (`evidence/build/shard.py`, unchanged)

Parts 0 to 7, one after another: 0, 5, 3, 7, 9, 4, 8, 5 passed, none failed. Part 0 exits 5 because the hash rule gives it no test. 41 ids collected, each run once (`id-check.txt`). Nothing to repeat on base.

Files: `gcp/x373-checks/` beside this file. 15 minutes, about USD 0.09; machine, disk and snapshots deleted.
