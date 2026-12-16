"""Prototype 2: homotopy with (a) the forward solve kept incrementally and (b) the products with G
taken on the inactive rows only. Same interface as homotopy.homotopy_path."""
import numpy as np, time, math
from scipy.linalg import blas, lapack
PIVOT = 1e-12; GROW = 64

class State:
    def __init__(self, gram, b):
        self.g, self.b = gram, b; q = self.q = gram.shape[0]
        self.cap = 0; self.a = 0; self.idx = []; self.slot = []
        self.L = np.zeros((0, 0), order="F"); self.GI = np.empty((q, 0), order="F")
        self.u = np.zeros(0); self.s = np.zeros(0); self.c = np.zeros(0)
        self.rowvar = np.arange(q); self.rowpos = np.arange(q); self.nI = q; self.r = b.copy()
        self._grow(GROW)
    def _grow(self, cap):
        cap = min(cap, self.q); a = self.a
        L = np.zeros((cap, cap), order="F"); L[:a, :a] = self.L[:a, :a]; L[np.arange(a, cap), np.arange(a, cap)] = 1.0
        GI = np.empty((self.q, cap), order="F"); GI[:self.nI, :a] = self.GI[:self.nI, :a]
        u = np.zeros(cap); u[:a] = self.u[:a]
        self.L, self.GI, self.u, self.cap = L, GI, u, cap
    def add(self, j, sign):
        a = self.a
        if a == self.cap: self._grow(self.cap + GROW)
        x = np.zeros(self.cap); x[:a] = self.g[self.idx, j]
        if a: x = blas.dtrsv(self.L, x, lower=1, overwrite_x=1)
        pivot = self.g[j, j] - x[:a] @ x[:a]
        if not pivot > PIVOT * self.g[j, j]: return False
        l = math.sqrt(pivot)
        self.L[a, :a] = x[:a]; self.L[a, a] = l
        self.u[a] = (sign - x[:a] @ self.u[:a]) / l
        rho = self.rowpos[j]; last = self.nI - 1
        if rho != last:
            self.GI[rho, :a] = self.GI[last, :a]; v = self.rowvar[last]
            self.rowvar[rho] = v; self.rowpos[v] = rho; self.r[rho] = self.r[last]
        self.nI = last; self.rowpos[j] = -1
        self.GI[:last, a] = self.g[self.rowvar[:last], j]
        self.idx.append(j); self.slot.append(a); self.a = a + 1
        self.s = np.append(self.s, sign); self.c = np.append(self.c, 0.0)
        return True
    def remove(self, p, lam):
        a = self.a; L = self.L; hyp = math.hypot; drot = blas.drot; u = self.u
        i = self.idx[p]; sign = self.s[p]
        if p: L[p:a - 1, :p] = L[p + 1:a, :p]
        for k in range(p, a - 1):
            col = L[:, k]; x, y = col[k + 1:a], L[k + 1:a, k + 1]
            f, g = x[0], y[0]; h = hyp(f, g)
            if f < 0: h = -h
            c, sn = f / h, g / h
            drot(x, y, c, sn, overwrite_x=1, overwrite_y=1)
            y[0] = 0.0
            uk, uk1 = u[k], u[k + 1]; u[k] = c * uk + sn * uk1; u[k + 1] = c * uk1 - sn * uk
            col[k:a - 1] = col[k + 1:a]
        u[a - 1] = 0.0
        L[a - 1, :a] = 0.0; L[:a, a - 1] = 0.0; L[a - 1, a - 1] = 1.0
        nI = self.nI; sp = self.slot[p]
        if sp != a - 1:
            self.GI[:nI, sp] = self.GI[:nI, a - 1]; self.slot[self.slot.index(a - 1)] = sp
        del self.idx[p]; del self.slot[p]; self.a = a - 1
        self.GI[nI, self.slot] = self.g[i, self.idx]
        self.rowvar[nI] = i; self.rowpos[i] = nI; self.r[nI] = sign * lam; self.nI = nI + 1
        self.s = np.delete(self.s, p); self.c = np.delete(self.c, p)
        return nI
    def _slotted(self, w):
        out = np.empty(self.a); out[self.slot] = w; return out
    def direction(self):
        a = self.a
        w = blas.dtrsv(self.L, self.u.copy(), lower=1, trans=1, overwrite_x=1)[:a]
        return w, self.GI[:self.nI, :a] @ self._slotted(w)
    def refresh(self, lam):
        """Exact point on the active set at lam, and the gradient on the inactive rows."""
        a = self.a
        if not a: self.r[:self.nI] = self.b[self.rowvar[:self.nI]]; return
        x = np.zeros(self.cap); x[:a] = self.s
        self.u = blas.dtrsv(self.L, x, lower=1, overwrite_x=1)
        x = np.zeros(self.cap); x[:a] = self.b[self.idx] - lam * self.s
        x = blas.dtrsv(self.L, x, lower=1, overwrite_x=1)
        self.c = blas.dtrsv(self.L, x, lower=1, trans=1, overwrite_x=1)[:a].copy()
        self.r[:self.nI] = self.b[self.rowvar[:self.nI]] - self.GI[:self.nI, :a] @ self._slotted(self.c)
    def rebuild(self, x):
        idx = np.flatnonzero(x); a = len(idx); q = self.q
        self.idx = idx.tolist(); self.slot = list(range(a)); self.a = 0; self.nI = 0
        self._grow(-(-max(a, 1) // GROW) * GROW); self.a = a
        inactive = np.flatnonzero(x == 0); self.nI = inactive.size
        self.rowvar[:self.nI] = inactive; self.rowpos[:] = -1; self.rowpos[inactive] = np.arange(self.nI)
        self.s = np.sign(x[idx]); self.c = x[idx].copy()
        if a:
            block = self.g[np.ix_(idx, idx)]
            c, info = lapack.dpotrf(block, lower=1)
            if info or not np.all(np.diag(c) ** 2 > PIVOT * np.diag(block)): return False
            self.L[:a, :a] = np.tril(c); self.GI[:self.nI, :a] = self.g[np.ix_(inactive, idx)]
            y = np.zeros(self.cap); y[:a] = self.s; self.u = blas.dtrsv(self.L, y, lower=1, overwrite_x=1)
        self.r[:self.nI] = self.b[inactive] - (self.GI[:self.nI, :a] @ self.c if a else 0.0)
        return True
    def full(self):
        x = np.zeros(self.q); x[self.idx] = self.c; return x

def homotopy_path(gram, linear, grid, polish, max_steps_per_segment=10**9, stats=None):
    q = gram.shape[0]; S = State(gram, linear)
    lam = float(np.max(np.abs(linear))); out = []
    st = dict(steps=0, adds=0, drops=0, bail=0, polish_steps=0, resync=0, t_polish=0.0, t_dir=0.0, t_add=0.0, t_rm=0.0, t_refresh=0.0)
    barred = -1; valid = True
    for target in map(float, grid):
        seg = 0
        while valid and lam > target:
            a, nI = S.a, S.nI
            t0 = time.perf_counter()
            if a: w, v = S.direction()
            else: w, v = np.zeros(0), np.zeros(nI)
            st["t_dir"] += time.perf_counter() - t0
            r = S.r[:nI]
            with np.errstate(divide="ignore", invalid="ignore"):
                d1 = (lam - r) / (1.0 - v); d2 = (lam + r) / (1.0 + v)
                d1[~(1.0 - v > 1e-14)] = np.inf; d2[~(1.0 + v > 1e-14)] = np.inf
                d = np.minimum(np.maximum(d1, 0.0), np.maximum(d2, 0.0))
                if barred >= 0: d[barred] = np.inf
                rho = int(np.argmin(d)) if nI else -1; d_in = d[rho] if nI else np.inf
                d_out = np.inf; p = -1
                if a:
                    dl = np.where(S.c * w < 0.0, -S.c / w, np.inf); p = int(np.argmin(dl)); d_out = dl[p]
            d_grid = lam - target; delta = min(d_in, d_out, d_grid)
            S.c = S.c + delta * w; r -= delta * v; barred = -1
            if delta == d_grid: lam = target; break
            lam -= delta; st["steps"] += 1; seg += 1
            t0 = time.perf_counter()
            if d_out <= d_in:
                barred = S.remove(p, lam); st["drops"] += 1; st["t_rm"] += time.perf_counter() - t0
            else:
                j = int(S.rowvar[rho])
                if not S.add(j, float(np.sign(r[rho]))): valid = False; st["bail"] += 1; break
                st["adds"] += 1; st["t_add"] += time.perf_counter() - t0
            if seg > max_steps_per_segment: valid = False; st["bail"] += 1; break
        t0 = time.perf_counter()
        if valid: S.refresh(target)
        st["t_refresh"] += time.perf_counter() - t0
        start = S.full() if (valid or lam > target) else (out[-1] if out else np.zeros(q))
        t0 = time.perf_counter(); steps = [0]
        x = polish(gram, linear, target, start, steps)
        st["t_polish"] += time.perf_counter() - t0; st["polish_steps"] += steps[0]
        out.append(x); lam = target
        if not (valid and steps[0] == 0 and np.array_equal(x, start)):
            valid = S.rebuild(x); st["resync"] += 1; barred = -1
    if stats is not None: stats.update(st)
    return out

if __name__ == "__main__":
    import sys, pickle
    from cleverly.estimators import atmle
    d = pickle.load(open(sys.argv[1], "rb")); G, b, grid = d["gram"], d["linear"], d["grid"]
    cap = int(sys.argv[2]) if len(sys.argv) > 2 else 10**9
    def polish(G, b, lam, start, steps): return atmle._lasso(G, b, lam, start, steps, None)
    st = {}; t = time.perf_counter()
    out = homotopy_path(G, b, grid, polish, cap, st); T = time.perf_counter() - t
    print(f"q={G.shape[0]} time {T:.2f}s", {k: (round(v, 2) if isinstance(v, float) else v) for k, v in st.items()})
    print("worst kkt/slack", max(atmle._optimality(G, b, float(l), x) / atmle._slack(b, float(l)) for l, x in zip(grid, out)))
    pickle.dump(np.array(out), open(sys.argv[1].replace("prob", "hsol"), "wb"))
    try:
        ref = pickle.load(open(sys.argv[1].replace("prob", "sol"), "rb")); new = np.array(out)
        gap = np.linalg.norm(new - ref, axis=1) / np.maximum(np.linalg.norm(ref, axis=1), 1e-300)
        supp = sum(int(((n != 0) != (o != 0)).sum()) for n, o in zip(new, ref))
        fit = [float(np.sqrt(max((n - o) @ G @ (n - o), 0))) for n, o in zip(new, ref)]
        print("max norm-rel coef gap vs current", gap.max(), "at", int(gap.argmax()), "median", np.median(gap), "support diffs", supp, "max fit gap", max(fit))
    except FileNotFoundError: pass
