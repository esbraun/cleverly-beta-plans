import sys
from sphinx.cmd.build import main
# Clear inventory targets during configuration, before the builder starts.
from sphinx.config import Config
read=Config.read
def config(*args,**kw):
    result=read(*args,**kw)
    result.intersphinx_mapping={}
    result._raw_config["intersphinx_mapping"]={}
    return result
Config.read=staticmethod(config)
def guard(event,args):
    if event in ("socket.connect","socket.getaddrinfo"):
        raise RuntimeError("offline build")
sys.addaudithook(guard)
sys.exit(main(["-W","--keep-going","-q","-b","html","docs","../html"]))
