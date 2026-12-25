"""Pack and restore the checkpoints of one shard of ``replicate-thin-projections``.

    python ckpt.py pack OUT DEST      # new checkpoints since the last pack, as DEST/pack-NNN.tar.xz
    python ckpt.py restore OUT DEST   # every pack back into the shard's --output

``OUT`` is the ``--output`` of the shard: ``checkpoints/`` with one small ``*.pkl.gz`` per kept draw, ``run.log`` and
``shard.json``. A pack holds the checkpoints no earlier pack holds, without their own gzip layer, so one xz stream
compresses them together, and the current ``run.log`` and ``shard.json``. ``restore`` writes the gzip layer again. The
driver replaces each checkpoint whole, so a pack never reads a half-written one. Run it with ``python3 -I``.
"""
import gzip
import io
import os
import sys
import tarfile
from pathlib import Path


def names(dest):
    return {line for index in dest.glob("pack-*.txt") for line in index.read_text().split("\n") if line}


def pack(runs, dest):
    dest.mkdir(parents=True, exist_ok=True)
    held = names(dest)
    fresh = [p for p in runs.rglob("*") if p.is_file() and p.name != "_lock" and not p.name.endswith((".tmp", ".started"))]
    # A checkpoint never changes; the few other files of the output may, so each pack takes them again.
    fresh = sorted(p for p in fresh if not p.name.endswith(".pkl.gz") or p.name.split(".")[0] not in held)
    checkpoints = [p.name.split(".")[0] for p in fresh if p.name.endswith(".pkl.gz")]
    # The last write of a shard is its final ``shard.json``, so a changed one is packed with no new checkpoint.
    stamp, sent = runs / "shard.json", dest / "shard.json"
    current = stamp.read_bytes() if stamp.exists() else b""
    if not checkpoints and sent.exists() and sent.read_bytes() == current:
        return print("nothing new to pack")
    number = len(list(dest.glob("pack-*.txt")))
    part, final = dest / f"pack-{number:03d}.part", dest / f"pack-{number:03d}.tar.xz"
    with tarfile.open(part, "w:xz", preset=1) as tar:
        for path in fresh:
            data = path.read_bytes()
            if path.name.endswith(".pkl.gz"):
                data = gzip.decompress(data)
            info = tarfile.TarInfo(str(path.relative_to(runs)))
            info.size = len(data)
            tar.addfile(info, io.BytesIO(data))
    os.replace(part, final)
    (dest / f"pack-{number:03d}.txt").write_text("\n".join(checkpoints))
    sent.write_bytes(current)
    print(f"{final.name}: {len(checkpoints)} checkpoints, {final.stat().st_size / 1e6:.1f} MB")


def restore(runs, dest):
    count = 0
    for archive in sorted(dest.glob("pack-*.tar.xz")):
        with tarfile.open(archive) as tar:
            for info in tar:
                path = runs / info.name
                if not path.resolve().is_relative_to(runs.resolve()):
                    raise SystemExit(f"{info.name} leaves the output")
                path.parent.mkdir(parents=True, exist_ok=True)
                data = tar.extractfile(info).read()
                path.write_bytes(gzip.compress(data, 1) if path.name.endswith(".pkl.gz") else data)
                count += 1
    print(f"restored {count} files into {runs}")


if __name__ == "__main__":
    {"pack": pack, "restore": restore}[sys.argv[1]](Path(sys.argv[2]), Path(sys.argv[3]))
