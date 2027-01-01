"""Run from the library root. Save the full search and the short list."""

from pathlib import Path
import re

root = Path(__file__).parent
routes = r"\b(?:TMLE|CTMLE|DRTMLE|AdaptiveIPTW|RieszTMLE)\b|['\"](?:tmle|ctmle|drtmle|adaptive_iptw)['\"]"
direct = r"_warn_on_positivity|_fit_single\b|fit_two_phase\b|_warn_on_zero_arm_probability|_first_sampling_pass|PositivityWarning|reviewed functions"
near = {
    "test_" + name + ".py"
    for name in (
        "point_memory_guard",
        "fit_warnings",
        "zero_arm_probability",
        "shared_nuisances",
        "two_phase",
        "case_control",
        "fold_evaluated_strata_refusals",
        "longitudinal_mixed_node_sites",
        "docs_map",
        "test_tiers",
        "ctmle_search_memory",
        "riesz_memory_guard",
    )
}
found = []
for p in sorted(Path("tests").glob("*/test*.py")):
    if p.parent.name == "canonical":
        continue
    s = p.read_text()
    if re.search(direct, s) or p.name in near or re.search(routes, s):
        found.append(
            (
                str(p),
                "nearest"
                if p.name in near
                else "direct"
                if re.search(direct, s)
                else "route",
            )
        )
for label in ["nearest", "direct", "route"]:
    files = [p for p, t in found if t == label]
    print(label, len(files))
    (root / (label + ".txt")).write_text("".join(p + "\n" for p in files))
