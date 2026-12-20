"""X182-F5 p13. Assignment constants shared by the supervisor and probes."""
from pathlib import Path

PIN = "e42b72ba6b8aea7dde178f4c02ab8eb85654a62e"
AUDIT = Path(__file__).resolve().parents[2]
ARCHIVE = AUDIT.parent/"library-audit-2026-12-06/evidence/X182/probes"
ORIGINAL = ARCHIVE/"p13_g_bounds_smoke.py"
BLOBS = {
    ORIGINAL.name: "80348dbc7579d442a16c58d0630cafefea75c810",
    "p13_0.3_correct.txt": "81611604df911a2f28b66d264c4126bc491a6ceb",
    "p13_0.3_wrong.txt": "abccb52ed2c1b2580b4fb629490b29f8baee42d0",
    "p13_auto_correct.txt": "ecb7242d4fded5728d778b0ea3a3abb9986b166d",
}
CELLS = {"tight":("0.3","correct"), "omit":("0.3","wrong"),
         "auto":("auto","correct"), "autoomit":("auto","wrong"), "mild":("0.05","correct")}
BASE = {"pilot":18261000, "main":18262000, "confirm":18270000}
R = {"pilot":6, "history":200, "main":4000, "confirm":16000}
WIDTH = {"history":200, "main":50, "confirm":50}
GROUPS = ("pooled", "supported")
STEP = 84


def check(ok, why):
    if not ok:
        raise ValueError(why)


def sizes(stage):
    return dict.fromkeys(tuple(CELLS)[:3] if stage=="history" else CELLS, R[stage]//WIDTH[stage])


def output(stage):
    return Path("runs")/("R-bounds-"+stage)


def targets(stage, requested):
    if stage!="confirm":
        check(requested=="","unexpected confirmation groups")
        return () if stage=="history" else GROUPS
    check(requested in ("pooled","supported","pooled,supported"), "missing or invalid confirmation groups")
    return tuple(requested.split(","))
