"""Fits on one checkout, hashed: what the tried fix of finding 2 moves.  python identical.py"""
import hashlib, sys, warnings; sys.path[:0] = ["src", ".", __file__.rpartition("/")[0]]; warnings.simplefilter("ignore")
import numpy as np
import finished_clusters as c
t = c.groups(4, 6000); t["id"] = np.arange(6000) // 100; t["v"] = np.where(t.id == 1, 5., 1.); t["w2"] = np.random.default_rng(1).uniform(.5, 1.5, 6000)
for label, bound, cols in [("plain", .1, {}), ("weighted", .1, {"weights": "w2"}), ("clustered", .1, {"id": "id"}), ("both, clips nothing", .001, {"id": "id", "weights": "v"}),
                           ("both, some withheld", .1, {"id": "id", "weights": "v"}), ("both, all withheld", .7, {"id": "id", "weights": "v"})]:
    for e in c.fit(t, bound, **cols).estimates.values():
        h = hashlib.sha256(np.asarray(e.influence_curve).tobytes() + repr((e.psi, e.plugin_std_error, e.plugin_interval, e.inference, e.reference_df)).encode())
        print(label, "|", e.name, e.inference, h.hexdigest()[:12])
