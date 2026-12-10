"""J2d rev 9 calibration grid on the J2g base. Usage: grid.py N OUT.jsonl FAMILY [FAMILY ...]

Each fit runs in this process after gc.collect() under a fresh tracemalloc start; a warm-up fit of
each estimator at 1,000 rows first keeps imports and first-use caches out of the traced fits.  The
counts are the guard's own: ``cleverly.longitudinal._memory_guard.fit_counts`` is wrapped and the
FitCounts of the fit's own preflight (the first call; replicates skip it) are recorded beside the
traced peak, the retained bytes and the seconds.  Calls a refusal records keep the peak up to it.

Families (see ``CASES``): im, f10, wide, extra, mtp, msm, hz_point, hz_back, hz_path, hz_policy,
ext (axis extensions, checked not fitted), variants (learned, separable, levels), gap (default
learners, checked), big (the 100k subset).  Cells already in OUT (same case and n) are skipped, so a stopped run resumes.
"""
import dataclasses, gc, itertools, json, sys, time, tracemalloc, warnings

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from cases import DEFAULTS, Hs, build  # noqa: E402
from cleverly.longitudinal import _memory_guard  # noqa: E402

n, out = int(sys.argv[1]), sys.argv[2]
families = sys.argv[3:]
EOS = ("ltmle_eos", "sdr", "ipsi")
SURV = ("ltmle_surv", "sdr_surv", "ipsi_surv")


