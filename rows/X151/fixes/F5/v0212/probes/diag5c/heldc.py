import sys, pickle, importlib.util
SP = "<scratch>"
spec = importlib.util.spec_from_file_location("d2c", f"{SP}/diag5c/d2c_select.py"); d2c = importlib.util.module_from_spec(spec); sys.modules["d2c"] = d2c; spec.loader.exec_module(d2c)
data = pickle.load(open(f"{SP}/diag5c/sw_held.pkl", "rb"))
for key in ("none|weighted|+0.0", "K1_2.42|weighted|+0.0"):
    for f, fa, fi in [(20, 24, 160), (20, 24, 40), (20, 20, 40), (20, 20, 160)]:
        r = d2c.evaluate(data, key, f, fa, fi, 20, blocks=("S", "W"))
        print(key, f, fa, fi, "fails", r["fails"], "| pooled", round(r["pooled_coverage"], 4), "| in-sample", r["in_sample"], round(r["in_sample"][1] / r["in_sample"][0], 4), flush=True)
