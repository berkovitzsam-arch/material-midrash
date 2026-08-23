import pytest
from pipeline import rights

OPEN_VALUES = [
    "https://creativecommons.org/publicdomain/zero/1.0/",
    "http://creativecommons.org/publicdomain/zero/1.0/",
    "http://creativecommons.org/publicdomain/mark/1.0/",
    "https://creativecommons.org/publicdomain/mark/1.0",
    "CC0",
    "cc0",
    "  CC0  ",
    "Public Domain",
    "https://creativecommons.org/licenses/by/4.0/",
    "https://creativecommons.org/licenses/by-nc/4.0/",
    "CC BY-NC-SA 4.0",
]

CLOSED_VALUES = [
    "",
    "   ",
    "http://rightsstatements.org/vocab/InC/1.0/",
    "Copyrighted",
    "Unknown",
    "CC0-adjacent nonsense",
]


@pytest.mark.parametrize("value", OPEN_VALUES)
def test_open_values_pass(value):
    assert rights.is_open(value) is True


@pytest.mark.parametrize("value", CLOSED_VALUES)
def test_everything_else_is_denied(value):
    assert rights.is_open(value) is False


def test_none_is_denied():
    assert rights.is_open(None) is False


def test_normalize_returns_canonical_uri():
    assert rights.normalize("CC0") == "https://creativecommons.org/publicdomain/zero/1.0/"
    assert rights.normalize("http://creativecommons.org/publicdomain/mark/1.0/") == \
        "https://creativecommons.org/publicdomain/mark/1.0/"
    assert rights.normalize("CC BY-NC-SA 4.0") == rights.CC_BY_NC_SA


def test_normalize_returns_empty_for_unrecognized():
    assert rights.normalize("Copyrighted") == ""


def test_noncommercial_license_is_mode_gated():
    assert rights.tier(rights.CC_BY_NC_SA) == rights.NONCOMMERCIAL
    assert rights.is_publishable(rights.CC_BY_NC_SA, "noncommercial") is True
    assert rights.is_publishable(rights.CC_BY_NC_SA, "commercial") is False
    assert rights.is_publishable(rights.CC_BY_NC_SA, "public-domain-only") is False


def test_attribution_license_requires_credit_and_record_link():
    assert rights.publication_errors(
        rights.CC_BY_NC_SA,
        publication_mode="noncommercial",
    ) == (
        "an attribution license requires credit_line",
        "an attribution license requires the museum record URL",
    )
    assert rights.publication_errors(
        rights.CC_BY_NC_SA,
        publication_mode="noncommercial",
        credit_line="© The Trustees of the British Museum",
        page_url="https://www.britishmuseum.org/collection/object/1",
    ) == ()


def test_unknown_publication_mode_is_rejected():
    with pytest.raises(ValueError):
        rights.is_publishable(rights.CC0, "anything-goes")
