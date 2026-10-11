"""Pre-run probe of the S2 overfitting pair: 200 fresh-seed draws at n = 1,000, both designs."""
import sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd
sys.path[:0] = ["src", "."]

DRAWS, N, BASE = 200, 1_000, 917_000_000


def one(k):
    import warnings
    warnings.simplefilter("ignore")
    from tests.studies import longitudinal_mtp_common as common
    from tests.studies import longitudinal_mtp_properties as props
    frame = common.sample_continuous(N, BASE + k, noise=True)
    out = {"draw": k}
    for name, cfg, folds in (("crossfit", "overfit_crossfit", 5), ("control", "overfit_control", 1)):
        est = props.continuous_fit(frame, cfg, n_folds=folds)[props.UP]
        out[f"{name}_psi"] = float(est.psi)
        out[f"{name}_se"] = float(est.std_error)
    return out


if __name__ == "__main__":
    from tests.studies import longitudinal_mtp_properties as props
    truth = float(props.TRUTH[props.CONTINUOUS][props.UP])
    start = time.time()
    with ProcessPoolExecutor(14) as pool:
        rows = pd.DataFrame(list(pool.map(one, range(DRAWS))))
    rows.to_csv(sys.argv[1], index=False)
    z = 1.959963984540054
    for arm in ("crossfit", "control"):
        psi, se = rows[f"{arm}_psi"], rows[f"{arm}_se"]
        cover = (np.abs(psi - truth) <= z * se)
        rows[f"{arm}_cover"] = cover
        print(arm, "bias", psi.mean() - truth, "emp sd", psi.std(ddof=1), "mean se", se.mean(),
              "se ratio", se.mean() / psi.std(ddof=1), "coverage", cover.mean())
    gain = rows["crossfit_cover"].astype(float) - rows["control_cover"].astype(float)
    print("coverage gain", gain.mean(), "+/-", 1.96 * gain.std(ddof=1) / np.sqrt(DRAWS))
    print("seconds", time.time() - start)
