import warnings, numpy as np
import cleverly.sensitivity.balance as B
rng = np.random.default_rng(1)
def old(matrix, rows, w):
    mask = np.zeros(matrix.shape[0], bool); mask[rows] = True
    return [B._weighted_moments(matrix[mask, j], w[mask]) for j in range(matrix.shape[1])]
def same(a, b): return np.float64(a).tobytes() == np.float64(b).tobytes()
def run(label, matrix, rows, w, errors):
    out = {}
    for name, fn in (("old", lambda: old(matrix, rows, w)),
                     ("full", lambda: B._group_moments(matrix, rows, w)),
                     ("means", lambda: B._group_moments(matrix, rows, w, means_only=True))):
        with warnings.catch_warnings(record=not errors) as rec:
            if errors: warnings.simplefilter("error", RuntimeWarning)
            else: warnings.simplefilter("always")
            try: r = fn(); e = None
            except BaseException as ex: r = None; e = type(ex).__name__
        out[name] = (r, e, None if errors else [str(x.message)[:40] for x in rec])
    o = out["old"][0]
    for k in ("full", "means"):
        r = out[k][0]
        if o is not None and r is not None:
            mb = all(same(o[j][0], r[0][j]) for j in range(len(o)))
            vb = all(same(o[j][1], r[1][j]) for j in range(len(o))) if k == "full" else None
        else: mb = vb = None
        print(f"{label:28s} err={errors!s:5} {k:5s} exc old={out['old'][1]} new={out[k][1]} means_bits={mb} var_bits={vb} warn old={out['old'][2]} new={out[k][2]}")
n, p = 9000, 7
M = rng.normal(size=(n, p)); M[5, 1] = np.nan; M[17, 2] = np.inf; M[40, 3] = -np.inf; M[41, 3] = np.inf
M[:, 4] = 3.0
w = rng.uniform(0.1, 2, n)
rows = np.flatnonzero(rng.random(n) < .6)
for errors in (False, True):
    run("nan/inf", M, rows, w, errors)
    run("one row", M, rows[:1], w, errors)
    run("empty rows", M, rows[:0], w, errors)
    w0 = w.copy(); w0[rows] = 0
    run("zero weights", M, rows, w0, errors)
    wn = w.copy(); wn[rows[3]] = np.nan
    run("nan weight", M, rows, wn, errors)
    wi = w.copy(); wi[rows[3]] = np.inf
    run("inf weight", M, rows, wi, errors)
    run("zero columns", M[:, :0], rows, w, errors)
    ws = w.copy(); ws[rows] = 0; ws[rows[0]] = 1.0; ws[rows[1]] = -1.0
    run("signed zero total", M, rows, ws, errors)
# blocked: shrink group elements
B._GROUP_ELEMENTS = 7 * 50
big = rng.normal(size=(20000, 13)); r = np.flatnonzero(rng.random(20000) < .7)
run("blocked short last", big, r, rng.uniform(0.1,2,20000), False)
