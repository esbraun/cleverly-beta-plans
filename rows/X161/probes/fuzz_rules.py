"""X161 C4: the X145 fuzzer's run_case on the learned-rule estimands only (in-process)."""
import dataclasses, json, sys
sys.path.insert(0, "/home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06")
from harness import fuzzer
RULES = ("learned_rule", "optimal_rule", "learned_rule_contrast", "optimal_rule_contrast")
names = sys.argv[1].split(",")
with open(sys.argv[2], "a") as handle:
    for case in fuzzer.CASES:
        if case.name not in names:
            continue
        keep = tuple(e for e in case.estimands if e in RULES) or ("learned_rule",)
        fuzzer.run_case(dataclasses.replace(case, estimands=keep), 600, 120, handle)
        handle.flush()
