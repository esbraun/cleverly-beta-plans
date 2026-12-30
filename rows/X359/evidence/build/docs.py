"""From tmle, with tmle/src and tmle first."""
import sys,subprocess,cleverly
from pathlib import Path
def offline(event,args):
    if event in ("socket.connect","socket.getaddrinfo"):
        raise RuntimeError(event)
sys.addaudithook(offline)
root=Path.cwd()
print(Path(cleverly.__file__).relative_to(root))
from tests import prose
pages=subprocess.check_output(["git","diff","--name-only","fcae02df9","--","docs"],text=True).splitlines()
for page in pages:
    sys.argv=['prose','--path',page]
    print(page)
    assert prose.main()==0
print("checked",len(pages),"pages")
from sphinx.application import Sphinx
app=Sphinx("docs","docs","../tmp/docs-html","../tmp/docs-doctrees","html",confoverrides={"intersphinx_mapping":{}},warningiserror=True,keep_going=True,status=None)
app.build()
print("sphinx",app.statuscode)
sys.exit(app.statuscode)
