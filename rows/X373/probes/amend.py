"""Run in a fresh interpreter. Base and review controls, then the amended rule."""
import sys
import threading as th
from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace
from repro import Pool, Controller, visible, u, t, fit
from cleverly.learners.torch._core import fit_threads
import prototype
from scope_check import Explicit


class Torch:
    def __init__(self):
        self.omp = Pool("libgomp", 6)
        self.default = None
        self.local = th.local()
        self.writes = []

    def get_num_threads(self):
        if not hasattr(self.local, "ready"):
            self.local.ready = True
            if self.default is not None:
                self.omp.set_num_threads(self.default)
                self.local.hidden = self.default
        return self.omp.num_threads

    def set_num_threads(self, n):
        self.get_num_threads()
        self.writes.append(n)
        self.default = self.local.hidden = n
        self.omp.set_num_threads(n)

    def pair(self):
        n = self.get_num_threads()
        return n, getattr(self.local, "hidden", n)


def fresh(f):
    with ThreadPoolExecutor(1) as ex:
        return ex.submit(f).result(5)


def setup():
    m = Torch()
    m.get_num_threads()
    m.omp.set_num_threads(5)
    assert m.pair() == (5, 5)
    m.set_num_threads(4)
    sys.modules["torch"] = m
    visible[:] = [m.omp]
    u._ThreadpoolController = Controller
    u.refresh_thread_pools()
    u.set_thread_limit(None)
    return m


def lazy():
    m = setup()
    del sys.modules["torch"]
    visible.clear()
    seen = []

    def read():
        sys.modules["torch"] = m
        if not visible:
            visible.append(m.omp)
        seen.append(m.get_num_threads())
        return seen[-1]

    t._Logged._note = lambda *_: None
    t._openmp = read
    for _ in range(2):
        seen.clear()
        result, _ = fit(1)
        print(seen, round(result.estimates["ate"].psi, 5))
        yield seen.copy()


def controls():
    m = setup()
    with u.thread_limit(1), fit_threads(m):
        assert m.pair() == (1, 1)
    print("base serial after", m.pair(), fresh(m.pair))
    assert m.pair() == (4, 1) and fresh(m.pair) == (1, 1)
    prototype.install()
    m = setup()
    with u.thread_limit(1), Explicit().enter(m):
        assert m.omp.num_threads == m.get_num_threads() == 1
        assert m.pair() == (1, 4)
        print("visible check green", m.pair())

    def worker():
        with u.thread_limit(1):
            return m.omp.num_threads, m.get_num_threads()

    assert fresh(worker) == (1, 4)
    print("fresh 1 -> 4")
    ex = Explicit()
    with u.thread_limit(4):
        # A late handle outside the pinned controller needs the explicit setter.
        late = Torch()
        late.set_num_threads(4)
        with u.thread_limit(2), ex.enter(late):
            assert fresh(late.pair) == (2, 2)
    assert list(lazy()) == [[4]*5, [1]*5]


# Isolated transition experiment. The library still owns validation and tokens.
import os
from contextlib import ExitStack
from unittest.mock import patch

stack = []
roots = {}
mutant = None
dirty = True
stamp = None


def refresh():
    global dirty
    with u._CONTROLLER_LOCK, u._STATE_LOCK:
        dirty = True


def last(entries, owner, torch=False):
    return next((e for e in reversed(entries)
                 if e.owner is owner and (not torch or e.module)), None)


