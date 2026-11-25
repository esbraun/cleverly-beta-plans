import sys, warnings, math
from concurrent.futures import ProcessPoolExecutor
warnings.filterwarnings("ignore")
import pandas as pd
def run(key):
    from tests.studies import longitudinal_mtp_properties as m
    return [dict(r) for r in m._run(key, m._draw(key))]
if __name__ == "__main__":
    from tests.studies import longitudinal_mtp_properties as m
    keys = [k for k in m._payloads(None) if m._replicate_of(k) in (0, 1)]
    print(len(keys), "keys", flush=True)
    rows = []
    with ProcessPoolExecutor(4) as ex:
        for out in ex.map(run, keys):
            rows += out
    new = pd.DataFrame(rows)
    old = pd.read_parquet(sys.argv[1])
    k = ["property", "cell", "replicate"]
    m2 = new.merge(old, on=k, suffixes=("_new", "_old"))
    print("rows refit", len(new), "matched", len(m2))
    worst = 0.0
    for c in ("estimate", "std_error"):
        d = ((m2[c+"_new"] - m2[c+"_old"]).abs() / m2[c+"_old"].abs().clip(lower=1e-12))
        print(c, "max rel diff", d.max(), "bitwise equal", int((m2[c+"_new"] == m2[c+"_old"]).sum()))
    m2["d_est"]=(m2.estimate_new-m2.estimate_old).abs(); m2["d_se"]=(m2.std_error_new-m2.std_error_old).abs(); m2["z"]=m2.d_est/m2.std_error_old
    print(m2.sort_values("z",ascending=False)[k+["estimate_new","estimate_old","d_est","d_se","z"]].head(32).to_string())
    print("covered equal", int((m2.covered_new == m2.covered_old).sum()), "of", len(m2))
