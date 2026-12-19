"""X142 part H: the allowance cells in the form generate._learner_cells reads.
Usage: allow.py OUT_DIR {glm,lib} OUT.jsonl
Each finished ``a-<kind>-*`` record (``out/<id>.json``) with its grid set renamed ``grid_set``
and ``set`` = ``final`` for the six sealed cells, else ``check``.  A one-worker resident record whose
child's resident set equals the parent's (a fork before exec, its pages shared) reads the parent's
rise, with the measured one kept as ``rise_measured``."""
import glob, json, os, sys
FINAL = {"a-lib-mtp-w60-B93-n2000-rss", "a-lib-sdr_mtp-w100-B40-n500-traced", "a-glm-sdr_mtp-w60-B40-n5000-traced",
         "a-glm-mtp-w60-B40-n5000-rss", "x-sdr_mtp-binned-w100-B93-n5000", "x-mtp-index-w100-B40-R4"}
out_dir, kind, out = sys.argv[1:4]
rows = []
for p in sorted(glob.glob(os.path.join(out_dir, f"a-{kind}-*.json"))):
    r = json.load(open(p))
    if r.get("status") != "ok" or not r.get("counts"):
        print("skipped", r["id"], r.get("status")); continue
    r = dict(r, grid_set=r["set"], set="final" if r["id"] in FINAL else "check")
    if r.get("mode") == "rss" and r.get("jobs") == 1 and r.get("rss_children") and r["rss_children"] == r["rss_parent"]:
        # A one-worker fit starts no worker; a child whose resident set equals the parent's at the
        # sampled instant is a fork before its exec (a subprocess call), whose pages are the
        # parent's, shared.  Counting it doubles the parent; the rise is the parent's own.
        r["rise_measured"] = r["rise"]
        r["rise"] = r["rss_parent"] - r["rss_before"]
        print("fork artifact:", r["id"], round(r["rise_measured"] / 2**20, 1), "->", round(r["rise"] / 2**20, 1), "MiB")
    rows.append(r)
with open(out, "w") as fh:
    for r in rows:
        fh.write(json.dumps(r, sort_keys=True) + "\n")
print(kind, len(rows), "cells;", sum(r["set"] == "final" for r in rows), "final")
