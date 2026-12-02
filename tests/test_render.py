#!/usr/bin/env python3
"""Tests for the Melody in Frame v2 renderer (no network, no files read
outside this repo). Run: python3 tests/test_render.py"""

import hashlib
import importlib.util
import os
import struct
import sys
import tempfile
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

spec = importlib.util.spec_from_file_location("melody_main", os.path.join(ROOT, "main.py"))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

FAILURES = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + ((" — " + str(detail)) if detail else ""))
    if not ok:
        FAILURES.append(name)


def read_png(path):
    with open(path, "rb") as fh:
        data = fh.read()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG"
    w, h = struct.unpack(">II", data[16:24])
    return data, w, h


def main():
    # 1. The melody itself: 8 notes, 7 beats, strictly increasing x.
    centers = m.note_centers()
    check("eight notes", len(centers) == 8, len(centers))
    check("beats sum to 7.0", abs(sum(n[2] for n in m.NOTES) - 7.0) < 1e-9,
          sum(n[2] for n in m.NOTES))
    xs = [c[1] for c in centers]
    check("note x strictly increasing", all(b > a for a, b in zip(xs, xs[1:])), xs)
    check("first note E4 on bottom line", centers[0][0] == "E4" and centers[0][2] == m.E4_Y)
    check("A5 above staff (ledger)", centers[4][2] < m.STAFF_LINES[0], centers[4][2])
    check("D4 below E4", centers[7][2] > m.E4_Y, centers[7][2])
    check("names match the melody",
          [c[0] for c in centers] == ["E4", "C5", "C5", "G4", "A5", "A5", "C5", "D4"])

    # 2. Every drawn string fits inside the ivory sheet (48..976 = 928 px).
    lines = [
        ("title", "Melody No. " + m.MELODY_NO, 72),
        ("subtitle", "Eight notes \u00b7 Seven beats \u00b7 3.15 seconds", 28),
        ("sequence", m.SEQUENCE, 30),
        ("footer", m.PASS_LINE, 26),
    ]
    for name, text, size in lines:
        w = m.text_width(text, size)
        check("line fits: " + name, w <= 928, round(w, 1))
        missing = [ch for ch in text if ch not in m.FONT]
        check("font covers: " + name, not missing, missing)
    for name, size in [("note name", 28), ("beat", 26)]:
        check("label fits half-beat gap: " + name,
              m.text_width("G4" if "name" in name else "\u00bd", size) < 48)

    # 3. Render twice to a temp dir: PNG, 1024x1024, <=1 MiB, deterministic.
    with tempfile.TemporaryDirectory() as td:
        p1 = os.path.join(td, "a.png")
        p2 = os.path.join(td, "b.png")
        sys.argv = ["main.py", p1]
        m.main()
        sys.argv = ["main.py", p2]
        m.main()
        d1, w1, h1 = read_png(p1)
        d2, w2, h2 = read_png(p2)
        check("PNG 1024x1024", (w1, h1) == (1024, 1024), (w1, h1))
        check("PNG <= 1 MiB", len(d1) <= 1048576, len(d1))
        check("deterministic bytes", d1 == d2,
              hashlib.sha256(d1).hexdigest()[:12])
        check("smaller than v1 (27989)", len(d1) < 27989, len(d1))
        # The image is not blank: a healthy share of navy ink.
        raw = zlib.decompress(b"".join(
            d1[i + 8:i + 8 + struct.unpack(">I", d1[i:i + 4])[0]]
            for i in range(8, len(d1))
            if d1[i + 4:i + 8] == b"IDAT"))
        navy = sum(1 for y in range(1024) for x in range(1024)
                   if tuple(raw[y * (1 + 1024 * 3) + 1 + x * 3:
                               y * (1 + 1024 * 3) + 4 + x * 3]) == m.NAVY)
        check("ink present (navy pixels)", navy > 20000, navy)

    # 4. Output-path resolution.
    sys.argv = ["main.py"]
    os.environ.pop("MAKEFUN_OUTPUT_DIR", None)
    check("default path /output/entry.png", m.out_path() == "/output/entry.png")
    os.environ["MAKEFUN_OUTPUT_DIR"] = "/tmp/xyz"
    check("env path honoured", m.out_path() == "/tmp/xyz/entry.png")
    os.environ.pop("MAKEFUN_OUTPUT_DIR", None)

    print()
    if FAILURES:
        print("FAILURES: %d — %s" % (len(FAILURES), FAILURES))
        return 1
    print("ALL TESTS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
