from pathlib import Path

p = Path("docs/technical-reference/scope-and-refusals.md")
s = p.read_text(encoding="utf-8")
lines = s.split("\n")
start = next(
    i
    for i, line in enumerate(lines)
    if line.startswith(
        "| a confidence interval, a p-value, or a standard error on a cross-fitted `TMLE` or `DRTMLE` fit with `id=` whose clusters differ"
    )
)
assert lines[start + 1].startswith(
    "| a confidence interval, a p-value, or a standard error on a `TMLE`, `DRTMLE`, or in-sample `LTMLE` fit with `id=` and fewer than 40"
)
lines[start : start + 2] = [
    "| a confidence interval, a p-value, or a standard error on a `TMLE`, `DRTMLE`, or in-sample "
    "`LTMLE` fit with `id=` and fewer than 4 positive-mass clusters in the fit or one reported "
    "baseline stratum | [clusters](inference.md#clusters). The fit takes the "
    '`"few_cluster_plugin"` status, in sample or cross-fitted. One such stratum withholds every '
    "interval. From 4 to 39 such clusters the fit reports intervals on a Student $t$ reference "
    "with $J - 2$ degrees of freedom, as Nugent et al. (2024), Section 2.2, recommend. Below 4 "
    "the reference has fewer than 2 degrees of freedom, and the package declares that floor. "
    "The point estimate remains, and `plugin_std_error` and `plugin_interval` retain the "
    "diagnostic on the normal reference. "
    "[F28](../roadmap.md#f28-finite-sample-limits-of-clustered-intervals) records the floor |",
    "| `simultaneous_bands()` over an estimate with a Student $t$ reference, below 40 "
    "positive-mass clusters | [clusters](inference.md#few-clusters). No source read here gives a "
    "$t$-calibrated joint band. `simultaneous_bands()` raises `CapabilityError`, and a fit skips "
    "its default band and names the reason in `summary()`. The pointwise intervals remain. "
    "`tests/unit/test_few_cluster_reference.py` checks both |",
]
s = "\n".join(lines)
old = "on the fits of the five rows above |"
assert s.count(old) == 1
s = s.replace(old, "on the fits of the four status rows above |")
p.write_text(s, encoding="utf-8", newline="\n")
print("ok")
