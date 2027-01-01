import os,inspect
from cleverly.inference import _hidden as h, influence as inf
for label,old,new in eval(open("mutations.txt").read()):
    if label==os.environ["MUT"]:
        s=inspect.getsource(h.adaptive_variance); assert old in s
        d=dict(h.__dict__); exec("from __future__ import annotations\n"+s.replace(old,new,1),d)
        h.adaptive_variance=inf.adaptive_variance=d["adaptive_variance"]
