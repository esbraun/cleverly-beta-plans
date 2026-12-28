"""Pytest plugin: before the pattern-scan test, list live threads and tracing state."""
import gc, threading, tracemalloc, pytest
@pytest.hookimpl(tryfirst=True)
def pytest_runtest_call(item):
    if "pattern_scan_holds" in item.name:
        import cleverly.inference._projection_leverage as L
        print("\nSCANWATCH", tracemalloc.is_tracing(), L._PATTERN_BLOCK, [t.name for t in threading.enumerate()], len(gc.get_objects()))
