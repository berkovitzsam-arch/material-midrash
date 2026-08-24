import re
from pathlib import Path

from pipeline import db, sefaria, world_discovery, worlds
from pipeline.models import MuseumObject


def world():
    lexeme = worlds.Lexeme("שרגא", "lamp", ("lamp", "lantern"))
    family = worlds.ObjectFamily("lamps", "Lamps", (lexeme,))
    return worlds.HistoricalWorld(
        "bavli", "Physical World", "Babylonian Talmud", 224, 651,
        ("Sasanian",), ("Talmud/Bavli/Seder Moed",), (family,),
    )


def obj(**overrides):
    defaults = dict(
        source="cleveland", source_id="1", title="Bronze lamp",
        date_display="400–500 CE", culture="Iran, Sasanian Empire",
        classification="Metalwork", medium="bronze",
        rights="https://creativecommons.org/publicdomain/zero/1.0/",
        image_url="https://example.test/lamp.jpg",
        page_url="https://example.test/lamp", start_year=400, end_year=500,
    )
    defaults.update(overrides)
    return MuseumObject(**defaults)


def test_museum_terms_match_whole_words_not_substrings():
    """'bit' must not match inside 'inhabited'.

    Found in a live run: an "Oval bowl with grapevine scrolls inhabited by
    birds" was harvested into the equestrian family because the museum term
    'bit' appears inside 'inhabited'. Short object words are common - bit,
    pin, pan, awl, urn - so naive substring matching quietly corrupts a queue.
    """
    assert not world_discovery._contains("Oval bowl with scrolls inhabited by birds", "bit")
    assert not world_discovery._contains("Rabbit-shaped vessel", "bit")
    assert world_discovery._contains("Horse bit and matching cavesson", "bit")


def test_museum_terms_still_match_plurals_and_case():
    """A leading boundary only - suffixes must still match.

    'lamp' has to keep matching 'Two lamps', or the fix for one bug creates a
    worse one.
    """
    assert world_discovery._contains("Two lamps from Ctesiphon", "lamp")
    assert world_discovery._contains("Storage Jars", "jar")
    assert world_discovery._contains("BOWL", "bowl")
    assert world_discovery._contains("Stamp seal: standing noble", "stamp seal")


def test_harvest_requires_date_culture_and_object_type():
    conn = db.connect(":memory:")
    db.create_schema(conn)
    db.upsert_objects(conn, [
        obj(source_id="good"),
        obj(source_id="late", start_year=900, end_year=950),
        obj(source_id="roman", culture="Roman"),
        obj(source_id="bowl", title="Bronze bowl"),
    ])
    found = world_discovery.harvest_family(conn, world(), world().families[0])
    assert [item.object.source_id for item in found] == ["good"]
    assert found[0].score >= 10


def test_pairing_only_joins_lexeme_to_its_museum_terms():
    family = world().families[0]
    catalog = world_discovery.CatalogObject(
        "lamps", obj(), 10, ("lamp",), ("title contains lamp",)
    )
    hit = sefaria.SearchHit(
        "Shabbat 22a:7", "he", "משרגא לשרגא", ("משרגא",), 17.0
    )
    result = world_discovery.LexemeResult(family.lexemes[0], (hit,), 94)
    pairings = world_discovery.pair_family(family, [catalog], [result])
    assert len(pairings) == 1
    assert pairings[0].object.source_id == "1"
    assert pairings[0].hit.ref == "Shabbat 22a:7"
    assert pairings[0].score == 12


def test_review_only_lexeme_never_generates_pairing():
    lexeme = worlds.Lexeme("כד", "jar", ("jar",), pairable=False)
    family = worlds.ObjectFamily("storage", "Storage", (lexeme,))
    catalog = world_discovery.CatalogObject(
        "storage", obj(title="Storage jar"), 10, ("jar",), ("title contains jar",)
    )
    hit = sefaria.SearchHit("Bava Batra 91b:6", "he", "כד הוה", ("כד",), 17)
    result = world_discovery.LexemeResult(lexeme, (hit,), 100)
    assert world_discovery.pair_family(family, [catalog], [result]) == []


