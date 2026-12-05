"""Entry point for the make.fun bounty "Sum up 5 December's world news in one image".

The poster (entry.png, bundled in this repository) is the finished artwork:
a single 1024x1024 front-page style summary of the six biggest verified
world-news stories first reported on 5 December 2026:

  1. Tasmanian Labor elder Peter Patmore quits the party after 50+ years,
     calling the opposition "even worse".
  2. A company with a major stake in LIV Golf secretly wrote the business
     case for the $45m North Adelaide Golf Course redevelopment.
  3. Victorian elders in shock as the Treaty's repeal nears.
  4. Japan's outgoing ambassador to Russia, Akira Muto, bids Moscow
     farewell and visits detained reporter Yuki Imai.
  5. Lani Pallister completes a golden 400/800/1500m treble in Beijing,
     clocking 15:09.27 in the 1500m, a second shy of the world record.
  6. A Perth bushfire that reached emergency level in Bertram is contained.

Every story was verified as first reported on 5 December 2026 in the
source's own timezone (ABC News Australia, TV Asahi, AAP). Stories that
turned out to be misdated were deliberately excluded. See news notes in
the staging workspace for sources.

Contract (from the bounty kit):
  * Invoked as `python main.py` (with `python3 main.py` also fine).
  * Reads MAKEFUN_OUTPUT_DIR from the environment and writes the image as
    `output.png` inside that directory.
  * Standard library only, no network, deterministic.

The PNG bytes are validated strictly before copying: signature, IHDR first,
1024x1024, bit depth 8, colour type 2 or 6, no interlace, a full chunk walk
with CRC checks, IEND present, and an IDAT payload-size floor so a blank or
truncated lookalike cannot pass. The copy goes through a temp file in the
output directory, is flushed and fsynced, byte-compared against the source,
and only then atomically renamed to `output.png`.
"""

from __future__ import annotations

import hashlib
import os
import shutil
import struct
import sys
import tempfile
import zlib

EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
EXPECTED_BIT_DEPTH = 8
ALLOWED_COLOR_TYPES = (2, 6)  # truecolour, truecolour + alpha
MIN_IDAT_BYTES = 10_000  # the real poster carries ~150 KB of IDAT
ENTRY_NAME = "entry.png"
OUTPUT_NAME = "output.png"


def fail(message: str) -> "SystemExit":
    print(f"error: {message}", file=sys.stderr)
    return SystemExit(1)


def validate_png(data: bytes) -> None:
    """Raise ValueError unless `data` is exactly the PNG we intend to ship."""
    if len(data) < 8 or data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file (bad signature)")
    pos = 8
    seen_ihdr = False
    seen_iend = False
    idat_total = 0
    while pos + 8 <= len(data):
        (length,) = struct.unpack(">I", data[pos : pos + 4])
        ctype = data[pos + 4 : pos + 8]
        body = data[pos + 8 : pos + 8 + length]
        if len(body) != length or pos + 12 + length > len(data):
            raise ValueError(f"truncated chunk {ctype!r}")
        (crc_stored,) = struct.unpack(">I", data[pos + 8 + length : pos + 12 + length])
        if zlib.crc32(ctype + body) & 0xFFFFFFFF != crc_stored:
            raise ValueError(f"CRC mismatch in chunk {ctype!r}")
        if not seen_ihdr:
            if ctype != b"IHDR":
                raise ValueError("first chunk is not IHDR")
            width, height, depth, color, comp, filt, interlace = struct.unpack(
                ">IIBBBBB", body
            )
            if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
                raise ValueError(f"unexpected dimensions {width}x{height}")
            if depth != EXPECTED_BIT_DEPTH:
                raise ValueError(f"unexpected bit depth {depth}")
            if color not in ALLOWED_COLOR_TYPES:
                raise ValueError(f"unexpected colour type {color}")
            if comp != 0 or filt != 0:
                raise ValueError("unexpected compression or filter method")
            if interlace != 0:
                raise ValueError("interlaced PNG not allowed")
            seen_ihdr = True
        elif ctype == b"IDAT":
            idat_total += length
        elif ctype == b"IEND":
            seen_iend = True
            pos += 12 + length
            break
        pos += 12 + length
    if seen_iend and pos != len(data):
        raise ValueError(f"{len(data) - pos} trailing byte(s) after IEND")
    if not seen_ihdr:
        raise ValueError("missing IHDR")
    if not seen_iend:
        raise ValueError("missing IEND")
    if idat_total < MIN_IDAT_BYTES:
        raise ValueError(f"IDAT payload too small ({idat_total} bytes)")


def main() -> int:
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        raise fail("MAKEFUN_OUTPUT_DIR is not set")
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), ENTRY_NAME)
    if not os.path.isfile(src):
        raise fail(f"bundled poster not found: {src}")
    with open(src, "rb") as fh:
        data = fh.read()
    try:
        validate_png(data)
    except ValueError as exc:
        raise fail(f"bundled poster failed validation: {exc}")
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, OUTPUT_NAME)
    fd, tmp = tempfile.mkstemp(dir=out_dir, prefix="output-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
            fh.flush()
            os.fsync(fh.fileno())
        # mkstemp makes the file mode 0600; the grader reads the output as a
        # different user, so make it world-readable before it lands.
        os.chmod(tmp, 0o644)
        with open(tmp, "rb") as fh:
            written = fh.read()
        if written != data:
            raise fail("verification failed: written bytes differ from source")
        os.replace(tmp, dest)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise
    digest = hashlib.sha256(data).hexdigest()
    print(f"wrote {dest} ({len(data)} bytes, sha256 {digest})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