def cases_of(family):
    c = []
    if family.startswith("@"):  # a JSON list of cases (refit.py)
        return [{**DEFAULTS, **x} for x in json.load(open(family[1:]))]
    if family == "im":
        for est, T, R, F in itertools.product(EOS + SURV, (2, 4, 8), (1, 2, 4), (1, 3)):
            for H in (Hs(T) if est in SURV else [1]):
                c.append(dict(est=est, T=T, R=R, folds=F, H=H))
    elif family == "f10":
        for est, T in itertools.product(EOS + SURV, (4, 8)):
            c.append(dict(est=est, T=T, R=2, folds=10, H=T if est in SURV else 1))
        for est in ("mtp", "sdr_mtp"):
            c.append(dict(est=est, T=4, R=2, folds=10, H=1, B=10))
        for est in ("hz_point", "hz_back", "hz_path"):
            c.append(dict(est=est, T=4, R=2, folds=10, H=4))
    elif family == "wide":
        for est, R, P, T in itertools.product(("ltmle_eos", "ltmle_surv", "sdr", "ipsi"), (1, 2, 4), (32, 128), (4, 8)):
            c.append(dict(est=est, T=T, R=R, folds=3, H=T if est in SURV else 1, P=P))
        for est, R, P in itertools.product(("hz_point", "hz_back", "hz_path"), (1, 2), (32, 128)):
            c.append(dict(est=est, T=4, R=R, folds=3, H=4, P=P))
    elif family == "extra":
        for est in EOS + SURV:
            base = dict(est=est, T=4, R=2, folds=3, H=4 if est in SURV else 1)
            c += [dict(base, censor=True), dict(base, repeats=2), dict(base, boot=3)]
        for est, T, R in itertools.product(SURV + ("hz_back", "hz_path"), (4, 8), (1, 2)):
            c.append(dict(est=est, T=T, R=R, folds=3, H=T, J=2))
        for est in SURV:
            c.append(dict(est=est, T=4, R=2, folds=3, H=4, J=2, censor=True))
    elif family == "mtp":
        for est, T, R, B, F in itertools.product(("mtp", "sdr_mtp"), (2, 4, 8), (1, 2, 4), (5, 20, 0), (1, 3)):
            c.append(dict(est=est, T=T, R=R, folds=F, H=1, B=B))
    elif family == "msm":
        for T, R, F, surv in itertools.product((2, 4, 8), (2, 4), (1, 3), (False, True)):
            for H in (Hs(T) if surv else [1]):
                c.append(dict(est="msm", T=T, R=R, folds=F, H=H, surv=surv))
    elif family == "hz_point":
        for T, R, F, J in itertools.product((2, 4, 8), (1, 2), (1, 3), (1, 2)):
            for H in Hs(T):
                c.append(dict(est="hz_point", T=T, R=R, folds=F, H=H, J=J))
    elif family == "hz_back":
        for T, R, F in itertools.product((2, 4, 8), (1, 2, 4), (1, 3)):
            if T == 8 and R == 4:
                continue
            for H in Hs(T):
                c.append(dict(est="hz_back", T=T, R=R, folds=F, H=H))
    elif family == "hz_path":
        for T, R, F in itertools.product((2, 4, 8, 10, 12), (1, 2, 4), (1, 3)):
            for H in (Hs(T) if T <= 8 else [T]):
                c.append(dict(est="hz_path", T=T, R=R, folds=F, H=H))
    elif family == "hz_policy":
        for T, k, J in itertools.product((4, 8), (1, 2, 3, 4), (1, 2)):
            if k <= T:
                c.append(dict(est="hz_policy", T=T, R=2, folds=3, H=T, k=k, J=J))
    elif family == "ext":
        for est in EOS + SURV:
            c.append(dict(est=est, T=12, R=2, folds=3, H=12 if est in SURV else 1))
        for est in ("ltmle_eos", "ltmle_surv", "sdr", "hz_path", "hz_back"):
            c.append(dict(est=est, T=4, R=8, folds=3, H=4 if est != "ltmle_eos" and est != "sdr" else 1))
        for est in ("ltmle_surv", "sdr_surv", "ipsi_surv"):
            c.append(dict(est=est, T=4, R=2, folds=3, H=4, J=3))
        for est in ("ltmle_eos", "sdr", "ltmle_surv"):
            c.append(dict(est=est, T=4, R=2, folds=3, H=4 if est in SURV else 1, levels=6))
    elif family == "variants":
        c += [dict(est="learned", T=2, R=1, folds=3, H=1), dict(est="hz_separable", T=4, R=4, folds=3, H=4, J=2)]
    elif family == "hz_sep":
        # added after the first fit: a separable fit was under-predicted 3x as hazard_one_node, so
        # separable fits get their own family (hazard_separable): two static and two separable arms.
        for T, F, P in itertools.product((2, 4, 8), (1, 3), (2, 32)):
            for H in Hs(T):
                c.append(dict(est="hz_separable", T=T, R=4, folds=F, H=H, J=2, P=P))
    elif family == "rev10":
        # rev 10 (design review of rev 9): separable fits with two arms, and box corners (checked).
        for T, F, H, R in itertools.product((4, 8), (1, 3), ("T", 1), (2, 3)):
            c.append(dict(est="hz_separable", T=T, R=R, folds=F, H=T if H == "T" else 1, J=2))
        c += [dict(est="hz_back", T=8, R=8, folds=3, H=8), dict(est="ipsi_surv", T=12, R=4, folds=10, H=12),
              dict(est="ltmle_surv", T=12, R=8, folds=10, H=12, outcome="linear"),
              dict(est="sdr_surv", T=12, R=8, folds=10, H=12, outcome="linear"),
              dict(est="ltmle_surv", T=8, R=4, folds=10, H=8, J=3, outcome="linear"),
              dict(est="hz_path", T=12, R=4, folds=10, H=12, J=2)]
    elif family == "rev10_big":
        c += [dict(est="hz_separable", T=4, R=4, folds=3, H=4, J=2), dict(est="hz_separable", T=8, R=2, folds=3, H=8, J=2)]
    elif family == "rev11":
        # rev 11 (design review of rev 10, finding 1): hazard paths with four regimens and two causes, fitted.
        for T, F in itertools.product((4, 8, 12), (1, 3)):
            c.append(dict(est="hz_path", T=T, R=4, folds=F, H=T, J=2))
    elif family == "bins":
        # rev 11c: density bins above the fitted 93 (registered studies use 320 at n 2,000), checked.
        for est, T, R, F, B in itertools.product(("mtp", "sdr_mtp"), (2, 4), (1, 4), (1, 5), (40, 80, 160, 320)):
            c.append(dict(est=est, T=T, R=R, folds=F, H=1, B=B))
            if T == 2 and R == 4:
                c.append(dict(est=est, T=T, R=R, folds=F, H=1, B=B, P=1))
    elif family == "bins_low":
        # rev 11c third amendment (review finding 1): n 2,000 at low bins, fitted.
        for est, T, R, F, B in itertools.product(("mtp", "sdr_mtp"), (2, 4, 8), (1, 4), (1, 3, 10), (5, 20)):
            c.append(dict(est=est, T=T, R=R, folds=F, H=1, B=B))
    elif family == "bins_check":
        # rev 11c third amendment (review finding 6): held-out corners, checked (n from argv: 2,000 or 5,000).
        for est in ("mtp", "sdr_mtp"):
            if n == 2000:
                c += [dict(est=est, T=8, R=1, folds=1, H=1, B=320), dict(est=est, T=2, R=4, folds=10, H=1, B=320)]
            else:
                c.append(dict(est=est, T=2, R=4, folds=3, H=1, B=20))
    elif family == "dens":
        # rev 11d: the index-only and classifier density routes, fitted.
        T_, R_, F_ = ((2, 8), (1, 4), (1, 10)) if n >= 20000 else ((2, 4, 8), (1, 4), (1, 3, 10))
        if n >= 100000:
            T_, R_, F_ = (4,), (2,), (3,)
        for est, T, R, F in itertools.product(("mtp", "sdr_mtp"), T_, R_, F_):
            for B in ((80,) if n >= 100000 else (20, 320) if n >= 20000 else (20, 80, 320)):
                c.append(dict(est=est, T=T, R=R, folds=F, H=1, B=B, density="index"))
            c.append(dict(est=est, T=T, R=R, folds=F, H=1, B=0, density="classifier"))
    elif family == "dens_check":
        # rev 11d: held-out cells, checked.
        for est in ("mtp", "sdr_mtp"):
            c += [dict(est=est, T=4, R=2, folds=5, H=1, B=160, density="index"),
                  dict(est=est, T=4, R=2, folds=5, H=1, B=0, density="classifier")]
    elif family == "band":
        # rev 11e: the simultaneous band on and off, checked (n from argv; 100k: two cells only).
        base = [dict(est="ltmle_eos", H=1), dict(est="ltmle_surv", H="T"), dict(est="sdr", H=1), dict(est="ipsi", H=1),
                dict(est="mtp", H=1, B=20), dict(est="mtp", H=1, B=80, density="index"), dict(est="mtp", H=1, B=0, density="classifier"),
                dict(est="sdr_mtp", H=1, B=80, density="index"), dict(est="hz_point", H="T"), dict(est="hz_back", H="T"),
                dict(est="hz_path", H="T"), dict(est="hz_separable", H="T", J=2)]
        if n >= 100000:
            base, TR = [base[0], base[6]], [(4, 2)]
        else:
            TR = [(T, R) for T in (2, 4) for R in (2, 4)]
        for b in base:
            for T, R in TR:
                for sim in (False, True):
                    x = dict(b, T=T, R=R, folds=1, sim=sim)
                    x["H"] = T if b["H"] == "T" else 1
                    c.append(x)
    elif family == "gap":
        # finding 4a: the default learner library, one cell per family, checked only.  First
        # declared on rss.py's cells (T 8, R 4); no cell finished in an hour under tracemalloc, so
        # shrunk to two-node fits with two regimens (hazard one node: four nodes).
        for x in (dict(est="ltmle_surv", T=2, R=2, folds=3, H=2), dict(est="mtp", T=2, R=2, folds=3, H=1, B=20),
                  dict(est="sdr", T=2, R=2, folds=3, H=1), dict(est="sdr_mtp", T=2, R=2, folds=3, H=1, B=20),
                  dict(est="ipsi", T=2, R=2, folds=3, H=1), dict(est="hz_point", T=4, R=2, folds=3, H=4, J=1),
                  dict(est="hz_back", T=2, R=2, folds=3, H=2), dict(est="hz_path", T=2, R=2, folds=3, H=2)):
            c.append(dict(x, default=True))
    elif family == "big":
        for est, T, R in itertools.product(EOS + SURV, (4, 8), (1, 4)):
            c.append(dict(est=est, T=T, R=R, folds=3, H=T if est in SURV else 1))
        for est in ("mtp", "sdr_mtp"):
            c += [dict(est=est, T=4, R=2, folds=3, H=1, B=20), dict(est=est, T=4, R=2, folds=3, H=1, B=0)]
        c += [dict(est="hz_point", T=8, R=2, folds=3, H=8, J=2), dict(est="hz_path", T=8, R=2, folds=3, H=8),
              dict(est="hz_path", T=12, R=2, folds=3, H=12), dict(est="hz_back", T=4, R=2, folds=3, H=4),
              dict(est="hz_policy", T=8, R=2, folds=3, H=8, k=3, J=1)]
    return [{**DEFAULTS, **x} for x in c]


