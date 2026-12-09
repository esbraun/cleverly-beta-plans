"""X159 p05: bases, evaluated against hand formulas, and their edge cases (C2 exact, C3).

Also times the evaluation of wide bases at n = 100,000 (Additive of 100 cosines of size 6,
Tensor of two Cosine(…, 6) blocks, interactions(order=2) of 20 Linear components).
"""
import time, traceback, warnings
import numpy as np, pandas as pd
warnings.simplefilter("ignore")
from scipy.interpolate import BSpline as SciB
from cleverly.bases import (Additive, BSpline, Constant, Cosine, Indicators, Linear, Modifiers,
                            Sieve, Tensor, UserBasis, interactions)

rng = np.random.default_rng(0)
n = 500
f = pd.DataFrame({"a": rng.uniform(2, 5, n), "b": rng.uniform(-1, 1, n),
                  "c": rng.choice(["lo", "mid", "hi"], n)})
M = Modifiers(["a", "b", "c"], domains={"a": (2, 5), "b": (-1, 1)}, levels={"c": ("lo", "mid", "hi")})
from cleverly.bases import resolve
def ev(basis, frame=f, mods=M):
    return np.asarray(resolve(basis, mods).evaluate(frame, mods))
def report(name, ok, extra=""):
    print(f"{'PASS' if ok else 'FAIL'} {name} {extra}")

u = (f.a - 2) / 3
X = ev(Cosine(["a"], 4))
hand = np.column_stack([np.ones(n)] + [np.sqrt(2) * np.cos(j * np.pi * u) for j in range(1, 5)])
report("Cosine formula", np.allclose(X, hand), Cosine(["a"], 4).terms)
X = ev(Linear(["a", "b"]))
report("Linear formula", np.allclose(X, np.column_stack([np.ones(n), f.a, f.b])))
X = ev(Indicators("c"))
hand = np.column_stack([np.ones(n), f.c == "mid", f.c == "hi"]).astype(float)
report("Indicators formula (first level reference)", np.allclose(X, hand), Indicators("c").named(M).terms)
Xb = ev(BSpline(["a"], n_interior_knots=3, degree=3, intercept=False))
report("BSpline rows sum to one without intercept", np.allclose(Xb.sum(1), 1), Xb.shape)
knots = np.r_[[0] * 4, [0.25, 0.5, 0.75], [1] * 4]
hand = SciB.design_matrix(u.clip(0, 1 - 1e-12).to_numpy(), knots, 3).toarray()
report("BSpline equals scipy on equally spaced knots", np.allclose(Xb, hand, atol=1e-10))
Xi = ev(BSpline(["a"], n_interior_knots=3))
report("BSpline with intercept drops first and is full rank", np.linalg.matrix_rank(Xi) == Xi.shape[1], Xi.shape)
T = Tensor(Linear(["a"]), Linear(["b"]))
X = ev(T)
cols = {"(intercept)": np.ones(n), "a": f.a, "b": f.b, "a:b": f.a * f.b, "b:a": f.a * f.b}
report("Tensor of two Linear: columns match their term names", np.allclose(X, np.column_stack([cols[t] for t in T.terms])), T.terms)
I2 = interactions(Additive(Linear(["a"]), Linear(["b"]), Indicators("c")), order=2)
X = ev(I2)
report("interactions order 2 full rank", np.linalg.matrix_rank(X) == X.shape[1], f"{X.shape} {resolve(I2, M).terms}")
ub = UserBasis(lambda v: np.column_stack([v["a"] * v["b"]]), terms=("ab",), columns=("a", "b"), basis_kind="known")
X = ev(ub)
report("UserBasis receives the columns", np.allclose(X[:, -1], f.a * f.b), getattr(ub, "terms", None))
S = Sieve(Cosine(["a"], 6), size=3)
report("Sieve truncate nests", np.allclose(ev(Cosine(["a"], 6).truncate(3)), ev(Cosine(["a"], 6))[:, :4]))

# Edge cases
def attempt(name, fn):
    try:
        out = fn()
        print(f"RAN  {name}: {np.asarray(out).shape if out is not None else ''}")
    except Exception as e:
        print(f"RAISE {name}: {type(e).__module__}.{type(e).__name__}: {str(e)[:220]}")
