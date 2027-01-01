import os
from threadpoolctl import threadpool_info
import cleverly
import torch
from cleverly.learners import _threads as u
print("available",len(os.sched_getaffinity(0)),"MKL",torch.backends.mkl.is_available())
for p in threadpool_info():
    print(p["prefix"],p["internal_api"],p.get("threading_layer"),p["version"],p["num_threads"])
with u.thread_limit(1):
    pass
original=u._ThreadpoolController
def fail(*a,**kw):
    raise AssertionError
u._ThreadpoolController=fail
with u.thread_limit(1):
    saved=u._helper
    u._helper=fail
    for i in range(100):
        with u.thread_limit():
            pass
    u._helper=saved
print("zero warm walks and covered helpers")
