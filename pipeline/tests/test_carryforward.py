"""Review verdicts must survive a discovery re-run deliberately, not by luck.

Every re-run of discovery regenerates candidate ids from
(world slug, family, object key, ref, lexeme). Matcher and config fixes change
that population, so a decision's id can vanish while its pairing - the same
object beside the same passage - still exists under a new id. The editorial
approvals reference those ids directly, so before overwriting a queue the
migration has to be planned: SURVIVED, REMATCHED, or ORPHANED, with nothing
written by the analysis itself.
"""

import json

from pipeline import carryforward


def cand(cid, obj="met:1", ref="Shabbat 46a:7", lexeme="שרגא"):
    return {
        "id": cid,
        "object_key": obj,
        "text_ref": ref,
        "lexeme": {"term": lexeme, "gloss": "gloss"},
    }


def queue(*candidates):
    return {"families": [{"candidates": list(candidates)}]}


def decision(
    cid,
    obj="met:1",
    ref="Shabbat 46a:7",
    lexeme="שרגא",
    verdict="shortlist",
    editorial=None,
):
    return {
        "candidate_id": cid,
        "decision": verdict,
        "object_key": obj,
        "text_ref": ref,
        "lexeme": lexeme,
        "editorial_decision": editorial,
    }


def review(*decisions):
    return {"decisions": list(decisions)}


def plan(old, rev, new):
    return carryforward.plan(old, rev, new)


def test_survived_when_the_id_is_still_in_the_new_queue():
    outcome = plan(
        queue(cand("w::f::met:1::Shabbat 46a:7::שרגא")),
        review(decision("w::f::met:1::Shabbat 46a:7::שרגא")),
        queue(cand("w::f::met:1::Shabbat 46a:7::שרגא")),
    )
    assert len(outcome) == 1
    assert outcome[0].status == carryforward.SURVIVED
    assert outcome[0].new_candidate_id == "w::f::met:1::Shabbat 46a:7::שרגא"
    assert outcome[0].note == ""


def test_remapped_when_the_id_gone_but_the_pairing_survives():
    outcome = plan(
        queue(cand("w::old-family::met:1::Shabbat 46a:7::שרגא")),
        review(decision("w::old-family::met:1::Shabbat 46a:7::שרגא")),
        queue(cand("w::new-family::met:1::Shabbat 46a:7::שרגא")),
    )
    assert len(outcome) == 1
    assert outcome[0].status == carryforward.REMATCHED
    assert outcome[0].new_candidate_id == "w::new-family::met:1::Shabbat 46a:7::שרגא"


def test_orphaned_when_neither_id_nor_pairing_exists():
    outcome = plan(
        queue(),
        review(decision("w::f::met:9::Berakhot 2:1::נר", obj="met:9", ref="Berakhot 2:1", lexeme="נר")),
        queue(cand("w::f::met:1::Shabbat 46a:7::שרגא")),
    )
    assert len(outcome) == 1
    assert outcome[0].status == carryforward.ORPHANED
    assert outcome[0].new_candidate_id is None


def test_orphaned_when_the_decision_lacks_its_own_coordinates():
    outcome = plan(
        queue(),
        review({"candidate_id": "w::f::x", "decision": "shortlist"}),
        queue(cand("w::f::met:1::R::ל")),
    )
    assert outcome[0].status == carryforward.ORPHANED
    assert outcome[0].note


def test_ambiguity_resolved_deterministically_and_flagged():
    """Two candidates share object+ref but differ in lexeme.

    The pick must be deterministic (same inputs, same answer) and the plan
    must say so rather than silently choosing.
    """
    new = queue(
        cand("w::f::met:1::R::נר", lexeme="נר"),
        cand("w::f::met:1::R::שרגא", lexeme="שרגא"),
    )
    outcomes = plan(queue(), review(decision("w::gone::met:1::R::שרגא")), new)
    assert outcomes[0].status == carryforward.REMATCHED
    assert outcomes[0].new_candidate_id == "w::f::met:1::R::שרגא"
    assert outcomes[0].note, "an ambiguous rematch must carry an explanatory note"
    again = plan(queue(), review(decision("w::gone::met:1::R::שרגא")), new)
    assert again[0].new_candidate_id == outcomes[0].new_candidate_id


