"""S2 20-draw failure-only probe. Not committed."""
import json, sys, time, warnings
WT = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x12"
sys.path[:0] = [WT, WT + "/src"]
warnings.simplefilter("ignore")
from tests.studies import longitudinal_mtp_properties as p
t = time.time()
print(json.dumps(p.failure_probe(20, n_jobs=1)), flush=True)
print("probe seconds", time.time() - t, flush=True)
