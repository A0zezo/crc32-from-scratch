# crc32-from-scratch

CRC-32, the IEEE 802.3 polynomial in its reflected form, written from the definition and checked against
`zlib.crc32`. The bitwise version is the definition: xor the byte into the register, then eight times shift
right and xor the polynomial when the bit that fell off was set. The table version does those same eight
steps in advance for every possible byte and then processes a byte at a time.

## Layout

```
crc/core.py        build_table, crc32 (table), crc32_bitwise (definition), crc32_hex
tests/test_core.py the standard check value, empty input, zlib comparison, table against bitwise, errors
demo.py            check values, a 200000-byte timing run, and what one flipped bit does
```

## Run it

```
python3 -m pytest -q
python3 demo.py
```

## Real output

```
check values
  empty            00000000  zlib 00000000  match True
  123456789        cbf43926  zlib cbf43926  match True
  quick brown fox  b74574de  zlib b74574de  match True

200000 random bytes
  table      72ec96fa  0.014 s
  bitwise    72ec96fa  0.104 s
  zlib (C)   72ec96fa  0.00016 s
  table is 7.6x faster than bitwise, zlib is 88x faster than the table

what a one-bit change does
  a1fb071c  invoice-2026-001 total 450
  d6fc378a  same text, last byte flipped
```

Tests:

```
.......                                                                  [100%]
7 passed in 0.01s
```

## What the numbers say

- The standard check value for `123456789` comes out `cbf43926`, which is the value the specification
  publishes, and 40 random buffers match `zlib.crc32` exactly.
- The table version is about 7.6x faster than the bitwise one on 200000 bytes (0.014 s against 0.104 s),
  which is what eight precomputed steps per byte buy you.
- `zlib`'s C implementation is another 88x faster than the table version. Same algorithm, different
  language.
- Flipping the last bit of an invoice string changes the checksum completely (`a1fb071c` to `d6fc378a`),
  which is the avalanche behaviour a checksum needs to catch a single-bit error.

## Limits

- This is a checksum, not a hash. CRC-32 detects accidental corruption; it is trivial to construct two
  messages with the same value on purpose, so it is not authentication.
- One polynomial only (reflected 0xEDB88320). CRC-32C, CRC-16 and the rest need a different table and a
  different initial and final xor.
- No streaming API: the whole buffer goes in at once. A `crc32_update` would be a few lines, and it is not
  here.
- The table is built lazily on the first call, which costs a few milliseconds once.
