# Patches RASC para o binutils 2.18

Diff extraído do `original-rasc-devkit` contra o binutils **2.18** original (tag `binutils-2_18`, `BFD_VERSION_DATE 20070828`).

Aplicar em `legacy/binutils/`, na ordem do `series`:

```sh
cd legacy/binutils
while read -r p; do
  [ -z "$p" ] || [ "${p#\#}" != "$p" ] && continue
  patch -p1 < ../binutils-patches/"$p"
done < ../binutils-patches/series
```

| Patch | O que faz |
| --- | --- |
| `0001-Add-RASC-BFD-GAS-LD-opcodes.patch` | Arquivos novos: BFD, GAS, LD, opcodes e `include/elf/rasc.h`. |
| `0002-Register-RASC-target.patch` | Liga o alvo `rasc` em Makefiles, `config.bfd`, relocs, `readelf`, `disassemble`. |
| `0003-Host-build-fixes.patch` | Ajustes de host que a ARM fez no kit ( `-Wno-error`, `format.c`/`opncls.c`, makeinfo). |
