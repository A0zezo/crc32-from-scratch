"""CRC-32 (the IEEE 802.3 polynomial, reflected) from the definition, checked against zlib.

The bitwise version is the definition: shift a register left, xor the polynomial when the top bit is set,
and do that once per bit. The table version does the same eight bit-steps in advance for every possible
byte and then processes a byte at a time, which is why it is roughly an order of magnitude faster.
"""
from __future__ import annotations

POLYNOMIAL = 0xEDB88320      # 0x04C11DB7 reflected
_TABLE = None


def build_table(polynomial: int = POLYNOMIAL):
    table = []
    for byte in range(256):
        value = byte
        for _ in range(8):
            value = (value >> 1) ^ polynomial if value & 1 else value >> 1
        table.append(value & 0xFFFFFFFF)
    return table


def _table():
    global _TABLE
    if _TABLE is None:
        _TABLE = build_table()
    return _TABLE


def crc32(data: bytes, table=None) -> int:
    if not isinstance(data, (bytes, bytearray, memoryview)):
        raise TypeError("crc32 takes bytes")
    lookup = table if table is not None else _table()
    if len(lookup) != 256:
        raise ValueError("the lookup table needs 256 entries")
    value = 0xFFFFFFFF
    for byte in bytes(data):
        value = lookup[(value ^ byte) & 0xFF] ^ (value >> 8)
    return value ^ 0xFFFFFFFF


def crc32_bitwise(data: bytes, polynomial: int = POLYNOMIAL) -> int:
    if not isinstance(data, (bytes, bytearray, memoryview)):
        raise TypeError("crc32_bitwise takes bytes")
    value = 0xFFFFFFFF
    for byte in bytes(data):
        value ^= byte
        for _ in range(8):
            value = (value >> 1) ^ polynomial if value & 1 else value >> 1
    return value ^ 0xFFFFFFFF


def crc32_hex(data: bytes) -> str:
    return f"{crc32(data):08x}"
