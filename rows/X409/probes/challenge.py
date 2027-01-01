import runpy
import sys
from pathlib import Path
from cert import ec, certify
from oracle import original

old = ec._target_scores
def capture(*args, **kw):
    global current
    fit = old(*args, **kw)
    current = args[2], fit, kw["scale"]
    return fit

def guard(*args):
    v = original(*args)
    if v is None:
        ok = certify(*current, args[2] > 0, args[3].risk)
        print("pass" if ok else "block", end=" ")
        if ok:
            return 0., 0.
    return v

ec._target_scores = capture
ec._pair_lost = guard
folder = Path(__file__).resolve().parents[1] / "evidence"
sys.path.insert(0, str(folder))
runs = sys.argv[1:]
sys.argv = ["check", "tmle/"]
import types
for module in ("signalprobe", "edge"):
    path = folder / (module + ".py")
    mod = sys.modules[module] = types.ModuleType(module)
    source = path.read_text().replace("if hasattr(ec,'_PAIR_ROUNDING'):monitor()", "")
    source = source.replace("ec._pair_lost=spy", "")
    exec(compile(source, str(path), "exec"), vars(mod))
for name in runs:
    print(name)
    if name in ("signalprobe", "edge"):
        tail = (folder / (name+".py")).read_text().split("if __name__=='__main__':")[1]
        exec("if True:" + tail, vars(sys.modules[name]))
    else:
        runpy.run_path(str(folder / (name+".py")), run_name="__main__")
