import inspect, cleverly._model_scope as M
src=inspect.getsource(M._row_support)
assert src.count("max(1e-9, 100")==1
def make(c):
    ns=dict(vars(M)); exec("from __future__ import annotations\n"+src.replace("max(1e-9, 100",f"max({c}, 100"),ns); return ns["_row_support"]
