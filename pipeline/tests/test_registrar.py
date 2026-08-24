"""Offline tests for pipeline.registrar -- mocked transport, no network."""

import json

import pytest
import requests

from pipeline import registrar


# ---------------------------------------------------------------- transports


class FakeResponse:
    def __init__(self, status, headers=None, final_url="", redirected=False):
        self.status = status
        self.headers = headers or {}
        self.final_url = final_url
        self.redirected = redirected


class ScriptedTransport:
    """Maps url -> list of outcomes; each outcome is a FakeResponse or an
    exception instance. Pops one per call; repeats the last one."""

    def __init__(self, script=None):
        self.script = script or {}
        self.calls = []  # (method, url)

    def __call__(self, method, url, timeout):
        self.calls.append((method, url))
        outcomes = self.script.get(url, [FakeResponse(404)])
        outcome = outcomes.pop(0) if len(outcomes) > 1 else outcomes[0]
        if isinstance(outcome, Exception):
            raise outcome
        return outcome

    def methods_for(self, url):
        return [m for m, u in self.calls if u == url]


def html(status, **kw):
    return FakeResponse(status, {"Content-Type": "text/html"}, **kw)


def img(status, **kw):
    return FakeResponse(status, {"Content-Type": "image/jpeg"}, **kw)


def make_checker(transport):
    return registrar.LinkChecker(
        transport=transport, delay=0.0, timeout=0.01, sleep=lambda _: None
    )


# ------------------------------------------------------------ classification


def test_ok_image():
    t = ScriptedTransport({"https://x/img.jpg": [img(200)]})
    v = make_checker(t).check("https://x/img.jpg", registrar.IMAGE)
    assert v.klass == registrar.OK
    assert v.final_url == "https://x/img.jpg"


def test_moved_follows_and_reports_final():
    t = ScriptedTransport(
        {
            "https://x/old.jpg": [
                img(200, final_url="https://y/new.jpg", redirected=True)
            ]
        }
    )
    v = make_checker(t).check("https://x/old.jpg", registrar.IMAGE)
    assert v.klass == registrar.MOVED
    assert v.final_url == "https://y/new.jpg"


@pytest.mark.parametrize("status", [404, 410])
def test_dead(status):
    t = ScriptedTransport({"https://x/img.jpg": [img(status)]})
    v = make_checker(t).check("https://x/img.jpg", registrar.IMAGE)
    assert v.klass == registrar.DEAD


def test_broken_tls_is_not_retried_into_something_else():
    t = ScriptedTransport(
        {"https://x/img.jpg": [requests.exceptions.SSLError("bad cert")]}
    )
    v = make_checker(t).check("https://x/img.jpg", registrar.IMAGE)
    assert v.klass == registrar.BROKEN_TLS


def test_timeout_after_retry():
    exc = requests.exceptions.ConnectTimeout("timed out")
    t = ScriptedTransport(
        {
            "https://x/img.jpg": [
                requests.exceptions.ConnectTimeout("timed out"),
                requests.exceptions.ReadTimeout("read timed out"),
            ]
        }
    )
    v = make_checker(t).check("https://x/img.jpg", registrar.IMAGE)
    assert v.klass == registrar.TIMEOUT
    assert len(t.calls) == 2  # exactly ONE retry


def test_connection_error_after_retry_is_timeout_class():
    t = ScriptedTransport(
        {
            "https://x/img.jpg": [
                requests.exceptions.ConnectionError("refused"),
                requests.exceptions.ConnectionError("refused"),
            ]
        }
    )
    v = make_checker(t).check("https://x/img.jpg", registrar.IMAGE)
    assert v.klass == registrar.TIMEOUT


def test_server_error_after_retry_5xx():
    t = ScriptedTransport({"https://x/api": [html(500), html(503)]})
    v = make_checker(t).check("https://x/api", registrar.RECORD)
    assert v.klass == registrar.SERVER_ERROR
    assert len(t.calls) == 2


def test_transient_5xx_recovers_on_retry():
    t = ScriptedTransport({"https://x/img.jpg": [img(503), img(200)]})
    v = make_checker(t).check("https://x/img.jpg", registrar.IMAGE)
    assert v.klass == registrar.OK
    assert len(t.calls) == 2


def test_persistent_429_is_unverifiable_not_dead():
    t = ScriptedTransport({"https://cdn/x.jpg": [img(429), img(429)]})
    v = make_checker(t).check("https://cdn/x.jpg", registrar.IMAGE)
    assert v.klass == registrar.UNVERIFIABLE


def test_non_error_statuses_are_never_retried():
    t = ScriptedTransport({"https://x/img.jpg": [img(404)]})
    make_checker(t).check("https://x/img.jpg", registrar.IMAGE)
    assert len(t.calls) == 1  # DEAD is definitive; no retry


# --------------------------------------------------------- HEAD -> GET fallback


