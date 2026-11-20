"""K2d plan item 7: the K2c replay keys whose glmstar arm polished or fell back, plus 50 random
K2c replay keys (seed 20261122). Writes glmstar-keys.json for ``k2c-replay/replay.py replay --keys``.

    python glmstar_keys.py OUT_DIR
"""
import gzip
import json
import sys
from pathlib import Path

import numpy as np

K2C = Path(__file__).resolve().parent.parent / "k2c-replay"
SEED = 20261122
keys, worked = set(), set()
for run in ("run", "run-three-class"):
    with gzip.open(K2C / run / "replay.jsonl.gz", "rt") as handle:
        for line in handle:
            item = json.loads(line)
            key = (item["study"], int(item["job"]), int(item["position"]))
            keys.add(key)
            if item.get("arm") == "glmstar" and any(
                p.get("polished", 0) > 0 or p.get("fallbacks", 0) > 0 for p in item.get("paths", [])
            ):
                worked.add(key)
rest = sorted(keys - worked)
rng = np.random.default_rng(SEED)
random = {rest[i] for i in rng.choice(len(rest), size=50, replace=False)}
chosen = sorted(worked | random)
out = Path(sys.argv[1])
(out / "glmstar-keys.json").write_text(json.dumps([list(k) for k in chosen]))
print({"k2c_replay_keys": len(keys), "polished_or_fallback": len(worked), "random": len(random), "total": len(chosen)})
