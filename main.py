#!/usr/bin/env python3
"""Hand the finished front page to the grader.

The 27 November front page is already drawn and stored next to this
file as entry.png. This program just delivers that file: it reads the
bytes, confirms they really form a 1024 by 1024 PNG picture, writes
them into the folder the grader points at, and then reads the written
file back to confirm nothing changed along the way. Nothing beyond
Python's built-in modules is imported, since the grading box installs
nothing extra.
"""

import hashlib
import os
import struct
import sys

IMAGE_FILE = "entry.png"
SIDE_PX = 1024


def main():
    folder = os.path.dirname(os.path.abspath(__file__))
    origin_path = os.path.join(folder, IMAGE_FILE)
    try:
        with open(origin_path, "rb") as stream:
            blob = stream.read()
    except OSError as problem:
        print("cannot read %s: %s" % (IMAGE_FILE, problem), file=sys.stderr)
        return 2
    if blob[:8] != b"\x89PNG\r\n\x1a\n":
        print("%s is not a PNG picture" % IMAGE_FILE, file=sys.stderr)
        return 2
    if len(blob) < 33 or blob[12:16] != b"IHDR":
        print("%s has no readable picture header" % IMAGE_FILE, file=sys.stderr)
        return 2
    px_w, px_h = struct.unpack(">II", blob[16:24])
    if px_w != SIDE_PX or px_h != SIDE_PX:
        print(
            "%s measures %d by %d, need %d by %d"
            % (IMAGE_FILE, px_w, px_h, SIDE_PX, SIDE_PX),
            file=sys.stderr,
        )
        return 2
    fingerprint = hashlib.sha256(blob).hexdigest()
    out_folder = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_folder, exist_ok=True)
    except OSError as problem:
        print("cannot prepare the output folder: %s" % problem, file=sys.stderr)
        return 2
    out_path = os.path.join(out_folder, IMAGE_FILE)
    try:
        with open(out_path, "wb") as stream:
            stream.write(blob)
    except OSError as problem:
        print("cannot write %s: %s" % (out_path, problem), file=sys.stderr)
        return 2
    try:
        with open(out_path, "rb") as stream:
            written = stream.read()
    except OSError as problem:
        print("cannot read %s back: %s" % (out_path, problem), file=sys.stderr)
        return 2
    if hashlib.sha256(written).hexdigest() != fingerprint:
        print("the delivered file differs from the original", file=sys.stderr)
        return 2
    if len(written) != len(blob):
        print("the delivered file changed size", file=sys.stderr)
        return 2
    print(
        "sent %s to the grader: %d by %d pixels, %d bytes"
        % (out_path, px_w, px_h, len(blob))
    )
    print("checksum %s" % fingerprint)
    return 0


if __name__ == "__main__":
    sys.exit(main())
