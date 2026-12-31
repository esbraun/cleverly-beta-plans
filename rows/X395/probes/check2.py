"""Re-use the original route, binomial-grid and shared-policy designs in memory."""

from pathlib import Path
from contextlib import redirect_stdout
import numpy as np, sys

home = Path(__file__).resolve().parent


def execute(file, *changes, main=True):
    src = file.read_text(encoding="utf8")
    for old, new in changes:
        assert old in src
        src = src.replace(old, new)
    ns = dict(__name__="__main__" if main else "probe", __file__=str(file))
    exec(compile(src, file.name, "exec"), ns)
    return ns


with (home / "checks2.txt").open("w", newline="") as f, redirect_stdout(f):
    sys.path.append(str(home.parent / "evidence-review"))
    execute(home.parent / "evidence-review/onmin.py")
    execute(
        home / "grid.py", ("q=t.ppf(.975,np.maximum(df,5))", "q=z"), ("d.to_csv(", "# d.to_csv(")
    )
    execute(
        home / "routes.py",
        ("min(e.effective_df or np.inf,max(5,e.small_sample_df))", "e.effective_df"),
        ("if (clustered", 'if (not e.name.startswith("rr") or clustered'),
    )
    f.flush()
# X334 records absent on the base. Use the pilot’s fitted-cell approximation on both arms.
pilot = execute(
    home.parents[1] / "X352/evidence/pilot.py",
    ("from ratio_hidden import hidden", ""),
    (
        "    return c,lab,state,*M",
        """    from cleverly.inference.delta import skew_widened_ci
    if not np.isfinite(now).all() or now[1]<=now[0]:return [0]*10
    today=e.effective_df
    small=min(today or np.inf,max(5.,e.small_sample_df))
    def read(df):
        l,h=skew_widened_ci(est,np.sqrt(y.variance),.05,df=df,acceleration=e.acceleration,margin=e.residual_margin)
        l,h=min(l,now[0]),max(h,now[1])
        return [l<=tr<=h,(h-l)/(now[1]-now[0]),l>0 or h<0]
    return [1,now[0]<=tr<=now[1],1,now[0]>0 or now[1]<0]+read(small)+read(today)
    return c,lab,state,*M""",
    ),
    main=False,
)
for c in [
    "skewed",
    "shared_rare",
    "natural",
    "large",
    "two_parts",
    "hidden_side",
    "empty_side",
    "tilt",
    "two_ways",
]:
    path = home / ("shared_" + c + ".txt")
    lines = path.read_text().splitlines() if path.exists() else []
    if lines and len(lines[0].split()) != 11:
        lines = []
        path.write_bytes(b"")
    n = sum(int(r.split()[0]) for r in lines)
    while n < 1000:
        z = np.array([pilot["one"]((c, i)) for i in range(n, n + 50)])
        with path.open("a", newline="") as f:
            print(50, *z.sum(axis=0), file=f)
        n += 50
    x = np.loadtxt(path)[:, 1:].sum(axis=0)
    print(c, x[0], np.round(x[1:] / x[0], 5), flush=True)
