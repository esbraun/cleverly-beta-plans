import timeit,statistics,sys
import torch
from cleverly.learners import _threads as u
torch.set_num_threads(4); u.refresh_thread_pools()
def b():
    with u.thread_limit(1): pass
m=lambda:round(statistics.median(timeit.repeat(b,number=200,repeat=7))/200*1e6,1)
o=m()
with u.thread_limit(1): print(sys.argv[1],"us per block: outermost",o,"nested",m())
