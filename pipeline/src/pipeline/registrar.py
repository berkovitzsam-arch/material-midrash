"""Registrar: verify every external URL the project publishes or depends on.

Motivated by two real incidents: the Met replacing a primary image file so an
inventory URL 404s silently, and the Met API degrading wholesale. This module
collects image and record URLs from both world inventories, the site pairing
data, checks local social/favicon assets, and probes each URL politely.

Classification vocabulary:
    OK            2xx, no redirect
    MOVED         3xx chain followed; final destination reported
    DEAD          404/410 -- the resource is gone (fatal)
    BROKEN-TLS    certificate/handshake failure (fatal)
    MISSING       local asset absent (fatal)
    TIMEOUT       network-level unreachable after one retry
    SERVER-ERROR  persistent 5xx / unexpected non-HTML access denial
    UNVERIFIABLE  bot walls, throttling, challenge pages -- not proof of death

Exit code is nonzero only for DEAD / BROKEN-TLS / MISSING.
"""

from __future__ import annotations

import json
import time
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

import requests

OK = "OK"
MOVED = "MOVED"
DEAD = "DEAD"
BROKEN_TLS = "BROKEN-TLS"
MISSING = "MISSING"
TIMEOUT = "TIMEOUT"
SERVER_ERROR = "SERVER-ERROR"
UNVERIFIABLE = "UNVERIFIABLE"

IMAGE = "IMAGE"
RECORD = "RECORD"

FATAL_CLASSES = {DEAD, BROKEN_TLS, MISSING}

DEFAULT_DELAY_S = 0.25
DEFAULT_TIMEOUT_S = 15.0
USER_AGENT = (
    "SefariaMuseums-LinkRegistrar/1.0 "
    "(link-health audit; contact via repository issue tracker)"
)

# Museums' HTML record pages sit behind bot walls that answer plain clients
# with 403/429; their open-access APIs and CDNs do not. A wall is NOT evidence
# that a record died, so such answers are UNVERIFIABLE, never DEAD.
# Verified against this project's hosts 2026-07/08 (see AI Handoff gotchas).
HOST_BEHAVIOR = {
    "www.metmuseum.org": "bot-block: museum web pages answer 429 to plain clients",
    "metmuseum.org": "bot-block: museum web pages answer 429 to plain clients",
    "www.clevelandart.org": "bot-block: HTML record pages answer 403 to plain clients",
    "clevelandart.org": "bot-block: HTML record pages answer 403 to plain clients",
    "www.artic.edu": "bot-block: HTML pages answer 403 to curl-like agents",
    "artic.edu": "bot-block: HTML pages answer 403 to curl-like agents",
    # Incapsula serves an HTTP-200 HTML challenge instead of the file,
    # so even a 200 from this host proves nothing without checking bytes.
    "resources.metmuseum.org": "challenge: Incapsula serves HTTP-200 HTML challenge pages",
}

INVENTORY_SOURCES = [
    ("babylonian-talmud-inventory", "data/worlds/babylonian-talmud-inventory.json"),
    ("rambam-inventory", "data/worlds/rambam-inventory.json"),
]
SITE_PAIRINGS = "site/src/data/pairings.json"
WORLD_PAIRINGS = "site/src/data/world-pairings.json"

LOCAL_ASSETS = [
    ("og.png", "site/public/og.png"),
    ("favicon.svg", "site/public/favicon.svg"),
]

URL_KEYS_IMAGE = {"image_url"}
URL_KEYS_RECORD = {"page_url", "rights", "rights_url", "citation_url", "url"}


@dataclass
class LinkTarget:
    url: str
    kind: str
    refs: list = field(default_factory=list)


@dataclass
class AssetCheck:
    name: str
    path: str
    exists: bool


@dataclass
class Verdict:
    klass: str
    detail: str
    final_url: str


def _walk_urls(node, path=()):
    """Yield (key_path, url) for every external http(s) string in JSON data."""
    if isinstance(node, dict):
        for key, value in node.items():
            yield from _walk_urls(value, path + (key,))
    elif isinstance(node, list):
        for item in node:
            yield from _walk_urls(item, path)
    elif isinstance(node, str) and node.startswith(("http://", "https://")):
        yield path, node


def _kind_for_key(path):
    key = path[-1] if path else ""
    if key in URL_KEYS_IMAGE:
        return IMAGE
    if key in URL_KEYS_RECORD:
        return RECORD
    return None


