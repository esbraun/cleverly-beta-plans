"""20-draw failure probe of S1 and S2 at the fresh declarations. Not committed."""
import json, sys, time, warnings
WT = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x12"
sys.path[:0] = [WT, WT + "/src"]
warnings.simplefilter("ignore")
from tests.studies import policy_point_mtp_properties as p1, longitudinal_mtp_properties as p2
t = time.time()
print("S1", json.dumps(p1.failure_probe(20, n_jobs=14)), flush=True)
print("S2", json.dumps(p2.failure_probe(20, n_jobs=14)), flush=True)
print("seconds", time.time() - t, flush=True)
