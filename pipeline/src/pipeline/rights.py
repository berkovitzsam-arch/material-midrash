"""Image rights gate. Default-deny: only CC0 and Public Domain Mark pass.

Anything unrecognized is rejected rather than flagged, because this project
republishes images on a public site.
"""

CC0 = "https://creativecommons.org/publicdomain/zero/1.0/"
PD_MARK = "https://creativecommons.org/publicdomain/mark/1.0/"

_ALIASES = {
    "cc0": CC0,
    "creativecommons.org/publicdomain/zero/1.0": CC0,
    "public domain": PD_MARK,
    "public domain mark": PD_MARK,
    "creativecommons.org/publicdomain/mark/1.0": PD_MARK,
}


def normalize(value: str | None) -> str:
    """Canonical URI for an open license, or '' if not recognized as open."""
    if not value:
        return ""
    cleaned = value.strip().lower().rstrip("/")
    for prefix in ("https://", "http://"):
        if cleaned.startswith(prefix):
            cleaned = cleaned[len(prefix):]
            break
    return _ALIASES.get(cleaned, "")


def is_open(value: str | None) -> bool:
    return normalize(value) != ""
