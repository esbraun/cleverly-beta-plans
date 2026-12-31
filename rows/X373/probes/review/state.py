"""What torch.set_num_threads writes: per thread or per process."""
import threading,re,torch
def mkl(): return int(re.search(r"mkl_get_max_threads\(\) : (\d+)",torch.__config__.parallel_info()).group(1))
def new(f):
    o=[]; t=threading.Thread(target=lambda:o.append(f())); t.start(); t.join(); return o[0]
r=lambda:(torch.get_num_threads(),mkl())
go,done=threading.Event(),threading.Event(); old=[]
def warm(): old.append(r()); go.set(); done.wait(); old.append(r())
w=threading.Thread(target=warm); w.start(); go.wait()
print("start main",r()); torch.set_num_threads(3); done.set(); w.join()
print("main set 3: main",r(),"older thread before/after",old,"fresh thread",new(r))
print("mkl on a fresh thread before torch is asked there",new(mkl))
new(lambda: torch.set_num_threads(2)); print("another thread set 2: main",r(),"fresh",new(r))
