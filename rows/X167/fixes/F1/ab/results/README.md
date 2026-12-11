# X167-F1 same-machine A/B results
Machine: cloud container, nproc 4, Intel Xeon @ 2.10GHz, torch 2.15.0+cpu, Python 3.13, one venv for both trees.
Commits: pin 4b50873d; branch claude/x167-f1 b9e2509f; scripts plans 79a3ef6de.
Wall times: see walltimes.txt (seconds per run; 2 processes at a time, so not timing evidence). The environment restarted once during pair 2; its S-d cells were rerun from draw 1.
All 12 comparisons: exact = true (pin1-pin2, pin1-def, def-def2, pin1-build, pin1-forced, build-forced, each for g63 and sd). See cmp-*.json.
