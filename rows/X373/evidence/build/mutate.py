"""Replace one function in memory, run its witness, restore even on failure."""
import inspect
from pytest import MonkeyPatch
from tests.unit import test_thread_limit as t
u=t._threads
cases=[
("hidden_count","_acquire","if helper is not None:", "if helper is not None and module.get_num_threads()!=resolved:"),
("first_use","_acquire","current = module.get_num_threads()", "current = module.omp.num_threads"),
("default_repaired","_put","helper()", "pass"),
("writer","_acquire"," or current != resolved",""),
("atomic_selection","_acquire","_STATE_LOCK, contextlib.ExitStack()", "contextlib.nullcontext(), contextlib.ExitStack()"),
("local_roots","_local","return getattr(pool, \"prefix\", None) in","return False and pool.prefix in"),
("readiness","_ready","return None if","return None if False and"),
]
for name,attr,old,new in cases:
    fn=getattr(u,attr)
    src=inspect.getsource(fn)
    assert old in src
    ns={}
    exec("from __future__ import annotations\n"+src.replace(old,new),vars(u),ns)
    with MonkeyPatch.context() as mp:
        backend=t.backend.__wrapped__(mp)
        mp.setattr(u,attr,ns[attr])
        args=[0] if name=="local_roots" else [mp] if name in ("atomic_selection","readiness") else []
        try:
            getattr(t,"test_"+name)(backend,*args)
        except AssertionError:
            print(name,"failed as required")
        else:
            raise AssertionError(name)
    u.refresh_thread_pools()
    assert not u._STACK and not u._TORCH_ROOTS and u._ROOT is None
