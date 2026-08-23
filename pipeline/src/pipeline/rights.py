"""Rights policy for images published by Material Midrash.

The project has three deliberately separate decisions:

* public-domain material can be used in every build;
* attribution licenses can be used in commercial or noncommercial builds;
* noncommercial licenses can be used only when the build declares itself
  noncommercial.

Unknown or missing statements remain research-only.  Recognising a license is
not the same thing as satisfying it: attributed licenses also require a credit
line and a source record URL.
"""

CC0 = "https://creativecommons.org/publicdomain/zero/1.0/"
PD_MARK = "https://creativecommons.org/publicdomain/mark/1.0/"
CC_BY = "https://creativecommons.org/licenses/by/4.0/"
CC_BY_SA = "https://creativecommons.org/licenses/by-sa/4.0/"
CC_BY_NC = "https://creativecommons.org/licenses/by-nc/4.0/"
CC_BY_NC_SA = "https://creativecommons.org/licenses/by-nc-sa/4.0/"

PUBLIC_DOMAIN = "public-domain"
ATTRIBUTION = "attribution"
NONCOMMERCIAL = "noncommercial"
RESEARCH_ONLY = "research-only"

PUBLICATION_MODES = frozenset({"public-domain-only", "commercial", "noncommercial"})

_ALIASES = {
    "cc0": CC0,
    "creativecommons.org/publicdomain/zero/1.0": CC0,
    "public domain": PD_MARK,
    "public domain mark": PD_MARK,
    "creativecommons.org/publicdomain/mark/1.0": PD_MARK,
    "cc by 4.0": CC_BY,
    "creativecommons.org/licenses/by/4.0": CC_BY,
    "cc by-sa 4.0": CC_BY_SA,
    "creativecommons.org/licenses/by-sa/4.0": CC_BY_SA,
    "cc by-nc 4.0": CC_BY_NC,
    "creativecommons.org/licenses/by-nc/4.0": CC_BY_NC,
    "cc by-nc-sa 4.0": CC_BY_NC_SA,
    "creativecommons.org/licenses/by-nc-sa/4.0": CC_BY_NC_SA,
}

_TIERS = {
    CC0: PUBLIC_DOMAIN,
    PD_MARK: PUBLIC_DOMAIN,
    CC_BY: ATTRIBUTION,
    CC_BY_SA: ATTRIBUTION,
    CC_BY_NC: NONCOMMERCIAL,
    CC_BY_NC_SA: NONCOMMERCIAL,
}

_NAMES = {
    CC0: "CC0 1.0",
    PD_MARK: "Public Domain Mark 1.0",
    CC_BY: "CC BY 4.0",
    CC_BY_SA: "CC BY-SA 4.0",
    CC_BY_NC: "CC BY-NC 4.0",
    CC_BY_NC_SA: "CC BY-NC-SA 4.0",
}


def normalize(value: str | None) -> str:
    """Return a canonical supported-rights URI, or ``''`` when unknown."""
    if not value:
        return ""
    cleaned = value.strip().lower().rstrip("/")
    for prefix in ("https://", "http://"):
        if cleaned.startswith(prefix):
            cleaned = cleaned[len(prefix):]
            break
    return _ALIASES.get(cleaned, "")


def tier(value: str | None) -> str:
    return _TIERS.get(normalize(value), RESEARCH_ONLY)


def license_name(value: str | None) -> str:
    return _NAMES.get(normalize(value), "Rights not cleared for publication")


def license_url(value: str | None) -> str:
    return normalize(value)


def requires_attribution(value: str | None) -> bool:
    return tier(value) in {ATTRIBUTION, NONCOMMERCIAL}


def is_publishable(value: str | None, publication_mode: str = "noncommercial") -> bool:
    """Whether ``value`` permits publication in the declared project mode."""
    if publication_mode not in PUBLICATION_MODES:
        raise ValueError(
            f"unknown publication mode {publication_mode!r}; expected one of "
            f"{', '.join(sorted(PUBLICATION_MODES))}"
        )
    rights_tier = tier(value)
    if rights_tier == PUBLIC_DOMAIN:
        return True
    if rights_tier == ATTRIBUTION:
        return publication_mode in {"commercial", "noncommercial"}
    if rights_tier == NONCOMMERCIAL:
        return publication_mode == "noncommercial"
    return False


def is_open(value: str | None) -> bool:
    """Backward-compatible shorthand for this project's noncommercial build."""
    return is_publishable(value, "noncommercial")


def publication_errors(
    value: str | None,
    *,
    publication_mode: str,
    credit_line: str = "",
    page_url: str = "",
) -> tuple[str, ...]:
    """Return actionable reasons an image cannot enter a published build."""
    problems: list[str] = []
    if not is_publishable(value, publication_mode):
        problems.append(
            f"{license_name(value)} is not permitted in a {publication_mode} build"
        )
    if requires_attribution(value):
        if not credit_line.strip():
            problems.append("an attribution license requires credit_line")
        if not page_url.strip():
            problems.append("an attribution license requires the museum record URL")
    return tuple(problems)
