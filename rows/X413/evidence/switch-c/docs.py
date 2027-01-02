import sys

from sphinx.application import Sphinx

# The online inventories are outside the permitted network destinations.
app = Sphinx(
    "docs",
    "docs",
    sys.argv[1],
    sys.argv[1] + "/.doctrees",
    "html",
    confoverrides={"intersphinx_mapping": {}},
    warningiserror=True,
    keep_going=True,
)
app.build()
sys.exit(app.statuscode)
