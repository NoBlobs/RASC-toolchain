# Patches RASC para o GCC 4.2.3

Diff extraído do `original-rasc-devkit` contra o GCC **4.2.3** original (`releases/gcc-4.2.3`, DATESTAMP `20080201`).

Aplicar em `legacy/gcc/`, na ordem do `series`:

```sh
cd legacy/gcc
while read -r p; do
  [ -z "$p" ] || [ "${p#\#}" != "$p" ] && continue
  patch -p1 < ../gcc-patches/"$p"
done < ../gcc-patches/series
```

| Patch | O que faz |
| --- | --- |
| `0001-Add-RASC-backend.patch` | Backend novo em `gcc/config/rasc/` (MD, C, CRT, ELF). |
| `0002-Register-RASC-target.patch` | Liga `rasc-*-elf` em `config.gcc`, `config.sub`, `configure`. |
| `0003-RASC-devkit-version-string.patch` | VERSUFFIX `rasc-devkit-1.1.4` e URL de bugs da ARM. |
| `0004-Host-build-fix-toplev-clz.patch` | Desliga builtins `clz`/`ctz` que quebram o GCC 4.2.3 em hosts modernos. |