def transition(n=None, leaving=None):
    global dirty, stamp
    with u._CONTROLLER_LOCK, u._STATE_LOCK, ExitStack() as cleanup:
        if leaving and leaving not in stack:
            return
        owner = th.current_thread()
        old = last(stack, owner)
        held = last(stack, owner, True)
        if leaving:
            e = leaving
            m = e.module
            future = [x for x in stack if x is not e]
        else:
            m = prototype.ready()
            if not stack and (dirty or stamp is not m):
                u._CONTROLLER = Controller()
                stamp, dirty = m, False
            e = SimpleNamespace(owner=owner, limit=n, module=m)
            future = stack + [e]
        after = last(future, owner)
        then = last(future, owner, True)
        change = m and (not held or not then or held.limit != then.limit)
        errors = []

        def attempt(f):
            for _ in range(2):
                try:
                    return f()
                except BaseException as exc:
                    errors.append(exc)
            return None

        helper = None
        if change:
            if not leaving and mutant != "first":
                before = m.get_num_threads()
            if mutant != "default":
                def start():
                    pool = cleanup.enter_context(ThreadPoolExecutor(1))
                    return pool, pool.submit(m.get_num_threads).result(5)
                helper = attempt(start) if leaving else start()
        pools = u._CONTROLLER.lib_controllers
        saved = [(p, p.num_threads) for p in pools] if not leaving else []
        local = lambda p: p.prefix in ("libgomp", "libomp", "libiomp")
        shared = lambda entries: entries[-1] if entries else None

        def put(k):
            try:
                m.set_num_threads(k)
            finally:
                if helper:
                    pool, default = helper
                    pool.submit(m.set_num_threads, default).result(5)

        if not leaving:
            try:
                for p, _ in saved:
                    prev = old if local(p) else shared(stack)
                    if not prev or prev.limit != n:
                        p.set_num_threads(n)
                if change:
                    if mutant == "first":
                        before = m.get_num_threads()
                    if mutant != "hidden" or m.get_num_threads() != n:
                        put(n)
            except BaseException:
                if change and mutant != "first":
                    attempt(lambda: put(before))
                for p, k in saved:
                    attempt(lambda: p.set_num_threads(k))
                raise
            for p, k in saved:
                roots.setdefault((owner if local(p) else None, p), k)
            if change:
                roots.setdefault((owner, m), before)
        else:
            if change:
                target = then.limit if then else roots.pop((owner, m))
                if helper or mutant == "default":
                    attempt(lambda: put(target))
            for p in pools:
                prev, new = (old, after) if local(p) else (shared(stack), shared(future))
                if not new or prev.limit != new.limit:
                    k = new.limit if new else roots.pop((owner if local(p) else None, p))
                    attempt(lambda: p.set_num_threads(k))
        stack[:] = future
        if errors:
            raise errors[0]
        return e


def reset():
    global dirty, stamp
    stack.clear()
    roots.clear()
    dirty, stamp = True, None


def install():
    u._controller = lambda: True
    u._acquire = lambda _, n: transition(n)
    u._release = lambda _, e: transition(leaving=e)
    u.refresh_thread_pools = refresh
    os.register_at_fork(after_in_child=reset)


