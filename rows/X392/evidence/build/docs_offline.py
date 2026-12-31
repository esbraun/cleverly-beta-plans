"""The docs session with installed extras and no external inventories."""
import sys
from pathlib import Path
import cleverly
assert Path(cleverly.__file__).is_relative_to(Path.cwd())
def offline(event,args):
    if event in ("socket.connect","socket.getaddrinfo"):
        raise OSError("offline")
sys.addaudithook(offline)
from sphinx.application import Sphinx
out=Path("../tmp")/sys.argv[1]
app=Sphinx("docs","docs",str(out/"html"),str(out/"doctrees"),"html",
    confoverrides={"intersphinx_mapping":{}},warningiserror=True,keep_going=True,parallel=1)
app.build()
sys.exit(app.statuscode)
