"""The guard family fit.py's counts_of assigns a row (rev 11d density route)."""


def family(r):
    fam = r["counts"]["family"]
    if r["est"] == "hz_separable":
        return "hazard_separable"
    if r.get("density") in ("index", "classifier") and not fam.endswith(r["density"]):
        return fam + "_" + r["density"]
    return fam