def test_diversity_collapses_cleveland_parent_and_face_records():
    candidates = [
        world_discovery.CatalogObject(
            "coins", obj(
                source_id="140462", title="Drachm",
                page_url="https://clevelandart.org/art/1964.377",
            ),
            10, ("drachm",), (),
        ),
        world_discovery.CatalogObject(
            "coins", obj(
                source_id="140463", title="Drachm obverse",
                page_url="https://clevelandart.org/art/1964.377.a",
            ),
            9, ("drachm",), (),
        ),
        world_discovery.CatalogObject(
            "coins", obj(
                source_id="150000", title="Another drachm",
                page_url="https://clevelandart.org/art/1965.100",
            ),
            8, ("drachm",), (),
        ),
    ]
    selected = world_discovery.select_diverse(candidates, 3)
    assert [item.object.source_id for item in selected] == [
        "140462", "150000"
    ]


def test_pairing_caps_object_fan_out_per_lexeme_and_ref():
    """One passage plus six interchangeable objects is one research question.

    The pilot produced 60 of its 108 candidates this way: six drachms against
    five refs, six seals against five refs. Capping the fan-out is a
    prerequisite for adding lexemes, not a nicety - without it a wider config
    multiplies redundancy instead of coverage.
    """
    family = world().families[0]
    catalog = [
        world_discovery.CatalogObject(
            "lamps", obj(source_id=str(index), title=f"Bronze lamp {index}"),
            score, ("lamp",), (),
        )
        for index, score in enumerate([12, 15, 9, 11], start=1)
    ]
    hit = sefaria.SearchHit("Shabbat 22a:7", "he", "שרגא", ("שרגא",), 1)
    result = world_discovery.LexemeResult(family.lexemes[0], (hit,), 3)

    pairings = world_discovery.pair_family(
        family, catalog, [result], max_objects_per_hit=2
    )

    assert len(pairings) == 2
    assert [item.object.source_id for item in pairings] == ["2", "1"]


def test_pairing_cap_applies_per_ref_not_across_the_family():
    family = world().families[0]
    catalog = [
        world_discovery.CatalogObject(
            "lamps", obj(source_id=str(index), title=f"Bronze lamp {index}"),
            10, ("lamp",), (),
        )
        for index in (1, 2, 3)
    ]
    hits = (
        sefaria.SearchHit("Shabbat 22a:7", "he", "שרגא", ("שרגא",), 1),
        sefaria.SearchHit("Shabbat 30b:1", "he", "שרגא אחרינא", ("שרגא",), 1),
    )
    result = world_discovery.LexemeResult(family.lexemes[0], hits, 3)

    pairings = world_discovery.pair_family(
        family, catalog, [result], max_objects_per_hit=2
    )

    assert len(pairings) == 4
    by_ref = {}
    for item in pairings:
        by_ref.setdefault(item.hit.ref, []).append(item.object.source_id)
    assert by_ref == {"Shabbat 22a:7": ["1", "2"], "Shabbat 30b:1": ["1", "2"]}


def test_deduplicates_the_same_mishnah_quoted_in_two_tractates():
    """Berakhot 51b:15 and Pesachim 103a:6 are one text, quoted twice.

    The pilot proposed both. So did Shabbat 46a:6 / Yevamot 14a:12 and
    Bava Kamma 32a:2 / 32a:14 - eight of its 36 refs were duplicates of
    another ref in the same queue.
    """
    berakhot = sefaria.SearchHit(
        "Berakhot 51b:15", "he",
        "בֵּית שַׁמַּאי אוֹמְרִים: נֵר וּמָזוֹן, בְּשָׂמִים וְהַבְדָּלָה. "
        "וּבֵית הִלֵּל אוֹמְרִים: נֵר וּבְשָׂמִים, מָזוֹן וְהַבְדָּלָה.",
        ("נֵר",), 12.0,
    )
    pesachim = sefaria.SearchHit(
        "Pesachim 103a:6", "he",
        "וּמַאי הִיא? דִּתְנַן, בֵּית שַׁמַּאי אוֹמְרִים: נֵר וּמָזוֹן, בְּשָׂמִים וְהַבְדָּלָה. "
        "וּבֵית הִילֵּל אוֹמְרִים: נֵר וּבְשָׂמִים, וּמָזוֹן וְהַבְדָּלָה.",
        ("נֵר",), 11.0,
    )
    kept = world_discovery.deduplicate_hits([berakhot, pesachim])
    assert [hit.ref for hit in kept] == ["Berakhot 51b:15"]


