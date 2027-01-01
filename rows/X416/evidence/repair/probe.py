"""Run in either library tree with its own source on PYTHONPATH."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from time import perf_counter
import numpy as np
from tests.canonical import regenerate
from tests.unit.test_study_shards import fixture_plan, loop, inline
from tests.studies.evidence import properties, shards, replication

def probe(root):
    p = fixture_plan(2, 1)
    a = root / "one"
    shards.run(p, 1, a, seconds=0, execute=loop())
    marker = a / (str(p.checkpoints()[0])[:-7] + ".started")
    marker.parent.mkdir(parents=True, exist_ok=True)
    marker.write_text("9\n")
    with shards.owned(p, 1, a):
        try:
            shards.snapshot(p, 1, a, root / "busy")
        except ValueError as e:
            print("snapshot while owned", e)
        else:
            print("FAIL snapshot while owned")
    shards.snapshot(p, 1, a, root / "export")
    restored = root / "copy"
    shards.restore(p, 1, root / "export", restored)
    print("restored kill counts", [shards.load(f) for f in restored.rglob("*.kills")])
    shards.run(p, 1, restored, seconds=60, execute=loop())
    before = shards.history(restored)
    shards.run(p, 1, restored, seconds=0, execute=loop())
    print("sealed history unchanged", before == shards.history(restored))

with TemporaryDirectory() as d, patch.object(regenerate,"git_state",return_value={"clean":True,"head":"a"*40}), patch.object(regenerate,"python_versions",return_value={}), patch.object(replication,"Parallel",inline):
    probe(Path(d))

x = np.arange(2_000_000) % 2
t = perf_counter()
assert np.array_equal(properties._flags(x), x)
print("flags 2M seconds", round(perf_counter()-t, 4))
t = perf_counter()
p = fixture_plan(50000,8)
print("plan 50k seconds", round(perf_counter()-t, 4))
t = perf_counter()
p.keys((1,8))
p.checkpoints((1,8))
print("keys and paths seconds",round(perf_counter()-t,4))
with patch.object(shards, "decode", wraps=shards.decode) as decode:
    for _ in range(3):
        p.spec["implementation"]
    print("repeat decodes", decode.call_count)
