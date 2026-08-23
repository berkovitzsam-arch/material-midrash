"""One-shot CEO session script: scholarship integration + editorial decisions.

Adds newly read open-access sources to four leads and records the delegated
editorial decision on all 20 shortlisted candidates in the review JSON.
Run from repo root: .venv/bin/python docs/decisions/2026-08-23_apply_editorial.py
"""
import json
from pathlib import Path

REVIEW = Path("data/worlds/babylonian-talmud-review.json")
data = json.loads(REVIEW.read_text(encoding="utf-8"))

MINOV = {
    "citation": (
        "Minov, Sergey. 2021. 'Christians, Jews, and Magic in the Sasanian Realm: "
        "Between Confrontation and Cooperation.' Entangled Religions 12, Article 9. "
        "Open access: er.ceres.rub.de. Read in full."
    ),
    "url": "https://er.ceres.rub.de/index.php/ER/article/view/9873",
    "supports": (
        "Independent corroboration of the Mesopotamian-form counter-fact, from the "
        "Mesopotamian side: bowls comprise the majority of magical artefacts produced by "
        "Jews of Babylonia, while evidence for worn metal amulets there is 'primarily "
        "literary' (citing Bohak 2019). EXPLICIT LIMIT: Minov never mentions Shabbat 61a-b "
        "or min ha-mumḥe, so this source cannot upgrade the lead past contextual."
    ),
}
EHSANI = {
    "citation": (
        "Ehsani-Chombeli, Azadeh. 2025. 'Middle Iranian words in the Talmud Bavli: "
        "mesachat Berachot.' Language Studies (IHCS) 15(2): 215-233. DOI "
        "10.30465/ls.2025.50786.2201. Open access; the גּוּשְׁפַּנְקָא entry read in full "
        "(pp. 221-222)."
    ),
    "url": "https://languagestudy.ihcs.ac.ir/article_9949.html?lang=en",
    "supports": (
        "Verifies the Middle Persian identification behind this family: MP/Parthian "
        "*gushpanqā, from *anguštpānak ('finger-ring finger'), meaning signet ring, a word "
        "of official/legal weight, with the Aramaic final -ק for MP -g, citing occurrences "
        "at Berakhot 6a, Gittin 57a, 58a and Shabbat 66b. This is a published scholarly "
        "verification of the loanword itself; it does not discuss Shabbat 60a or seals as "
        "material evidence, so it does not by itself raise scholarly_support above 2."
    ),
}
BIVAR = {
    "citation": (
        "Bivar, A. D. H. 'A Sassanian Iconography of the Dēn.' CAIS archive "
        "(cais-soas.com), open access reprint. Read in full."
    ),
    "url": "https://www.cais-soas.com/CAIS/Art/iconography_den.htm",
    "supports": (
        "Partial open-access substitute for the unread Gignoux & Gyselen 1989: observes "
        "that the standing-female-with-flower seal motif appears on seals owned by BOTH men "
        "and women, distinguishing those from seals bearing female names owned by women. A "
        "quotable datum that women owned and used seals in their own names - consistent "
        "with the counterpoint already recorded against Rava's gendered split."
    ),
}
KOSSOWSKA = {
    "citation": (
        "Kossowska-Janik, D. 2016. 'Cotton and Wool: Textile Economy in the Serakhs Oasis "
        "during the Late Sasanian Period, the Case of Spindle Whorls from Gurukly Depe "
        "(Turkmenistan).' Ethnobiology Letters 7. Open access. Read in full."
    ),
    "url": "https://ojs.ethnobiology.org/index.php/ebl/article/view/682",
    "supports": (
        "The first real open-access scholarly treatment of Sasanian spindle whorls AS A "
        "CLASS: 102 Late-Sasanian whorls with weight analysis arguing cotton spinning. "
        "LIMIT: Turkmenistan (Serakhs oasis), not Mesopotamia, so it supports the object "
        "class and its gendered domestic economy, not the Babylonian setting specifically."
    ),
}

