"""Time full registered refit arms without writing any study artifacts."""
from time import process_time,perf_counter
from tests.studies import replicate_weight_ltmle as s
from threadpoolctl import threadpool_limits
c=s.CELLS["L31"]
with threadpool_limits(limits=1):
    for part in s.REFIT:
        start=process_time()
        wall=perf_counter()
        for i in [0,1,48]:
            d=s.draw(c,s.draw_seed(c.name,i))
            row,=s.refit_rows(c,i,d,part,budget=None,stream="property")
            print(part,i,row["failed_refits"],flush=True)
        cpu=process_time()-start
        print(part,cpu,perf_counter()-wall,cpu/3*5600/3600,flush=True)
