from pathlib import Path
import cleverly
print(Path(cleverly.__file__).resolve().relative_to(Path.cwd() / "src").as_posix())
from sphinx.config import Config
from sphinx.cmd.build import main
read = Config.read

def offline(*args, **kwargs):
    config = read(*args, **kwargs)
    config.intersphinx_mapping = {}
    return config

Config.read = staticmethod(offline)
raise SystemExit(main(["-q", "-W", "--keep-going", "-b", "html", "docs", "../tmp/hazard-site"]))
