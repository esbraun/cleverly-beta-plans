"""F18 control M1 (identity calibration) re-read on the step 5c dev and held records of
``scale_L0.0065_noid``: the shipped candidate's interval under the ``raw`` variant (no variance
calibration, correction on) against the shipped one (k20). M1 fires if SE/SD <= 0.93 on EY1 and
on the ATE. Usage as ``controls_reread.py``."""

import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
import d2_select as d  # noqa: E402

KEY = d.ckey(("none", "weighted", 0.0))
out_path, roots = sys.argv[1], sys.argv[2:]
tmp = Path(tempfile.mkdtemp(prefix="m1-reread-"))
links = []
for i, root in enumerate(roots):
    for sub in ("dev", "held"):
        (tmp / str(i) / sub).mkdir(parents=True)
        for path in (Path(root) / sub).glob("S~scale_L0.0065_noid.*"):
            (tmp / str(i) / sub / path.name).symlink_to(path.resolve())
    links.append(str(tmp / str(i)))
s = d.d1._study()
out = {}
for sub in ("dev", "held"):
    rows = d.load(links, [sub])["S:scale_L0.0065_noid"]
    truth = d._sas_truth("S:scale_L0.0065_noid")
    for variant in ("k20", "raw"):
        for est in ("ey1", "ate"):
            recs = d._candidate_records(d._records_of(rows, variant, est), KEY, {})
            z = d.arrays(recs, float(truth[est]), 20.0)
            rd = d.reading(z, s.boot_seed("scale_L0.0065_noid", est))
            out[f"{sub}|{variant}|{est}"] = {
                "n": rd.n, "coverage": rd.coverage, "se_sd": rd.ratio, "se_sd_sd": rd.ratio_se,
            }
Path(out_path).write_text(json.dumps(out, indent=1))
for k, v in out.items():
    print(k, {a: round(b, 4) for a, b in v.items()})