def test_deduplication_ignores_vocalization():
    vocalized = sefaria.SearchHit(
        "Chullin 16a:7", "he",
        "הַכּוֹפֶה קְעָרָה עַל הַכּוֹתֶל בִּשְׁבִיל שֶׁתּוּדַח",
        ("קְעָרָה",), 11.3,
    )
    plain = sefaria.SearchHit(
        "Chullin 16a:11", "he",
        "הכופה קערה על הכותל בשביל שתודח",
        ("קערה",), 11.7,
    )
    kept = world_discovery.deduplicate_hits([vocalized, plain])
    assert [hit.ref for hit in kept] == ["Chullin 16a:7"]


def test_deduplication_keeps_genuinely_different_passages():
    first = sefaria.SearchHit(
        "Shabbat 43a:1", "he",
        "כּוֹפִין קְעָרָה עַל הַנֵּר שֶׁלֹּא יֵאָחֵז בַּקּוֹרָה",
        ("קְעָרָה",), 12.2,
    )
    second = sefaria.SearchHit(
        "Shabbat 44a:8", "he",
        "הָתָם קְעָרָה דּוּמְיָא דְנֵר, הָכָא קְעָרָה דּוּמְיָא דְכוֹס",
        ("קְעָרָה",), 14.2,
    )
    kept = world_discovery.deduplicate_hits([first, second])
    assert [hit.ref for hit in kept] == ["Shabbat 43a:1", "Shabbat 44a:8"]


def test_neighbor_refs_walks_adjacent_segments():
    assert world_discovery.neighbor_refs("Shabbat 46a:6", span=1) == [
        "Shabbat 46a:5", "Shabbat 46a:7",
    ]
    assert world_discovery.neighbor_refs("Shabbat 46a:2", span=2) == [
        "Shabbat 46a:1", "Shabbat 46a:3", "Shabbat 46a:4",
    ]
    assert world_discovery.neighbor_refs("Berakhot 2a", span=1) == []


def _passage(ref, hebrew):
    return sefaria.Passage(
        ref=ref, he_ref="", hebrew=hebrew, english="",
        hebrew_version="v", english_version="v",
        hebrew_license="CC-BY-NC", english_license="CC-BY-NC",
    )


def test_expansion_recovers_the_naphtha_lamp_next_to_a_retrieved_hit():
    """The pilot's best lamp passage sat one segment past a retrieved hit.

    Shabbat 46a:7 - Rav Yehuda distinguishing an oil lamp, which may be moved
    on Shabbat, from a naphtha lamp, which may not - never entered the queue
    because the sampler took the top five hits and never looked beside them.
    Naphtha is a distinctively Mesopotamian fuel.
    """
    texts = {
        "Shabbat 46a:5": "אָמַר רַבִּי יְהוֹשֻׁעַ בֶּן לֵוִי הוֹרָה בִּמְנוֹרָה",
        "Shabbat 46a:7": (
            "אָמַר רַב יְהוּדָה: שְׁרָגָא דְּמִשְׁחָא שְׁרֵי לְטַלְטוֹלַהּ, "
            "דְּנַפְטָא — אֲסִיר לְטַלְטוֹלַהּ."
        ),
    }
    fetched = []

    def fake_fetch(ref, cache_dir, **kwargs):
        fetched.append(ref)
        if ref not in texts:
            raise LookupError(ref)
        return _passage(ref, texts[ref])

    hit = sefaria.SearchHit(
        "Shabbat 46a:6", "he", "טַילְטֵל שְׁרָגָא", ("שְׁרָגָא",), 12.0
    )
    expanded = world_discovery.expand_with_neighbors(
        [hit], "שרגא", Path("/tmp"), span=1, fetch_passage=fake_fetch
    )

    refs = [item.ref for item in expanded]
    assert "Shabbat 46a:7" in refs
    assert refs[0] == "Shabbat 46a:6"
    naphtha = next(item for item in expanded if item.ref == "Shabbat 46a:7")
    unpointed = re.sub(r"[֑-ׇ]", "", naphtha.snippet)
    assert "נפטא" in unpointed
    assert "שרגא" in unpointed
    assert set(fetched) == {"Shabbat 46a:5", "Shabbat 46a:7"}


def test_expansion_skips_neighbors_without_the_term():
    def fake_fetch(ref, cache_dir, **kwargs):
        return _passage(ref, "וְכֵן קוֹרָה שֶׁנִּשְׁבְּרָה סוֹמְכִין אוֹתָהּ בַּסַּפְסָל")

    hit = sefaria.SearchHit("Shabbat 43a:1", "he", "קְעָרָה", ("קְעָרָה",), 12.0)
    expanded = world_discovery.expand_with_neighbors(
        [hit], "קערה", Path("/tmp"), span=1, fetch_passage=fake_fetch
    )
    assert [item.ref for item in expanded] == ["Shabbat 43a:1"]


