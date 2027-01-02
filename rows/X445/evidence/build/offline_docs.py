from sphinx.cmd.build import main
import sphinx.ext.intersphinx as intersphinx
setup = intersphinx.setup
def offline(app):
    info=setup(app)
    app.connect('config-inited',lambda app,config:setattr(config,'intersphinx_mapping',{}),priority=1)
    return info
intersphinx.setup=offline
raise SystemExit(main(['-W','--keep-going','-q','-b','html','docs','../html']))
