"""Sefaria client. No API key required for any documented endpoint.

Text versions carry their own licenses (CC-BY-NC for the JPS English,
CC-BY-SA for the Masoretic Hebrew) which are NOT CC0 - the site must display
versionTitle and license for every passage it renders.
"""

import re
from dataclasses import dataclass
from pathlib import Path

from pipeline import http_cache

TEXTS_URL = "https://www.sefaria.org/api/v3/texts/{ref}"
TOPIC_URL = "https://www.sefaria.org/api/v2/topics/{slug}"
CALENDAR_URL = "https://www.sefaria.org/api/calendars"
RELATED_URL = "https://www.sefaria.org/api/related/{ref}"
SEARCH_URL = "https://www.sefaria.org/api/search-wrapper"


def _url_ref(ref: str) -> str:
    """Sefaria wants underscores, not dots, between words.

    "Mishnah Shabbat 2:1" -> "Mishnah.Shabbat.2:1" returns 404; the same ref
    with underscores returns 200. Dots separate depth levels, not words.
    """
    return (ref or "").strip().replace(" ", "_")


# Footnotes must be removed with their contents, not just unwrapped. Sefaria
# marks them up as <sup class="footnote-marker">*</sup><i class="footnote">…</i>,
# and merely stripping tags splices the editor's note into the middle of the
# verse: "מִקְשָׁ֞ה תֵּעָשֶׂ֤ה * (בספרי ספרד…".
_FOOTNOTE = re.compile(
    r"<sup[^>]*class=\"[^\"]*footnote-marker[^\"]*\"[^>]*>.*?</sup>"
    r"|<i[^>]*class=\"[^\"]*footnote[^\"]*\"[^>]*>.*?</i>",
    re.DOTALL,
)
_TAG = re.compile(r"<[^>]+>")
_WHITESPACE = re.compile(r"\s+")


@dataclass(frozen=True)
class Passage:
    ref: str
    he_ref: str
    hebrew: str
    english: str
    hebrew_version: str
    english_version: str
    hebrew_license: str
    english_license: str


@dataclass(frozen=True)
class SearchHit:
    ref: str
    language: str
    snippet: str
    matched_forms: tuple[str, ...]
    score: float


def strip_html(value: str) -> str:
    """Remove Sefaria's footnotes and markup, and collapse whitespace.

    Footnotes go first, contents and all, so an editor's note never ends up
    reading as part of the verse.
    """
    without_notes = _FOOTNOTE.sub("", value or "")
    return _WHITESPACE.sub(" ", _TAG.sub(" ", without_notes)).strip()


def _flatten(text) -> str:
    if isinstance(text, list):
        return " ".join(_flatten(part) for part in text)
    return str(text or "")


def fetch_passage(
    ref: str,
    cache_dir: Path,
    fetch=http_cache.get_json,
) -> Passage:
    payload = fetch(
        TEXTS_URL.format(ref=_url_ref(ref)),
        {"version": ["english", "hebrew"]},
        cache_dir,
    )
    by_language = {}
    for version in payload.get("versions", []):
        by_language.setdefault(version.get("actualLanguage"), version)

    hebrew = by_language.get("he", {})
    english = by_language.get("en", {})

    return Passage(
        ref=payload.get("ref", ref),
        he_ref=payload.get("heRef", ""),
        hebrew=strip_html(_flatten(hebrew.get("text"))),
        english=strip_html(_flatten(english.get("text"))),
        hebrew_version=hebrew.get("versionTitle", ""),
        english_version=english.get("versionTitle", ""),
        hebrew_license=hebrew.get("license", ""),
        english_license=english.get("license", ""),
    )


def fetch_topic_labels(
    slug: str,
    cache_dir: Path,
    fetch=http_cache.get_json,
) -> dict[str, list[str]]:
    """Every title variant Sefaria knows for a topic, split by language.

    This is the seed for a concept's query set - Sefaria supplies variants
    (Chanukkiah / Menora / Candelabras) that no single label would reach.
    """
    payload = fetch(TOPIC_URL.format(slug=slug), {}, cache_dir)
    labels: dict[str, list[str]] = {"en": [], "he": []}
    for title in payload.get("titles", []):
        language = title.get("lang")
        text = (title.get("text") or "").lstrip("#").strip()
        if language in labels and text and text not in labels[language]:
            labels[language].append(text)
    return labels