def collect_targets(repo_root: Path) -> list:
    repo_root = Path(repo_root)
    targets: dict = {}

    def add(url, kind, ref, source):
        target = targets.setdefault(url, LinkTarget(url=url, kind=kind))
        target.refs.append(f"{source}:{ref}")
        if kind == IMAGE:
            target.kind = IMAGE  # an IMAGE classification wins ties

    def add_json(rel_path, source, ref_of):
        path = repo_root / rel_path
        if not path.exists():
            return
        payload = json.loads(path.read_text(encoding="utf-8"))
        for path_keys, url in _walk_urls(payload):
            kind = _kind_for_key(path_keys)
            if kind is None:
                continue
            add(url, kind, ref_of(path_keys, payload), source)

    for source, rel in INVENTORY_SOURCES:
        path = repo_root / rel
        if not path.exists():
            continue
        payload = json.loads(path.read_text(encoding="utf-8"))
        for i, obj in enumerate(payload.get("objects", [])):
            key = obj.get("key") or f"{obj.get('source')}:{obj.get('source_id')}"
            for field_name, kind in (("image_url", IMAGE), ("page_url", RECORD)):
                url = obj.get(field_name)
                if isinstance(url, str) and url.startswith(("http://", "https://")):
                    add(url, kind, key, source)

    def generic_ref(path_keys, _payload):
        return "/".join(str(k) for k in path_keys[-3:])

    add_json(SITE_PAIRINGS, "pairings", generic_ref)
    add_json(WORLD_PAIRINGS, "world-pairings", generic_ref)

    return [targets[url] for url in sorted(targets)]


def collect_assets(repo_root: Path) -> list:
    repo_root = Path(repo_root)
    assets = []
    for name, rel in LOCAL_ASSETS:
        path = repo_root / rel
        assets.append(AssetCheck(name=name, path=rel, exists=path.is_file()))
    return assets


class LinkChecker:
    """Polite sequential checker with injectable transport for offline tests."""

    def __init__(self, transport=None, delay=DEFAULT_DELAY_S,
                 timeout=DEFAULT_TIMEOUT_S, sleep=time.sleep):
        self._session = None
        self.transport = transport or self._requests_transport
        self.delay = delay
        self.timeout = timeout
        self.sleep = sleep

    def _requests_transport(self, method, url, timeout):
        if self._session is None:
            self._session = requests.Session()
            self._session.headers["User-Agent"] = USER_AGENT
        resp = self._session.request(
            method, url, timeout=timeout, allow_redirects=True, stream=True
        )
        probe = FakeProbe(
            status=resp.status_code,
            headers=dict(resp.headers),
            final_url=resp.url,
            redirected=bool(resp.history),
        )
        if method == "GET":
            resp.close()  # headers only; never pull big bodies
        return probe

    def check(self, url, kind) -> Verdict:
        attempts = 2  # initial try + exactly ONE retry on transient errors
        last_exc = None
        probe = None
        for attempt in range(attempts):
            if attempt:
                self.sleep(self.delay)
            try:
                probe = self.transport("HEAD", url, self.timeout)
            except requests.exceptions.SSLError as exc:
                return Verdict(BROKEN_TLS, f"TLS failure: {exc}", url)
            except (requests.exceptions.Timeout,
                    requests.exceptions.ConnectionError) as exc:
                last_exc = exc
                continue
            last_exc = None
            if probe.status in (405, 501):  # HEAD rejected -> GET fallback
                try:
                    probe = self.transport("GET", url, self.timeout)
                except requests.exceptions.SSLError as exc:
                    return Verdict(BROKEN_TLS, f"TLS failure: {exc}", url)
                except (requests.exceptions.Timeout,
                        requests.exceptions.ConnectionError) as exc:
                    last_exc = exc
                    continue
            if not (probe.status >= 500 or probe.status == 429):
                break  # definitive answer; no retry
        else:
            pass
        if last_exc is not None:
            return Verdict(TIMEOUT, f"unreachable after retry ({type(last_exc).__name__})", url)
        if probe is None:
            return Verdict(TIMEOUT, "no response", url)
        return self._classify(url, kind, probe)

    def _classify(self, url, kind, probe) -> Verdict:
        host = (urlparse(url).hostname or "").lower()
        behavior = HOST_BEHAVIOR.get(host, "")
        ctype = (probe.headers.get("Content-Type") or "").lower()
        status = probe.status
        if 200 <= status < 300:
            if "text/html" in ctype and "challenge" in behavior:
                return Verdict(
                    UNVERIFIABLE, f"HTTP {status} but {behavior}", url)
            if probe.redirected:
                return Verdict(
                    MOVED, f"redirected; final HTTP {status} at {probe.final_url}",
                    probe.final_url or url)
            return Verdict(OK, f"HTTP {status}", probe.final_url or url)
        if status in (404, 410):
            return Verdict(DEAD, f"HTTP {status}", url)
        if status in (401, 403):
            if "text/html" in ctype or "bot-block" in behavior:
                why = behavior or "HTML error page (bot wall)"
                return Verdict(UNVERIFIABLE, f"HTTP {status}: {why}", url)
            return Verdict(SERVER_ERROR, f"HTTP {status} ({ctype or 'unknown type'})", url)
        if status == 429:
            note = f"; {behavior}" if behavior else ""
            return Verdict(UNVERIFIABLE, f"HTTP 429 throttled{note}", url)
        if 500 <= status < 600:
            return Verdict(SERVER_ERROR, f"HTTP {status}", url)
        if 300 <= status < 400:
            return Verdict(MOVED, f"HTTP {status}; redirect chain did not settle", url)
        return Verdict(SERVER_ERROR, f"unexpected HTTP {status}", url)