def test_expansion_never_duplicates_a_ref_already_retrieved():
    def fake_fetch(ref, cache_dir, **kwargs):
        return _passage(ref, "שְׁרָגָא")

    hits = [
        sefaria.SearchHit("Shabbat 46a:6", "he", "שרגא", ("שרגא",), 12.0),
        sefaria.SearchHit("Shabbat 46a:7", "he", "שרגא", ("שרגא",), 11.0),
    ]
    expanded = world_discovery.expand_with_neighbors(
        [hits[0], hits[1]], "שרגא", Path("/tmp"), span=1, fetch_passage=fake_fetch
    )
    assert [item.ref for item in expanded].count("Shabbat 46a:7") == 1
    assert [item.ref for item in expanded].count("Shabbat 46a:6") == 1


def test_search_family_expands_neighbors_then_drops_duplicates():
    """The two fixes have to compose, and in that order.

    Expansion widens recall; deduplication then removes what the wider net
    caught twice. Running them the other way round would re-admit duplicates.
    """
    family = world().families[0]

    duplicate_a = sefaria.SearchHit(
        "Yevamot 14a:12", "he",
        "רַבִּי אֲבָהוּ כִּי אִיקְּלַע לְאַתְרֵיהּ דְּרַבִּי יְהוֹשֻׁעַ בֶּן לֵוִי הֲוָה מְטַלְטֵל שְׁרָגָא",
        ("שְׁרָגָא",), 12.0,
    )
    duplicate_b = sefaria.SearchHit(
        "Shabbat 46a:6", "he",
        "רבי אבהו כי איקלע לאתריה דרבי יהושע בן לוי הוה מטלטל שרגא",
        ("שרגא",), 11.0,
    )

    def fake_search(term, filters, cache_dir, *, limit, field):
        return [duplicate_a, duplicate_b], 66

    def fake_fetch(ref, cache_dir, **kwargs):
        if ref == "Yevamot 14a:13":
            return _passage(ref, "שְׁרָגָא דְּנַפְטָא אֲסִיר לְטַלְטוֹלַהּ")
        return _passage(ref, "אין כאן דבר")

    results = world_discovery.search_family(
        family, world(), Path("/tmp"),
        search=fake_search, fetch_passage=fake_fetch, neighbor_span=1,
    )

    refs = [hit.ref for hit in results[0].hits]
    assert "Yevamot 14a:13" in refs, "adjacency must run"
    assert "Shabbat 46a:6" not in refs, "the duplicate anecdote must be dropped"
    assert results[0].raw_total == 66


def test_search_family_can_run_without_adjacency():
    family = world().families[0]
    hit = sefaria.SearchHit("Shabbat 46a:6", "he", "שרגא", ("שרגא",), 11.0)

    def fake_search(term, filters, cache_dir, *, limit, field):
        return [hit], 5

    def exploding_fetch(ref, cache_dir, **kwargs):
        raise AssertionError("adjacency must not run when the span is zero")

    results = world_discovery.search_family(
        family, world(), Path("/tmp"),
        search=fake_search, fetch_passage=exploding_fetch, neighbor_span=0,
    )
    assert [hit.ref for hit in results[0].hits] == ["Shabbat 46a:6"]


def test_build_payload_is_explicitly_unreviewed():
    family = world().families[0]
    catalog = world_discovery.CatalogObject(
        "lamps", obj(), 10, ("lamp",), ("title contains lamp",)
    )
    hit = sefaria.SearchHit("Shabbat 22a:7", "he", "שרגא", ("שרגא",), 1)
    result = world_discovery.LexemeResult(family.lexemes[0], (hit,), 3)
    pairings = world_discovery.pair_family(family, [catalog], [result])
    payload = world_discovery.build_payload(
        world(), [(family, [catalog], [result], pairings)],
        generated_at="2026-08-01T00:00:00+00:00",
    )
    assert payload["status"].startswith("unreviewed")
    assert payload["stats"] == {
        "families": 1,
        "catalog_objects": 1,
        "unique_text_refs": 1,
        "pairing_candidates": 1,
        "place_scopes": {"unknown": 1},
    }
    report = world_discovery.render_report(payload)
    assert "Shabbat 22a:7" in report
    assert "does not mean" in report
    assert world_discovery.pilot_summary(payload) == {
        "slug": "bavli",
        "title": "Physical World",
        "generated_at": "2026-08-01T00:00:00+00:00",
        "status": "Pilot run complete; lexical and curatorial review underway",
        "stats": {
            "families": 1,
            "catalog_objects": 1,
            "unique_text_refs": 1,
            "pairing_candidates": 1,
            "place_scopes": {"unknown": 1},
        },
    }


