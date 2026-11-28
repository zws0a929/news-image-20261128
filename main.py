#!/usr/bin/env python3
"""Entrypoint for the news-image-20261128 front-page entry.

The image is a newspaper front page, "THE WORLD TODAY — Saturday,
November 28, 2026", summarising the day's world news in one 1024x1024
picture. The stories it covers:

  Lead. A blast beside a school in Asadabad, Kunar province,
  Afghanistan, kills 7 pupils and wounds about 97.
  1. Russia claims it downed a record 1,246 Ukrainian drones in one
     night (not independently verified); Kyiv proposes a Black Sea
     ceasefire to protect grain exports.
  2. The U.S. Navy seizes the Pacific Archer in the Gulf of Oman,
     accused of breaking the blockade of Iran; Tehran says it is
     breaking the blockade of the Strait of Hormuz.
  3. Saudi air defences stop a Houthi cruise missile aimed at Riyadh,
     the third kind of weapon fired at the kingdom in 72 hours.
  4. An Israeli missile kills two Médecins Sans Frontières staff
     outside a clinic in Gaza City; 17 of the group's workers have
     now died in Gaza.
  5. Conservatives sweep the Victoria state election, ending 12 years
     of Labor rule; Jess Wilson is set to become the state's first
     elected woman premier.
  6. Taiwan votes in 22 counties and cities and on a nuclear-energy
     referendum while mainland China flies 33 warplanes and sails
     8 warships around the island.
  In brief. Spain votes in a snap election on Sunday, polls putting
  the People's Party ahead; Germany's Bundestag passes a record
  €556bn budget for 2027 by 317 votes to 260; Trump calls U.S. GDP
  figures "rigged" and demands an inquiry into the Commerce Dept.
  Also today. Kenya cult leader Paul Mackenzie is found guilty of
  the manslaughter of 123 followers; a Peru air force helicopter
  crashes in the VRAEM valley, killing 8; a magnitude 6.7 earthquake
  strikes Kamchatka; U.S. Black Friday online sales are set to top
  $13bn while 360,000 homes are still without power after the
  Thanksgiving storm; Uganda starts Africa's first mRNA Ebola
  vaccine trial; L'Oréal is to buy a large stake in Armani.

The picture itself is drawn by draw_frontpage.py (Pillow, build time
only) and stored in this repository as entry.png. This script uses
only the Python 3.13 standard library. It validates entry.png and
copies it byte for byte to /output/entry.png:

  * the 8-byte PNG magic must match;
  * every chunk's CRC-32 must verify, chunk lengths must be sane,
    and the stream must end with a single IEND chunk and no trailing
    bytes;
  * IHDR must declare 1024x1024, 8-bit depth, colour type RGB (2) or
    RGBA (6), with standard compression/filter/interlace settings;
  * the IDAT data must decompress to exactly the scanlines the IHDR
    describes (one filter byte per row plus the pixel bytes);
  * no PLTE chunk may appear in a truecolour image;
  * the file must be at most 1 MiB;
  * the copy is confirmed with SHA-256, and a determinism self-check
    re-reads the input and compares digests before finishing.

The output directory is never deleted (the grader mounts it); the
copy is written through a fixed-name temporary file with open() and
chmod 0644, never through tempfile.mkstemp (whose 0600 mode the
grader cannot read).

Usage:
    python3 main.py               # validate and copy to /output/entry.png
    python3 main.py --verify-only # validate only, write nothing
"""

from __future__ import annotations

import argparse
import hashlib
import os
import struct
import sys
import zlib
from pathlib import Path

ENTRY_PNG = Path(__file__).resolve().parent / "entry.png"
OUTPUT_DIR = Path("/output")
OUTPUT_PNG = OUTPUT_DIR / "entry.png"

MAX_BYTES = 1024 * 1024
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
ALLOWED_COLOUR_TYPES = (2, 6)  # truecolour, truecolour with alpha


class PngError(ValueError):
    """Raised when entry.png fails a validation check."""


def sha256_hex(data: bytes) -> str:
    """Return the hex SHA-256 digest of *data*."""
    return hashlib.sha256(data).hexdigest()


