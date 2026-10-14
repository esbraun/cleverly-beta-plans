import json, sys
sys.path.insert(0, "/tmp/claude-0/-home-claude/44609520-f6c1-558c-92f0-35550266fee3/scratchpad")
import sizing
from tests.unit import test_sequential_baselines_design as d
from tests.studies import canonical_sequential_baselines as s
rows = sizing.load()
summ = sizing.summary(rows)
pilot = {k: (v["k"], round(v["ratio"], 4), round(v["noise"], 4), round(v["bias_over_sd"], 4), round(v["sqrt_n_sd"], 4)) for k, v in summ.items()}
d.PILOT.clear(); d.PILOT.update(pilot)
R = None
for r in range(400, 40001, 400):
    p = d.family_pass_probability(r)
    if p >= 0.95:
        R = r; break
print("R", R, "p", d.family_pass_probability(R), "p(R-400)", d.family_pass_probability(R - 400) if R > 400 else None)
import tests.studies.sequential_baselines_properties as props
props.CALIBRATION_REPLICATES = R
for e in s.ESTIMATORS:
    k, ratio, noise, bias, _ = pilot[f"misspecification_control/{e}_x_contrast__main_terms"]
    print("K1", e, ratio, bias, "power", 1 - d._pass(R, ratio, noise, bias))
for fam, side in (("fixed_mechanism_se", "above"), ("first_node_se", "below")):
    for c in s.PROPERTY_CELLS[fam]:
        print(fam, c, pilot[f"{fam}/{c}"][1], "power", round(d._direction_power(f"{fam}/{c}", side), 4))
cpu = rows.groupby("cell")["cpu_seconds"].mean()
per_set = {}
for fs in ["calibration_d2", "calibration_g", "calibration_d2s", "calibration_d2c", "calibration_gm", "misspecification_x"]:
    pass
json.dump({"pilot": pilot, "R": R}, open("/tmp/claude-0/-home-claude/44609520-f6c1-558c-92f0-35550266fee3/scratchpad/final.json", "w"), indent=1)
print("PILOT = {")
for k in sorted(pilot): print(f'    "{k}": {pilot[k]},')
print("}")
print("NOISE", {k.split("/")[1].split("__")[0]: v[4] for k, v in pilot.items() if k.startswith("interval_calibration/") and k.endswith("correctly_specified")})
