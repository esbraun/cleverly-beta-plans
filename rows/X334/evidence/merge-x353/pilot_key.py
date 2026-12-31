"""Identify the previous draw from its seed without generating any observations."""
from pathlib import Path
import json
import numpy as np
cell="half_hidden"
seed=int(np.random.SeedSequence([33419291,*cell.encode(),0]).generate_state(1)[0])
with Path("../scratch/half_hidden.ndjson").open() as source:
    first=json.loads(next(source))[0]
assert (first["cell"],first["seed"],first["rep"])==(cell,seed,0)
print(cell,seed,"matches pilot replicate 0")
