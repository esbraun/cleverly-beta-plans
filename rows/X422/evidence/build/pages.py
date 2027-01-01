"""Run in the library checkout. Disable external inventories for an offline build."""
import sys
from sphinx.application import Sphinx

app = Sphinx("docs", "docs", sys.argv[1], sys.argv[1]+"/.doctrees", "html",
             confoverrides={"intersphinx_mapping": {}}, warningiserror=True,
             freshenv=False)
app.build(filenames=["docs/technical-reference/adaptive-iptw.md", "docs/development/releases.md"])
raise SystemExit(app.statuscode)
