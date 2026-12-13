"""Assemble p16: static/record/shingle ties, trigger batches, manual ties, findings."""
import csv, collections, re, subprocess, sys
D = "/tmp/x182/p16/"
base = {r["line"]: r for r in csv.DictReader(open(D + "combined2.csv"))}
final = {l: dict(line=l, section=r["section"], stated=r["stated"], tie=r["tie"], evidence="", got="") for l, r in base.items()}
# trigger batches: later batch wins; pass only
for f in ["trig.csv", "trig1b.csv", "trig1c.csv", "trig2.csv", "trig2b.csv", "trig2c.csv", "contract.csv", "trig3.csv"]:
    for r in csv.DictReader(open(D + f)):
        if r["line"] in final and r["status"] == "pass":
            final[r["line"]].update(tie="trigger_pass", got=r["got"], evidence=f"{f}: {r['message'][:120]}")
MANUAL = {
    **{str(l): ("unit_test", "tests/unit/test_blip_projection_refusals.py asserts the reason") for l in range(1009, 1019)},
    **{str(l): ("unit_test", "tests/unit/test_long_panel.py raises DataError (invalid_declaration)") for l in range(1197, 1204)},
    "838": ("static_site", "src/cleverly/learners/_keeping.py _pickled"),
    "947": ("static_site", "src/cleverly/longitudinal/joint.py:993"),
    "1184": ("static_site", "src/cleverly/msm.py:401,417"),
    "1128": ("static_site", "src/cleverly/_planned_fits.py:1249; validation/_planned_refits.py:294 IMPLEMENTATION_GAP"),
    "874": ("static_site", "src/cleverly/estimators/collaborative.py:153-184 IMPLEMENTATION_GAP"),
    "136": ("static_site", "src/cleverly/longitudinal/structural.py:233 _COVARIATE_FEATURE_REFUSAL API_REDIRECTION"),
    "340": ("unit_test", "tests/unit/test_atmle_refusals.py::test_a_ratio_scale_is_not_derived (TRIAL_RATIO_REFUSAL, F40)"),
    "1196": ("static_site", "src/cleverly/longitudinal/data.py:1766 DataError off-grid censoring"),
    "1204": ("static_site", "src/cleverly/study.py:1605-1615 DataError"),
    "835": ("static_site", "src/cleverly/learners/_keeping.py:107 refuse_keeping IMPLEMENTATION_GAP; tests/unit/test_keep_learners_sites.py"),
    "277": ("record", "AdaptiveIPTW R1 record"),
    "100": ("summary_row", "codes per check are rows 599-612 of the arm-indexed contract subsection, all 14 pass by trigger"),
    "1191": ("unreachable", "no keyword splits a cluster across folds: folds group by id, so the refusal is a statement of design"),
}
FIND = {
    "207": "X182-F16: _reject_unusable_baseline inherits the exact-route code (implementation_gap for CV fits, non-DERIVED methods, non-arm axis)",
    "208": "X182-F16: as 207; trigger got inference_gap",
    "210": "X182-F16: stale row; CDE derived RR now runs (retarget passes intermediate_value)",
    "1160": "X182-F17: PropensityArrays (estimators/ctmle.py:643,652) raises bare ValueError, no refusal code",
}
for l, (k, e) in MANUAL.items():
    if l in final and final[l]["tie"] == "open":
        final[l].update(tie=k, evidence=e)
for l, e in FIND.items():
    final[l].update(tie="finding", evidence=e)
rows = sorted(final.values(), key=lambda r: int(r["line"]))
with open(sys.argv[1], "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=["line", "section", "stated", "tie", "got", "evidence"]); w.writeheader(); w.writerows(rows)
c = collections.Counter(r["tie"] for r in rows); print(len(rows), dict(c))
print("open:", [r["line"] for r in rows if r["tie"] == "open"])
# reverse check
src = subprocess.run(["grep", "-rhoE", r"RefusalReason\.[A-Z_]+", "/home/user/cleverly-tmle/src/cleverly"], capture_output=True, text=True).stdout.split()
codes = {s.split(".")[1].lower() for s in src}
table = open("/home/user/cleverly-tmle/docs/technical-reference/scope-and-refusals.md").read()
print("reverse:", {k: (f"`{k}`" in table) for k in sorted(codes)})
