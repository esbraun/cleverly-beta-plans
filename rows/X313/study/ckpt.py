"""Pack and restore the driver's checkpoints of ``clustered-arm-reference``.

    python ckpt.py pack DEST      # new checkpoints since the last pack, as DEST/pack-NNN.tar.xz
    python ckpt.py restore DEST   # every pack back into the run scratch

The run keeps one small ``*.pkl.gz`` per kept fit (about 460,000). A pack holds the files no earlier
pack holds, without their own gzip layer, so one xz stream compresses them together. ``restore`` writes
the gzip layer again. The driver replaces each file whole, so a pack never reads a half-written one.
"""
import gzip
import io
import os
import sys
import tarfile
from pathlib import Path

RUNS = Path.home() / ".cache" / "cleverly" / "runs" / "clustered-arm-reference"


def names(dest):
    return {line for index in dest.glob("pack-*.txt") for line in index.read_text().split("\n") if line}


def pack(dest):
    dest.mkdir(parents=True, exist_ok=True)
    held = names(dest)
    # The driver's tables of all rows (`.rows-*`, `.columns-*`) are large and can be rebuilt.
    spooled = lambda p: any(part.startswith((".rows-", ".columns-")) for part in p.relative_to(RUNS).parts)
    fresh = [p for p in RUNS.rglob("*") if p.is_file() and not spooled(p) and p.name != "_lock" and not p.name.endswith((".tmp", ".started"))]
    # A checkpoint never changes; the few other files of the scratch may, so each pack takes them again.
    fresh = sorted(p for p in fresh if not p.name.endswith(".pkl.gz") or p.name.split(".")[0] not in held)
    checkpoints = [p.name.split(".")[0] for p in fresh if p.name.endswith(".pkl.gz")]
    if not checkpoints:
        return print("nothing new to pack")
    number = len(list(dest.glob("pack-*.txt")))
    part, final = dest / f"pack-{number:03d}.part", dest / f"pack-{number:03d}.tar.xz"
    with tarfile.open(part, "w:xz", preset=1) as tar:
        for path in fresh:
            data = path.read_bytes()
            if path.name.endswith(".pkl.gz"):
                data = gzip.decompress(data)
            info = tarfile.TarInfo(str(path.relative_to(RUNS)))
            info.size = len(data)
            tar.addfile(info, io.BytesIO(data))
    os.replace(part, final)
    (dest / f"pack-{number:03d}.txt").write_text("\n".join(checkpoints))
    print(f"{final.name}: {len(checkpoints)} checkpoints, {final.stat().st_size / 1e6:.1f} MB")


def restore(dest):
    count = 0
    for archive in sorted(dest.glob("pack-*.tar.xz")):
        with tarfile.open(archive) as tar:
            for info in tar:
                path = RUNS / info.name
                if not path.resolve().is_relative_to(RUNS.resolve()):
                    raise SystemExit(f"{info.name} leaves the scratch")
                path.parent.mkdir(parents=True, exist_ok=True)
                data = tar.extractfile(info).read()
                path.write_bytes(gzip.compress(data, 1) if path.name.endswith(".pkl.gz") else data)
                count += 1
    print(f"restored {count} files into {RUNS}")


if __name__ == "__main__":
    {"pack": pack, "restore": restore}[sys.argv[1]](Path(sys.argv[2]))