recorded = []
_real = _memory_guard.fit_counts


def _spy(*args, **kwargs):
    counts = _real(*args, **kwargs)
    recorded.append(counts)
    return counts


_memory_guard.fit_counts = _spy


def quiet(call):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return call()


def key(c):
    return json.dumps({k: c[k] for k in sorted(c)}, sort_keys=True)


done = set()
try:
    for line in open(out):
        r = json.loads(line)
        done.add(key({k: r.get(k, DEFAULTS.get(k)) for k in DEFAULTS.keys() | {"est", "T", "R", "folds", "H"}}) + f"/{r['n']}")
except FileNotFoundError:
    pass

warmed = set()
with open(out, "a") as fh:
    for fam in families:
        for c in cases_of(fam):
            if key({k: c.get(k) for k in DEFAULTS.keys() | {"est", "T", "R", "folds", "H"}}) + f"/{n}" in done:
                continue
            if c["est"] not in warmed:
                warmed.add(c["est"])
                try:
                    small = dict(c, T=min(c["T"], 2) if c["est"] not in ("hz_policy",) else c["T"], R=min(c["R"], 2),
                                 H=min(c["H"], 2), folds=1, repeats=1, boot=0, n_jobs=1, P=2)
                    quiet(build(small, 1000)[1])
                except Exception:
                    pass
            if fam == "bins" and 8 * 1.03 * n * c["B"] ** 2 > 10 * 2**30:
                # rev 11c: skip a cell whose leading term (8 n BB B^2 bytes, BB 1.03) alone passes 10 GiB
                continue
            try:
                engine, call = build(c, n)
            except Exception as e:
                rec = dict(c, family=fam if not fam.startswith("@") else c.get("family", "refit"), n=n, status="build_error", error=f"{type(e).__name__}: {str(e)[:300]}")
                fh.write(json.dumps(rec) + "\n"); fh.flush(); print(rec, flush=True); continue
            recorded.clear()
            gc.collect(); tracemalloc.start(); base = tracemalloc.get_traced_memory()[0]
            start = time.perf_counter(); status, err, result = "ok", None, None
            try:
                result = quiet(call)
            except Exception as e:
                status, err = "refused", f"{type(e).__name__}: {str(e)[:300]}"
            seconds = time.perf_counter() - start
            peak = tracemalloc.get_traced_memory()[1] - base
            del call
            gc.collect(); retained = tracemalloc.get_traced_memory()[0] - base
            tracemalloc.stop(); del result, engine
            counts = dataclasses.asdict(recorded[0]) if recorded else None
            rec = dict(c, family=fam if not fam.startswith("@") else c.get("family", "refit"), n=n, status=status, error=err, peak=peak, retained=retained,
                       seconds=round(seconds, 3), counts=counts, guard_calls=len(recorded))
            fh.write(json.dumps(rec) + "\n"); fh.flush()
            print(fam, " ".join(f"{k}={c[k]}" for k in ("est", "T", "R", "folds", "H", "J", "P", "B", "k")),
                  status, round(peak / 2**20, 1), "MiB", round(seconds, 1), "s", (err or "")[:100], flush=True)
