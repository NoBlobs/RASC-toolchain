#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Differential disassembler test: legacy rasc-devkit objdump vs modern objdump.

Every 16-bit instruction word is placed in its own 8-byte slot followed by
fixed suffix bytes.  Both objdumps disassemble the same raw image; the first
instruction of every slot must decode to the same text.  The modern
disassembler appends '\t# 0x...' comments for instruction-counting branches;
those are stripped before comparing.
"""
import argparse, re, subprocess, sys, pathlib, tempfile

SLOT = 8
SUFFIX = bytes([0x11, 0x22, 0x33, 0x44, 0x55, 0x66])

def build_image(path):
    data = bytearray()
    for w in range(0x10000):
        data += bytes([w & 0xff, w >> 8]) + SUFFIX
    path.write_bytes(data)

LINE = re.compile(r"^\s*([0-9a-f]+):\s+((?:[0-9a-f]{2} )+)\s*(.*)$")

def disasm(objdump, image):
    out = subprocess.run([objdump, "-D", "-b", "binary", "-m", "rasc", str(image)],
                         check=True, capture_output=True, text=True).stdout
    res = {}
    for line in out.splitlines():
        m = LINE.match(line)
        if not m:
            continue
        addr = int(m.group(1), 16)
        if addr % SLOT:
            continue
        text = re.sub(r"\t# 0x[0-9a-f]+$", "", m.group(3)).rstrip()
        res[addr // SLOT] = (m.group(2).strip(), text)
    return res

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("legacy_objdump")
    ap.add_argument("modern_objdump")
    ap.add_argument("--report", type=pathlib.Path)
    a = ap.parse_args()
    with tempfile.TemporaryDirectory() as d:
        img = pathlib.Path(d) / "sweep.bin"
        build_image(img)
        old = disasm(a.legacy_objdump, img)
        new = disasm(a.modern_objdump, img)
    diffs = []
    for w in range(0x10000):
        if old.get(w) != new.get(w):
            diffs.append(f"{w:04x}: legacy={old.get(w)} modern={new.get(w)}")
    if a.report:
        a.report.write_text("\n".join(diffs) + "\n")
    print(f"words checked: 65536, legacy decoded: {len(old)}, modern decoded: {len(new)}, differences: {len(diffs)}")
    for d in diffs[:20]:
        print(d)
    return 1 if diffs else 0

if __name__ == "__main__":
    sys.exit(main())
