#!/usr/bin/env python3
"""Apply the ANGEL (DoomKIT) patch to a DOOM2.EXE without DOS.

Does exactly what the 16-bit loader inside ANGEL.EXE does:
  1. checks that DOOM2.EXE is 686,921 bytes (pirated 1.666 build);
  2. writes Code1 (0xCD8 bytes) at file offset 0x80A64;
  3. writes Code2 (0x861 bytes) at file offset 0x81A34;
  4. applies the 33 records of the patch table.

Usage: python3 patch.py vendor/ANGEL.EXE path/to/doom2.exe
The target file is modified in place, so patch a copy.
"""

import hashlib
import struct
import sys

EXPECTED_SIZE = 0xA7B49  # 686,921
EXPECTED_MD5 = "b9c24975cb0c064a7c4f39c1d0b999ae"
PATCHED_MD5 = "75c9ae283d45009959c3be750262fb7d"

# (file offset in ANGEL.EXE, length, file offset in DOOM2.EXE)
CODE1 = (0x200, 0xCD8, 0x80A64)
CODE2 = (0xEE0, 0x861, 0x81A34)
TABLE_START, TABLE_END, TABLE_RECORDS = 0x1A07, 0x1B73, 33


def main() -> int:
    if len(sys.argv) != 3:
        print("usage: python3 patch.py vendor/ANGEL.EXE path/to/doom2.exe")
        return 2
    angel = open(sys.argv[1], "rb").read()
    path = sys.argv[2]
    exe = bytearray(open(path, "rb").read())

    md5 = hashlib.md5(exe).hexdigest()
    if md5 == PATCHED_MD5:
        print("already patched")
        return 1
    if len(exe) != EXPECTED_SIZE:
        print(f"Invalid File Length: {len(exe)} (expected {EXPECTED_SIZE})")
        return 1
    if md5 != EXPECTED_MD5:
        print(f"warning: unexpected MD5 {md5}, patching anyway (size matches)")

    for src, size, dst in (CODE1, CODE2):
        if any(exe[dst : dst + size]):
            print(f"area at {dst:#x} is not empty, refusing to patch")
            return 1
        exe[dst : dst + size] = angel[src : src + size]

    p, n = TABLE_START, 0
    while p < TABLE_END:
        off, size = struct.unpack("<IH", angel[p : p + 6])
        exe[off : off + size] = angel[p + 6 : p + 6 + size]
        p += 6 + size
        n += 1
    assert p == TABLE_END and n == TABLE_RECORDS, (hex(p), n)

    open(path, "wb").write(exe)
    print(f"Suxxessfully Patched: {n} records, md5 {hashlib.md5(exe).hexdigest()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
