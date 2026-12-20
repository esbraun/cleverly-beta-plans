"""Fixed-input variants of X151 F2, F11 and F12. Original sources are read-only."""
from pathlib import Path
import warnings
import sys

def run(name, code):
    print("probe", name, flush=True)
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("always")
        state = {"__name__":"__main__"}
        try:
            exec(compile(code, name, "exec"),state)
        except Exception as exc:
            print("exception", type(exc).__name__,str(exc)[:500])
        print("warnings", sorted({(w.category.__name__,str(w.message)[:160]) for w in seen}))
    return state

def variant(src):
    assert src.count('warnings.simplefilter("ignore")')==1
    return src.replace('warnings.simplefilter("ignore")','warnings.simplefilter("always")')

key, path = sys.argv[1:]
src=Path(path).read_text(encoding="utf-8")
run(key+" original",src)
if key=="f2":
    base=variant(src).split('\nst = CausalStudy')[0]
    assert base!=variant(src) and 'fit(jk1, type="BRR"' in base
    for psus in (32,16):
        for cf in (False,True):
            if (psus,cf)==(32,False): continue
            probe=base.replace("cross_fit=False",f"cross_fit={cf}")
            if psus==16:
                probe=probe.replace("32 / 31","16 / 15").replace("1:17","1:9").replace("32","16")
            run(f"F2 PSUs={psus} cf={cf}",probe)
elif key=="f11":
    assert "32/31" in src and "range(32)" in src
    # Preserve the earlier 16-PSU retention result. Use a different fold assignment here.
    run("F11 split",variant(src).replace("random_state=0","random_state=95304"))
elif key=="f12":
    setup=variant(src).split('print("weights"')[0]
    for cf in (False,True):
        base=setup.replace("cross_fit=False",f"cross_fit={cf}")
        for label, call in [
            ("plain","fit(f)"), ("constant",'fit(f.assign(w=2.),weights="w")'),
            ("integer",'fit(f, weights="w")'),("rescaled",'fit(f.assign(w=7.3*f.w),weights="w")')]:
            if not cf and label in ("integer","rescaled"): continue
            run(f"F12 cf={cf} {label}",base+"\nprint("+call+")\n")
else:
    raise ValueError(key)
