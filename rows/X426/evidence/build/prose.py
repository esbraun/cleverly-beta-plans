from tests import prose
import sys
for path in sys.argv[1:]:
    sys.argv=["prose","--path",path]
    prose.main()
