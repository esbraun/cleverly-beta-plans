"""Fits shown by the plan's rule although a high-score arm (or both) is silent. usage: kept.py <csv> [...]"""
import sys,pandas as pd,numpy as np
t=pd.concat([pd.read_csv(f) for f in sys.argv[1:]]); t=t[t.shown.astype(bool)]
q=lambda d:f"{len(d)}: {d['cov'].mean():.3f}" if len(d) else '0'
for l,d in t.groupby('law'): k=d.m0<=.1; print(f"{l}: high {d.high.mean():.2f} noise {d.om.mean():.2f} | today {q(d)} | kept {q(d[k])} | both silent, shown {q(d[k&(d.case=='both')])} | one arm, shown {q(d[k&(d.case=='one arm')])} | varies {q(d[k&(d.case=='varies')])} | gap rule also withholds {q(d[k&(d.m1>.1)])}, keeps {q(d[d.m1<=.1])}")