def exercise():
    m = setup()
    limit = u.thread_limit
    with limit(2):
        writes = m.writes.copy()
        with limit(2):
            assert m.pair() == (2, 2)
        assert m.writes == writes
        with limit(3):
            assert m.pair() == (3, 3)
        assert m.pair() == (2, 2)
        inherited = stack[-1]
        pid = os.fork()
        if not pid:
            try:
                with limit(1):
                    assert m.pair() == (1, 1)
                transition(leaving=inherited)
                assert not stack and not roots and m.pair() == (2, 2)
            except BaseException:
                os._exit(1)
            os._exit(0)
        assert os.waitpid(pid, 0)[1] == 0
    assert m.pair() == fresh(m.pair) == (4, 4)

    def gen():
        with limit(2):
            yield 1
            yield 2

    g = gen()
    next(g)
    assert m.pair() == (2, 2)
    g.close()
    assert m.pair() == (4, 4) and not stack
    barrier = th.Barrier(2, timeout=5)

    def worker(k):
        barrier.wait()
        with limit(k):
            barrier.wait()
            assert m.pair() == (k, k)
            barrier.wait()
        return m.pair()

    with ThreadPoolExecutor(2) as pool:
        assert list(pool.map(worker, (2, 3))) == [(4, 4)]*2
    assert fresh(m.pair) == (4, 4)
    for phase in ("entry", "exit"):
        for fault in ("start", "helper", "setter", "read"):
            original = m.set_num_threads
            read = m.get_num_threads
            start = th.Thread.start
            armed = False

            def trip(kind):
                nonlocal armed
                if armed and fault == kind:
                    armed = False
                    raise RuntimeError(kind)

            def write(k):
                original(k)
                trip("setter" if th.current_thread() is th.main_thread() else "helper")

            def getter():
                if th.current_thread() is not th.main_thread():
                    trip("read")
                return read()

            def launch(thread):
                trip("start")
                start(thread)

            with patch.object(m, "set_num_threads", write), patch.object(
                m, "get_num_threads", getter
            ), patch.object(th.Thread, "start", launch):
                armed = phase == "entry"
                try:
                    with limit(1):
                        armed = phase == "exit"
                except RuntimeError as exc:
                    assert str(exc) == fault
                else:
                    raise AssertionError(fault)
            assert not stack and not roots and u.get_thread_limit() is None
            assert m.pair() == fresh(m.pair) == (4, 4)
    original = m.set_num_threads
    exposed = []

    def sample(k):
        original(k)
        if th.current_thread() is th.main_thread():
            exposed.append(fresh(m.pair))

    with patch.object(m, "set_num_threads", sample), limit(1):
        assert fresh(m.pair) == (4, 4)
    assert exposed == [(1, 1), (4, 4)]
    print("fork, close, barrier, eight faults passed. Gap", exposed)
    assert list(lazy()) == [[4, 1, 1, 1, 1], [1]*5]
    m = setup()
    m.__spec__ = SimpleNamespace(_initializing=True)
    visible.clear()
    with limit(1):
        assert m.pair() == (4, 4)
        m.__spec__._initializing = False
        visible.append(m.omp)
        with limit(1):
            assert m.pair() == (1, 1) and not u._CONTROLLER.lib_controllers
    with limit(1):
        assert u._CONTROLLER.lib_controllers == [m.omp]
    print("partial import passed")
    class Unknown:
        prefix = "unknown"
        num_threads = 12

        def set_num_threads(self, n):
            self.num_threads = n

    p = Unknown()
    visible.append(p)
    refresh()
    from contextvars import Context
    a, b = Context(), Context()
    x, y = limit(2), limit(3)
    a.run(x.__enter__)
    b.run(y.__enter__)
    a.run(x.__exit__, None, None, None)
    assert (p.num_threads, m.pair()) == (3, (3, 3))
    b.run(y.__exit__, None, None, None)
    assert (p.num_threads, m.pair()) == (12, (4, 4))
    m = setup()
    with limit(2):
        with patch.object(th.Thread, "start", side_effect=RuntimeError("start")):
            try:
                with limit(3):
                    raise AssertionError
            except RuntimeError as exc:
                assert str(exc) == "start"
        assert m.pair() == (2, 2)
    assert m.pair() == fresh(m.pair) == (4, 4)
    with patch.object(m, "set_num_threads", side_effect=RuntimeError("permanent")):
        try:
            with limit(1):
                raise AssertionError
        except RuntimeError as exc:
            assert str(exc) == "permanent"
    assert not stack and not roots and m.pair() == (4, 4)
    seen = []
    t._openmp = lambda: seen.append(m.get_num_threads()) or seen[-1]
    for _ in range(2):
        seen.clear()
        fit(1)
        assert seen == [1]*5


def mutations():
    global mutant
    for mutant in (None, "hidden", "first", "default"):
        m = setup()
        with u.thread_limit(1):
            hidden = m.pair()[1]

        def run():
            with u.thread_limit(1):
                pass
            return m.omp.num_threads

        m.set_num_threads(4)
        first = fresh(run)
        m.set_num_threads(4)
        with u.thread_limit(1):
            default = fresh(m.get_num_threads)
        result = hidden, first, default
        print(mutant, result)
        assert result == {None: (1, 4, 4), "hidden": (4, 4, 4),
                          "first": (1, 6, 4), "default": (1, 4, 1)}[mutant]
    mutant = None


if __name__ == "__main__":
    controls()
    install()
    exercise()
    mutations()