def placed_world():
    """The Bavli world's real geographic perimeter.

    ``world()`` above deliberately carries no target places, because most tests
    are about lexemes. Findspot scoring needs the real thing.
    """
    return worlds.HistoricalWorld(
        "bavli", "Physical World", "Babylonian Talmud", 224, 651,
        ("Sasanian",), ("Talmud/Bavli/Seder Moed",), world().families,
        target_place_terms=("Ctesiphon", "Mesopotamia", "Babylonia", "Iraq"),
    )


def test_excavated_findspot_outscores_the_same_object_from_the_dynastic_homeland():
    """Place is evidence; culture is only the harvest perimeter.

    The Met's own 1931-32 expedition dug the Ctesiphon lamp out of Mesopotamia,
    the Bavli's own landscape. The Qasr-i Abu Nasr lamp stand is a thousand km
    away in Fars. Both are catalogued `Sasanian`, so before this the pipeline
    could not tell them apart.
    """
    target = placed_world()
    family = target.families[0]
    ctesiphon = world_discovery.score_catalog_object(target, family, obj(
        source_id="ctesiphon", title="Lamp", country="Iraq",
        subregion="Ctesiphon", excavation="Ctesiphon",
    ))
    fars = world_discovery.score_catalog_object(target, family, obj(
        source_id="fars", title="Lamp", country="Iran",
        subregion="Qasr-i Abu Nasr", excavation="Qasr-i Abu Nasr",
    ))
    assert ctesiphon.score > fars.score
    assert ctesiphon.place_scope == "bavli_region"
    assert fars.place_scope == "iranian_plateau"


def test_bactrian_object_is_penalised_below_one_with_no_recorded_place():
    """The worked example from the curatorial review.

    The Bactrian Kushano-Sasanian cup was rejected on geography in review and
    selected again by the next run. An object recorded a thousand km outside
    the corpus's world must rank below one whose findspot is merely unknown.
    """
    target = placed_world()
    family = target.families[0]
    bactrian = world_discovery.score_catalog_object(target, family, obj(
        source_id="bactria", title="Lamp", country="Afghanistan", region="Bactria",
    ))
    unknown = world_discovery.score_catalog_object(target, family, obj(
        source_id="unknown", title="Lamp",
    ))
    assert bactrian.score < unknown.score
    assert bactrian.place_scope == "elsewhere"
    assert unknown.place_scope == "unknown"


def test_perimeter_label_scoring_follows_the_world_config():
    """A world that renames its perimeter scope must still score its findspots.

    The Rambam config labels its in-perimeter scope 'in_perimeter'; without
    this normalization the FINDSPOT_SCORES table (keyed on 'bavli_region')
    would silently score every in-perimeter Rambam object at 0.
    """
    target = worlds.HistoricalWorld(
        "rambam", "Physical World of the Rambam", "Mishneh Torah", 969, 1250,
        ("Fatimid",), ("Halakhah/Mishneh Torah/Sefer Madda",), world().families,
        target_place_terms=("Egypt", "Cairo", "Fustat"),
        place_scope_label="in_perimeter",
    )
    family = target.families[0]
    placed = world_discovery.score_catalog_object(target, family, obj(
        source_id="egypt", title="Lamp", country="Egypt", city="Fustat",
    ))
    assert placed.place_scope == "in_perimeter"
    unknown = world_discovery.score_catalog_object(target, family, obj(
        source_id="unknown", title="Lamp",
    ))
    assert placed.score >= unknown.score + 4


def test_findspot_outweighs_the_sasanian_culture_bonus():
    """`score findspot above culture` - the review's recommendation 3.

    A Bavli-region findspot on a record the museum never called Sasanian must
    beat a Bactrian record that the museum did.
    """
    target = placed_world()
    family = target.families[0]
    placed = world_discovery.score_catalog_object(target, family, obj(
        source_id="placed", title="Lamp", culture="Mesopotamia, Parthian period",
        country="Iraq", subregion="Ctesiphon",
    ))
    named = world_discovery.score_catalog_object(target, family, obj(
        source_id="named", title="Lamp", culture="Kushano-Sasanian",
        region="Bactria",
    ))
    assert placed.score > named.score


