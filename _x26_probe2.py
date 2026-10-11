import numpy as np
import _x26_probe as P
orig = P.bound_ratio
def br(theta_ic, plug, ctl, nu2, s2, eps, strength):
    out = {}
    for cfy, cfd in ((0.5, 0.3), (0.5, 0.5), (0.9, 0.9)):
        k = np.sqrt(cfy * cfd / (1 - cfd))
        out[f"{cfy},{cfd}"] = orig(theta_ic, plug, ctl, nu2, s2, eps, k)["lower"]
    return out
P.bound_ratio = br
for k, v in P.binary().items():
    print("binary", k, "nu2", round(v["nu2"], 4), "ratio_nu2", round(v["ratio_nu2"], 4), {a: round(b, 4) for a, b in v["bound_rm22"].items()}, "sd_plug", round(v["sd_plug"], 3), "sd_dr", round(v["sd_dr"], 3))
for c, icpt in ((((0.3, -0.2), (-0.2, 0.3)), (0.0, 0.0)), (((0.4, -0.3), (-0.3, 0.4)), (0.2, -0.1))):
    print("== multi", c, icpt)
    for k, v in P.multi(c, icpt).items():
        print(k, "nu2", round(v["nu2"], 4), "sd_plug", round(v["sd_plug"], 3), "sd_ctl", round(v["sd_ctl"], 3), "ratio_nu2", round(v["ratio_nu2"], 4), {a: round(b, 4) for a, b in v["bound_rm22"].items()})
