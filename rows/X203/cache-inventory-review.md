merge after fixes

Blockers 0, majors 0, minors 0, nits 0.

Static repeat review of X203 b0a64f33cc4..1f637940ff69, limited to the Python 3.11 shard 5 generator inventory failure. No tests launched.

## Verified, no finding

- tests/unit/test_assessment_cache_budget.py:839-844,864,980-997. The scanner strips indentation and emits the relative path and full line at sensitivity/_simulated_confounding_continuous.py:554 exactly once. The line is `return np.random.default_rng([0x544945, bits & 0xFFFFFFFF, bits >> 32])`. The previous `default_rng(seed)` fragment misses this list argument. X203 needs the new classification.
- Continuous module lines 1281-1299, 1158-1159, 644-668, 598 and 551-554. Both state paths use the tagged child of the resolved root (survival module lines 59-73). For a winner with two competitors, the unit's tied-set uniform supplies both words of the retry seed. For example, 0.5 yields low word 0 and high word 1048576. The fixed tag and two integers cannot request fresh entropy.
- The exact path and stripped line must occur once before fragment matching. Removing, relocating to another file, editing the call or duplicating the exact line trips the pin. The other sites still face the original inventory and marker checks. No scanner exclusion, threshold, floor, production change or unrelated exemption was added.

## Findings

None.
