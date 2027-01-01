# Timing of fits with and without torch

Place: Google, one regular-price machine with nothing else running on it. A few minutes. Same job as [the memory check](runner-brief-memory.md), but run this first and alone.

Checkouts: BASE is cleverly-tmle ab7b9df6ae9d323ca24831803b1a2ad1e06a211b, TMLE is branch claude/project-thread-4wigqw at 300ffd98, which is the build at 18d0c8cb with the review's repair. The two do the same without torch, so a finished half without torch at 18d0c8cb stands. Use one locked Python 3.13 development environment for both, without installing the project.

1. Without torch in the environment, run `python probes/wheel.py <base root> <tmle root>` from this row's folder, three times.
2. Install the CPU wheel of torch (never the GPU one) at the version the lock names. Repeat step 1, three times.

Archive every printed line, the exit codes, the processor model and the load before each run. Change no line, repeat count or limit in the probe. The gate is the plan's: the lower end of the build's slowdown stays within 2%. Report all six results, also when some fail. The laptop's three runs without torch gave lower ends of -3.2%, -3.0% and -3.6%, the cloud's two gave -11.8% and +39.3%.
