"""Check the value against zlib, then compare the bit-at-a-time and table versions."""
import random
import time
import zlib

from crc import crc32, crc32_bitwise, crc32_hex

print("check values")
for data, label in [(b"", "empty"), (b"123456789", "123456789"), (b"The quick brown fox", "quick brown fox")]:
    print(f"  {label:<16} {crc32_hex(data)}  zlib {zlib.crc32(data):08x}  match {crc32(data) == zlib.crc32(data)}")

rng = random.Random(0)
payload = bytes(rng.randrange(256) for _ in range(200_000))
start = time.perf_counter()
table_value = crc32(payload)
table_seconds = time.perf_counter() - start
start = time.perf_counter()
bitwise_value = crc32_bitwise(payload)
bitwise_seconds = time.perf_counter() - start
start = time.perf_counter()
zlib.crc32(payload)
zlib_seconds = time.perf_counter() - start
print()
print("200000 random bytes")
print(f"  table      {table_value:08x}  {table_seconds:.3f} s")
print(f"  bitwise    {bitwise_value:08x}  {bitwise_seconds:.3f} s")
print(f"  zlib (C)   {zlib.crc32(payload):08x}  {zlib_seconds:.5f} s")
print(f"  table is {bitwise_seconds / table_seconds:.1f}x faster than bitwise, zlib is {table_seconds / zlib_seconds:.0f}x faster than the table")

print()
print("what a one-bit change does")
original = b"invoice-2026-001 total 450"
changed = bytearray(original)
changed[-1] ^= 0x01
print(f"  {crc32_hex(original)}  {original.decode()}")
print(f"  {crc32_hex(bytes(changed))}  same text, last byte flipped")
