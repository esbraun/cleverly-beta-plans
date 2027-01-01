from pathlib import Path
import cleverly
assert Path(cleverly.__file__).resolve().is_relative_to(Path("tmle/src").resolve())
"""Match committed cells. Fresh fits on declared seeds, not registered evidence."""

import json
import sys
import time
from dataclasses import replace
from pathlib import Path

import numpy as np
from tests.studies import adaptive_iptw_properties as ap
from tests.studies import adaptive_iptw_repeats_properties as rp
from tests.studies import canonical_adaptive_iptw_pairing as pair
from tests.studies import longitudinal_repeated_crossfit_properties as lp


root = Path(__file__).parent


def run(study, label, seed, fn, ai=False):
    path = root / ("paired.txt" if Path(sys.argv[0]).stem == "paired" else "replay.txt")
    if path.exists() and any(
        (x["label"], x["seed"]) == (label, seed)
        for x in map(json.loads, path.read_text().splitlines())
    ):
        return

    tick = time.process_time()
    f = fn()
    elapsed = time.process_time() - tick
    changes = []
    for key, e in f.estimates.items():
        if not key.startswith("ate") or not e.supplies_inference:
            continue
        a = [r.estimates[key] for r in f.repeats]
        if not ai and not all(r._takes_skew() for r in a) and not any(r._added for r in a):
            continue
        if len(a)>1:
            z=replace(e, variance=e._split_base if e._split_base is not None else e.variance,
                _split_added=None,_split_base=None,_split_adaptive=False,skew_interval=all(x.skew_interval for x in a))
        else:
            z=replace(e,_adaptive_pair=None)
        factor=pair.variance_multiplier(e) if study is pair.STUDY else 1.
        if study is pair.STUDY:
            lev=e.leverage.multiplier if e.leverage and e.leverage.scales_variance else 1.
            np.testing.assert_allclose(e.std_error/np.sqrt(factor),np.sqrt(e.variance/lev),rtol=1e-10,atol=1e-13)
        changes.append([key,float(e.std_error/z.std_error),float(np.ptp(e.ci)/np.ptp(z.ci)),
            bool(np.max(abs(np.subtract(e.ci,z.ci)))>1e-12),float(e.psi),float(e.std_error),*map(float,e.ci),float(factor),float(z.std_error)])
    row = dict(study=study.slug, label=label, seed=seed, changes=changes, sec=elapsed)
    with path.open("a", newline="\n") as file:
        print(json.dumps(row), file=file, flush=True)


def main(i):
    for mod, name in [(ap, "pd_known"), (rp, "pd_repeats")]:
        scene = mod.SCENES[name]
        f = mod._draw((name, i, 0))
        for fit in scene.fits:
            if "regimes" in fit:
                run(
                    mod.STUDY,
                    fit,
                    i,
                    lambda: mod.study.FITS[fit](f, scene.n, mod._fit_seed(name, i)),
                    True,
                )
    for name in pair.STUDY.scenarios:
        if "pd_known_regimes" in name:
            n = pair.STUDY.n_of(name)
            frame, _ = pair.draw_scenario(name, n, i)
            run(
                pair.STUDY,
                name,
                i,
                lambda: pair.fit_scenario(name, frame, n, i)[0],
                True,
            )
    for name in ("law_d_ltmle", "law_d_sdr", "law_s"):
        n = lp.STUDY.n_of(name)
        frame, _ = lp.study.draw_scenario(name, n, i)
        run(lp.STUDY, name, i, lambda: lp.study.fit_scenario(name, frame))
    for name in (
        "calibration_d",
        "calibration_i",
        "calibration_s",
        "ipsi_primary",
        "increment_s",
    ):
        if i > 0 and name in ("calibration_i", "ipsi_primary"):
            continue
        frame = lp.draw((name, i, 1))
        for scenario in lp.FIT_SETS[name][1]:
            run(
                lp.STUDY,
                name + "." + scenario,
                i,
                lambda: lp.study.fit_scenario(scenario, frame),
            )


if __name__ == "__main__":
    for i in range(int(sys.argv[1])):
        main(i)
