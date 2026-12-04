# RASC patches for binutils 2.18

Diff extracted from `original-rasc-devkit` against the original binutils **2.18** (tag `binutils-2_18`, `BFD_VERSION_DATE 20070828`).

Apply them in `legacy/binutils/`, in `series` order:

```sh
cd legacy/binutils
while read -r p; do
  [ -z "$p" ] || [ "${p#\#}" != "$p" ] && continue
  patch -p1 < ../binutils-patches/"$p"
done < ../binutils-patches/series
```

| Patch | What it does |
| --- | --- |
| `0001-Add-RASC-BFD-GAS-LD-opcodes.patch` | New files: BFD, GAS, LD, opcodes and `include/elf/rasc.h`. |
| `0002-Register-RASC-target.patch` | Registers the `rasc` target in the Makefiles, `config.bfd`, relocs, `readelf`, `disassemble`. |
| `0003-Host-build-fixes.patch` | Host fixes ARM made in the kit (`-Wno-error`, `format.c`/`opncls.c`, makeinfo). |
