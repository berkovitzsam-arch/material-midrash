from io import StringIO

from pipeline import rights
from pipeline.sources import british_museum


def test_parse_collection_export_with_image_and_attribution():
    source = StringIO(
        "Unique object ID,Museum number,Object name,Production date,"
        "Culture/period/dynasty,Materials,Production place,Findspot,Image URL\n"
        "H_1890-0101-1,1890,stamp-seal,AD 300-500,Sasanian,chalcedony,"
        "Mesopotamia,Ctesiphon,https://media.britishmuseum.org/example.jpg\n"
    )
    [obj] = list(british_museum.parse_csv(source))

    assert obj.source == "british-museum"
    assert obj.source_id == "H_1890-0101-1"
    assert obj.object_name == "stamp-seal"
    assert obj.start_year == 300
    assert obj.end_year == 500
    assert obj.culture == "Sasanian"
    assert obj.locale == "Mesopotamia"
    assert obj.locus == "Ctesiphon"
    assert obj.rights == rights.CC_BY_NC_SA
    assert obj.credit_line == "© The Trustees of the British Museum"
    assert obj.page_url.endswith("/collection/object/H_1890-0101-1")


def test_record_without_image_remains_research_only():
    [obj] = list(british_museum.parse_csv(StringIO(
        "Museum number,Object name,Culture\n123,bowl,Sasanian\n"
    )))
    assert obj.image_url == ""
    assert obj.rights == ""
    assert rights.tier(obj.rights) == rights.RESEARCH_ONLY
