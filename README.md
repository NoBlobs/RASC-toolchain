# RASC toolchain

This repository exists to bring **RASC microcontroller support into current GCC
and binutils**, so we can build firmware for the
[Arm China **Linlon V5** VPU](https://github.com/NoBlobs/ARM_Linlon-V5).

RASC is ARM’s internal microcontroller ISA. The only public compiler is
[ARM-software/rasc-devkit](https://github.com/ARM-software/rasc-devkit), a
legacy fork of **GCC 4.2.3** and **binutils 2.18**. That kit is unmaintained
and is not the compiler we want to ship firmware with.

The work here is to study that old port, extract it as patches against the
original GCC 4.2.3 / binutils 2.18 trees, and reimplement the target on
**GCC 16** and current binutils.

## Layout

```
legacy/
  original-rasc-devkit/  ARM’s legacy RASC kit (already ported)
  gcc/                   upstream GCC 4.2.3
  binutils/              upstream binutils 2.18
  gcc-patches/           RASC diff to apply on legacy/gcc
  binutils-patches/      RASC diff to apply on legacy/binutils
gcc/                     current GCC (releases/gcc-16) — port target
binutils/                current binutils — port target
```

## Apply the legacy patches

```sh
cd legacy/gcc
while read -r p; do
  [ -z "$p" ] || [ "${p#\#}" != "$p" ] && continue
  patch -p1 < ../gcc-patches/"$p"
done < ../gcc-patches/series

cd ../binutils
while read -r p; do
  [ -z "$p" ] || [ "${p#\#}" != "$p" ] && continue
  patch -p1 < ../binutils-patches/"$p"
done < ../binutils-patches/series
```

## Build the legacy kit

From `legacy/original-rasc-devkit/` or `legacy/`:

```sh
make rasc-all
```

Default `PREFIX` is `$(pwd)/out`. Binaries land in `$PREFIX/bin`.
