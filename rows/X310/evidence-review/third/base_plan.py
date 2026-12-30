import sys
from pathlib import Path
sys.argv.append('old')
exec(Path(__file__).with_name('compare.py').read_text().split('def bits')[0])
source=Path(__file__).with_name('supplied.py')
exec(compile(source.read_text(),source.name,'exec'))