g = f.copy(); g.loc[0, "a"] = 5.5
attempt("value outside domain, refuse", lambda: ev(Cosine(["a"], 3), g))
Mc = Modifiers(["a", "b", "c"], domains={"a": (2, 5), "b": (-1, 1)}, levels={"c": ("lo", "mid", "hi")}, outside="clip")
attempt("value outside domain, clip", lambda: ev(Cosine(["a"], 3), g, Mc))
g = f.copy(); g.loc[0, "a"] = np.nan
attempt("NaN in a continuous modifier (Cosine)", lambda: ev(Cosine(["a"], 3), g))
attempt("NaN in a continuous modifier (Linear)", lambda: ev(Linear(["a"]), g))
g = f.copy(); g.loc[0, "a"] = np.inf
attempt("inf in a modifier (Linear)", lambda: ev(Linear(["a"]), g))
g = f.copy(); g.loc[0, "c"] = "other"
attempt("undeclared level", lambda: ev(Indicators("c"), g))
g = f.copy(); g.loc[0, "c"] = None
attempt("None level", lambda: ev(Indicators("c"), g))
g = f.copy(); g["c"] = g["c"].astype("category")
attempt("pandas categorical modifier", lambda: ev(Indicators("c"), g))
g = f.copy(); g["c"] = g["c"].astype("string")
attempt("pandas string dtype modifier", lambda: ev(Indicators("c"), g))
g = f.copy(); g["a"] = g["a"].astype("float32")
attempt("float32 modifier", lambda: ev(Cosine(["a"], 3), g))
g = f.copy(); g["b"] = pd.array(np.round(g.b * 3).astype(int), dtype="Int64")
Mi = Modifiers(["b"], domains={"b": (-3, 3)})
attempt("nullable Int64 modifier (Linear), domain (-3, 3)", lambda: ev(Linear(["b"]), g, Mi))
g = f.copy(); g["b"] = pd.array(np.round(g.b * 3).astype(int), dtype="Int64"); g.loc[1, "b"] = pd.NA
attempt("pd.NA in Int64 modifier (Linear)", lambda: ev(Linear(["b"]), g, Mi))
attempt("Cosine size 0", lambda: Cosine(["a"], 0))
attempt("BSpline degree 0", lambda: BSpline(["a"], degree=0))
attempt("Modifiers domain low == high", lambda: Modifiers(["a"], domains={"a": (2, 2)}))
attempt("Modifiers domain reversed", lambda: Modifiers(["a"], domains={"a": (5, 2)}))
attempt("Modifiers domain inf", lambda: Modifiers(["a"], domains={"a": (0, np.inf)}))
attempt("Indicators with one level", lambda: ev(Indicators("c"), f, Modifiers(["c"], levels={"c": ("lo",)})))
attempt("Linear on string column", lambda: ev(Linear(["c"])))
attempt("Tensor of a basis with itself (duplicate columns)", lambda: ev(Tensor(Linear(["a"]), Linear(["a"]))))
attempt("Additive with duplicated component", lambda: ev(Additive(Linear(["a"]), Linear(["a"]))))
attempt("UserBasis without basis_kind", lambda: UserBasis(lambda v: v["a"][:, None], terms=("a",), columns=("a",)))
attempt("UserBasis returning wrong width", lambda: ev(UserBasis(lambda v: np.column_stack([v["a"], v["a"]]), terms=("x",), columns=("a",), basis_kind="known")))
attempt("UserBasis returning NaN", lambda: ev(UserBasis(lambda v: np.full((len(v["a"]), 1), np.nan), terms=("x",), columns=("a",), basis_kind="known")))
try:
    import polars as pl
    attempt("polars frame", lambda: ev(Cosine(["a"], 3), pl.from_pandas(f)))
except ImportError:
    print("polars not installed")
import pyarrow as pa
attempt("pyarrow Table", lambda: ev(Cosine(["a"], 3), pa.Table.from_pandas(f)))
attempt("dict of arrays", lambda: ev(Cosine(["a"], 3), {"a": f.a.to_numpy()}))

# Wide bases at n = 100,000
N = 100_000
W = pd.DataFrame(rng.uniform(-1, 1, (N, 100)), columns=[f"w{j}" for j in range(100)])
MW = Modifiers(list(W.columns), domains={c: (-1, 1) for c in W.columns})
for name, b in [("Additive of 100 Cosine(size 6)", Additive(*[Cosine([c], 6) for c in W.columns])),
                ("Cosine(100 columns, 6)", Cosine(list(W.columns), 6)),
                ("Sieve.default(100 modifiers) at its max", Sieve.default(MW).basis if hasattr(Sieve.default(MW), "basis") else None),
                ("interactions(order=2) of 20 Linear", interactions(Additive(*[Linear([c]) for c in W.columns[:20]]), order=2)),
                ("interactions(order=2) of 100 Linear", interactions(Additive(*[Linear([c]) for c in W.columns]), order=2)),
                ("Tensor(Cosine(w0,6), Cosine(w1,6))", Tensor(Cosine(["w0"], 6), Cosine(["w1"], 6)))]:
    if b is None:
        continue
    t = time.perf_counter()
    try:
        X = np.asarray(resolve(b, MW).evaluate(W, MW))
        print(f"TIME {name}: {X.shape} {time.perf_counter() - t:.2f}s {X.nbytes / 1e9:.2f} GB")
    except Exception as e:
        print(f"TIME {name}: raised {type(e).__name__}: {str(e)[:150]}")
