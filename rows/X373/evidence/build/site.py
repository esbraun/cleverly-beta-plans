import sys
def offline(event,args):
    if event in ("socket.connect","socket.getaddrinfo"): raise OSError("offline docs")
sys.addaudithook(offline)
from sphinx.application import Sphinx
app=Sphinx("docs","docs","../html","../doctrees","html",confoverrides={"intersphinx_mapping":{}},warningiserror=True)
app.build()
raise SystemExit(app.statuscode)