class FakeProbe:
    def __init__(self, status, headers, final_url, redirected):
        self.status = status
        self.headers = headers
        self.final_url = final_url
        self.redirected = redirected


def run_audit(repo_root, checker=None, output="data/link-health/report.json",
              delay=DEFAULT_DELAY_S, timeout=DEFAULT_TIMEOUT_S):
    """Audit everything; write report.json; return (report, exit_code)."""
    repo_root = Path(repo_root)
    checker = checker or LinkChecker(delay=delay, timeout=timeout)
    targets = collect_targets(repo_root)
    assets = collect_assets(repo_root)

    per_source: dict = {}
    all_totals: dict = {IMAGE: Counter(), RECORD: Counter()}
    failures = []

    for target in targets:
        verdict = checker.check(target.url, target.kind)
        sources = sorted({ref.split(":", 1)[0] for ref in target.refs})
        for source in sources:
            bucket = per_source.setdefault(source, {IMAGE: Counter(), RECORD: Counter()})
            bucket[target.kind][verdict.klass] += 1
        all_totals[target.kind][verdict.klass] += 1
        if verdict.klass not in (OK,):
            if verdict.klass != MOVED:
                failures.append({
                    "url": target.url,
                    "kind": target.kind,
                    "class": verdict.klass,
                    "refs": target.refs,
                    "detail": verdict.detail,
                })

    asset_failures = []
    asset_report = []
    for asset in assets:
        entry = {"name": asset.name, "path": asset.path,
                 "status": OK if asset.exists else MISSING}
        asset_report.append(entry)
        if not asset.exists:
            asset_failures.append({
                "url": f"local:{asset.path}",
                "kind": "ASSET",
                "class": MISSING,
                "refs": [asset.name],
                "detail": "published local asset is missing",
            })
    failures.extend(asset_failures)

    fatal = any(f["class"] in FATAL_CLASSES for f in failures)
    report = {
        "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "totals": {
            "per_source_world": {
                source: {kind: dict(counter) for kind, counter in buckets.items()}
                for source, buckets in per_source.items()
            },
            "all": {kind: dict(counter) for kind, counter in all_totals.items()},
        },
        "assets": asset_report,
        "failures": failures,
        "notes": [
            "UNVERIFIABLE means a host's bot wall or throttle prevented the "
            "check; it is NOT evidence that a resource is gone.",
            "TIMEOUT/SERVER-ERROR are transient-class; re-run before acting.",
            "resources.metmuseum.org may serve HTTP-200 Incapsula challenge "
            "pages; its results cannot be trusted without byte inspection.",
        ],
    }

    if output is not None:
        out_path = Path(output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(
            json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
        )

    print_summary(report)
    exit_code = 1 if fatal else 0
    return report, exit_code


def print_summary(report):
    totals = report["totals"]
    grand = sum(sum(c.values()) for c in totals["all"].values())
    print(f"link health @ {report['checked_at']}: {grand} URLs checked")
    for source, buckets in totals["per_source_world"].items():
        for kind, counts in buckets.items():
            bits = ", ".join(f"{k}={v}" for k, v in sorted(counts.items()))
            print(f"  {source} [{kind}]: {bits or 'nothing'}")
    for asset in report["assets"]:
        flag = "" if asset["status"] == OK else "  <-- MISSING"
        print(f"  asset {asset['name']} ({asset['path']}): {asset['status']}{flag}")
    if report["failures"]:
        print(f"\nFAILURES ({len(report['failures'])}):")
        for f in report["failures"]:
            refs = ", ".join(f["refs"])
            print(f"  [{f['class']}] {f['kind']} {f['url']}  <- {refs}")
            print(f"      {f['detail']}")
    else:
        print("\nNo failures.")