def test_harvest_prefers_the_bavli_region_object():
    conn = db.connect(":memory:")
    db.create_schema(conn)
    db.upsert_objects(conn, [
        obj(source_id="bactria", title="Lamp A", region="Bactria"),
        obj(source_id="ctesiphon", title="Lamp B", subregion="Ctesiphon", country="Iraq"),
    ])
    found = world_discovery.harvest_family(
        conn, placed_world(), placed_world().families[0], limit=1,
    )
    assert [item.object.source_id for item in found] == ["ctesiphon"]


def test_candidate_payload_publishes_the_findspot_it_scored_on():
    """A reviewer must be able to see the geography the score used."""
    target = placed_world()
    family = target.families[0]
    catalog = world_discovery.score_catalog_object(target, family, obj(
        title="Lamp", subregion="Ctesiphon", country="Iraq",
        excavation="Ctesiphon", city="Ctesiphon",
    ))
    hit = sefaria.SearchHit("Shabbat 22a:7", "he", "שרגא", ("שרגא",), 1)
    result = world_discovery.LexemeResult(family.lexemes[0], (hit,), 3)
    pairings = world_discovery.pair_family(family, [catalog], [result])
    payload = world_discovery.build_payload(
        target, [(family, [catalog], [result], pairings)],
        generated_at="2026-08-01T00:00:00+00:00",
    )
    published = payload["families"][0]["objects"][0]["place"]
    assert published["scope"] == "bavli_region"
    assert published["confidence"] == "high"
    assert "Ctesiphon" in published["evidence"]
    assert any("Ctesiphon" in reason for reason in pairings[0].reasons)


def test_report_states_the_findspot_beside_every_object():
    """Geography has to be readable without opening the JSON.

    The v2 queue is 501 candidates across 16 families. A reviewer who cannot
    see 'Fars' next to an object will re-litigate the Ctesiphon/Qasr-i Abu Nasr
    split by hand for every one of them.
    """
    target = placed_world()
    family = target.families[0]
    catalog = [
        world_discovery.score_catalog_object(target, family, obj(
            source_id="c", title="Lamp", subregion="Ctesiphon", country="Iraq")),
        world_discovery.score_catalog_object(target, family, obj(
            source_id="b", title="Lamp", region="Bactria")),
    ]
    payload = world_discovery.build_payload(
        target, [(family, catalog, [], [])],
        generated_at="2026-08-01T00:00:00+00:00",
    )
    assert payload["stats"]["place_scopes"] == {"bavli_region": 1, "elsewhere": 1}
    report = world_discovery.render_report(payload)
    assert "bavli region" in report
    assert "elsewhere" in report
    assert "Bactria" in report


def _placed(source_id, title, scope, score, terms):
    return world_discovery.CatalogObject(
        "table-vessels",
        obj(
            source_id=source_id, title=title,
            page_url=f"https://example.test/{source_id}",
        ),
        score, terms, (), place_scope=scope,
    )


def test_object_vocabulary_diversity_never_readmits_a_rejected_geography():
    """The worked example, closed properly.

    Scoring alone was not enough. `select_diverse` promotes any object that
    contributes an unrepresented museum term *before* it looks at score, so the
    Bactrian Kushano-Sasanian cup came back as the family's only 'cup' at score
    2 - the same object the curatorial review rejected on geography. Diversity
    exists to broaden object vocabulary, not to smuggle a findspot back in.
    """
    selected = world_discovery.select_diverse([
        _placed("bowl", "Bowl", "bavli_region", 16, ("bowl",)),
        _placed("bowl2", "Bowl fragment", "bavli_region", 16, ("bowl",)),
        _placed("bactria", "Footed cup with human busts", "elsewhere", 2, ("cup",)),
    ], 2)
    assert [item.object.source_id for item in selected] == ["bowl", "bowl2"]


def test_an_out_of_world_object_is_still_offered_when_nothing_else_fills_the_family():
    """Penalised, not banned.

    A family with nothing better should still show the reviewer what exists,
    ranked last and carrying its geography - silently emptying a family hides
    a collection gap instead of reporting one.
    """
    selected = world_discovery.select_diverse([
        _placed("bowl", "Bowl", "bavli_region", 16, ("bowl",)),
        _placed("bactria", "Footed cup with human busts", "elsewhere", 2, ("cup",)),
    ], 6)
    assert [item.object.source_id for item in selected] == ["bowl", "bactria"]


