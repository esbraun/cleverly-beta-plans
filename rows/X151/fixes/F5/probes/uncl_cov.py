"""Unclustered normal-reference coverage of the lib variant in f5_decomp.py output (the interval an
unclustered fit, row T02.binary, reports). Usage: python uncl_cov.py OUT.csv [...]"""
import sys, json, numpy as np, pandas as pd
T = json.load(open("/home/user/cleverly-beta-plans/rows/X151/fixes/F1/d2/truths.json"))
for f in sys.argv[1:]:
    d = pd.read_csv(f); d = d[d.variant == "lib"]; law = d.cell.iloc[0].replace("iid_", "")
    for e, g in d.groupby("est", sort=False):
        se = np.sqrt(g.var_uncl)
        print(law, e, "R", len(g), "SE ratio %.3f" % (np.sqrt(g.var_uncl.mean()) / g.psi.std()),
              "coverage %.3f" % np.mean(np.abs(g.psi - T[law][e]) <= 1.96 * se))
