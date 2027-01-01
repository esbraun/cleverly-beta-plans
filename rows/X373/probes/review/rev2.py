"""Run a probe with the amended rule (probes/amend.py) on the real libraries.
python rev2.py <script> [arguments]; `--reapply` first adds the reviewer's change to rule 6."""
import os,sys,runpy
here=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.path.dirname(here),here]
import amend
from cleverly.learners import _threads as u
from cleverly.learners.torch import _core
argv=sys.argv[1:]
re_on=argv[0]=="--reapply"
if re_on: argv=argv[1:]
amend.Controller=u._ThreadpoolController          # the stand-in pools give way to the real ones
inner=amend.transition
def transition(n=None,leaving=None):
    with u._claimed(): return inner(n,leaving)
if re_on:
    def transition(n=None,leaving=None,plain=inner):
        """As the plan, but a skipped write is done after all when the live count is not the target."""
        with u._claimed():
            e=plain(n,leaving); owner=amend.th.current_thread()
            me,it=amend.last(amend.stack,owner),amend.last(amend.stack,owner,True)
            if it and it.module.get_num_threads()!=it.limit:
                m=it.module
                with amend.ThreadPoolExecutor(1) as pool:
                    k=pool.submit(m.get_num_threads).result(5)
                    m.set_num_threads(it.limit); pool.submit(m.set_num_threads,k).result(5)
            if me:
                for p in u._CONTROLLER.lib_controllers: p.set_num_threads(me.limit if p.user_api=="openmp" else amend.stack[-1].limit)
            return e
u._controller=lambda: True
u._acquire=lambda _,n: transition(n); u._release=lambda _,e: transition(leaving=e); u.refresh_thread_pools=amend.refresh
os.register_at_fork(after_in_child=amend.reset)
_core.fit_threads=lambda torch: u.thread_limit()
sys.argv=argv; runpy.run_path(argv[0],run_name="__main__")
