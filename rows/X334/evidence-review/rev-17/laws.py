import sys
sys.path.append("plans/rows/X334/evidence")
import flag_search as f
for fam,k,i,kind in [("cov",2,846,"any"),("cov",2,1928,"early"),("path",4,240,"any"),("path",4,112,"cancel")]:
    a=f.one((fam,k,i,1000,101,kind,0,1.3))
    print(i,a["stage"],*[round(a[x]/a["fits"],5) for x in ("u1.3","none","built","r1.3","mover")])
