# X413 switch verification

Place: Google

Use the locked development environment and full checkouts at c3d7e472c513834c5aa78efbe65f2458d642a0d8 and the assembled switch. Verify the package import in separate processes. Set PYTHONHASHSEED=0, MPLBACKEND=Agg and one thread per numerical library. Keep outputs separate by revision and shard. Never draw a registered key. Run the replay only, leaving the coverage study to its own brief.

Use the same tests/studies/cautions_replay.py and caution_counts.py side by side in both processes. For each i from 0 through 15, run the following with TREE and i expanded. The existing generator uses the independent 71304987 replay stream and partitions the 253 kinds and 400 draws by index.

    python cautions_replay.py TREE-i.jsonl --shards 16 --shard i --random 400
    python cautions_replay.py head-i.jsonl --against base-i.jsonl --shards 16 --shard i --random 400

Capture both logs even on nonzero exit. The earlier brief predates the switch. The raw comparison includes intended schema and wording changes. Require both control sets to detect all five mutations. Require identical case keys. Inspect each differing section before acceptance. Preserve IEEE bits of shared numerical fields, endpoints, curves, bootstrap, simultaneous bands, raw support, sensitivity licences and grids. Require the same refusal codes, verdicts and warning categories and numbers except the retired OutcomeTailWarning. A changed hash in presentation requires a field comparison against switch-texts.md. Any unexplained difference blocks acceptance.

Run evidence/switch-a/audit_v3.py i 16 with the same shard numbers on the assembled tree. Inspect every READ against the theory list, including any second match in a permitted case. Require 699 shown intervals across the 253 kinds on the pinned setup, all exported readings and no unapproved leaks. Execute the listed calls with calls.py i 16 AUDIT_LOG. Run the tests listed in candidates.txt, skipping any case that draws a registered key. Check documentation examples and reversed row order independently. Retain command lines, last lines, times, every exception and failing node. Compare failing nodes alone on BASE. Save results in pieces below 1 MB.
