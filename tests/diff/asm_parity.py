#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Assembler parity: legacy rasc-devkit gas vs modern gas.

Corpus 1 (operands): every distinct instruction text produced by the legacy
decoder (tests/diff/rasc_disasm_dump.c output) that is not PC-relative is
assembled by both assemblers; the .text bytes must be identical.

Corpus 2 (branches): label-based programs exercise every relaxable branch
form (3-bit instruction-count branches, 8/16/24-bit suffixes, lpc, dbcc,
br/bsr) at many distances; .text bytes and relocations of the linked image
must be identical, and so must the relocations of the objects.
"""
import argparse, os, re, subprocess, sys, tempfile, pathlib, random

PCREL = re.compile(r"^(br|bsr|lpc|dbne|dbpl)\b|<skip|^(beq|bne|blt|bge|blo|bhs|ble|bls|bteq|btne)\s+\S+,\S+$|^(beq|bne|blt|bge|blo|bhs|ble|bls|bteq|btne)\s+\S+,\S+,0x")

def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)

def assemble(asm, src, obj):
    r = run([asm, "-o", obj, src])
    return r.returncode, r.stderr

def text_bytes(objcopy, obj, out):
    run([objcopy, "-O", "binary", "-j", ".text", obj, out], check=True)
    return pathlib.Path(out).read_bytes()

def corpus_operands(dump):
    seen = []
    have = set()
    for line in open(dump):
        parts = line.rstrip("\n").split(" ", 2)
        if len(parts) < 3:
            continue
        text = parts[2].strip()
        if text.startswith(".") or not text:
            continue
        text = re.sub(r"\s+", " ", text, count=1)
        if PCREL.search(text) or text in have:
            continue
        have.add(text)
        seen.append(text)
    return seen

def legacy_accepts(asm, lines, d):
    """Drop lines the legacy assembler rejects (it stops at the first error)."""
    lines = list(lines)
    rejected = []
    while True:
        src = os.path.join(d, "c1.s")
        with open(src, "w") as f:
            f.write("\t.text\n" + "".join(f"\t{l}\n" for l in lines))
        rc, err = assemble(asm, src, os.path.join(d, "c1.o"))
        if rc == 0:
            return lines, rejected
        m = re.search(r"c1\.s:(\d+):", err)
        if not m:
            raise SystemExit("legacy as failed without a line number:\n" + err)
        idx = int(m.group(1)) - 2
        rejected.append(lines.pop(idx))

def branch_program(seed):
    rnd = random.Random(seed)
    fill = ["mov r1,r2", "add r3,5", "mov r0,0x12345", "ld r4,[r5,0x40]",
            "mov r6,0xff", "lsl r7,3", "st r1,[r2,4]", "mov r8,0x1234567"]
    forms = ["beq r1,3,{L}", "bne r1,7,{L}", "blt r2,0x300,{L}", "bge r2,0x12345,{L}",
             "beq r1,r2,{L}", "bne r3,r1,{L}", "bls r4,r5,{L}", "blo r5,r4,{L}",
             "beq r6,{L}", "bne r6,{L}", "dbne r7,{L}", "dbpl r7,{L}",
             "br {L}", "bsr {L}", "lpc r9,{L}", "bteq r1,1,{L}", "btne r1,2,{L}"]
    out, n = [], 0
    for i in range(400):
        form = rnd.choice(forms)
        # Conditional branches reach at most a 16-bit suffix; only
        # br/bsr/lpc have 24-bit forms.
        far = form.startswith(("br ", "bsr ", "lpc "))
        dist = rnd.choice([0, 1, 2, 3, 5, 8, 9, 20, 60, 200, 3000]
                          + ([20000] if far else []))
        back = rnd.random() < 0.3
        lab = f"L{n}"; n += 1
        if back:
            out.append(f"{lab}:")
            out += [rnd.choice(fill) for _ in range(dist)]
            out.append(form.format(L=lab))
        else:
            out.append(form.format(L=lab))
            out += [rnd.choice(fill) for _ in range(dist)]
            out.append(f"{lab}:")
    out.append("wait")
    return "\t.text\n" + "".join((f"{l}\n" if l.endswith(":") else f"\t{l}\n") for l in out)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--legacy", required=True, help="legacy binutils build dir")
    ap.add_argument("--modern", required=True, help="modern binutils build dir")
    ap.add_argument("--dump", required=True, help="decoder dump (legacy.txt)")
    ap.add_argument("--programs", type=int, default=20)
    a = ap.parse_args()
    las, lld, locp = (f"{a.legacy}/gas/as-new", f"{a.legacy}/ld/ld-new", f"{a.legacy}/binutils/objcopy")
    mas, mld, mocp = (f"{a.modern}/gas/as-new", f"{a.modern}/ld/ld-new", f"{a.modern}/binutils/objcopy")
    fails = 0
    with tempfile.TemporaryDirectory() as d:
        lines = corpus_operands(a.dump)
        ok, rejected = legacy_accepts(las, lines, d)
        src = os.path.join(d, "c1.s")
        mrc, merr = assemble(mas, src, os.path.join(d, "m1.o"))
        if mrc:
            print("modern as failed on corpus 1:\n" + merr[:2000]); return 1
        lb = text_bytes(locp, os.path.join(d, "c1.o"), os.path.join(d, "l1.bin"))
        mb = text_bytes(mocp, os.path.join(d, "m1.o"), os.path.join(d, "m1.bin"))
        print(f"corpus 1: {len(ok)} instructions ({len(rejected)} rejected by legacy as), "
              f"{len(lb)} bytes: {'IDENTICAL' if lb == mb else 'DIFFERENT'}")
        if lb != mb:
            fails += 1
            off = next(i for i in range(min(len(lb), len(mb))) if lb[i] != mb[i]) if lb[:len(mb)] != mb[:len(lb)] else min(len(lb), len(mb))
            print(f"  first difference at offset {off:#x}")
        script = os.path.join(d, "t.ld")
        pathlib.Path(script).write_text("SECTIONS { . = 0x1000; .text : { *(.text) } }\n")
        same = 0
        for s in range(a.programs):
            src = os.path.join(d, f"b{s}.s")
            pathlib.Path(src).write_text(branch_program(s))
            res = []
            for asm, ld, ocp, tag in ((las, lld, locp, "l"), (mas, mld, mocp, "m")):
                obj = os.path.join(d, f"b{s}{tag}.o"); elf = obj + ".elf"
                rc, err = assemble(asm, src, obj)
                if rc:
                    res.append(("as-fail", err[:300])); continue
                r = run([ld, "-T", script, "-o", elf, obj])
                if r.returncode:
                    res.append(("ld-fail", r.stderr[:300])); continue
                # Unlinked objects may differ in placeholder bytes that a
                # relocation overwrites; compare the relocations instead.
                relocs = run([f"{a.modern}/binutils/readelf", "-rW", obj],
                             check=True).stdout.splitlines()[3:]
                res.append(("ok", text_bytes(ocp, elf, elf + ".bin"),
                            "\n".join(relocs)))
            if res[0] == res[1]:
                same += 1
            else:
                fails += 1
                print(f"  program {s}: legacy={res[0][0]} modern={res[1][0]}")
                if res[0][0] != "ok" or res[1][0] != "ok":
                    print("   ", res[0][1:], res[1][1:])
        print(f"corpus 2: {same}/{a.programs} branch programs identical (object and linked image)")
    return 1 if fails else 0

if __name__ == "__main__":
    sys.exit(main())
