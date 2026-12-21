import numpy as np, warnings
from tests.studies import clustered_panel_laws as law
from tests.studies import few_cluster_longitudinal_msm as m
for dn in ("k2_l3_censored_end", "k3_l2_none_survival", "k2_l2_censored_competing", "k1_l2_none_end"):
    d = law.DESIGNS_BY_NAME[dn]
    for link in m.LINKS:
        zs = []
        for rep in range(3):
            frame = law.draw(d, 150, "equal40", 500 + rep)
            fit = f"ltmle_in_sample_known_{link}"
            rows, _ = m.fit_rows(fit, d, "equal40", 150, rep, frame, requested=1)
            for r in rows:
                if r["cell"].endswith("__t_reference"):
                    zs.append((r["estimate"] - r["truth"]) / r["std_error"])
        zs = np.array(zs)
        print(dn, link, "n", len(zs), "mean z", round(zs.mean(), 2), "max |z|", round(np.abs(zs).max(), 2), flush=True)
