"""Fit every ordering in screen.py, retaining exact numerical digests and bit masks."""

from pathlib import Path

source = Path(__file__).with_name("screen.py").read_text()
source = source.replace("            if j:\n                continue\n", "")
assert "if j:" not in source
source = source.replace(
    "results.append(str(e)[:160])",
    "digest.update(str(e).encode()); results.append(None)",
)
source = (
    source[: source.index("            results.append(\n")]
    + """
            digest.update(np.array([(e.psi,e.variance) for e in out]).tobytes())
            results.append(''.join('1' if e.supplies_inference else '0' for e in out))
    assert len(results)==24
    print(json.dumps([name,digest.hexdigest(),results]),flush=True)
"""
)
exec(source)
