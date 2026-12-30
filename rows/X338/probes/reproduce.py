"""X54 law, seed 70000. Run with src and the library root on PYTHONPATH."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evidence"))
sys.argv = ["clip", ".", ".", "-", "k3_l2_censored_end", ".1", "2000", "1", "1", "0"]
import clip

if __name__ == "__main__":
    for row in clip.one(0):
        print(row)
