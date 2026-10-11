from pathlib import Path

p = Path("src/cleverly/_inference_status.py")
s = p.read_text(encoding="utf-8")
start = s.index('        "few_cluster_plugin": StatusRecord(\n            reason=(')
start = s.index("reason=(", start) + len("reason=(")
end = s.index("            ),\n            assessment_note=(", start)
s = (
    s[:start]
    + '''
                "A clustered fit reports no confidence interval, no p-value and no standard "
                f"error when it reads fewer than {MINIMUM_INTERVAL_CLUSTERS} clusters with "
                "positive weight mass, in the fit or in one reported baseline stratum, or "
                f"fewer than {MINIMUM_LONGITUDINAL_INTERVAL_CLUSTERS} on a longitudinal fit. "
                f"From that floor to {FEW_CLUSTER_THRESHOLD - 1} such clusters the package uses "
                "a Student t reference with J - 2 degrees of freedom, as Nugent et al. (2024), "
                "Section 2.2, last paragraph, recommend. The registered few-cluster study "
                f"measures point-treatment fits from {MINIMUM_INTERVAL_CLUSTERS} clusters and "
                f"longitudinal fits from {MINIMUM_LONGITUDINAL_INTERVAL_CLUSTERS}, and no "
                "registered study measures an interval below those counts. The point estimate "
                "stands. The plug-in standard error of the reported curve remains as a "
                "diagnostic under plugin_std_error and plugin_interval, which use the normal "
                "reference. F28 in docs/roadmap.md owns fits with fewer clusters and the open "
                "small-sample work."
'''
    + s[end:]
)
old = '''                f"p-value is available for a fit with fewer than {MINIMUM_INTERVAL_CLUSTERS} "
                "clusters, and F28 in the roadmap is the condition that reopens it"'''
new = '''                f"p-value is available for a fit with fewer than {MINIMUM_INTERVAL_CLUSTERS} "
                f"clusters ({MINIMUM_LONGITUDINAL_INTERVAL_CLUSTERS} for a longitudinal fit), "
                "and F28 in the roadmap is the condition that reopens it"'''
assert s.count(old) == 1
s = s.replace(old, new)
old = """MINIMUM_INTERVAL_CLUSTERS: Final[int] = 10
"""
new = """MINIMUM_INTERVAL_CLUSTERS: Final[int] = 10

#: The same floor for a longitudinal fit. The registered few-cluster study measures in-sample
#: ``LTMLE`` from 20 clusters: at 10, about 1 draw in 4,000 admits no LTMLE fit, so those cells
#: are not in its grid. Below this count an ``LTMLE`` fit takes ``"few_cluster_plugin"``.
MINIMUM_LONGITUDINAL_INTERVAL_CLUSTERS: Final[int] = 20
"""
assert s.count(old) == 1
s = s.replace(old, new)
old = '''    "MINIMUM_INTERVAL_CLUSTERS",
'''
assert s.count(old) == 1
s = s.replace(old, old + '''    "MINIMUM_LONGITUDINAL_INTERVAL_CLUSTERS",
''')
p.write_text(s, encoding="utf-8", newline="\n")
print("ok")
