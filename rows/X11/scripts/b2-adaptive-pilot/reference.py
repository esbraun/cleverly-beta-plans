"""The parametric reference of the weight error: the parent's correct parametric learners
(cell ``declared``) on throwaway label 20271997, sample seed (1000 l + i) mod 2**32, fold seed
(1000 l + i + 500000) mod 2**32. Fit only, no harness. Usage: start count out."""
import json, sys, warnings
from tests.studies import _learned_regimen_k3_law as law
warnings.simplefilter("ignore")
label, start, count, out = 20271997, int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
with open(out, "a") as fh:
    for r in range(start, start + count):
        frame = law.draw(3200, (label * 1000 + r) % 2**32)
        result = law.fit(frame, "declared", (label * 1000 + r + 500000) % 2**32)
        fh.write(json.dumps({"label": label, "replicate": r, **law.weight_errors(result, frame)}) + "\n")
