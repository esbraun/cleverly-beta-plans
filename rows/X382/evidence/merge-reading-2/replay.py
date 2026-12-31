from common import *
from cleverly.inference import node_variance as nv
def trace(units,order,mass,coefficient,**kw):
    import numpy as np
    read=(mass>0)|(coefficient>0)
    cuts=nv._significant(order[read])
    print("actual cuts",[(float(k),int((coefficient[read][cuts==k]>0).sum())) for k in np.unique(cuts)])
    return real(units,order,mass,coefficient,**kw)
real=nv.cell_reach
nv.cell_reach=trace
def replay():
    source=(first/"witness.py").read_text().replace('    fit = result.', '''    fit = result.''').replace('    print(len(data)', '''    print("estimate, SE, CI",float(est.psi),float(est.std_error),tuple(map(float,est.ci)))
    print(len(data)''')
    if tree=="before":
        print("parent witness")
        exec(source,{})
        print("parent trial")
        exec((first/"trial.py").read_text().replace("Path('scratch/witness.py').read_text()","supplied"),dict(supplied=source))
    else:
        print("repair witness (trial factor already included)")
        exec(source,{})
save("replay-"+tree,replay)
