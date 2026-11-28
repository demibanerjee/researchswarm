"""Atomic single-writer checkpoints on one filesystem."""

import gzip
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile


def save(path: Path, state):
    tmp = None
    try:
        with NamedTemporaryFile(dir=path.parent, delete=False) as stream:
            tmp = Path(stream.name)
            with gzip.GzipFile(
                fileobj=stream, filename="", mode="wb", mtime=0, compresslevel=1
            ) as packed:
                packed.write(
                    json.dumps(state, separators=(",", ":"), allow_nan=False).encode()
                )
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(tmp, path)
    finally:
        if tmp is not None:
            tmp.unlink(missing_ok=True)


def load(path):
    with gzip.open(path, "rt") as stream:
        return json.load(stream)
