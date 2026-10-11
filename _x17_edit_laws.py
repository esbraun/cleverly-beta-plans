P = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x17/tests/studies/oat_per_arm_laws.py"
s = open(P, encoding="utf-8").read()


def rep(old, new):
    global s
    assert s.count(old) == 1, old[:60]
    s = s.replace(old, new)


rep(
    """    ate_ratio = []
    ate_sd = []""",
    """    ate_ratio = []
    ate_sd = []
    ate_eif_sd = []""",
)
rep(
    """        ate_ratio.append(numerator / denominator)
        ate_sd.append(float(np.sqrt(numerator)))""",
    """        ate_ratio.append(numerator / denominator)
        ate_sd.append(float(np.sqrt(numerator)))
        ate_eif_sd.append(float(np.sqrt(denominator)))""",
)
rep(
    """        "ate_sd": ate_sd,""",
    """        "ate_sd": ate_sd,
        "ate_eif_sd": ate_eif_sd,""",
)
rep(
    """efficient influence function's variance, per arm mean), ``ate_ratio`` and
        ``ate_sd`` (the same, and the projection curve's standard deviation, for each
        contrast against arm 0),""",
    """efficient influence function's variance, per arm mean), ``ate_ratio``, ``ate_sd`` and
        ``ate_eif_sd`` (the same, the projection curve's standard deviation and the efficient
        influence function's, for each contrast against arm 0),""",
)
open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
