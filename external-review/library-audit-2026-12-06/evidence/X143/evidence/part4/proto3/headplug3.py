"""pytest plugin: run the plug-in suite with the rev 3 prototype installed (all seams)."""
import pytest


@pytest.fixture(autouse=True)
def _head(monkeypatch):
    import stream3
    stream3.install(monkeypatch)
    yield
