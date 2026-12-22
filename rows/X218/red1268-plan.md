# X218 prerequisite for Red main #1268
Rev 1, 2026-12-22

## 0. Evidence

Base cleverly-tmle bd9cb302d16. The coordinator reports job 158059737626 on 2d05ab21c92, Python 3.13 once shard 4/7. The last RM18 comparator-density test refused before fitting. The point guard required 1,138,414,965 bytes and found 1,118,920,704 available, a deficit of 19,494,261 bytes. The job saw 715 MiB minimum available and 1,968 MiB swap use. Its interval audit and band tests rose by 5,538 and 3,133 MiB respectively. These are separate observations. They establish memory pressure but cannot identify the precise concurrent allocation or show RM18 exceeded its per-test allowance.

- tests/unit/test_rm18_comparator_density_diagnostic.py lines 65–74 and 169–174 independently call cd.refit(0). The first checks binned reproduction and movement on retargeting. The second checks the analytic estimate and SE against committed values. tests/diagnostics/rm18_comparator_density/run.py lines 111–125 draws one frame, fits, obtains binned rows and retargets.
- tests/tiers.py line 327 and .github/workflows/ci.yml lines 305–330 place the tests in parallel CI. docs/development/testing-strategy.md lines 233–247 describes the four workers, their memory limit and lock. tests/conftest.py lines 119–123 puts lock waiting outside test timing.
- tests/memory_budget.py lines 62–145, 169–209 and 249–255 couples machine serialization to exemption from the 1,536 MiB rise check. tests/unit/test_memory_budget.py lines 19–65 pins those semantics.

## 1–2. Scope and claims

Repair test scheduling only. Retain both independent executions, their exact inputs, assertions and tolerances. No change to the point prediction or refusal, oracle design, study implementation or estimator. No new statistical claim, identification argument, influence curve, remainder, interval or refusal.

## 3. Implementation

In tests/memory_budget.py introduce a private immutable set of exactly two lock-only node IDs under tests/unit/test_rm18_comparator_density_diagnostic.py, naming test_one_refit_reproduces_its_committed_rows and test_one_committed_analytic_row_retargets_again. Factor the existing group-suffix stripping into a private helper preserving @ inside parameter brackets. Let a private scheduling predicate return heavy(nodeid) or exact bare membership. Use that predicate only for Recorder's existing _lock() acquisition. Preserve lock lifetime across setup, call, teardown and pool release, including when reporting is disabled. Keep HEAVY, heavy semantics, check, timing, limits, workers and fallback unchanged. Update module and lock comments.

This excludes both vulnerable tests from overlap with each other and all listed peaks on Linux regardless of shard assignment. An xdist group alone cannot exclude other groups. Sharing a fit alone still leaves one exposed. Adding either node to HEAVY would bypass the gate without a measured excess.

## 4. Verification

Extend tests/unit/test_memory_budget.py. Pin both exact keys to live test definitions (parse the sibling test source for top-level function names to avoid importing diagnostic data). Check bare and grouped IDs, a near miss, a real heavy case and an unrelated ordinary test. Exercise Recorder's hook with reporting disabled and a fake lock to show it acquires before yielding and closes afterwards for both protected nodes and existing heavy cases only. For each protected ID require heavy false and a synthetic rise of LIMIT_MIB + 1 to fail check, with equality passing. This catches a broadened exemption or a predicate left disconnected from the hook.

Run targeted pytest on tests/unit/test_memory_budget.py and tests/unit/test_rm18_comparator_density_diagnostic.py, the latter with -n 2 --dist loadgroup and committed inputs present. Check lint and docs impact. On Linux CI verify green once shards and memory checks, including both real fits. Record observed headroom where reported. Never skip, retry a refusal inside tests or override available memory.

## 5–7. Studies, surfaces and documentation

No studies or reruns. No result, plotting, assessment or support changes. In docs/development/testing-strategy.md near line 242 distinguish guarded tests sharing the lock from measured HEAVY exemptions. No roadmap change.

## 8–9. Order and uncertainty

Review this plan, implement with regression checks, review the shared scheduling list and its pins, disclose the change in the PR, verify CI before merge and resume X218. The lock cannot reserve RAM against unlisted tests or retained worker memory. If pressure persists, correlate worker timestamps and resident growth with the refusal and reduce the demonstrated source before merging. No evidence here warrants changing study code or relaxing any gate.
