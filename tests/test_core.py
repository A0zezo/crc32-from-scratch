import random
import zlib

import pytest

from crc import build_table, crc32, crc32_bitwise, crc32_hex


def test_standard_check_value():
    assert crc32(b"123456789") == 0xCBF43926
    assert crc32_hex(b"123456789") == "cbf43926"


def test_empty_input():
    assert crc32(b"") == 0
    assert crc32_bitwise(b"") == 0
    assert zlib.crc32(b"") == 0


def test_matches_zlib_on_random_data():
    rng = random.Random(0)
    for _ in range(40):
        data = bytes(rng.randrange(256) for _ in range(rng.randrange(0, 300)))
        assert crc32(data) == zlib.crc32(data)


def test_bitwise_matches_table():
    rng = random.Random(2)
    for _ in range(20):
        data = bytes(rng.randrange(256) for _ in range(rng.randrange(0, 60)))
        assert crc32_bitwise(data) == crc32(data)


def test_table_shape():
    table = build_table()
    assert len(table) == 256
    assert table[0] == 0
    assert table[1] == 0x77073096


def test_single_bit_change_changes_the_value():
    first = crc32(b"report final v1")
    second = crc32(b"report final v2")
    assert first != second
    flipped = bytearray(b"report final v1")
    flipped[0] ^= 0x01
    assert crc32(bytes(flipped)) != first


def test_errors():
    with pytest.raises(TypeError):
        crc32("a string")
    with pytest.raises(TypeError):
        crc32_bitwise("a string")
    with pytest.raises(ValueError):
        crc32(b"abc", table=[0] * 10)
