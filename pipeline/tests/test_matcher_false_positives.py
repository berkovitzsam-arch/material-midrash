"""The two matcher false positives recorded in the handoff 2026-08-23.

Found by the sub-family payoff analysis: the architecture family's generic
museum term 'wall' (כותל) matched "Wall decoration..." titles - a wall
decoration is decoration APPLIED to a wall, not a wall - and the markets-money
family's generic term 'weight' (משקל) matched "Loom weight", pulling textile-
work equipment into commerce. Both fixes are config-level exclude_terms, the
lever built for exactly this trap; these tests pin the real config, so the
exclusions cannot silently disappear on a future config edit.
"""

from pathlib import Path

from pipeline import world_discovery, worlds
from pipeline.models import MuseumObject

REPO = Path(__file__).resolve().parents[2]
CONFIG = REPO / "data" / "worlds" / "babylonian-talmud.json"


def bavli():
    return worlds.load(CONFIG)


def family(slug):
    return next(f for f in bavli().families if f.slug == slug)


def obj(**overrides):
    defaults = dict(
        source="met", source_id="1", title="Weight",
        date_display="ca. 3rd–7th century CE", culture="Sasanian",
        classification="Stone-Implements", medium="Stone",
        rights="https://creativecommons.org/publicdomain/zero/1.0/",
        image_url="https://example.test/o.jpg",
        page_url="https://example.test/o", start_year=200, end_year=699,
    )
    defaults.update(overrides)
    return MuseumObject(**defaults)


def test_a_wall_decoration_is_not_a_wall():
    """The named defect: 'wall' matched "Wall decoration with geometric design".

    A wall painting is the same class of thing - decoration applied to a wall,
    catalogued by the inventory as stucco relief or wall-painting sub-families,
    never as a wall itself.
    """
    architecture = family("architecture-building")
    for title in (
        "Wall decoration with geometric design",
        "Fragment of a wall decoration with wine jar",
        "Fragment of wall painting: male head",
    ):
        assert world_discovery.score_catalog_object(
            bavli(), architecture, obj(title=title)
        ) is None, title


def test_a_genuine_wall_still_reaches_the_kotel_lexeme():
    """The exclusion must kill only the decoration titles.

    The two plain 'Weight' records and any genuine wall must keep matching -
    an exclusion that swallows its own family is the generic-term trap again,
    pointed the other way.
    """
    scored = world_discovery.score_catalog_object(
        bavli(), family("architecture-building"), obj(title="Mudbrick wall")
    )
    assert scored is not None
    assert "wall" in scored.matched_terms


def test_a_loom_weight_is_not_a_money_weight():
    """The named defect: 'weight' pulled loom weights into markets-money."""
    assert world_discovery.score_catalog_object(
        bavli(), family("markets-money"), obj(title="Loom weight")
    ) is None


def test_a_commercial_weight_still_matches_the_money_family():
    """Met 36.30.2 and 36.30.3 are stone weights from Qasr-i Abu Nasr.

    They are exactly what משקל's museum term 'weight' exists for.
    """
    scored = world_discovery.score_catalog_object(
        bavli(), family("markets-money"), obj(title="Weight")
    )
    assert scored is not None
    assert "weight" in scored.matched_terms


def test_a_loom_weight_still_belongs_to_tools_and_work():
    """Loom weights belong to textile work, never to markets.

    כיתנא (flax) carries the specific museum term 'loom weight', so killing
    the generic match must not strand the object.
    """
    scored = world_discovery.score_catalog_object(
        bavli(), family("tools-crafts"), obj(title="Loom weight")
    )
    assert scored is not None
    assert "loom weight" in scored.matched_terms
