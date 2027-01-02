"""Run the repository docs command with external inventories disabled."""
from sphinx.application import Sphinx
import sys
def offline(event, args):
    if event in ("socket.connect", "socket.getaddrinfo"):
        raise OSError("offline docs")
sys.addaudithook(offline)
app=Sphinx("docs","docs","../html","../doctrees","html",confoverrides={"intersphinx_mapping":{}},warningiserror=True,keep_going=True)
app.build()
sys.exit(app.statuscode)
