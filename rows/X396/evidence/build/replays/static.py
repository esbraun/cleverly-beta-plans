from pathlib import Path
import cleverly
assert Path(cleverly.__file__).resolve().is_relative_to(Path("tmle/src").resolve())
"""Declared draws only, compare the two interval rules in memory."""
import time
import warnings
from dataclasses import replace

import numpy as np
import psutil
from tests.studies import (
    adaptive_iptw_repeats_properties as ai,
    canonical_ipsi_repeated as ipsi,
    canonical_ltmle_repeated as outcome,
    canonical_sdr_repeated as sdr,
    ctmle_oat_per_arm_parametric_crossfit_properties as param,
    ctmle_oat_per_arm_properties as oat,
    longitudinal_repeated_crossfit_properties as long,
    repeated_crossfit as point,
    repeated_crossfit_properties as prop,
    structural_nested_mean_repeated as sn,
)
from tests.studies.evidence import properties as pr

warnings.filterwarnings("ignore")


def compare(label, i, f):
    changes = []
    n = shown = all_skew = adds = eligible = 0
    for name, e in f.estimates.items():
        if not name.startswith("ate"):
            continue
        n += 1
        if not e.supplies_inference or len(f.repeats) < 2:
            continue
        shown += 1
        parts = [r.estimates[name] for r in f.repeats]
        routes = [p._difference_arms() is not None and p._mover_arms() is None for p in parts]
        eligible += sum(routes)
        all_skew += int(all(routes))
        adds += int(any(p._added for p in parts))
        z=e
        e=replace(z,variance=z._split_base if z._split_base is not None else z.variance,
                  _split_base=None,_split_added=None,skew_interval=all(p.skew_interval for p in parts))
        if max(abs(np.subtract(z.ci, e.ci))) > 1e-12:
            changes.append((name, float(z.std_error/e.std_error),
                            float(np.ptp(z.ci)/np.ptp(e.ci))))
    print(label, i, len(f.repeats), n, shown, eligible, all_skew, adds, changes, flush=True)


def primary(mod, case, i):
    n = mod.STUDY.n_of(case)
    data, _ = mod.draw_scenario(case, n, i)
    if mod is point:
        f = mod.fit_cleverly(data, case)
    elif mod is sn:
        f = mod.fit(mod.SETUP_OF[case], data)
    elif mod is ai.study:
        f = mod.fit_pd_repeats(data, n, mod.replicate_seed(mod.STUDY, case, i))
    elif mod is long.study:
        f = mod.fit_scenario(case, data)
    elif mod is outcome:
        f = mod.fit_cleverly(data)
    else:
        f = mod.fit_cleverly(data, folds=mod.SCENARIO_FOLDS[case])
    compare(mod.STUDY.slug+"/"+case, i, f)


def property_draw(mod, prefix, i):
    batch, = mod.sampling_batches()
    cell = next(c for c in batch.cells if c.cell.startswith(prefix))
    seed = pr.sample_seed_streams({cell.seed: cell.replicates})[cell.seed][i]
    data, _ = pr._CellDraw(batch.estimator)((cell, i, int(seed)))
    f = batch.estimator(cell)().fit(data, **cell.fit_kwargs).single()
    compare(mod.STUDY.slug+"/"+cell.cell, i, f)


def run(i):
    for mod in (point, ai.study, sn, long.study, outcome, sdr, ipsi):
        for case in mod.STUDY.scenarios:
            if case not in ("law_m", "l"):
                primary(mod, case, i)
    property_draw(prop, "correctly_specified", i)
    property_draw(oat, "binary_repeats", i)
    group = param.GROUPS["repeats"]
    compare(param.STUDY.slug+"/repeats", i,
            param.fit_cleverly(param._draw(("repeats", i)), group.fits[0]))
    data = ai._draw(("pd_repeats", i, 0))
    for fit in ai.SCENES["pd_repeats"].fits:
        if "arms" in fit:
            compare(fit, i, ai.study.FITS[fit](data, ai.SCENES["pd_repeats"].n,
                                               ai._fit_seed("pd_repeats", i)))
    data = long.draw(("calibration_c", i, 1))
    compare("calibration_c", i, long.study.fit_scenario("law_c", data))


if __name__ == "__main__":
    start = time.process_time()
    print("case i splits differences shown_medians skew_parts all_skew any_T changes(name SE length)")
    for i in range(3):
        run(i)
    print("CPU seconds", time.process_time()-start,
          "peak MiB", round(psutil.Process().memory_info().peak_wset/2**20))