def check_signature(data: bytes) -> None:
    """The first 8 bytes must be the PNG magic."""
    if len(data) < len(PNG_MAGIC):
        raise PngError("file is shorter than the 8-byte PNG magic")
    if data[:8] != PNG_MAGIC:
        raise PngError("bad PNG signature: first 8 bytes are not the PNG magic")


def parse_chunks(data: bytes) -> list[tuple[str, bytes, int]]:
    """Walk the chunk stream after the signature.

    Returns a list of (type, payload, crc) triples. Raises PngError on
    truncated lengths, bad CRC-32 values, a chunk after IEND, or a
    stream that never reaches IEND.
    """
    chunks: list[tuple[str, bytes, int]] = []
    offset = len(PNG_MAGIC)
    seen_iend = False
    while offset < len(data):
        if seen_iend:
            raise PngError("trailing bytes after IEND chunk")
        if offset + 8 > len(data):
            raise PngError("truncated chunk header at offset %d" % offset)
        length = struct.unpack(">I", data[offset:offset + 4])[0]
        ctype = data[offset + 4:offset + 8]
        if length > len(data):
            raise PngError(
                "chunk %r declares impossible length %d" % (ctype, length)
            )
        body_start = offset + 8
        body_end = body_start + length
        if body_end + 4 > len(data):
            raise PngError("truncated chunk %r at offset %d" % (ctype, offset))
        payload = data[body_start:body_end]
        stored_crc = struct.unpack(">I", data[body_end:body_end + 4])[0]
        actual_crc = zlib.crc32(ctype + payload) & 0xFFFFFFFF
        if stored_crc != actual_crc:
            raise PngError(
                "CRC-32 mismatch in chunk %r: stored %08x, computed %08x"
                % (ctype, stored_crc, actual_crc)
            )
        try:
            name = ctype.decode("ascii")
        except UnicodeDecodeError:
            raise PngError("non-ASCII chunk type at offset %d" % offset)
        if not name.isalpha() or not name.isascii():
            raise PngError("invalid chunk type %r at offset %d" % (name, offset))
        chunks.append((name, payload, stored_crc))
        offset = body_end + 4
        if name == "IEND":
            seen_iend = True
    if not seen_iend:
        raise PngError("missing IEND chunk")
    if not chunks or chunks[0][0] != "IHDR":
        raise PngError("first chunk is not IHDR")
    if chunks[-1][0] != "IEND":
        raise PngError("last chunk is not IEND")
    return chunks


def check_ihdr(chunks: list[tuple[str, bytes, int]]) -> tuple[int, int, int]:
    """Validate the IHDR payload; return (width, height, colour type)."""
    name, payload, _crc = chunks[0]
    if name != "IHDR":
        raise PngError("first chunk is %r, expected IHDR" % name)
    if len(payload) != 13:
        raise PngError("IHDR payload is %d bytes, expected 13" % len(payload))
    width, height, depth, colour, compression, filter_, interlace = (
        struct.unpack(">IIBBBBB", payload)
    )
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise PngError(
            "IHDR dimensions are %dx%d, expected %dx%d"
            % (width, height, EXPECTED_WIDTH, EXPECTED_HEIGHT)
        )
    if depth != 8:
        raise PngError("bit depth is %d, expected 8" % depth)
    if colour not in ALLOWED_COLOUR_TYPES:
        raise PngError(
            "colour type is %d, expected RGB (2) or RGBA (6)" % colour
        )
    if compression != 0 or filter_ != 0:
        raise PngError(
            "unexpected IHDR settings: compression=%d filter=%d"
            % (compression, filter_)
        )
    if interlace not in (0, 1):
        raise PngError("unexpected IHDR interlace value %d" % interlace)
    return width, height, colour