def test_a_term_may_not_match_a_longer_word_it_merely_prefixes():
    """The 2026-08-02 fix anchored only the START of a term. Not enough.

    Three prefix false positives corrupted the v3 queue: 'stand' matched
    'STANDing noble' and put a stamp seal in the table family, 'mat' matched
    'MATching cavesson' and put a horse bit in the mat family, and 'pen'
    matched 'PENdant' and put two pendants in the pen family. 29 candidates
    from one defect.
    """
    assert not world_discovery._contains("Stamp seal: standing noble holding a flower", "stand")
    assert not world_discovery._contains("Horse bit and matching cavesson", "mat")
    assert not world_discovery._contains("Pendant", "pen")
    assert not world_discovery._contains("Pendant fragment", "pen")


def test_plurals_and_exact_words_still_match():
    """The narrower anchor must not break the case the looser one was for."""
    assert world_discovery._contains("Two lamps from Ctesiphon", "lamp")
    assert world_discovery._contains("Storage Jars", "jar")
    assert world_discovery._contains("BOWL", "bowl")
    assert world_discovery._contains("Stamp seal: standing noble", "stamp seal")
    assert world_discovery._contains("Horse bit and matching cavesson", "horse bit")
    assert world_discovery._contains("Pen case", "pen")


def test_iconography_described_after_a_colon_is_not_the_object():
    """A museum title often says what is DEPICTED, not what the thing is.

    'Drachm: Bust of Hormizd II Wearing Crown' entered the jewelry family as a
    crown, and a coin reverse showing a priest 'holding sword' entered the
    weapons family. Both records' own object_name reads 'Coins'. The head of
    the title names the object; everything after the colon describes its
    imagery.
    """
    coin = "Drachm: Bust of Hormizd II Wearing Crown (obverse)"
    assert world_discovery._contains(coin, "drachm")
    assert not world_discovery._contains(coin, "crown")
    reverse = "Drachm: Fire altar, Zoroastrian priest holding sword left"
    assert world_discovery._contains(reverse, "drachm")
    assert not world_discovery._contains(reverse, "sword")


def test_diversity_keeps_seals_that_differ_in_material_despite_one_shared_title():
    """The Met titles every seal 'Stamp seal'. That collapsed four into one.

    Brunner's published catalogue of the Met's Sasanian seals contains
    32.150.194, .199 and .201 from Ctesiphon; it does NOT contain the ceramic
    32.150.180. All four score identically and share a title, so the title
    signature discarded the three catalogued sealstones and kept the one that
    is not a sealstone at all.
    """
    def seal(sid, medium):
        return world_discovery.CatalogObject(
            "seals", obj(source="met", source_id=sid, title="Stamp seal", medium=medium,
                         page_url=f"https://example.test/{sid}"),
            16, ("stamp seal",), (), place_scope="bavli_region", place_confidence="high")
    selected = world_discovery.select_diverse([
        seal("322757", "Ceramic"), seal("322771", "Glass, black"),
        seal("322775", "Chalcedony, brown"), seal("322777", "Hematite"),
    ], 4)
    assert [item.object.source_id for item in selected] == ["322757", "322771", "322775", "322777"]


def test_a_chapter_colophon_is_not_a_passage():
    """Eruvin 82a:9 is הדרן עלך חלון - a chapter-closing formula, English empty.

    It entered the v3 queue as a reviewable candidate. A candidate that cannot
    be read is pure noise.
    """
    colophon = sefaria.SearchHit("Eruvin 82a:9", "he", "הַדְרָן עֲלָךְ חַלּוֹן", ("חלון",), 5.0)
    real = sefaria.SearchHit("Eruvin 76b:7", "he", "אֶחָד לִי חַלּוֹן שֶׁבֵּין שְׁתֵּי חֲצֵירוֹת", ("חלון",), 5.0)
    assert world_discovery.is_structural_segment(colophon)
    assert not world_discovery.is_structural_segment(real)
    assert world_discovery.drop_structural_segments([colophon, real]) == [real]


def test_a_country_only_findspot_is_weaker_evidence_than_an_excavation():
    """Specificity should modulate the penalty.

    Met 65.126 'Head of a king' records its place only as 'Iran'; Met 36.30.295
    was excavated at Qasr-i Abu Nasr. Both currently score -4, but a country
    name is much weaker evidence of a wrong findspot than a named dig.
    """
    vague = world_discovery.findspot_score("iranian_plateau", "low")
    precise = world_discovery.findspot_score("iranian_plateau", "medium")
    assert precise < vague < 0


