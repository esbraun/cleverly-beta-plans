# Reproducing the comparison

Use the locked environment with one numerical thread. Work in the parent of
the two lean library trees. The comparison needs the saved prejoin.diff
against 12affa5ef and the joined patch against b41286958. Keep the original
source in oldbuild/src and its patched test_policy_ratio_interval.py as
test_prejoin.py. The joined tree is tmle. No study artifacts are required.

Run each of these from the parent in a new process for each import root.
Use TAG before for the old source and after for the joined source. Include
tmle on PYTHONPATH after the corresponding source root for the fixtures.

    python -B plans/rows/X426/evidence/build/witnesses.py TAG
    python -B plans/rows/X426/evidence/build/edges.py TAG
    python -B plans/rows/X426/evidence/build/smoke_compare.py TAG

Then run compare.py in the same directory. Arrays are scratch data.
The smoke helper calls only the explicitly separate smoke stream. Never run
the registered study for a comparison. The older recheck.sh includes
broader selections from the initial build and excludes all six known
registered-key callers. The join reruns the focused suites listed in the report.

For timings, mainbench/src is exactly src at 3fc04a60bbcbe42a3de34842f7ff9ca7e4495550.
The original BASE differs from that tree in five source files. Copy its src
and replace those five files with git show at the benchmark commit. Verify
each with git hash-object and git rev-parse. Run time-fits.sh using bash,
redirecting stdout to benchmarks.log. Run time-summary.py. The timed region
starts after imports and fixture generation and stops after fit().single().
Peak resident memory is the entire fresh process, including fixture and imports.

For the separate constant-level comparison, repairbase/src is a copy of src on
12affa5ef with the only changed source file, inference/_hidden.py, replaced by
the version on b41286958 and verified by object hash. The X385 test is from
ce2f794c4. Use the two exclusions from recheck.sh in both runs. Run
constant-check.sh only after the joined run, with its pytest cache intact.