# candidate_id substring -> sources to append
ADDITIONS = {
    "seals-documents::met:322538::Shabbat 60a:3": [EHSANI, BIVAR],
    "amulets-ritual::met:322408::Shabbat 61a:16": [MINOV],
    "amulets-ritual::met:322405::Shabbat 61a:16": [MINOV],
    "amulets-ritual::met:322405::Sanhedrin 67b:11": [MINOV],
    "tools-crafts::met:322783::Megillah 14b:4": [KOSSOWSKA],
}

APPROVED = [
    # contextual tier - scholarly_support >= 2, citations verified
    "amulets-ritual::met:322405::Shabbat 61a:16",
    "amulets-ritual::met:322408::Shabbat 61a:16",
    "amulets-ritual::met:322405::Sanhedrin 67b:11",
    "seals-documents::met:322771::Avodah Zarah 31a:10",
    "seals-documents::met:322538::Shabbat 60a:3",
    # parallel tier - fits >=3/3/2 on Bavli-region objects, no blocking question
    "lamps-light::met:322742::Shabbat 46a:7",
    "table-vessels::met:322406::Shabbat 43a:1",
    "tools-crafts::met:322783::Megillah 14b:4",
    "storage-vessels::met:322676::Avodah Zarah 65a:9",
    "storage-vessels::met:322402::Chullin 107a:9",
    "architecture-building::met:322628::Eruvin 76b:7",
    "jewelry-adornment::met:322780::Shabbat 63b:6",
    "storage-vessels::met:322716::Shabbat 78b:1",
]
NOT_APPROVED = [  # remain published research questions
    "dress-personal::met:322425::Shabbat 59b:11",       # Fars findspot; arukta unverified
    "games-play::met:323199::Sanhedrin 24b:15",         # Fars findspot; no OA kubbiya study
    "jewelry-adornment::met:323196::Shabbat 109a:1",    # Fars; Met records no function
    "medicine-grooming::met:323196::Shabbat 77b:4",     # Fars; function unestablished
    "table-vessels::met:322800::Shabbat 76b:7",         # blocked: Met dimension query open
    "weapons-armor::met:323474::Shabbat 62a:6",         # Fars; splint-vs-scale unresolved
    "architecture-building::met:322642::Bava Metzia 118b:2",  # glazed vs sun-dried mismatch
]

added = decided = 0
for d in data["decisions"]:
    cid = d["candidate_id"]
    for key, sources in ADDITIONS.items():
        if key in cid:
            existing = {s["citation"] for s in d.get("sources", [])}
            for s in sources:
                if s["citation"] not in existing:
                    d.setdefault("sources", []).append(s)
                    added += 1
    if d["decision"] == "shortlist":
        match = [k for k in APPROVED + NOT_APPROVED if k in cid]
        assert len(match) == 1, f"{cid}: matched {match}"
        d["editorial_decision"] = (
            "approved" if match[0] in APPROVED else "research_question"
        )
        d["editorial_decision_by"] = "Claude (delegated editorial authority, Sam's instruction 2026-08-23)"
        decided += 1

data["editorial"] = {
    "decided_at": "2026-08-23",
    "decided_by": "Claude, acting as project owner under Sam's explicit delegation of this session",
    "summary": "13 approved (5 contextual, 8 parallel), 7 retained as research questions, 2 holds unchanged.",
    "basis": (
        "Approval criteria: link_type contextual requires verified page-level citations; "
        "parallel requires object_type_fit=3, historical_fit=3, functional_fit>=2, no open "
        "question that would change the pairing, and a recorded findspot in or argued toward "
        "the Bavli's region. Leads resting solely on Fars (Qasr-i Abu Nasr) objects, on an "
        "unestablished object function, or blocked on a museum query are retained as "
        "research questions. Publication remains gated by rights-checked compile; nothing "
        "is public until deployed."
    ),
}
assert decided == 20, f"expected 20 shortlisted, touched {decided}"

REVIEW.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"sources appended: {added}; editorial decisions recorded: {decided}")
print("approved:", sum(1 for d in data['decisions'] if d.get('editorial_decision') == 'approved'))