def test_specificity_softens_the_plateau_penalty_but_never_the_elsewhere_one():
    """A vague 'Iran' is weak evidence. A vague 'Greece' is not.

    Softening `elsewhere` by specificity let AIC 1940.30 back into the queue -
    the Varahran II drachm whose recorded place of origin is GREECE and which
    the project has documented as unusable as recorded. `elsewhere` means
    outside the Sasanian world altogether, and even a vague attribution to it
    is a strong signal.
    """
    assert world_discovery.findspot_score("iranian_plateau", "low") == -2
    assert world_discovery.findspot_score("iranian_plateau", "medium") == -4
    assert world_discovery.findspot_score("elsewhere", "low") == -8
    assert world_discovery.findspot_score("elsewhere", "medium") == -8


def _reviewed(object_key, ref, term):
    return frozenset({(object_key, ref, term)})


def test_an_adjudicated_pairing_is_never_evicted_by_the_fan_out_cap():
    """Re-running discovery must not silently destroy review work.

    Measured on the real v4 run: admitting two higher-scoring incantation bowls
    evicted `met:322408 x Shabbat 61a:16` - the project's best-supported lead,
    carrying two read scholarly sources - purely because the cap keeps the top
    two by score. Every re-run of this project so far (v1-v4) has invalidated
    verdicts this way.
    """
    family = world().families[0]
    catalog = [
        world_discovery.CatalogObject(
            "lamps", obj(source_id=key, title=f"Object {key}",
                         page_url=f"https://example.test/{key}"),
            score, ("lamp",), (),
        )
        for key, score in (("reviewed", 16), ("newA", 20), ("newB", 20))
    ]
    hit = sefaria.SearchHit("Shabbat 61a:16", "he", "קמיע", ("שרגא",), 1)
    result = world_discovery.LexemeResult(family.lexemes[0], (hit,), 3)

    unprotected = world_discovery.pair_family(family, catalog, [result], max_objects_per_hit=2)
    assert "cleveland:reviewed" not in [item.object.key for item in unprotected]

    protected = world_discovery.pair_family(
        family, catalog, [result], max_objects_per_hit=2,
        reviewed=_reviewed("cleveland:reviewed", "Shabbat 61a:16", "שרגא"),
    )
    keys = [item.object.key for item in protected]
    assert "cleveland:reviewed" in keys
    assert len(keys) == 2, "the cap still bounds the total, it just cannot evict the reviewed one"


def test_an_object_carrying_a_verdict_survives_object_selection():
    """Protection has to apply at selection too, not only at pairing.

    Met 25.80, the ring seal behind a `contextual` verdict, left the v4 queue
    before pairing: three Ctesiphon sealstones scoring 16 displaced it at 11.
    """
    def seal(sid, score, medium):
        return world_discovery.CatalogObject(
            "seals", obj(source="met", source_id=sid, title="Stamp seal", medium=medium,
                         page_url=f"https://example.test/{sid}"),
            score, ("stamp seal",), (), place_scope="bavli_region", place_confidence="high")
    pool = [seal("322771", 16, "Glass"), seal("322775", 16, "Chalcedony"),
            seal("322777", 16, "Hematite"), seal("322538", 11, "Marble")]
    assert "met:322538" not in [i.object.key for i in world_discovery.select_diverse(pool, 3)]
    kept = world_discovery.select_diverse(pool, 3, reviewed_keys=frozenset({"met:322538"}))
    assert "met:322538" in [i.object.key for i in kept]
    assert len(kept) == 3


def test_a_family_can_exclude_a_term_a_generic_one_would_swallow():
    """'bowl' matched 'Incantation bowl' and pulled magic bowls into tableware.

    That displaced the plain Ctesiphon bowl from Shabbat 43a:1, where a bowl is
    inverted over a lamp - a ruling an incantation bowl fits worse, not better.
    Fourth instance of the generic-term trap, so the config now gets a lever.
    """
    family = worlds.ObjectFamily(
        "table-vessels", "Table vessels",
        (worlds.Lexeme("קערה", "bowl", ("bowl",)),),
        exclude_terms=("incantation bowl",),
    )
    target = placed_world()
    magic = world_discovery.score_catalog_object(target, family, obj(
        title="Incantation bowl with Aramaic inscription", subregion="Ctesiphon"))
    plain = world_discovery.score_catalog_object(target, family, obj(
        title="Bowl", subregion="Ctesiphon"))
    assert magic is None
    assert plain is not None
