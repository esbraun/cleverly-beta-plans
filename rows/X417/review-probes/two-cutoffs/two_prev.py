# the build's witness, unpatched library
import re,os
s=open(os.path.join(os.environ["WITNESS"],"prevalence.py")).read()
s=s.replace("from alt import make\n","").replace("for j in range(7)","for j in range(3)")
i=s.index("        for cut in"); k=s.index("            with (\n"); s=s[:i]+"        if True:\n            k = list(cols).index(1)\n"+s[k:]
s=s.replace('                patch("cleverly._model_scope._row_support", f),\n','')
i=s.index("                print(\n"); s=s[:i]+"                print(j,claims,e.inference,e.psi*units[k],e.ci if e.supplies_inference else None,sum(not x.supplies_inference for x in r.estimates.values()))\n"
exec(s)
