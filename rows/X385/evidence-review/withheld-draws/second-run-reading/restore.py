import sys,sqlite3,shutil,json
from pathlib import Path
from unittest.mock import patch
sys.path.append("driver/rows/X385/replay")
import replay
src=Path("scratch/source")
dst=Path("scratch/restored")
src.mkdir()
dst.mkdir()
replay.OUT=src
replay.stamp=lambda: {}
(src/"queue.json").write_text("{}")
(src/"assessment.jsonl").write_text("")
(src/"reduction.json").write_text(json.dumps(replay.seal([])))
for name in ("budget.sqlite","extension.sqlite"):
    with sqlite3.connect(src/name) as db,sqlite3.connect(dst/name) as restored:
        db.backup(restored)
for pattern in ("*.json","*.jsonl.gz","*.stop"):
    for f in src.glob(pattern): shutil.copyfile(f,dst/f.name)
replay.OUT=dst
try: replay.seal([])
except FileNotFoundError as e: print("seal missing",Path(e.filename).name)
with patch.object(replay,"shards",lambda:[]),patch.object(sys,"argv",["replay.py","reduce"]):
    try: replay.main()
    except AssertionError as e:
        import traceback
        print("reduce refused",traceback.extract_tb(e.__traceback__)[-1].line)
