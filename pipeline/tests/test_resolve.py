import json
from pathlib import Path

from bridge.scholarship import openalex, resolve

FIXTURES = Path(__file__).parent / "fixtures"


def openalex_payload():
    return json.loads((FIXTURES / "openalex_search.json").read_text(encoding="utf-8"))


def unpaywall_payload():
    return json.loads((FIXTURES / "unpaywall_oa.json").read_text(encoding="utf-8"))


def test_search_maps_work_fields():
    works = openalex.search(
        "Imperial Matter", Path("/tmp/unused"),
        fetch=lambda u, p, c, session=None: openalex_payload(),
    )
    assert len(works) == 1
    work = works[0]
    assert work.openalex_id == "W123456789"
    assert work.year == 2016
    assert work.doi == "10.1525/luminos.13"
    assert work.authors == ("Matthew P. Canepa",)
    assert work.is_oa is True


def test_search_sends_contact_email(monkeypatch):
    monkeypatch.setenv("CONTACT_EMAIL", "someone@example.test")
    captured = {}

    def fake_fetch(url, params, cache_dir, session=None):
        captured.update(params)
        return openalex_payload()

    openalex.search("anything", Path("/tmp/unused"), fetch=fake_fetch)
    assert captured["mailto"] == "someone@example.test"


def test_search_with_no_results_returns_empty():
    works = openalex.search(
        "nothing", Path("/tmp/unused"),
        fetch=lambda u, p, c, session=None: {"meta": {"count": 0}, "results": []},
    )
    assert works == []


def test_resolve_returns_doi_and_oa_url():
    def fake_fetch(url, params, cache_dir, session=None):
        if "openalex" in url:
            return openalex_payload()
        return unpaywall_payload()

    result = resolve.citation(
        "Imperial Matter", Path("/tmp/unused"), fetch=fake_fetch
    )
    assert result.doi == "10.1525/luminos.13"
    assert result.oa_url == "https://example.test/best.pdf"
    assert result.source == "openalex+unpaywall"


def test_resolve_falls_back_to_openalex_oa_url_when_unpaywall_has_none():
    def fake_fetch(url, params, cache_dir, session=None):
        if "openalex" in url:
            return openalex_payload()
        return {"is_oa": False, "best_oa_location": None}

    result = resolve.citation(
        "Imperial Matter", Path("/tmp/unused"), fetch=fake_fetch
    )
    assert result.oa_url == "https://example.test/luminos13.pdf"


def test_unresolvable_citation_returns_none():
    """The expected outcome for pre-DOI Jewish studies. Not an error."""
    result = resolve.citation(
        "Sperber Silver as a Status-Symbol in Sasanian Persia",
        Path("/tmp/unused"),
        fetch=lambda u, p, c, session=None: {"meta": {"count": 0}, "results": []},
    )
    assert result is None


def test_work_without_doi_resolves_without_calling_unpaywall():
    payload = openalex_payload()
    payload["results"][0]["doi"] = None
    calls = []

    def fake_fetch(url, params, cache_dir, session=None):
        calls.append(url)
        return payload

    result = resolve.citation("anything", Path("/tmp/unused"), fetch=fake_fetch)
    assert result.doi == ""
    assert not any("unpaywall" in c for c in calls)


def test_blank_query_makes_no_request():
    def explode(url, params, cache_dir, session=None):
        raise AssertionError("should not fetch for a blank query")

    assert openalex.search("  ", Path("/tmp/unused"), fetch=explode) == []
    assert resolve.citation("", Path("/tmp/unused"), fetch=explode) is None
