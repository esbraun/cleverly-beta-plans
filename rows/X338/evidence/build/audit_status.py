"""Cost and coverage of the whole audit: audit_status.py OUT, with one folder a group in OUT.

Prints one line a family and the projected CPU hours of all groups together, both sides included.
Exit 0 only when every requested draw is screened, every clipped draw has its pair and nothing is
unresolved. Exit 2 when the whole audit is projected over its cap, 1 otherwise.
"""

import json
import sqlite3
import sys
from pathlib import Path

CAP = 100.0
# Requested draws of each family at the pinned source, and its group. Zero: cleared by proof.
FAMILIES = {
    "blip_projection": ("A", 66600),
    "projection_thin_cells": ("B", 62000),
    "working_model_few_events": ("C", 18500),
    "longitudinal_repeated_crossfit": ("C", 28000),
    "three": ("C", 410),
    "blip_projection_ladder": ("D", 2000),
    "replicate_thin_projections": ("D", 0),
    "hazard_msm": ("D", 31600),
    "hazard_multinode": ("D", 8800),
    "ltmle_msm": ("D", 14500),
    "lmtp_ltmle_msm": ("D", 30500),
    "longitudinal_sdr": ("D", 8000),
    "longitudinal_mtp": ("D", 2000),
    "stochastic_categorical_ltmle": ("D", 4000),
    "long_horizon_ltmle": ("D", 0),
    "in_sample_design_width_longitudinal": ("D", 20000),
    "default_bands": ("D", 4000),
}
# Seconds a draw from six draws each, used only until a family has 200 of its own.
FIRST = 0.7

out = Path(sys.argv[1])
total = 0.0
complete = True
for group in "ABCD":
    path = out / group / "ledger.sqlite"
    families = {k: n for k, (g, n) in FAMILIES.items() if g == group}
    if not path.exists():
        print(group, "has no ledger")
        complete = False
        total += sum(families.values()) * FIRST / 3600
        continue
    db = sqlite3.connect(f"file:{path}?mode=ro", uri=True, timeout=60)
    spent = db.execute("SELECT coalesce(sum(seconds),0) FROM costs").fetchone()[0]
    left = 0.0
    for family in {r[0] for r in db.execute("SELECT DISTINCT family FROM jobs")} - families.keys():
        print(group, "UNEXPECTED FAMILY", family)
        complete = False
    for family, requested in families.items():
        sides = {}
        for side in ("change", "base"):
            sides[side] = {
                number: (seconds, clip, error)
                for number, seconds, clip, error in db.execute(
                    "SELECT number,seconds,json_extract(data,'$.clip'),json_extract(data,'$.error') FROM jobs WHERE family=? AND side=?",
                    (family, side),
                )
            }
        change, base = sides["change"], sides["base"]
        clipped = {k for k, v in change.items() if v[1]}
        errors = sum(v[2] is not None for v in [*change.values(), *base.values()])
        asked = out / group / f"change-{family}-requested.json"
        if asked.exists() and json.loads(asked.read_text())["requested"] != requested:
            print(group, family, "ASKED FOR ANOTHER NUMBER OF DRAWS")
            complete = False
        whole = change.keys() == set(range(requested)) and asked.exists()
        paired = clipped == base.keys()
        complete &= whole and paired and not errors
        rate = sum(v[0] for v in change.values()) / len(change) if len(change) >= 200 else FIRST
        pair = (
            sum(v[0] for v in base.values()) / len(base)
            if len(base) >= 200
            else 1.5 * max([rate, *(change[k][0] for k in clipped)])
        )
        share = len(clipped) / len(change) if change else 0.0
        waiting = max(0.0, share * requested - len(base))
        left += (requested - len(change)) * rate + waiting * pair
        print(
            f"{group} {family}: {len(change)}/{requested} screened, {len(clipped)} clipped, "
            f"{len(base)} paired, {errors} unresolved, {'done' if whole and paired else 'open'}"
        )
    total += (spent + left) / 3600
    print(f"{group}: {spent / 3600:.2f} CPU hours spent, {left / 3600:.2f} projected to come")
print(f"whole audit: {total:.1f} CPU hours projected, cap {CAP:.0f}, complete: {complete}")
sys.exit(2 if total >= CAP else 0 if complete else 1)
