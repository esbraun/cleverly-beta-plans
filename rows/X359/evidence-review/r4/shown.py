"""Label and shown interval of today's guard ('Q','g') on law inside, 300 rows. python shown.py"""
import warnings,numpy as np,pandas as pd;warnings.simplefilter("ignore")
import inside_library as L
s=open(L.__file__).read().replace('[(e.psi,e.plugin_std_error,e.inference=="influence_curve") for e in E]','[(e.name if hasattr(e,"name") else "",tuple(np.round(e.ci,3)),str(e.support)[:160]) for e in E]');ns={"__name__":"x"};exec(s,ns)
for x in ns["go"]((0,300)): print(x)
