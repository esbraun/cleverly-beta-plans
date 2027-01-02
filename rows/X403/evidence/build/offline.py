from sphinx.application import Sphinx
from pathlib import Path
import socket
def deny(*args,**kwargs):
    raise OSError("offline")
socket.getaddrinfo=deny
app=Sphinx("docs","docs","../html","../doctrees","html",confoverrides={"intersphinx_mapping":{}},warningiserror=True,keep_going=True)
app.build()
raise SystemExit(app.statuscode)
