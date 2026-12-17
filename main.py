#!/usr/bin/env python3
"""Sofa Fluff Denial entry.

Ships one original 1024x1024 picture (assets/entry.png): a golden
retriever sitting proudly amid exploded sofa cushion fluff, fluff
wig and moustache in place, captioned "What cushion?" -- pretending
it never touched the cushion.

The program validates the picture against the competition gate
(whole PNG, exactly 1024x1024, at most 1 MiB) and writes it to
/output/entry.png, world-readable (mode 0644) so the grader can
read it back. The write is atomic and the final mode and bytes are
verified before exit: a previous entry was rejected because the
output landed mode 0600 under a restrictive umask, so the chmod is
explicit, applied twice, and checked -- never left to the umask.
"""

import binascii
import hashlib
import os
import struct
import sys
import tempfile

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1024 * 1024  # 1 MiB gate cap
OUTPUT_MODE = 0o644


def fail(message):
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(1)


def read_picture(path):
    if not os.path.isfile(path):
        fail(f"picture not found: {path}")
    with open(path, "rb") as handle:
        data = handle.read()
    if not data:
        fail("picture is empty")
    if len(data) > MAX_BYTES:
        fail(f"picture is {len(data)} bytes, over the {MAX_BYTES}-byte cap")
    return data


def check_png(data):
    """Walk every chunk: CRCs must match, IHDR must be 1024x1024,
    and the file must end exactly at IEND (a whole PNG, no tail)."""
    if len(data) < 8 or not data.startswith(PNG_SIGNATURE):
        fail("picture does not start with a PNG signature")
    offset = len(PNG_SIGNATURE)
    width = height = None
    seen_iend = False
    while offset < len(data):
        if offset + 12 > len(data):
            fail("truncated PNG chunk header")
        length = struct.unpack(">I", data[offset:offset + 4])[0]
        chunk_type = data[offset + 4:offset + 8]
        chunk_end = offset + 8 + length
        if chunk_end + 4 > len(data):
            fail(f"truncated PNG chunk {chunk_type!r}")
        stored_crc = struct.unpack(">I", data[chunk_end:chunk_end + 4])[0]
        actual_crc = binascii.crc32(data[offset + 4:chunk_end]) & 0xFFFFFFFF
        if stored_crc != actual_crc:
            fail(f"CRC mismatch in PNG chunk {chunk_type!r}")
        if width is None:
            if chunk_type != b"IHDR" or length != 13:
                fail("first PNG chunk is not a 13-byte IHDR")
            width, height = struct.unpack(">II", data[offset + 8:offset + 16])
        offset = chunk_end + 4
        if chunk_type == b"IEND":
            seen_iend = True
            break
    if not seen_iend:
        fail("PNG has no IEND chunk")
    if offset != len(data):
        fail(f"{len(data) - offset} trailing bytes after IEND")
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        fail(f"picture is {width}x{height}, need {EXPECTED_WIDTH}x{EXPECTED_HEIGHT}")
    return width, height


def choose_output_dir():
    # The grader provides /output; locally fall back to ./output so a
    # plain `python3 main.py` run can be inspected afterwards.
    for candidate in ("/output", os.path.join(os.getcwd(), "output")):
        try:
            os.makedirs(candidate, exist_ok=True)
        except OSError:
            continue
        if os.access(candidate, os.W_OK):
            return candidate
    fail("no writable output directory (/output or ./output)")


def write_output(output_path, data):
    """Atomically place data at output_path with mode exactly 0644."""
    output_dir = os.path.dirname(output_path)
    fd, temp_path = tempfile.mkstemp(dir=output_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        # mkstemp creates mode 0600; fix it before the rename so the
        # file is never visible to the grader unreadable, then fix
        # it again after the rename and verify, whatever the umask.
        os.chmod(temp_path, OUTPUT_MODE)
        os.replace(temp_path, output_path)
    except BaseException:
        try:
            os.unlink(temp_path)
        except OSError:
            pass
        raise
    os.chmod(output_path, OUTPUT_MODE)


def verify_output(output_path, data):
    mode = os.stat(output_path).st_mode & 0o7777
    if mode != OUTPUT_MODE:
        fail(f"output mode is {mode:04o}, need 0644")
    with open(output_path, "rb") as handle:
        written = handle.read()
    if hashlib.sha256(written).digest() != hashlib.sha256(data).digest():
        fail("output bytes differ from the shipped picture")


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    picture_path = os.path.join(here, "assets", "entry.png")
    data = read_picture(picture_path)
    width, height = check_png(data)

    output_path = os.path.join(choose_output_dir(), "entry.png")
    write_output(output_path, data)
    verify_output(output_path, data)

    print(f"wrote {output_path}: {width}x{height} PNG, {len(data)} bytes, mode 0644")


if __name__ == "__main__":
    main()
