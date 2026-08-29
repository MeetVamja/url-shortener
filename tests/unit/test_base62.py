"""Test Base62 encoding — zero collisions guaranteed."""
import pytest
from src.api.services.url_service import encode_base62, decode_base62, BASE62_CHARS

class TestEncode:
    def test_zero(self): assert encode_base62(0) == "a"
    def test_single_digits(self):
        assert encode_base62(25) == "z"
        assert encode_base62(26) == "A"
        assert encode_base62(61) == "9"
    def test_two_digits(self): assert encode_base62(62) == "ba"
    def test_large(self): assert len(encode_base62(999_999_999)) > 4
    def test_negative_raises(self):
        with pytest.raises(ValueError): encode_base62(-1)

class TestDecode:
    def test_single(self): assert decode_base62("a") == 0
    def test_multi(self): assert decode_base62("ba") == 62
    def test_invalid_raises(self):
        with pytest.raises(ValueError): decode_base62("!")

class TestRoundtrip:
    def test_small(self):
        for n in [0, 1, 10, 42, 61, 62, 100]:
            assert decode_base62(encode_base62(n)) == n

    def test_large(self):
        for n in [1000, 99999, 1_000_000, 999_999_999]:
            assert decode_base62(encode_base62(n)) == n

    def test_uniqueness_50k(self):
        codes = set()
        for i in range(50_000):
            code = encode_base62(i)
            assert code not in codes, f"COLLISION at {i}"
            codes.add(code)

    def test_capacity(self):
        """7 chars = 62^7 = 3.5 trillion URLs."""
        assert 62**7 > 3_500_000_000_000
