import time, warnings
warnings.simplefilter("ignore")
from tests.studies import clustered_crossfit_ltmle_properties as A, few_cluster_crossfit_properties as B
for name, m in (("A", A), ("B", B)):
    t = time.time()
    rows = m.generate_property_rows(n_jobs=1, budget=20)
    s = m.summarize_properties(rows)
    print(name, f"{time.time()-t:.0f}s", "failed_replicates max", rows["failed_replicates"].max())
    print(s[["cell","role","coverage","se_ratio"]].to_string())
