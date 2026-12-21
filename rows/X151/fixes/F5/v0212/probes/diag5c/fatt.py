import sys, pickle, importlib.util
SP = "<scratch>"
spec = importlib.util.spec_from_file_location("d2c", f"{SP}/diag5c/d2c_select.py"); d2c = importlib.util.module_from_spec(spec); sys.modules["d2c"] = d2c; spec.loader.exec_module(d2c)
sub = sys.argv[1]
data = pickle.load(open(f"{SP}/diag5c/sw_{sub}.pkl", "rb"))
key = sys.argv[2] if len(sys.argv) > 2 else "none|weighted|+0.0"
for f, fa, fi in [(20, 20, 160), (20, 24, 160), (20, 28, 160), (20, 32, 160), (20, 24, 40), (20, 32, 40), (25, 28, 160), (15, 24, 160)]:
    r = d2c.evaluate(data, key, f, fa, fi, 20, blocks=("S", "W"))
    print(f, fa, fi, "fails", r["fails"], "| ATT pool", r["att_pool"], "| in-sample", r["in_sample"], flush=True)
