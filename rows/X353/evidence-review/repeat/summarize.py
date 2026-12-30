"""Summarize paired horizon-two reports, including failures and withheld intervals."""
from pathlib import Path
import numpy as np
import pandas as pd

root = Path(__file__).parent
hidden = .8 * .5 * .9 * (.01 + .17 * .5)
truth = .2 + hidden
keys = ["n", "seed", "mode"]


def read(rev):
    d = pd.read_csv(root / f"ordinary-{rev}.csv", dtype=str)
    for k in d.columns:
        if k not in ("mode", "status", "label", "error", "detail"):
            d[k] = d[k].map(float if k not in ("n", "seed") else int)
    print(rev, len(d), d.status.value_counts(dropna=False).to_dict())
    if "error" in d:
        print(d.groupby(["mode", "error"]).size())
        print(d.dropna(subset=["error"]).groupby("error").detail.first().to_dict())
    d["shown"] = d.lo.notna()
    d["hit"] = (d.lo <= truth) & (truth <= d.hi)
    d["gap"] = np.maximum(0, np.maximum(d.lo - truth, truth - d.hi))
    d["width"] = d.hi - d.lo
    assert not d.duplicated(keys).any()
    return d.set_index(keys).sort_index()


new, old = read("head"), read("fcae02df")
assert new.index.equals(old.index)
valid = new.psi.notna() & old.psi.notna()
both = new.shown & old.shown
print("truth, hidden", truth, hidden)
for name, mask in {
    "different failures": new.psi.isna() != old.psi.isna(),
    "changed psi": valid & (new.psi != old.psi),
    "changed status": valid & (new.status != old.status),
    "changed label": valid & (new.label != old.label),
    "changed shown": new.shown != old.shown,
    "variance fell": valid & (new["var"] < old["var"]),
    "narrower": both & (new.width < old.width),
    "not nested": both & ((new.lo > old.lo) | (new.hi < old.hi)),
    "worse gap": both & (new.gap > old.gap),
    "lost hit": both & old.hit & ~new.hit,
    "gained hit": both & ~old.hit & new.hit,
    "wider": both & (new.width > old.width),
    "changed unflagged width": both & new.flag.eq(0) & (new.width != old.width),
}.items():
    print(name, mask.sum(), list(new.index[mask][:3]))
print("labels", new.label.value_counts().to_dict(), "flags vs node", pd.crosstab(new.flag, new.node))
print("all fits by size and mode, then flag only")
print("n mode valid shown hit oldHit flagged shownF hitF oldHitF medianR short medianPositiveGap maxGap meanWidthF oldWidthF riskRows high late clipped")
for (n, mode), a in new.groupby(level=["n", "mode"]):
    b = old.loc[a.index]
    f = a[a.flag == 1]
    g = b.loc[f.index]
    print(n, mode, a.psi.count(), a.shown.sum(), a.hit.sum(), b.hit.sum(),
          len(f), f.shown.sum(), f.hit.sum(), g.hit.sum(), round(f.reach.median(), 6),
          (f.reach < hidden).sum(), round(f.loc[f.gap > 0, "gap"].median(), 6),
          round(f.gap.max(), 6), round(f.width.mean(), 6), round(g.width.mean(), 6),
          *(int(f[k].sum()) for k in ["double", "high", "late", "clipped"]))
flag = new[new.flag == 1]
for mode, f in flag.groupby(level="mode"):
    g = old.loc[f.index]
    print(mode, "flags", len(f), "shown", f.shown.sum(), "hit", f.hit.sum(), g.hit.sum(),
          "R below hidden", (f.reach < hidden).sum(), "status", f.status.value_counts().to_dict())
    if f.shown.any():
        worst = f.gap.idxmax()
        print("worst", worst, f.loc[worst].to_dict(), "old", g.loc[worst, ["lo", "hi"]].tolist())
for mode in ["tree", "logit"]:
    a = flag.xs(mode, level="mode")
    b = flag.xs(mode + "-low", level="mode")
    c = flag.xs("known-low", level="mode")
    print(mode, "paired", (a.reach < b.reach - 1e-12).sum(),
          "crossed hidden", ((a.reach < hidden) & (b.reach >= hidden)).sum(),
          "low vs known crossed", ((b.reach < hidden) & (c.reach >= hidden)).sum())
    print(pd.crosstab(a.late > 0, np.where(a.shown, np.where(a.hit, "hit", "miss"), "withheld")))
    print("late with low bound and short", ((b.late > 0) & (b.reach < hidden)).sum())
    print("default short and missed", ((a.reach < hidden) & (a.gap > 0)).sum())
    print("max R deficit", (hidden-a.reach).max())
    for idx in a[(a.late > 0) & (a.gap > 0)].index[:2]:
        print(idx, a.loc[idx].to_dict(), "low R", b.loc[idx].reach, "known R", c.loc[idx].reach)

prior = read("20d12fd2")
assert prior.index.equals(new.index)
for label, other in (("main", old), ("before repair", prior)):
    for group, modes in (("all", new.index.levels[2]), ("auto untrimmed", ["tree", "cross", "logit"])):
        sub = new[new.index.get_level_values("mode").isin(modes)]
        ref = other.loc[sub.index]
        print(label, group, len(sub), "shown", sub.shown.sum(), "hits", sub.hit.sum(), ref.hit.sum(),
              "not nested", ((sub.lo > ref.lo) | (sub.hi < ref.hi)).sum(),
              "max loss", max(0, (sub.lo - ref.lo).max(), (ref.hi - sub.hi).max()),
              "changed status", (sub.status != ref.status).sum(), "changed point", (sub.psi != ref.psi).sum(),
              "wider", (sub.width > ref.width).sum())
        print("unflagged shown, hits", sub.loc[sub.flag == 0, "shown"].sum(), sub.loc[sub.flag == 0, "hit"].sum())
for mode in ("logit", "tree", "cross", "tree-trim", "tree-low", "logit-low", "known-low"):
    a = flag.xs(mode, level="mode")
    b = old.xs(mode, level="mode").loc[a.index]
    if mode == "tree-trim":
        # After trimming the stored denominator is implied, not a fitted probability.
        continue
    print(mode, "doubly treated, high, late, clipped", a[["double", "high", "late", "clipped"]].sum().tolist(),
          "median of within-draw mean g", a.avg_g.median(),
          "max old miss", b.gap.max(), "max new miss", a.gap.max(),
          "max reach deficit", (hidden-a.reach).clip(lower=0).max())
    print("short shown", ((a.reach < hidden) & a.shown).sum(),
          "short and late", ((a.reach < hidden) & (a.late > 0)).sum())
    if mode in ("tree", "logit"):
        low = flag.xs(mode+"-low", level="mode")
        print("low recovered hits on shown", (a.shown & ~a.hit & low.hit).sum(),
              "low lost hits on shown", (a.hit & low.shown & ~low.hit).sum())
        for key in a[a.gap > 0].index:
            print(key, "upper, old, low, reach, low", a.hi[key], b.hi[key], low.hi[key],
                  a.reach[key], low.reach[key])

a = flag[flag.index.get_level_values("mode").isin(["tree", "cross", "logit"]) & flag.shown]
for mode, sub in a.groupby(level="mode"):
    other = old.loc[sub.index]
    print(mode, "shown flags, width ratio median and max", len(sub),
          (sub.width / other.width).median(), (sub.width / other.width).max())
print("shown flags at defaults", len(a), "new, main hits", a.hit.sum(), old.loc[a.index].hit.sum(),
      "width ratio median and max", (a.width / old.loc[a.index].width).median(),
      (a.width / old.loc[a.index].width).max())
