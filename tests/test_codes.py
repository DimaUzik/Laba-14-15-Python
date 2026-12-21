import pytest

from shortener import codes


def test_generate_code_length_and_alphabet():
    code = codes.generate_code()
    assert len(code) == codes.CODE_LENGTH
    assert all(ch in codes.ALPHABET for ch in code)


def test_generate_code_custom_length():
    assert len(codes.generate_code(10)) == 10


def test_generate_code_is_random():
    assert len({codes.generate_code() for _ in range(50)}) > 40


@pytest.mark.parametrize("url", ["http://example.com", "https://example.com/a?b=1#c", "https://sub.site.ua/path"])
def test_valid_urls(url):
    assert codes.is_valid_url(url)


@pytest.mark.parametrize("url", ["", "example.com", "ftp://example.com", "javascript:alert(1)", "http://", None, 123, "https://" + "a" * 2100])
def test_invalid_urls(url):
    assert not codes.is_valid_url(url)


@pytest.mark.parametrize("code", ["abc", "My_Link-1", "a" * 32])
def test_valid_custom_codes(code):
    assert codes.is_valid_custom_code(code)


@pytest.mark.parametrize("code", ["ab", "a" * 33, "bad code", "кирилиця", "api", "API", "health", None])
def test_invalid_custom_codes(code):
    assert not codes.is_valid_custom_code(code)