def test_head_rejected_405_falls_back_to_get():
    t = ScriptedTransport(
        {"https://x/page": [html(405), html(200)]}
    )
    v = make_checker(t).check("https://x/page", registrar.RECORD)
    assert t.methods_for("https://x/page") == ["HEAD", "GET"]
    assert v.klass == registrar.OK


def test_head_rejected_501_falls_back_to_get():
    t = ScriptedTransport({"https://x/page": [html(501), html(200)]})
    v = make_checker(t).check("https://x/page", registrar.RECORD)
    assert t.methods_for("https://x/page") == ["HEAD", "GET"]
    assert v.klass == registrar.OK


def test_get_fallback_result_governs_classification():
    t = ScriptedTransport({"https://x/page": [html(405), html(404)]})
    v = make_checker(t).check("https://x/page", registrar.RECORD)
    assert v.klass == registrar.DEAD


def test_get_fallback_can_also_be_retried_when_transient():
    t = ScriptedTransport(
        {"https://x/page": [html(405), requests.exceptions.ConnectTimeout("t"), html(200)]}
    )
    v = make_checker(t).check("https://x/page", registrar.RECORD)
    assert v.klass == registrar.OK
    assert len(t.calls) == 3


# ------------------------------------------------------ host-behavior table


def test_cleveland_html_record_403_is_unverifiable():
    url = "https://www.clevelandart.org/art/1953.11"
    t = ScriptedTransport({url: [html(403)]})
    v = make_checker(t).check(url, registrar.RECORD)
    assert v.klass == registrar.UNVERIFIABLE


def test_unknown_host_non_html_403_is_server_error():
    url = "https://unknown-cdn.example/x.jpg"
    t = ScriptedTransport({url: [img(403)]})
    v = make_checker(t).check(url, registrar.IMAGE)
    assert v.klass == registrar.SERVER_ERROR


def test_incapsula_challenge_200_is_unverifiable_even_with_ok_status():
    url = "https://resources.metmuseum.org/pdf/brunner.pdf"
    t = ScriptedTransport(
        {url: [FakeResponse(200, {"Content-Type": "text/html"})]}
    )
    v = make_checker(t).check(url, registrar.RECORD)
    assert v.klass == registrar.UNVERIFIABLE


def test_host_table_records_behavior_in_detail():
    url = "https://www.metmuseum.org/art/collection/search/123"
    t = ScriptedTransport({url: [html(429)]})
    v = make_checker(t).check(url, registrar.RECORD)
    assert v.klass == registrar.UNVERIFIABLE
    assert "429" in v.detail or "bot" in v.detail.lower()


# --------------------------------------------------------------- collection


def write_repo(tmp_path):
    (tmp_path / "data/worlds").mkdir(parents=True, exist_ok=True)
    (tmp_path / "site/src/data").mkdir(parents=True, exist_ok=True)
    (tmp_path / "site/public").mkdir(parents=True, exist_ok=True)
    bavli = {
        "objects": [
            {
                "key": "met:1",
                "source": "met",
                "source_id": "1",
                "image_url": "https://img.example/one.jpg",
                "page_url": "https://museum.example/1",
            },
            {
                "key": "met:2",
                "source": "met",
                "source_id": "2",
                "image_url": None,
                "page_url": "https://museum.example/2",
            },
        ]
    }
    rambam = {
        "objects": [
            {
                "key": "cleveland:9",
                "source": "cleveland",
                "source_id": "9",
                "image_url": "https://img.example/nine.jpg",
                "page_url": "https://museum2.example/9",
            }
        ]
    }
    (tmp_path / "data/worlds/babylonian-talmud-inventory.json").write_text(
        json.dumps(bavli)
    )
    (tmp_path / "data/worlds/rambam-inventory.json").write_text(json.dumps(rambam))
    pairings = {
        "concepts": [
            {
                "slug": "menorah",
                "objects": [
                    {
                        "source_id": "7",
                        "image_url": "https://img.example/one.jpg",
                        "page_url": "https://museum.example/1",
                        "citation_url": "",
                    },
                    {
                        "source_id": "8",
                        "image_url": "https://img.example/eight.jpg",
                        "page_url": "https://museum.example/8",
                    },
                ],
            }
        ],
        "portions": [],
    }
    (tmp_path / "site/src/data/pairings.json").write_text(json.dumps(pairings))
    world_pairings = {
        "babylonian-talmud": {
            "pairings": [
                {
                    "id": "p1",
                    "object": {
                        "image_url": "https://img.example/bowl.jpg",
                        "page_url": "https://museum.example/3",
                    },
                    "citations": [{"url": "https://scholar.example/a"}],
                }
            ]
        }
    }
    (tmp_path / "site/src/data/world-pairings.json").write_text(
        json.dumps(world_pairings)
    )
    (tmp_path / "site/public/og.png").write_bytes(b"\x89PNG")
    (tmp_path / "site/public/favicon.svg").write_text("<svg/>")
    return tmp_path


