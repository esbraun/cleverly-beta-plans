"""Inspect the offline HTML build given its output directory."""
from pathlib import Path
import sys
from html import unescape
import re

root = Path(sys.argv[1])
page = (root / "technical-reference/adaptive-iptw.html").read_text()
release = (root / "development/releases.html").read_text()
assert 'href="../technical-reference/adaptive-iptw.html#the-estimator"' in release
section = page.split('<section id="the-estimator">')[1].split("</section>")[0]
start = section.index("Changing the zero")
print(unescape(re.sub("<[^>]+>", "", section[start:section.index("Contrasts, ratios", start)])))
