from reproduce import draw, m, src
import time
start=time.process_time()
exec(src.replace(', "par", "paf"','').replace('+[f["par"],f["paf"]]','')+'''    es, notes=fit("all")
    return es[4],notes
''',vars(m))
for j in (14,0,9,10):
    cnt=0
    for i in range(40):
        e,notes=m.draw(j,90000+i)
        if not i: print(j,e.psi,e.ci,e.support.label,notes)
        cnt+=bool(e._added)
    print('nonzero',cnt,'of 40',time.process_time()-start)
