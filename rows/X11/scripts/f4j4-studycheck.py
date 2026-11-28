"""R6 study check (plan section 5): does any registered level study's data hold an empty
(arm, Z = z) cell, with the Delta mask?  Reads the generated samples at the recorded seeds;
fits nothing."""
import importlib, sys, warnings
warnings.simplefilter("ignore")
import numpy as np

def cells(frame, name):
    z = frame["Z"].to_numpy(dtype=float)
    a = frame["A"].to_numpy(dtype=float)
    obs = np.ones(len(frame), bool)
    for col in ("Delta", "delta", "D"):
        if col in frame.columns:
            obs = frame[col].to_numpy(dtype=float) == 1
    w = frame["w"].to_numpy(dtype=float) if "w" in frame.columns else np.ones(len(frame))
    worst = None
    for level in (0.0, 1.0):
        for arm in np.unique(a):
            m = float(np.sum(w[(z == level) & (a == arm) & obs]))
            if worst is None or m < worst[0]:
                worst = (m, level, arm)
    return worst

def report(label, frames):
    count = 0; smallest = None
    for frame in frames:
        if "Z" not in frame.columns:
            continue
        count += 1
        w = cells(frame, label)
        if smallest is None or w[0] < smallest[0]:
            smallest = w
    print(f"{label}: {count} samples, smallest cell mass {smallest}", flush=True)

def primary(modname, keep=lambda s: True):
    m = importlib.import_module(f"tests.studies.{modname}")
    st = m.STUDY
    for scenario in st.scenarios:
        if not keep(scenario):
            continue
        frames = (m.draw_scenario(scenario, st.n, r)[0] for r in range(st.replicates))
        report(f"{modname}/{scenario} n={st.n} R={st.replicates}", frames)

which = sys.argv[1]
if which == "primary":
    for mod in ("canonical_cde_tmle", "learned_rule_intermediate", "ovb_limit_coverage", "projection_evidence"):
        primary(mod)
    primary("learned_rule_optimal_compositions", keep=lambda s: "intermediate" in s)
elif which == "cde_props":
    m = importlib.import_module("tests.studies.cde_tmle_properties")
    report("cde_tmle_properties", (m._draw(key) for key in m._payloads()))
elif which == "lri_props":
    m = importlib.import_module("tests.studies.learned_rule_intermediate_properties")
    report("learned_rule_intermediate_properties", (m._draw(key) for key in m._payloads(m.STUDY, None)))
