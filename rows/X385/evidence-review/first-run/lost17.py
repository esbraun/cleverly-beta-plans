"""Refit the 17 flagged draws of the two clustered studies and read the gates. usage: lost17.py (from the merged checkout)"""
import importlib, sys, warnings
import pandas as pd
from scipy.stats import beta
warnings.filterwarnings("ignore")
IDS = {"few_cluster_arm_means_ltmle": ("arm_means_equal40_j10", [94, 174, 181, 255, 281, 365, 383, 585, 691, 717, 756, 814, 869, 895, 917, 975]), "few_cluster_crossfit_ltmle": ("few_equal_j20", [667])}
lo = lambda h, n: round(float(beta.ppf(0.005, h, n - h + 1)), 4)
for mod, (s, ids) in IDS.items():
    m = importlib.import_module("tests.studies." + mod)
    c = pd.read_parquet(f"tests/canonical/{mod}/replicates.parquet"); c = c[c.scenario == s]
    n = int(c.n.iloc[0]) if "n" in c else m.PRIMARY_N
    R = pd.DataFrame([x for r in ids for x in m.cleverly_rows(*m.draw_scenario(s, n, r), s, r)])
    for e, g in c.groupby("estimand"):
        x = R[R.estimand == e]; held = set(x.replicate[x.ci_lower.isna()]); d = g[g.replicate.isin(x.replicate)].set_index("replicate")
        shift = (x.set_index("replicate").estimate - d.estimate).abs().max()
        h, N, L = int(g.covered.sum()), len(g), int(d.covered[d.index.isin(held)].sum())
        sh = g[~g.replicate.isin(held)]; r = sh.std_error.mean() / (sh.estimate - sh.truth).std()
        print(mod, e, f"| committed {h}/{N} lower {lo(h,N)} | lost {len(held)}, {L} of them covered | as misses {h-L}/{N} lower {lo(h-L,N)} | left out {h-L}/{len(sh)} lower {lo(h-L,len(sh))} se/sd {r:.4f} | max shift {shift:.1e}")