def test_collect_distinguishes_image_from_record_kinds(tmp_path):
    root = write_repo(tmp_path)
    targets = registrar.collect_targets(root)
    by_url = {t.url: t for t in targets}
    assert by_url["https://img.example/one.jpg"].kind == registrar.IMAGE
    assert by_url["https://museum.example/1"].kind == registrar.RECORD
    assert by_url["https://scholar.example/a"].kind == registrar.RECORD
    # null image_url must not create a target
    assert "None" not in by_url


def test_collect_dedupes_and_merges_refs_across_sources(tmp_path):
    root = write_repo(tmp_path)
    targets = {t.url: t for t in registrar.collect_targets(root)}
    shared = targets["https://img.example/one.jpg"]
    refs = " ".join(shared.refs)
    assert "babylonian-talmud-inventory" in refs
    assert "pairings" in refs
    assert sum(len(t.refs) for t in targets.values()) >= 8


def test_collect_checks_local_assets(tmp_path):
    root = write_repo(tmp_path)
    assets = registrar.collect_assets(root)
    names = {a.name for a in assets}
    assert {"og.png", "favicon.svg"} <= names
    assert all(a.exists for a in assets)


def test_missing_asset_is_reported_and_fatal(tmp_path):
    root = write_repo(tmp_path)
    (root / "site/public/og.png").unlink()
    checker = registrar.LinkChecker(
        transport=ScriptedTransport({}), delay=0.0, sleep=lambda _: None
    )
    report, code = registrar.run_audit(root, checker=checker, output=None)
    missing = [f for f in report["failures"] if f["class"] == registrar.MISSING]
    assert missing, "a removed asset should surface as MISSING"
    assert code != 0


# ------------------------------------------------------------- report + exit


def seeded_audit(tmp_path):
    root = write_repo(tmp_path)
    script = {
        "https://img.example/one.jpg": [img(200)],
        "https://img.example/nine.jpg": [img(200)],
        "https://museum2.example/9": [html(200)],
        "https://museum.example/1": [html(200)],
        "https://museum.example/2": [img(404)],
        "https://img.example/eight.jpg": [
            requests.exceptions.ReadTimeout("t"),
            requests.exceptions.ReadTimeout("t"),
        ],
        "https://museum.example/8": [html(200)],
        "https://img.example/bowl.jpg": [img(200)],
        "https://museum.example/3": [html(200)],
        "https://scholar.example/a": [html(301, redirected=False)],
    }
    # museum.example/2 is the dead one (404 on an image-kind? it's RECORD kind)
    checker = registrar.LinkChecker(
        transport=ScriptedTransport(script), delay=0.0, sleep=lambda _: None
    )
    return root, checker


def test_report_shape(tmp_path):
    root, checker = seeded_audit(tmp_path)
    report, _ = registrar.run_audit(root, checker=checker, output=None)
    assert report["checked_at"]
    totals = report["totals"]
    assert "per_source_world" in totals and "all" in totals
    bavli = totals["per_source_world"]["babylonian-talmud-inventory"]
    assert set(bavli) <= {registrar.IMAGE, registrar.RECORD}
    failures = report["failures"]
    kinds = {(f["class"], f["url"]) for f in failures}
    assert (registrar.DEAD, "https://museum.example/2") in kinds
    dead_entry = next(
        f for f in failures if f["url"] == "https://museum.example/2"
    )
    assert dead_entry["refs"] and dead_entry["kind"] == registrar.RECORD


def test_exit_code_nonzero_only_for_dead_or_broken(tmp_path):
    root, checker = seeded_audit(tmp_path)
    _, code = registrar.run_audit(root, checker=checker, output=None)
    assert code != 0  # contains a DEAD url

    # now remove the dead URL from the repo so only soft failures remain
    inv = json.loads(
        (root / "data/worlds/babylonian-talmud-inventory.json").read_text()
    )
    inv["objects"][1]["page_url"] = "https://museum.example/soft"
    (root / "data/worlds/babylonian-talmud-inventory.json").write_text(
        json.dumps(inv)
    )
    script = dict(checker.transport.script)
    del script["https://museum.example/2"]
    script["https://museum.example/soft"] = [
        requests.exceptions.ReadTimeout("t"),
        requests.exceptions.ReadTimeout("t"),
    ]
    soft_checker = registrar.LinkChecker(
        transport=ScriptedTransport(script), delay=0.0, sleep=lambda _: None
    )
    report, code = registrar.run_audit(root, checker=soft_checker, output=None)
    classes = {f["class"] for f in report["failures"]}
    assert classes and classes <= {
        registrar.TIMEOUT,
        registrar.UNVERIFIABLE,
        registrar.SERVER_ERROR,
        registrar.MOVED,
    }
    assert code == 0


def test_audit_writes_report_file(tmp_path):
    root = write_repo(tmp_path)
    out = root / "data/link-health/report.json"
    checker = registrar.LinkChecker(
        transport=ScriptedTransport({}), delay=0.0, sleep=lambda _: None
    )
    registrar.run_audit(root, checker=checker, output=out)
    payload = json.loads(out.read_text())
    assert payload["checked_at"]
