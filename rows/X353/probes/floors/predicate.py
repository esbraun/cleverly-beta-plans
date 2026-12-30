"""The draws and estimates that `splice.one` keeps are all that a refit of every draw changes."""
from splice import *

if __name__ == "__main__":
    todo = configurations()
    pick = [todo[i] for i in np.random.default_rng(3532).permutation(len(todo))[:80]]
    a = pd.concat([g for g, _ in Parallel(4)(delayed(one)(*c[1:5], 200, 225, None, False, True) for c in pick)])
    b = pd.concat([g for g, _ in Parallel(4)(delayed(one)(*c[1:5], 200, 225) for c in pick)])
    a = a[a.new != a.old]
    keys = lambda t: set(zip(t.cell, t.replicate, t.new, t.old))
    print("changed estimates of all draws", len(a), "of the chosen draws", len(b), "equal", keys(a.dropna(subset=["new"])) == keys(b.dropna(subset=["new"])))
