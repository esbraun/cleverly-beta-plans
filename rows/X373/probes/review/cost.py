import sys,timeit,statistics
sys.path[:0]=[sys.argv[1],__import__("os").path.dirname(__import__("os").path.abspath(__file__))]
import torch,fix
from cleverly.learners import _threads as u
torch.set_num_threads(4)
def b():
    with u.thread_limit(1): pass
m=lambda:statistics.median(timeit.repeat(b,number=300,repeat=7))/300*1e6
print("base us/block",m()); fix.install(); b(); print("fix us/block",m())

with u.thread_limit(1): print("fix nested us/block",m())
