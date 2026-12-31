"""From either library root. Keep raw bytes in scratch, print compact hashes."""
import hashlib
import itertools
from pathlib import Path
import pickle
import sys
import warnings

import cleverly
from cleverly.interventions import RiskRatioTilt

assert Path(cleverly.__file__).resolve().parents[2] == Path.cwd()
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "probes"))
sys.argv[1:] = ["."]
from grid import case, run

raw = Path("../scratch")
base = Path.cwd().name == "base"
counts = {}
for k, x, y in itertools.product((1, 5), "TRSHFDP", "TRSHFDP"):
    key = f"{k}{x}{y}"
    code = x+y
    path = raw / f"{key}.bytes"
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        nodes, kw = case(code.replace("R","S"))
        nodes = tuple(RiskRatioTilt(.75) if letter=="R" else node for letter,node in zip(code,nodes))
        try:
            result = run(nodes,k,**kw)
        except Exception as exc:
            status = type(exc).__name__
            assert base or not path.exists(), key
            print(key,status,str(exc)[:100])
        else:
            payload = pickle.dumps((result.estimates,
                [(a.std_error,a.ci) if a.supplies_inference else None for a in result.estimates.values()],
                [(d.estimates,d.folds.assignment) for d in result.repeats],
                [w.category.__name__ for w in caught]),protocol=5)
            if base:
                path.write_bytes(payload)
                status = "BASE"
            elif path.exists():
                status = "equal" if payload==path.read_bytes() else "DIFFERENT"
            else:
                status = "new"
            print(key,status,len(payload),hashlib.sha256(payload).hexdigest())
    counts[k,status] = counts.get((k,status),0)+1
print(counts)
assert not any(status=="DIFFERENT" for k,status in counts)

