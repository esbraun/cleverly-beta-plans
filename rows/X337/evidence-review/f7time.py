import cProfile,pstats,time
sys_argv=None
import sys; sys.argv=["f7.py","1",sys.argv[1],sys.argv[2]]
t=time.time(); p=cProfile.Profile(); p.enable(); exec(open("f7.py").read()); p.disable(); print("time",round(time.time()-t,2))
import io; b=io.StringIO(); pstats.Stats(p,stream=b).sort_stats("cumtime").print_stats("hazard.py|collaborative.py",16); print("\n".join(l[:150] for l in b.getvalue().splitlines()[8:]))
