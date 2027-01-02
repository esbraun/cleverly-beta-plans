from probes.reproduce import draw,src,m
import time
for name,j in [('ordinary',0),('small12',14),('grouped',14),('fold',8),('moderate',9),('poor',10)]:
    gen=src.replace('law, cl = cells[j]','law, cl = cells[j]; cl = 1') if name=='grouped' else src
    exec(gen+'''    return fit("all")
''',vars(m))
    t=time.process_time()
    for i in range(12):
        es,_=m.draw(j,80000+i+(100 if name=='grouped' else 0))
        assert es[4].ci[0]<=es[4].ci[1]
    print(name,(time.process_time()-t)/12,flush=True)
