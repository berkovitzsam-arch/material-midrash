import inventory from '../../../data/worlds/rambam-inventory.json';
import review from '../../../data/worlds/rambam-review.json';
import pilot from '../../../data/worlds/rambam-pilot.json';
import documentaryPairings from './documentary-pairings.json';

// The Rambam world has no lexical-inventory JSON and no approved object–
// passage pairings yet (see rambam-review-report.md §9), so this module
// derives only from inventory + pilot + review, plus the documentary tier:
// `documentary-pairings.json` is compiled by `pipeline geniza-build` from
// editorial_decision == "approved" in scribal-family.json and is gated,
// verified output — not research questions. Nothing here approves anything else.

const objectByKey = new Map();
for (const object of inventory.objects) {
  objectByKey.set(object.key, object);
  for (const memberKey of object.member_keys ?? []) objectByKey.set(memberKey, object);
}

function sefariaUrl(ref) {
  return `https://www.sefaria.org/${ref.replaceAll(' ', '_')}`;
}

// Review sources here are recorded as prose strings, not objects. Extract a
// resolvable DOI link when one is present; otherwise render citation text only.
function sourceEntry(text) {
  const doi = text.match(/10\.\d{4,9}\/[^\s,;)]+/);
  return {
    citation: text,
    url: doi ? `https://doi.org/${doi[0].replace(/[.)]+$/, '')}` : null,
  };
}

function researchLead(decision) {
  const object = objectByKey.get(decision.object_key);
  return {
    id: decision.candidate_id,
    decision: decision.decision,
    family: decision.family,
    object: object ? {
      key: object.key,
      title: object.title,
      imageUrl: object.image_url,
      pageUrl: object.page_url,
      date: object.date_display,
      medium: object.medium,
      rights: object.rights,
      rightsTier: object.rights_tier,
      creditLine: object.credit_line,
      placeScope: object.place.scope,
      place: object.place.evidence,
    } : {
      key: decision.object_key,
      title: decision.object_key,
      imageUrl: '',
      pageUrl: '',
      date: '',
      medium: '',
      rights: '',
      rightsTier: 'research-only',
      creditLine: '',
      placeScope: 'unknown',
      place: 'Object metadata unavailable in the inventory',
    },
    textRef: decision.text_ref,
    textUrl: sefariaUrl(decision.text_ref),
    lexeme: decision.lexeme,
    linkType: decision.suggested_link_type,
    reason: decision.reason,
    workingAssertion: decision.suggested_assertion,
    unresolved: decision.unresolved ?? [],
    sources: (decision.sources ?? []).map(sourceEntry),
  };
}

// Documentary evidence: compiled by `pipeline geniza-build` from the
// scribal-family editorial decisions. Every document below carries a
// verbatim assertion, a verified rights note, and a Sefaria passage ref.
export const rambamDocumentary = {
  family: documentaryPairings.family,
  world: documentaryPairings.world,
  publicationMode: documentaryPairings.publication_mode,
  decidedAt: documentaryPairings.decided_at,
  decidedBy: documentaryPairings.decided_by,
  ruling: documentaryPairings.ruling,
  passageVerification: documentaryPairings.passage_verification,
  documents: (documentaryPairings.documents ?? []).map((doc) => ({
    id: doc.id,
    pgpid: doc.pgpid,
    shelfmark: doc.shelfmark,
    library: doc.library,
    documentType: doc.document_type,
    dateDisplay: doc.date_display,
    descriptionExcerpt: doc.description_excerpt,
    imageUrl: doc.image_url,
    manifestUrl: doc.manifest_url,
    pageUrl: doc.page_url,
    rightsLabel: doc.rights_label,
    rightsUrl: doc.rights_url,
    creditLine: doc.credit_line,
    linkType: doc.link_type,
    assertion: doc.assertion,
    passageRef: doc.proposed_passage_ref,
    sefariaUrl: sefariaUrl(doc.proposed_passage_ref),
  })),
};

export const rambamResearch = {
  generatedAt: inventory.generated_at,
  reviewedAt: review.reviewed_at,
  // No approved object–passage pairings exist for this world. The field stays
  // null so any future component fails loud rather than silently rendering an
  // empty set. Documentary evidence is separate: see rambamDocumentary.
  approvedPairings: [],
  approvedDecision: null,
  // Documentary evidence (top billing) — compiled by `pipeline geniza-build`.
  documentary: rambamDocumentary,
  inventory: {
    stats: inventory.stats,
    families: inventory.families,
  },
  currentQueue: {
    candidates: pilot.stats.pairing_candidates,
    families: pilot.stats.families,
    objects: pilot.stats.catalog_objects,
    distinctRefs: review.queue_reviewed.match(/(\d+) distinct refs/)?.[1] ?? null,
    placeScopes: pilot.stats.place_scopes ?? {},
    generatedAt: pilot.generated_at,
  },
  // Families the queue configured lexemes for but where the census holds zero
  // objects — the honest acquisition-gap list, derived not narrated.
  emptyFamilies: pilot.families
    .filter((family) => (family.objects ?? []).length === 0)
    .map((family) => ({
      slug: family.slug,
      display: family.display,
      lexemes: (family.lexemes ?? []).map((lexeme) => ({
        term: lexeme.term,
        gloss: lexeme.gloss,
      })),
    })),
  review: {
    coverage: review.coverage,
    questions: review.decisions
      .filter((decision) => decision.decision === 'shortlist')
      .map(researchLead),
    holds: review.decisions
      .filter((decision) => decision.decision === 'hold')
      .map(researchLead),
  },
};
