import sys, pickle, importlib.util
SP = "<scratch>"
spec = importlib.util.spec_from_file_location("d2c", f"{SP}/diag5c/d2c_select.py"); d2c = importlib.util.module_from_spec(spec); sys.modules["d2c"] = d2c; spec.loader.exec_module(d2c)
for sub in ("dev", "held"):
    data = pickle.load(open(f"{SP}/diag5c/sw_{sub}.pkl", "rb"))
    for fa in (20, 24):
        r = d2c.d7(data, "none|weighted|+0.0", 20, fa, 160, 20)
        att = {k: v for k, v in r["witnesses"].items() if k.endswith(":att")}
        low = sorted(att.items(), key=lambda kv: kv[1]["coverage"])[:3]
        print(sub, "F_att", fa, "fired", r["fired"], "lowest ATT witnesses", [(k, round(v["coverage"], 3), v.get("n")) for k, v in low], flush=True)
