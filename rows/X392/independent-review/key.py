import sys,time,resource;sys.path.insert(0,".")
from tests.studies import few_cluster_point_estimands as s
k=s.ratio_shards()[0][0];t=time.process_time();n=int(sys.argv[1])
r=s.key_rows(k,stream="property",replicates=n);c=time.process_time()-t
print(k,len(r),"lost",len(r.attrs["lost"]),"cpu/draw %.3f"%(c/n),"key hours %.2f"%(c/n*8000/3600),"MB per 1000 draws %.0f"%(r.memory_usage(deep=True).sum()/n*1000/1e6),"RSS MB",resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1000)
