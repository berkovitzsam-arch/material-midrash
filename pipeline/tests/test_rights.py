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
]

CLOSED_VALUES = [
    "",
    "   ",
    "https://creativecommons.org/licenses/by/4.0/",
    "https://creativecommons.org/licenses/by-nc/4.0/",
    "https://creativecommons.org/licenses/by-sa/4.0/",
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


def test_normalize_returns_empty_for_unrecognized():
    assert rights.normalize("https://creativecommons.org/licenses/by/4.0/") == ""
