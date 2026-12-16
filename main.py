"""Sofa Fluff Denial — pairwise image judge entry.

Writes the finished 1024x1024 editorial-cartoon picture (a golden
retriever sitting proudly amid exploded sofa-cushion fluff, wearing a
fluff wig and moustache, caption: "What cushion?") to
/output/entry.png, as the competition gate requires.

The picture ships with the repository as assets/entry.png; this
program validates it against the gate (whole PNG, 1024x1024, at most
1 MiB) and copies it to the output path. Standard library only, no
network, deterministic.
"""

from __future__ import annotations

import binascii
import hashlib
import os
import struct
import sys
import tempfile
from pathlib import Path

OUTPUT_PATH = Path("/output/entry.png")
ASSET_RELATIVE = Path("assets") / "entry.png"
MAX_BYTES = 1_048_576  # 1 MiB gate
EXPECTED_SIZE = (1024, 1024)
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def find_asset() -> Path:
    """Locate the shipped picture relative to this file, then the cwd."""
    candidates = [
        Path(__file__).resolve().parent / ASSET_RELATIVE,
        Path.cwd() / ASSET_RELATIVE,
    ]
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    raise FileNotFoundError(f"shipped picture not found; looked in {candidates}")


def png_dimensions(data: bytes) -> tuple[int, int]:
    """Validate the whole PNG and return its (width, height).

    Walks every chunk, checking lengths and CRCs, so a truncated or
    corrupted asset fails here instead of at the sealed gate. The walk
    must end exactly at IEND with no trailing bytes.
    """
    if len(data) < 24 or not data.startswith(PNG_SIGNATURE):
        raise ValueError("asset is not a PNG file")
    offset = len(PNG_SIGNATURE)
    size: tuple[int, int] | None = None
    seen_iend = False
    while offset < len(data):
        if offset + 12 > len(data):
            raise ValueError("asset PNG ends inside a chunk header")
        (length,) = struct.unpack(">I", data[offset : offset + 4])
        chunk_type = data[offset + 4 : offset + 8]
        chunk_end = offset + 12 + length
        if chunk_end > len(data):
            raise ValueError(f"asset PNG chunk {chunk_type!r} overruns the file")
        payload = data[offset + 8 : offset + 8 + length]
        (stored_crc,) = struct.unpack(">I", data[offset + 8 + length : chunk_end])
        actual_crc = binascii.crc32(chunk_type + payload) & 0xFFFFFFFF
        if actual_crc != stored_crc:
            raise ValueError(f"asset PNG chunk {chunk_type!r} has a bad CRC")
        if size is None:
            if chunk_type != b"IHDR" or length != 13:
                raise ValueError("asset PNG does not start with a 13-byte IHDR")
            size = struct.unpack(">II", payload[:8])
        if chunk_type == b"IEND":
            seen_iend = True
            offset = chunk_end
            break
        offset = chunk_end
    if size is None or not seen_iend:
        raise ValueError("asset PNG has no IHDR/IEND pair")
    if offset != len(data):
        raise ValueError("asset PNG has trailing bytes after IEND")
    return size


def write_atomically(output: Path, data: bytes) -> None:
    """Write via a temp file in the same directory, then rename.

    The gate never sees a half-written entry.png, and the written
    bytes are re-read and hash-checked against the validated asset.
    """
    output.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(dir=output.parent, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
        os.replace(tmp_name, output)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise
    written = output.read_bytes()
    if hashlib.sha256(written).digest() != hashlib.sha256(data).digest():
        raise ValueError("written entry.png does not match the validated asset")


def main() -> int:
    asset = find_asset()
    data = asset.read_bytes()

    if len(data) > MAX_BYTES:
        raise ValueError(f"asset is {len(data)} bytes, over the 1 MiB gate")
    size = png_dimensions(data)
    if size != EXPECTED_SIZE:
        raise ValueError(f"asset is {size[0]}x{size[1]}, expected 1024x1024")

    output = Path(os.environ.get("ENTRY_OUTPUT", OUTPUT_PATH))
    write_atomically(output, data)
    print(f"wrote {output} ({len(data)} bytes, {size[0]}x{size[1]})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
