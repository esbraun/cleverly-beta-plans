"""Run one pytest batch under a Windows private-memory ceiling."""
import ctypes as c
from ctypes import wintypes as w
from pathlib import Path
import sys


class Limits(c.Structure):
    _fields_ = [
        ("process_time", c.c_int64), ("job_time", c.c_int64), ("flags", w.DWORD),
        ("min_ws", c.c_size_t), ("max_ws", c.c_size_t), ("active", w.DWORD),
        ("affinity", c.c_size_t), ("priority", w.DWORD), ("scheduling", w.DWORD),
        ("counters", c.c_uint64 * 6), ("process_bytes", c.c_size_t),
        ("job_bytes", c.c_size_t), ("peak_process", c.c_size_t), ("peak_job", c.c_size_t),
    ]


def limit():
    api = c.WinDLL("kernel32", use_last_error=True)
    api.CreateJobObjectW.restype = w.HANDLE
    api.GetCurrentProcess.restype = w.HANDLE
    job = w.HANDLE(api.CreateJobObjectW(None, None))
    settings = Limits(flags=0x100, process_bytes=680 * 1024**2)
    if not api.SetInformationJobObject(job, 9, c.byref(settings), c.sizeof(settings)):
        raise c.WinError(c.get_last_error())
    if not api.AssignProcessToJobObject(job, w.HANDLE(api.GetCurrentProcess())):
        raise c.WinError(c.get_last_error())


limit()
import cleverly
assert Path(cleverly.__file__).resolve() == Path("src/cleverly/__init__.py").resolve()
print("verified", Path.cwd().name, flush=True)
if "--warm" in sys.argv:
    sys.argv.remove("--warm")
    import warm
import pytest
sys.exit(pytest.main(["-v", "-p", "no:cacheprovider", "--tb=short", *sys.argv[1:]]))
