from shortener import storage


def shorten(client, **body):
    return client.post("/api/shorten", json=body)


def test_health(client):
    assert client.get("/health").get_json() == {"status": "ok"}


def test_shorten_returns_201_and_link(client):
    resp = shorten(client, url="https://example.com/page")
    assert resp.status_code == 201
    data = resp.get_json()
    assert len(data["code"]) == 6
    assert data["short_url"].endswith("/" + data["code"])
    assert data["url"] == "https://example.com/page"
    assert data["clicks"] == 0


def test_redirect_and_click_counter(client):
    code = shorten(client, url="https://example.com").get_json()["code"]
    resp = client.get("/" + code)
    assert resp.status_code == 302
    assert resp.headers["Location"] == "https://example.com"
    client.get("/" + code)
    assert client.get(f"/api/links/{code}").get_json()["clicks"] == 2


def test_custom_code(client):
    resp = shorten(client, url="https://example.com", custom_code="my-link")
    assert resp.status_code == 201
    assert resp.get_json()["code"] == "my-link"


def test_custom_code_conflict(client):
    shorten(client, url="https://a.com", custom_code="taken")
    resp = shorten(client, url="https://b.com", custom_code="taken")
    assert resp.status_code == 409


def test_reserved_custom_code_rejected(client):
    assert shorten(client, url="https://a.com", custom_code="api").status_code == 400


def test_invalid_url_rejected(client):
    assert shorten(client, url="not-a-url").status_code == 400
    assert shorten(client, url="javascript:alert(1)").status_code == 400


def test_missing_url_rejected(client):
    assert shorten(client).status_code == 400


def test_non_json_body_rejected(client):
    resp = client.post("/api/shorten", data="url=https://a.com")
    assert resp.status_code == 400


def test_invalid_expiry_rejected(client):
    for value in (0, -1, "week", True):
        assert shorten(client, url="https://a.com", expires_in_days=value).status_code == 400


def test_unknown_code_404(client):
    assert client.get("/zzzzzz").status_code == 404
    assert client.get("/api/links/zzzzzz").status_code == 404


def test_expired_link_returns_410(client, tmp_path):
    code = shorten(client, url="https://a.com", expires_in_days=1).get_json()["code"]
    conn = storage.connect(str(tmp_path / "test.db"))
    conn.execute("UPDATE links SET expires_at = '2000-01-01T00:00:00+00:00'")
    conn.commit()
    conn.close()
    assert client.get("/" + code).status_code == 410


def test_list_links(client):
    for i in range(3):
        shorten(client, url=f"https://a.com/{i}")
    data = client.get("/api/links").get_json()
    assert len(data) == 3
    assert len(client.get("/api/links?limit=2").get_json()) == 2


def test_list_bad_params(client):
    assert client.get("/api/links?limit=abc").status_code == 400


def test_delete_link(client):
    code = shorten(client, url="https://a.com").get_json()["code"]
    assert client.delete(f"/api/links/{code}").status_code == 204
    assert client.get("/" + code).status_code == 404
    assert client.delete(f"/api/links/{code}").status_code == 404


def test_generated_code_collision_is_retried(client, monkeypatch):
    shorten(client, url="https://a.com", custom_code="aaaaaa")
    codes_iter = iter(["aaaaaa", "bbbbbb"])
    monkeypatch.setattr("shortener.codes.generate_code", lambda: next(codes_iter))
    resp = shorten(client, url="https://b.com")
    assert resp.status_code == 201
    assert resp.get_json()["code"] == "bbbbbb"


def test_gives_up_after_many_collisions(client, monkeypatch):
    shorten(client, url="https://a.com", custom_code="aaaaaa")
    monkeypatch.setattr("shortener.codes.generate_code", lambda: "aaaaaa")
    assert shorten(client, url="https://b.com").status_code == 500
