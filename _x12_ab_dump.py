"""Dump the first replications of studies with the code on sys.path. Not committed."""
import sys, pickle, warnings, importlib
root = sys.argv[1]
sys.path[:0] = [root + "/src", root]
warnings.simplefilter("ignore")
import cleverly
assert cleverly.__file__.replace("\\", "/").startswith(root), cleverly.__file__
from tests.studies.evidence.registry import registered
out = {}
for slug in sys.argv[3:]:
    record = [r for r in registered() if r.slug == slug][0]
    module = importlib.import_module(record.runner_module)
    _, _, rows = module.draw_and_fit(replicates=5, n=record.n, n_jobs=1)
    out[slug] = rows
pickle.dump(out, open(sys.argv[2], "wb"))
print("dumped", list(out))
