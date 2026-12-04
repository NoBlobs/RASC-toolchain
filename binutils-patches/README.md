# RASC patches for current binutils

Port of the `rasc-elf` target from `legacy/binutils-patches/` (binutils 2.18) to current binutils: the `binutils/` submodule at commit `a7648734` (`BFD_VERSION 2.47.50`).

Apply them in `binutils/`, in `series` order:

```sh
cd binutils
while read -r p; do
  [ -z "$p" ] || [ "${p#\#}" != "$p" ] && continue
  patch -p1 < ../binutils-patches/"$p"
done < ../binutils-patches/series
```

| Patch | What it does |
| --- | --- |
| `0001-Add-RASC-BFD-GAS-LD-opcodes.patch` | New files: BFD (`cpu-rasc.c`, `elf32-rasc.c`), GAS (`tc-rasc.c/h`), LD (`elf32rasc.sh`), opcodes (`rasc-opc.c/h`, `rasc-dis.c/h`) and `include/elf/rasc.h`. |
| `0002-Register-RASC-target.patch` | Registers the `rasc` target in `config.sub`, `configure`, `config.bfd`, `targets.c`, `archures.c`, `reloc.c`, the Makefiles, `readelf`, `disassemble.c`, and the gas and ld `configure.tgt`. Includes the regenerated `bfd-in2.h` and `libbfd.h` (`make -C bfd headers`). |

The generated files (`Makefile.in`, `configure`) were edited by hand, because binutils requires autoconf 2.69 and automake 1.15.1 to regenerate them.

## Build

```sh
mkdir -p build/binutils && cd build/binutils
../../binutils/configure --target=rasc-elf --prefix=$PWD/../../out \
    --disable-nls --disable-gdb --disable-gdbserver --disable-sim \
    --disable-gprof --disable-gprofng
make -j$(nproc) && make install
```

## Differences from the legacy kit

- Output identical to the legacy kit: decoder on 2,065,536 inputs, assembler on 465,793 instructions, relocations and linked image on 40 branch programs (`tests/diff/`).
- `bsr`/`lpc`/`br` with a literal numeric address no longer crash `as` (they become relocations against `*ABS*`).
- The disassembler shows the target of 3-bit branches (which count instructions) as a `# 0x...` comment.
- Fixups in data and debug sections are resolved by `as`; only code sections are left to linker relaxation.
- Relocations keep the symbol only when it is in a code section.
- `_stack`/`_stack_size` are only created in a final link (not in `ld -r`).
- `EM_RASC = 0xFEDE` and the relocation numbers are the same as in the legacy kit.

## License

The files that come from `rasc-devkit` carry an ARM notice of **GPL version 2 only**; current binutils is GPLv3+. This conflict already existed in ARM's kit and must be resolved before binaries are distributed.
