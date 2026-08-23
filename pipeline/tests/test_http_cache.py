from pipeline import http_cache


class FakeResponse:
    def __init__(self, payload):
        self._payload = payload

    def raise_for_status(self):
        return None

    def json(self):
        return self._payload


class FakeSession:
    def __init__(self, payload):
        self.payload = payload
        self.calls = 0

    def get(self, url, params=None, timeout=None):
        self.calls += 1
        return FakeResponse(self.payload)

    def post(self, url, json=None, timeout=None):
        self.calls += 1
        return FakeResponse(self.payload)


def test_fetches_and_caches(tmp_path):
    session = FakeSession({"total": 7})
    result = http_cache.get_json(
        "https://example.test/api", {"q": "lamp"}, tmp_path, session=session
    )
    assert result == {"total": 7}
    assert session.calls == 1
    assert list(tmp_path.glob("*.json"))


def test_second_call_uses_cache(tmp_path):
    session = FakeSession({"total": 7})
    args = ("https://example.test/api", {"q": "lamp"}, tmp_path)
    http_cache.get_json(*args, session=session)
    result = http_cache.get_json(*args, session=session)

    assert result == {"total": 7}
    assert session.calls == 1, "second call must not hit the network"


def test_different_params_are_cached_separately(tmp_path):
    session = FakeSession({"total": 7})
    http_cache.get_json("https://example.test/api", {"q": "lamp"}, tmp_path, session=session)
    http_cache.get_json("https://example.test/api", {"q": "coin"}, tmp_path, session=session)
    assert session.calls == 2
    assert len(list(tmp_path.glob("*.json"))) == 2


def test_post_json_caches_by_body(tmp_path):
    session = FakeSession({"hits": {"total": 3}})
    body = {"query": "שרגא", "filters": ["Talmud/Bavli"]}
    first = http_cache.post_json(
        "https://example.test/search", body, tmp_path, session=session
    )
    second = http_cache.post_json(
        "https://example.test/search", body, tmp_path, session=session
    )
    assert first == second == {"hits": {"total": 3}}
    assert session.calls == 1
