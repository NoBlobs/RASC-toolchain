# RASC patches for GCC 4.2.3

Diff extracted from `original-rasc-devkit` against the original GCC **4.2.3** (`releases/gcc-4.2.3`, DATESTAMP `20080201`).

Apply them in `legacy/gcc/`, in `series` order:

```sh
cd legacy/gcc
while read -r p; do
  [ -z "$p" ] || [ "${p#\#}" != "$p" ] && continue
  patch -p1 < ../gcc-patches/"$p"
done < ../gcc-patches/series
```

| Patch | What it does |
| --- | --- |
| `0001-Add-RASC-backend.patch` | New backend in `gcc/config/rasc/` (MD, C, CRT, ELF). |
| `0002-Register-RASC-target.patch` | Registers `rasc-*-elf` in `config.gcc`, `config.sub`, `configure`. |
| `0003-RASC-devkit-version-string.patch` | VERSUFFIX `rasc-devkit-1.1.4` and ARM's bug-report URL. |
| `0004-Host-build-fix-toplev-clz.patch` | Disables the `clz`/`ctz` builtins that break GCC 4.2.3 on modern hosts. |
