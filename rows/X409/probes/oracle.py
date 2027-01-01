from base import fit, np, pd, seed
from cleverly import effect_curves as ec
from unittest.mock import patch

original = ec._pair_lost


def oracle(*args):
    result = original(*args)
    if result is None:
        return 0., 0.
    return result


def show(d):
    with patch.object(ec, "_pair_lost", oracle):
        r, _ = fit(d)
    v = r["risk_difference[S - Z]"]
    print(r.span["rank"], v.psi, v.plugin_std_error, v.supplies_inference, v.inference)


if __name__ == "__main__":
    w, a, y = np.tile(np.indices((3, 2, 2)).reshape(3, -1), 40)
    s = (w - 1) / 4
    d = pd.DataFrame(dict(W=w, A=a, Y=y, S=s, Z=-s, G=np.arange(len(s)) // 12))
    show(d)
    for i in range(100):
        rng = np.random.default_rng([seed, 40, 5, 1, i + 1])
        w = np.repeat(np.arange(40) % 2, 2)
        a = np.concatenate([rng.permutation(2) for _ in range(40)])
        y = rng.binomial(1, .05, size=80)
        if y.sum() and not np.diff(y.reshape(-1, 2)[1::2], axis=1).any():
            d = pd.DataFrame(dict(A=a, W=w, Y=y, S=w/8, Z=-w/8, G=np.arange(80)//2))
            r, _ = fit(d)
            if isinstance(r, str) and "above rounding" in r:
                print(i, y.sum(), end=" ")
                show(d)