def check_idat(chunks: list[tuple[str, bytes, int]], colour: int) -> None:
    """Require at least one non-empty IDAT chunk carrying image data.

    The concatenated IDAT payload must also decompress to exactly the
    scanlines the IHDR describes: one filter byte per row plus the
    pixel bytes (3 per pixel for RGB, 4 for RGBA).
    """
    idat = [payload for name, payload, _crc in chunks if name == "IDAT"]
    if not idat:
        raise PngError("no IDAT chunk: image carries no pixel data")
    if any(len(payload) == 0 for payload in idat):
        raise PngError("empty IDAT chunk found")
    if len([name for name, _p, _c in chunks if name == "IHDR"]) != 1:
        raise PngError("expected exactly one IHDR chunk")
    channels = 3 if colour == 2 else 4
    expected = EXPECTED_HEIGHT * (1 + EXPECTED_WIDTH * channels)
    try:
        raw = zlib.decompress(b"".join(idat))
    except zlib.error as exc:
        raise PngError("IDAT zlib stream is corrupt: %s" % exc)
    if len(raw) != expected:
        raise PngError(
            "IDAT decompresses to %d bytes, expected %d for a %dx%d "
            "image" % (len(raw), expected, EXPECTED_WIDTH, EXPECTED_HEIGHT)
        )


def validate_png(data: bytes) -> str:
    """Run every check; return the SHA-256 hex digest on success."""
    if len(data) == 0:
        raise PngError("file is empty")
    if len(data) > MAX_BYTES:
        raise PngError(
            "file is %d bytes, over the %d-byte limit" % (len(data), MAX_BYTES)
        )
    check_signature(data)
    chunks = parse_chunks(data)
    _width, _height, colour = check_ihdr(chunks)
    if any(name == "PLTE" for name, _p, _c in chunks):
        raise PngError(
            "PLTE chunk present in a truecolour image (colour type %d)"
            % colour
        )
    check_idat(chunks, colour)
    return sha256_hex(data)


def write_output(data: bytes, digest: str) -> None:
    """Write the validated bytes to /output/entry.png, mode 0644.

    The output directory is created if missing and never deleted.
    The copy goes through a fixed-name temporary file written with
    open() and chmod 0644, so the grader can read it.
    """
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    tmp_path = OUTPUT_DIR / ".entry.png.tmp"
    with open(tmp_path, "wb") as handle:
        handle.write(data)
    os.chmod(tmp_path, 0o644)
    os.replace(tmp_path, OUTPUT_PNG)
    os.chmod(OUTPUT_PNG, 0o644)
    reread = OUTPUT_PNG.read_bytes()
    if sha256_hex(reread) != digest:
        raise PngError("output copy digest mismatch after write")
    # Re-validate the file that actually landed on disk, chunk by
    # chunk, so a truncated or corrupted write cannot slip through.
    if validate_png(reread) != digest:
        raise PngError("written /output/entry.png failed re-validation")


def determinism_check(digest: str) -> None:
    """Re-read the source image and confirm its digest is unchanged."""
    again = ENTRY_PNG.read_bytes()
    if sha256_hex(again) != digest:
        raise PngError(
            "determinism self-check failed: source changed between reads"
        )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate entry.png and copy it to /output/entry.png."
    )
    parser.add_argument(
        "--verify-only",
        action="store_true",
        help="validate entry.png without writing /output/entry.png",
    )
    args = parser.parse_args(argv)

    try:
        data = ENTRY_PNG.read_bytes()
    except FileNotFoundError:
        print("error: entry.png not found next to main.py", file=sys.stderr)
        return 1
    except OSError as exc:
        print("error: cannot read entry.png: %s" % exc, file=sys.stderr)
        return 1

    try:
        digest = validate_png(data)
    except PngError as exc:
        print("error: entry.png failed validation: %s" % exc, file=sys.stderr)
        return 1

    print("entry.png OK: %d bytes, sha256 %s" % (len(data), digest))
    if args.verify_only:
        print("verify-only: no output written")
        return 0

    try:
        determinism_check(digest)
        write_output(data, digest)
    except PngError as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 1
    except OSError as exc:
        print("error: cannot write /output/entry.png: %s" % exc, file=sys.stderr)
        return 1

    print("wrote /output/entry.png (%d bytes, mode 0644)" % len(data))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
