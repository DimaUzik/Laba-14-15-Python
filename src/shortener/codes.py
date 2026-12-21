"""Генерація та перевірка коротких кодів і URL."""
import re
import secrets
import string
from urllib.parse import urlparse

ALPHABET = string.ascii_letters + string.digits
CODE_LENGTH = 6
CUSTOM_CODE_RE = re.compile(r"^[A-Za-z0-9_-]{3,32}$")
RESERVED_CODES = {"api", "health", "static"}
MAX_URL_LENGTH = 2048


def generate_code(length=CODE_LENGTH):
    """Повертає випадковий код із літер і цифр."""
    return "".join(secrets.choice(ALPHABET) for _ in range(length))


def is_valid_url(url):
    """Приймає лише http/https-адреси з доменом і розумною довжиною."""
    if not isinstance(url, str) or not url or len(url) > MAX_URL_LENGTH:
        return False
    parsed = urlparse(url)
    return parsed.scheme in ("http", "https") and bool(parsed.netloc)


def is_valid_custom_code(code):
    """Власний код: 3-32 символи (літери, цифри, _ та -), не зарезервований."""
    return (
        isinstance(code, str)
        and bool(CUSTOM_CODE_RE.match(code))
        and code.lower() not in RESERVED_CODES
    )
