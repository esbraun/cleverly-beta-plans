"""Ordinary clustered data: forecasts of a clustered bootstrap at the usual worker counts.

Usage: python cluster_boot.py <tree> ... ; prints GB for each tree in order."""
import os, subprocess, sys
CODE = '''
import sys, numpy as np; sys.path.insert(0, %r)
from cluster_boot_sizes import sites, households
import probe
from cleverly.estimators import _memory
D = {"50k rows 100 sites 40 cov": (sites(50000,100,1.),40), "200k rows 200 sites 40 cov": (sites(200000,200,1.),40), "200k rows 200 sites 100 cov": (sites(200000,200,1.),100), "100k rows households 40 cov": (households(100000),40)}
for name, (s, W) in D.items():
    for jobs in (1, 4, 8):
        e, d = probe.build(dict(n=int(s.sum()), W=W, m=5, clusters=[[1, int(v)] for v in s], jobs=jobs, opts=dict(n_bootstrap=500)))
        seen, o = [], _memory.predict
        _memory.predict = lambda c: seen.append(o(c)) or seen[-1]
        e._planned_fits(d); _memory.predict = o
        print(f"{name} jobs {jobs}: {seen[-1].predicted/1e9:.2f}")
''' % os.path.dirname(os.path.abspath(__file__))
rows = [subprocess.run([sys.executable, "-c", CODE], env=dict(os.environ, PYTHONPATH=t + "/src"), capture_output=True, text=True).stdout.splitlines() for t in sys.argv[1:]]
for r in zip(*rows): print(r[0], *(x.split(": ")[1] for x in r[1:]))