def test_ambiguous_rematch_without_a_lexeme_match_takes_the_lowest_id():
    new = queue(
        cand("w::f::met:1::R::ב", lexeme="ב"), cand("w::f::met:1::R::א", lexeme="א")
    )
    outcomes = plan(
        queue(), review(decision("w::gone::met:1::R::ג", lexeme="ג")), new
    )
    assert outcomes[0].new_candidate_id == "w::f::met:1::R::א"
    assert outcomes[0].note


def test_exact_lexeme_match_beats_an_ambiguous_field_but_still_flags():
    new = queue(
        cand("w::f::met:1::R::א", lexeme="א"), cand("w::f::met:1::R::ב", lexeme="ב")
    )
    outcomes = plan(queue(), review(decision("w::gone::met:1::R::ב", lexeme="ב")), new)
    assert outcomes[0].new_candidate_id == "w::f::met:1::R::ב"
    assert outcomes[0].note


def test_only_non_reject_decisions_are_planned():
    outcomes = plan(
        queue(cand("w::f::met:1::R::ל")),
        review(
            decision("w::f::met:1::R::ל", verdict="reject"),
            decision("w::f::met:1::R::ל", verdict="hold"),
            decision("w::f::met:1::R::ל", verdict="shortlist", editorial="approved"),
        ),
        queue(cand("w::f::met:1::R::ל")),
    )
    assert sorted(o.decision for o in outcomes) == ["hold", "shortlist"]


def test_holds_without_editorial_fields_are_still_planned():
    outcomes = plan(
        queue(),
        review(decision("w::gone::met:1::R::ל", verdict="hold")),
        queue(cand("w::f::met:1::R::ל")),
    )
    assert outcomes[0].status == carryforward.REMATCHED


def test_markdown_reports_each_status_with_object_and_ref():
    outcomes = plan(
        queue(
            cand("w::f::met:1::A::ל"),
            cand("w::f::met:2::B::מ"),
        ),
        review(
            decision("w::f::met:1::A::ל", editorial="approved"),
            decision("w::gone::met:2::B::מ"),
            decision("w::gone::met:3::C::נ", obj="met:3", ref="C", lexeme="נ"),
        ),
        queue(
            cand("w::g::met:1::A::ל"),
            cand("w::h::met:4::D::ס", obj="met:4", ref="D", lexeme="ס"),
        ),
    )
    text = carryforward.render_markdown(outcomes)
    assert "survived" in text
    assert "rematched" in text
    assert "orphaned" in text
    assert "met:1" in text and "met:3" in text
    assert "| " in text


def test_markdown_counts_are_derivable():
    outcomes = plan(
        queue(cand("w::f::met:1::A::ל")),
        review(
            decision("w::f::met:1::A::ל", editorial="approved"),
            decision("w::gone::met:9::B::מ", obj="met:9", ref="B", lexeme="מ",
                     editorial="approved"),
        ),
        queue(cand("w::f::met:1::A::ל")),
    )
    text = carryforward.render_markdown(outcomes)
    assert "**Approved:** 2 decisions — 1 survived · 0 rematched · 1 orphaned" in text


def test_module_runs_as_a_script(tmp_path, capsys):
    old = tmp_path / "old-pilot.json"
    new = tmp_path / "new-pilot.json"
    rev = tmp_path / "world-review.json"
    old.write_text(json.dumps(queue(cand("w::f::met:1::A::ל"))), encoding="utf-8")
    new.write_text(json.dumps(queue(cand("w::g::met:1::A::ל"))), encoding="utf-8")
    rev.write_text(json.dumps(review(decision("w::f::met:1::A::ל"))), encoding="utf-8")
    rc = carryforward.main([str(old), str(new), str(rev)])
    out = capsys.readouterr().out
    assert rc == 0
    assert "rematched" in out


def test_main_defaults_the_review_path_from_the_old_queue(tmp_path, capsys):
    old = tmp_path / "babylonian-talmud-pilot.json"
    new = tmp_path / "babylonian-talmud-pilot-new.json"
    rev = tmp_path / "babylonian-talmud-review.json"
    world = {"world": {"slug": "babylonian-talmud"}}
    old.write_text(json.dumps({**world, **queue(cand("w::f::met:1::A::ל"))}), encoding="utf-8")
    new.write_text(json.dumps({**world, **queue(cand("w::g::met:1::A::ל"))}), encoding="utf-8")
    rev.write_text(json.dumps(review(decision("w::f::met:1::A::ל"))), encoding="utf-8")
    rc = carryforward.main([str(old), str(new)])
    assert rc == 0
    assert capsys.readouterr().out
