import hashlib
import json
import time
from pathlib import Path

import requests

_DEFAULT_SESSION: requests.Session | None = None
_POLITE_DELAY_SECONDS = 0.2


def _session() -> requests.Session:
    global _DEFAULT_SESSION
    if _DEFAULT_SESSION is None:
        _DEFAULT_SESSION = requests.Session()
        _DEFAULT_SESSION.headers["User-Agent"] = (
            "SefariaMuseums/0.1 (personal research project)"
        )
    return _DEFAULT_SESSION


def _cache_path(url: str, params: dict, cache_dir: Path) -> Path:
    payload = json.dumps({"url": url, "params": params}, sort_keys=True)
    digest = hashlib.sha256(payload.encode()).hexdigest()[:24]
    return cache_dir / f"{digest}.json"


def get_json(url: str, params: dict, cache_dir: Path, session=None) -> dict:
    """Fetch JSON, caching the response on disk forever.

    The cache never expires; delete data/cache/ to force a refresh.
    """
    cache_dir = Path(cache_dir)
    cache_dir.mkdir(parents=True, exist_ok=True)
    path = _cache_path(url, params, cache_dir)

    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))

    response = (session or _session()).get(url, params=params, timeout=30)
    response.raise_for_status()
    payload = response.json()
    path.write_text(json.dumps(payload), encoding="utf-8")
    if session is None:
        time.sleep(_POLITE_DELAY_SECONDS)
    return payload


def post_json(url: str, body: dict, cache_dir: Path, session=None) -> dict:
    """POST a JSON request and cache its JSON response by complete body."""
    cache_dir = Path(cache_dir)
    cache_dir.mkdir(parents=True, exist_ok=True)
    path = _cache_path(url, {"__post_json__": body}, cache_dir)

    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))

    response = (session or _session()).post(url, json=body, timeout=30)
    response.raise_for_status()
    payload = response.json()
    path.write_text(json.dumps(payload), encoding="utf-8")
    if session is None:
        time.sleep(_POLITE_DELAY_SECONDS)
    return payload
