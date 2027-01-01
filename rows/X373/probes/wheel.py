"""CPU wheel acceptance. No args checks correctness. Two checkout roots time A and B."""
import json
import os
import re
import subprocess
import sys
import threading
import timeit
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np


def compare():
    for mode in ("bare", "loaded"):
        rows = []
        for _ in range(3):
            procs = []
            try:
                for root in sys.argv[1:]:
                    paths = [str(Path(root).resolve() / p) for p in ("src", ".")]
                    env = dict(os.environ, PYTHONPATH=os.pathsep.join(paths))
                    procs.append(subprocess.Popen(
                        [sys.executable, __file__, mode], env=env, text=True,
                        stdin=subprocess.PIPE, stdout=subprocess.PIPE))
                for p in procs:
                    assert p.stdout.readline().strip() == "ready"
                for _ in range(5):
                    for i in (0, 1, 1, 0):
                        p = procs[i]
                        print("run", file=p.stdin, flush=True)
                        rows.append(json.loads(p.stdout.readline()))
            finally:
                for p in procs:
                    p.stdin.close()
                    assert p.wait(timeout=60) == 0
        a = np.array(rows).reshape(-1, 2, len(rows[0]))
        a[1::2] = a[1::2, ::-1].copy()
        b = a[:, 1]
        a = a[:, 0]
        ids = np.random.default_rng(373).integers(len(a), size=(10000, len(a)))
        delta = np.median((b-a)[ids, 0], axis=1)/np.median(a[ids, 0], axis=1)
        low = np.quantile(delta, .025)
        print(mode, "fit/default ms, outer/nested us", np.median(a, 0),
              np.median(b, 0), "lower", low)
        if mode == "bare" and low > .02:
            print("BLOCK")


if __name__ == "__main__" and len(sys.argv) == 3:
    compare()
    sys.exit()

from repro import u, t, fit
from cleverly.learners.torch._core import fit_threads
import joblib


def bench(mode):
    if mode == "loaded":
        import torch as backend
        backend.set_num_threads(4)
    u.set_thread_limit(1)
    t._Logged._note = lambda *_: None
    t._openmp = lambda: 1

    def block():
        with u.thread_limit(1):
            pass

    fit(1)
    print("ready", flush=True)
    for _ in sys.stdin:
        row = [timeit.timeit(lambda: fit(k), number=3)*1000/3 for k in (1, None)]
        row.append(timeit.timeit(block, number=100)*10000)
        with u.thread_limit(1):
            row.append(timeit.timeit(block, number=100)*10000)
        assert ("torch" in sys.modules) == (mode == "loaded")
        print(json.dumps(row), flush=True)


def train():
    g=torch.Generator().manual_seed(0); x=torch.randn(4000,64,generator=g); y=x[:,:1]*.5+torch.randn(4000,1,generator=g)
    w=[torch.randn(64,128,generator=g)/8,torch.randn(128,1,generator=g)/8]; [v.requires_grad_() for v in w]
    for _ in range(50):
        l=((torch.tanh(x@w[0])@w[1]-y)**2).mean(); l.backward()
        with torch.no_grad():
            for v in w: v-=.05*v.grad; v.grad=None
    return (torch.tanh(x@w[0])@w[1]).detach()


def pair():
    n = torch.get_num_threads()
    match = re.search(r"mkl_get_max_threads\(\)\s*:\s*(\d+)", torch.__config__.parallel_info())
    if not match:
        assert not torch.backends.mkl.is_available(), "unrecognized MKL report"
    return n, int(match[1]) if match else None


def check(k):
    n, hidden = pair()
    assert n == k and hidden in (None, k), (n, hidden, k)


def fresh():
    with ThreadPoolExecutor(1) as ex:
        ex.submit(check, 4).result(30)


def overlap(reverse):
    a, b, c = [threading.Event() for _ in range(3)]

    def worker(i):
        if i:
            assert a.wait(30)
        with u.thread_limit(i+2), fit_threads(torch):
            check(i+2)
            (b if i else a).set()
            assert b.wait(30)
            if i != reverse:
                assert c.wait(30)
            check(i+2)
        check(4)
        c.set()

    with ThreadPoolExecutor(2) as ex:
        list(ex.map(worker, (0, 1)))
    check(4)
    fresh()


def oracle():
    seen = set()

    def note(_, step):
        check(1)
        seen.add(step)

    def run(jobs, seed):
        seen.clear()
        t._Logged._note = note
        t._openmp = torch.get_num_threads if jobs == 2 else lambda: 1
        est = t._tmle(Path("unused"), .04, threads_per_fit=1, n_jobs=jobs)
        est.n_folds = 5
        with joblib.parallel_backend("threading"):
            r = est.fit(t._frame(seed=seed), outcome="Y", treatment="A",
                        covariates=["W1", "W2"]).single()
        assert seen == {"fit", "predict"}
        e = r.estimates["ate"]
        return np.r_[e.psi, e.variance, e.ci, e.influence_curve]

    for seed in range(5):
        ref = run(1, seed)
        np.testing.assert_allclose(run(2, seed), ref, rtol=1e-10, atol=1e-12)
        check(4)
        fresh()
        print(seed, ref[:4])


if __name__ == "__main__":
    if len(sys.argv) == 2:
        bench(sys.argv[1])
        sys.exit()
    assert "torch" not in sys.modules
    u._controller()
    import torch
    print(torch.__version__)
    torch.set_num_threads(4)
    if pair()[1] is None:
        print("SKIP hidden checks only, build lacks MKL")
    with u.thread_limit(1):
        check(1)
        with u.thread_limit(2):
            check(2)
        check(1)
    check(4)
    fresh()
    for order in (0, 1):
        overlap(order)
    oracle()
    torch.set_num_threads(1)
    ref = train()
    torch.set_num_threads(4)
    with u.thread_limit(1), fit_threads(torch):
        check(1)
        assert torch.equal(train(), ref)
    check(4)
    fresh()
    print("passed")
