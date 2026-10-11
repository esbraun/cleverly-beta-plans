import sys, time, warnings, tracemalloc
WT = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x12"
sys.path[:0] = [WT, WT + "/src"]
warnings.simplefilter("ignore")
from tests.studies import longitudinal_mtp_common as c, longitudinal_mtp_properties as p, canonical_longitudinal_mtp as s
K = int(sys.argv[2]); n = int(sys.argv[1])
s.DENSITY_BINS = K; s.MECHANISM_ONLY_BINS = K
f = c.sample_continuous(n, 5)
tracemalloc.start(); t = time.time()
r = p.continuous_fit(f, "both_correct")
print(n, K, "seconds", round(time.time() - t, 1), "peak GiB", round(tracemalloc.get_traced_memory()[1] / 2**30, 2))
