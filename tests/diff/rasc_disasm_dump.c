/* SPDX-License-Identifier: GPL-3.0-or-later */
/* Dump the stand-alone RASC decoder output for a fixed set of inputs:
   every 16-bit word (with fixed suffix bytes) and a deterministic sample of
   vector-instruction words (low nibble 0xF).  Built once against the legacy
   rasc-dis.c/rasc-opc.c and once against the ported ones; the two outputs
   must be identical.  */
#include <stdio.h>
#include <stdint.h>
#include <string.h>

int rasc_disasm (int addr, const unsigned char *ibytes, int avail_bytes,
		 char buf[512]);

static void
dump (unsigned long id, const unsigned char *b, int n)
{
  char buf[512];
  int len;

  memset (buf, 0, sizeof buf);
  len = rasc_disasm (0x1000, b, n, buf);
  printf ("%06lx %d %s\n", id, len, buf);
}

int
main (void)
{
  unsigned char b[16];
  unsigned long w, i;
  uint64_t x = 0x9e3779b97f4a7c15ull;

  for (w = 0; w < 0x10000; w++)
    {
      static const unsigned char sfx[14] =
	{ 0x11, 0x22, 0x33, 0x44, 0x55, 0x66, 0x77, 0x88,
	  0x99, 0xaa, 0xbb, 0xcc, 0xdd, 0xee };
      b[0] = w & 0xff;
      b[1] = w >> 8;
      memcpy (b + 2, sfx, sizeof sfx);
      dump (w, b, 16);
    }

  for (i = 0; i < 2000000; i++)
    {
      int k;
      x ^= x << 13; x ^= x >> 7; x ^= x << 17;
      for (k = 0; k < 8; k++)
	b[k] = (unsigned char) (x >> (8 * k));
      x ^= x << 13; x ^= x >> 7; x ^= x << 17;
      for (k = 8; k < 16; k++)
	b[k] = (unsigned char) (x >> (8 * (k - 8)));
      b[0] |= 0x0f;
      dump (0x10000 + i, b, 16);
    }
  return 0;
}