def fetch_related_topics(
    ref: str,
    cache_dir: Path,
    fetch=http_cache.get_json,
) -> list[str]:
    """Topic slugs Sefaria links to a passage.

    Note the limits: these are thematic and halakhic tags. Bava Kamma 117a
    returns 'laws-of-theft' and 'nations-of-the-world', not 'Rav Kahana' or
    'Babylonia'. Useful, but never sufficient on its own.
    """
    payload = fetch(RELATED_URL.format(ref=_url_ref(ref)), {}, cache_dir)
    topics: list[str] = []
    for entry in payload.get("topics", []):
        slug = entry.get("topic") if isinstance(entry, dict) else entry
        if slug and slug not in topics:
            topics.append(slug)
    return topics


def current_parashah(
    cache_dir: Path,
    fetch=http_cache.get_json,
) -> tuple[str, str]:
    """(name, ref) for this week's Torah portion."""
    payload = fetch(CALENDAR_URL, {}, cache_dir)
    for item in payload.get("calendar_items", []):
        if item.get("title", {}).get("en") == "Parashat Hashavua":
            return item.get("displayValue", {}).get("en", ""), item.get("ref", "")
    return "", ""


_MATCHED_FORM = re.compile(r"<b>(.*?)</b>", re.DOTALL)
_HIT_LANGUAGE = re.compile(r"\[([a-z]{2})\]\)\s*$")


def _hit_ref(hit: dict) -> str:
    source = hit.get("_source") or {}
    if source.get("ref"):
        return str(source["ref"])
    return str(hit.get("_id", "")).rsplit(" (", 1)[0].strip()


def search_corpus(
    term: str,
    corpus_filters: tuple[str, ...] | list[str],
    cache_dir: Path,
    *,
    limit: int = 6,
    field: str = "exact",
    fetch=http_cache.post_json,
) -> tuple[list[SearchHit], int]:
    """Search original-language text segments inside one Sefaria corpus.

    Sefaria indexes multiple versions of the same segment. Results are
    deduplicated by ref and restricted to Hebrew/Aramaic records so English
    translations cannot manufacture a lexical connection.
    """
    cleaned = term.strip()
    filters = tuple(item.strip() for item in corpus_filters if item.strip())
    if not cleaned or not filters or limit <= 0:
        return [], 0
    if field not in {"exact", "naive_lemmatizer"}:
        raise ValueError(f"unsupported Sefaria search field: {field}")

    body = {
        "query": cleaned,
        "type": "text",
        "field": field,
        "filters": list(filters),
        "filter_fields": ["path"] * len(filters),
        "size": max(limit * 6, 20),
        "start": 0,
        "aggs": ["path"],
    }
    payload = fetch(SEARCH_URL, body, cache_dir)
    hits_block = payload.get("hits") or {}
    total_value = hits_block.get("total", 0)
    if isinstance(total_value, dict):
        total = int(total_value.get("value", 0))
    else:
        total = int(total_value or 0)

    deduped: dict[str, SearchHit] = {}
    for hit in hits_block.get("hits", []):
        hit_id = str(hit.get("_id", ""))
        language_match = _HIT_LANGUAGE.search(hit_id)
        language = language_match.group(1) if language_match else str(
            (hit.get("_source") or {}).get("lang", "")
        )
        if language != "he":
            continue
        ref = _hit_ref(hit)
        if not ref or ref in deduped:
            continue
        snippets = (hit.get("highlight") or {}).get(field, [])
        raw_snippet = " … ".join(str(part) for part in snippets)
        matched = tuple(dict.fromkeys(
            strip_html(form) for form in _MATCHED_FORM.findall(raw_snippet)
            if strip_html(form)
        ))
        deduped[ref] = SearchHit(
            ref=ref,
            language=language,
            snippet=strip_html(raw_snippet),
            matched_forms=matched,
            score=float(hit.get("_score") or 0),
        )
        if len(deduped) >= limit:
            break
    return list(deduped.values()), total
