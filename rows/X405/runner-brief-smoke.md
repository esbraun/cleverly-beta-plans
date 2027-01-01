# X405 registry smoke

Place Google. No study run or registration. Use the locked development environment and one numerical thread. Keep checkpoints off. Inspect seed isolation before execution, including generators with precomputed keys. Skip any adapter that still draws from registered roots and report it for repair.

Run `python shard.py i 32` from the library tree with the evidence script, for i from 0 through 31. The smoke uses roots 870113 through 870115. Run the torch job separately with the CPU extra and `pytest -q -m torch tests/unit/test_property_runner_smoke.py --durations=0`. Record CPU and elapsed seconds, peak RSS rise and failed slug for each case. No registered trials or pilot draws.

Each nonempty declaration must reach a worker, return rows and pass its validator. Shard-only adapters must lose no draws. Empty declarations must produce empty output. One key cannot exclude a later failing cell. A failure blocks handoff for that adapter. Measure on CI before merge. Above 1500 seconds per unit, 1.5 GiB rise or 60 minutes per job, split the deep stack by arm on the same smoke sample and remeasure. No budget exception. These checks decide runner readiness only. They cannot change a historical verdict or label.
