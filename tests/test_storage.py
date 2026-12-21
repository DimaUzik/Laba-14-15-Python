from datetime import timedelta

import pytest

from shortener import storage


@pytest.fixture
def conn(tmp_path):
    c = storage.connect(str(tmp_path / "s.db"))
    yield c
    c.close()


def test_add_and_get(conn):
    link = storage.add_link(conn, "abc", "https://example.com")
    assert link["code"] == "abc"
    assert link["clicks"] == 0
    assert storage.get_link(conn, "abc")["url"] == "https://example.com"


def test_get_missing_returns_none(conn):
    assert storage.get_link(conn, "nope") is None


def test_duplicate_code_raises(conn):
    storage.add_link(conn, "abc", "https://a.com")
    with pytest.raises(storage.CodeExistsError):
        storage.add_link(conn, "abc", "https://b.com")


def test_register_click(conn):
    storage.add_link(conn, "abc", "https://a.com")
    storage.register_click(conn, "abc")
    storage.register_click(conn, "abc")
    assert storage.get_link(conn, "abc")["clicks"] == 2


def test_expiry(conn):
    link = storage.add_link(conn, "abc", "https://a.com", expires_in_days=1)
    assert not storage.is_expired(link)
    conn.execute(
        "UPDATE links SET expires_at = ? WHERE code = 'abc'",
        ((storage.now() - timedelta(seconds=1)).isoformat(),),
    )
    assert storage.is_expired(storage.get_link(conn, "abc"))


def test_no_expiry_by_default(conn):
    assert not storage.is_expired(storage.add_link(conn, "abc", "https://a.com"))


def test_list_and_paging(conn):
    for i in range(5):
        storage.add_link(conn, f"code{i}", "https://a.com")
    assert len(storage.list_links(conn)) == 5
    assert len(storage.list_links(conn, limit=2)) == 2
    assert len(storage.list_links(conn, limit=10, offset=4)) == 1


def test_delete(conn):
    storage.add_link(conn, "abc", "https://a.com")
    assert storage.delete_link(conn, "abc") is True
    assert storage.delete_link(conn, "abc") is False
