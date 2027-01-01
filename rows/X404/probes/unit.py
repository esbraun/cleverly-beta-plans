"""Prototype of the interval operation only, before bootstrap or pooling."""
from check import fit, convert, key, np, show
from cleverly.inference.results import linear_functional

def unit(a, d, sign=-1):
    names = [f"risk_regimen[{p} @ t=1]" for p in ("always", "never")]
    z = linear_functional(a.estimates, dict(zip(names, (sign, -sign))),
                          n=a.n, cluster=a.data.cluster, alpha=a.config.alpha_sig,
                          name=key, scale="difference",
                          support_kind="restricted_mean_difference", own_target=True)
    return z, d*np.array(z.plugin_interval)

if __name__ == "__main__":
    a = fit()
    b = convert(a, 7)
    z, ci = unit(b, 7)
    print(show(z, 7), max(abs(ci-7*np.array(a.estimates[key].plugin_interval))))
