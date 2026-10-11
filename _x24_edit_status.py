from pathlib import Path
p = Path("src/cleverly/_inference_status.py")
s = p.read_text(encoding="utf-8")
def sub(old, new):
    global s
    assert s.count(old) == 1, old[:60]
    s = s.replace(old, new)
sub('''__all__ = [
    "FEW_CLUSTER_THRESHOLD",
    "HELD_OUT_SCALE",
    "NON_INFERENTIAL",
    "NO_SIMULTANEOUS_BANDS",''', '''__all__ = [
    "FEW_CLUSTER_THRESHOLD",
    "HELD_OUT_SCALE",
    "MINIMUM_INTERVAL_CLUSTERS",
    "NON_INFERENTIAL",
    "NO_SIMULTANEOUS_BANDS",
    "NO_T_REFERENCE_BANDS",''')
sub('''    "T_REFERENCE_BOOTSTRAP_NOTE",''' if False else '''    "status_record",
    "supplies_inference",
]''', '''    "T_REFERENCE_BOOTSTRAP_NOTE",
    "T_REFERENCE_NOTE",
    "status_record",
    "supplies_inference",
]''')
sub('''    "estimated_weight_plugin",
    "unequal_cluster_plugin",
    "few_cluster_plugin",
]''', '''    "estimated_weight_plugin",
    "few_cluster_plugin",
]''')
i = s.index("# A clustered fit with fewer clusters than this")
j = s.index("FEW_CLUSTER_THRESHOLD: Final[int] = 40\n") + len("FEW_CLUSTER_THRESHOLD: Final[int] = 40\n")
s = s[:i] + '''# Below this many clusters with positive weight mass, in the fit or in the stratum an
# estimate reads, the estimate takes a Student t reference with J - 2 degrees of freedom.
# Nugent, Marquez, Charlebois, Abbott and Balzer (2024), Biostatistics 25(3):599-616,
# Section 2.2, last paragraph: "In CRTs with fewer than 40 clusters randomized (N < 40),
# we recommend using the Student's t distribution with N - 2 degrees of freedom", citing
# Hayes and Moulton (2009). That is the only explicit threshold in a source read here.
# Benitez et al. (2023), Stat Med 42(19):3443-3466, Section 3.1.2, paragraph on inference,
# and Section 3.2.1, last paragraph, recommend t with J - 2 degrees of freedom at every
# cluster count. At this count and above, the normal reference stays.
#: The cluster count below which a clustered estimate takes a Student t reference.
FEW_CLUSTER_THRESHOLD: Final[int] = 40

#: The fewest clusters with positive weight mass for which a clustered fit reports an
#: interval: J - 2 = 2 degrees of freedom. A declared floor, because t with 1 degree of
#: freedom has no finite mean. Below it the fit takes ``"few_cluster_plugin"``.
MINIMUM_INTERVAL_CLUSTERS: Final[int] = 4

#: The paragraph a result summary prints under a table whose estimates use a t reference.
#: ``{clusters}`` is the positive-mass cluster count of the fit.
T_REFERENCE_NOTE: Final[str] = (
    "Intervals and p-values use a Student t reference with J - 2 degrees of freedom, "
    "because the fit reads {clusters} clusters with positive weight mass, fewer than "
    f"{FEW_CLUSTER_THRESHOLD} (Nugent et al. (2024), Section 2.2). A stratum estimate uses "
    "its own cluster count. The df column gives each estimate's degrees of freedom. The "
    "registered few-cluster evidence uses parametric nuisance learners; Wang et al. (2024), "
    "Remark 3, caution against complex learners at about 20 clusters."
)

#: The parenthesis a summary prints beside the bootstrap percentile range of an estimate
#: with a t reference.
T_REFERENCE_BOOTSTRAP_NOTE: Final[str] = (
    f"a diagnostic; no result validates the cluster bootstrap below {FEW_CLUSTER_THRESHOLD} "
    "clusters"
)
''' + s[j:]
sub('''NO_SIMULTANEOUS_BANDS: Final[str] = (
    "no simultaneous bands: a band is a joint confidence statement, and this fit reports none."
)
''', '''NO_SIMULTANEOUS_BANDS: Final[str] = (
    "no simultaneous bands: a band is a joint confidence statement, and this fit reports none."
)

#: The line a result summary prints when a fit skips its default band because an estimate
#: carries a Student t reference.
NO_T_REFERENCE_BANDS: Final[str] = (
    f"no simultaneous bands: the fit reads fewer than {FEW_CLUSTER_THRESHOLD} clusters with "
    "positive weight mass, and it reports pointwise t intervals only."
)
''')
i = s.index('        "unequal_cluster_plugin": StatusRecord(')
j = s.index('        "few_cluster_plugin": StatusRecord(')
s = s[:i] + s[j:]
i = s.index('        "few_cluster_plugin": StatusRecord(\n            reason=(')
j = s.index('            summary_label="normal-reference se",')
s = s[:i] + '''        "few_cluster_plugin": StatusRecord(
            reason=(
                "This fit reads fewer than "
                f"{MINIMUM_INTERVAL_CLUSTERS} clusters with positive weight mass, in the fit "
                "or in one reported baseline stratum. Below "
                f"{FEW_CLUSTER_THRESHOLD} such clusters the package uses a Student t "
                "reference with J - 2 degrees of freedom, as Nugent et al. (2024), Section "
                "2.2, last paragraph, recommend, and the package declares 2 degrees of "
                "freedom as its floor. The point estimate stands. The plug-in standard error "
                "of the reported curve remains as a diagnostic under plugin_std_error and "
                "plugin_interval, which use the normal reference. F28 in docs/roadmap.md "
                "records this floor and the open small-sample work."
            ),
            assessment_note=(
                "the reported curve is a few-cluster diagnostic: no confidence interval or "
                f"p-value is available for a fit with fewer than {MINIMUM_INTERVAL_CLUSTERS} "
                "clusters, and F28 in the roadmap is the condition that reopens it"
            ),
''' + s[j:]
sub('''            diagnostic_noun="few-cluster plug-in diagnostic",
            reopened_by="X24",''', '''            diagnostic_noun="few-cluster plug-in diagnostic",
            reopened_by="F28",''')
p.write_text(s, encoding="utf-8", newline="\n")
